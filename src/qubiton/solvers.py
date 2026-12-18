"""Public API: max_cut, maximum_independent_set, min_vertex_cover, modularity_communities.
Each returns (value, solution, Receipt)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import networkx as nx

from . import qubo as Q_
from .backends import BackendResult, get_backend
from .kernelize import peel_isolated
from .validate import validate_graph


@dataclass
class Receipt:
    backend: str
    job_ids: list
    verify_urls: list
    n_vars: int
    qubo_energy: float
    elapsed: float
    meta: dict

    @property
    def verified_on_hardware(self) -> bool:
        return self.backend == "planck2" and bool(self.job_ids)

    def __str__(self):
        urls = (
            ", ".join(self.verify_urls)
            if self.verify_urls
            else "none (no hardware receipt)"
        )
        return f"Receipt[{self.backend}] vars={self.n_vars} {self.elapsed:.2f}s verify: {urls}"


def _receipt(results: list[BackendResult], n_vars: int) -> Receipt:
    jobs = [r.job_id for r in results if r.job_id]
    return Receipt(results[0].backend, jobs, [r.verify_url for r in results if r.job_id],
                   n_vars, float(sum(r.energy for r in results)),
                   float(sum(r.elapsed for r in results)), results[0].meta)


def _run(Q, backend, name):
    return get_backend(backend).solve(Q, name=name)


# ---------------------------------------------------------------- Max-Cut
def max_cut(G: nx.Graph, weight: Optional[str] = "weight", backend=None):
    validate_graph(G)
    core, isolated = peel_isolated(G)
    nodes, idx = Q_.index_nodes(core)
    if not nodes:
        return (
            0.0,
            (set(isolated), set()),
            _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0),
        )
    W = Q_.weight_matrix(core, nodes, idx, weight)
    res = _run(Q_.maxcut_qubo(W), backend, "max_cut")
    x = res.x
    S = {v for v, i in idx.items() if x[i] == 1} | set(isolated)
    return Q_.cut_value(W, x), (S, set(G.nodes()) - S), _receipt([res], len(nodes))


# ------------------------------------------------- Independent set / cover
def _repair_is(G, nodes, idx, x, w):
    """Repair x into a valid independent set and greedily extend."""
    sel = {v for v in nodes if x[idx[v]] == 1}
    for u, v in G.edges():
        if u != v and u in sel and v in sel:
            sel.discard(u if w[idx[u]] <= w[idx[v]] else v)
    for v in sorted(nodes, key=lambda v: -w[idx[v]]):
        if v not in sel and not any(nb in sel for nb in G[v] if nb != v):
            sel.add(v)
    return sel


def maximum_independent_set(G: nx.Graph, weight: Optional[str] = None, backend=None):
    validate_graph(G)
    nodes, idx = Q_.index_nodes(G)
    Q, w = Q_.mis_qubo(G, nodes, idx, weight)
    res = _run(Q, backend, "max_independent_set")
    sel = _repair_is(G, nodes, idx, res.x, w)
    value = float(sum(w[idx[v]] for v in sel))
    return value, sel, _receipt([res], len(nodes))


def min_vertex_cover(G: nx.Graph, weight: Optional[str] = None, backend=None):
    value_is, iset, receipt = maximum_independent_set(G, weight=weight, backend=backend)
    cover = set(G.nodes()) - iset                      # complement of an IS is a vertex cover
    w = (lambda v: 1.0) if weight is None else (lambda v: float(G.nodes[v].get(weight, 1.0)))
    return float(sum(w(v) for v in cover)), cover, receipt


# ------------------------------------------------------------ Modularity
def _modularity(W, two_m, labels):
    if two_m == 0:
        return 0.0
    k = W.sum(axis=1)
    same = labels[:, None] == labels[None, :]
    return float(np.sum((W - np.outer(k, k) / two_m) * same) / two_m)


def modularity_communities(G: nx.Graph, weight: Optional[str] = "weight", backend=None,
                           max_communities: Optional[int] = None):
    """Newman divisive bisection; every split is a dense QUBO (<=512 vars -> native on Planck)."""
    validate_graph(G)
    if max_communities is not None and max_communities < 1:
        raise ValueError("max_communities must be >= 1")
    nodes, idx = Q_.index_nodes(G)
    n = len(nodes)
    B, W, two_m = Q_.modularity_matrix(G, nodes, idx, weight)
    labels = np.zeros(n, dtype=int)
    results: list[BackendResult] = []
    if two_m == 0 or n < 2:
        comms = [set(nodes)] if nodes else []
        return 0.0, comms, _receipt(results or [BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], n)
    queue, nxt = [0], 1
    while queue and (max_communities is None or nxt < max_communities):
        g = queue.pop(0)
        group = np.where(labels == g)[0]
        if len(group) < 2:
            continue
        Q, _ = Q_.bisection_qubo(B, group)
        res = _run(Q, backend, "modularity_split")
        results.append(res)
        s = res.x
        if s.sum() in (0, len(group)):
            continue
        trial = labels.copy()
        trial[group[s == 1]] = nxt
        if _modularity(W, two_m, trial) > _modularity(W, two_m, labels) + 1e-9:
            labels, nxt = trial, nxt + 1
            queue += [g, nxt - 1]
    q = _modularity(W, two_m, labels)
    comms = [{nodes[i] for i in np.where(labels == c)[0]} for c in np.unique(labels)]
    return q, comms, _receipt(results or [BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], n)


# -------------------------------------------------------------- Max-Clique
def max_clique(G: nx.Graph, weight: Optional[str] = None, backend=None):
    """Maximum (weighted) clique via maximum independent set on the complement graph."""
    G_comp = nx.complement(G)
    if weight is not None:
        for v, data in G.nodes(data=True):
            if weight in data:
                G_comp.nodes[v][weight] = data[weight]
    return maximum_independent_set(G_comp, weight=weight, backend=backend)


# ------------------------------------------------ Minimum Dominating Set
def _repair_dominating_set(G: nx.Graph, nodes, idx, x, w):
    sel = {v for v in nodes if x[idx[v]] == 1}
    covered = set(sel)
    for v in sel:
        covered.update(G[v])
    while len(covered) < len(nodes):
        best_v = min(
            (v for v in nodes if v not in sel),
            key=lambda v: w[idx[v]] / max(1, len(({v} | set(G[v])) - covered)),
        )
        sel.add(best_v)
        covered.add(best_v)
        covered.update(G[best_v])
    for v in sorted(sel, key=lambda v: -w[idx[v]]):
        trial = sel - {v}
        cov = set(trial)
        for u in trial:
            cov.update(G[u])
        if len(cov) == len(nodes):
            sel = trial
    return sel


def min_dominating_set(G: nx.Graph, weight: Optional[str] = None, backend=None):
    validate_graph(G)
    nodes, idx = Q_.index_nodes(G)
    if not nodes:
        return 0.0, set(), _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0)
    Q, w = Q_.dominating_set_qubo(G, nodes, idx, weight)
    res = _run(Q, backend, "min_dominating_set")
    sel = _repair_dominating_set(G, nodes, idx, res.x, w)
    value = float(sum(w[idx[v]] for v in sel))
    return value, sel, _receipt([res], len(nodes))


# ---------------------------------------------------------- Graph Coloring
def _repair_coloring(G: nx.Graph, coloring: dict, k: int) -> dict:
    """Greedily recolor conflicting nodes to minimize edge conflicts."""
    coloring = dict(coloring)
    for u, v in G.edges():
        if u != v and coloring[u] == coloring[v]:
            for node in (u, v):
                used = {coloring[nb] for nb in G[node] if nb != node}
                free = [c for c in range(k) if c not in used]
                if free:
                    coloring[node] = free[0]
                    break
    return coloring


def graph_coloring(G: nx.Graph, k: int, backend=None):
    """k-coloring on Planck 2. Returns (num_conflicts, coloring_dict, Receipt)."""
    validate_graph(G)
    if k < 1:
        raise ValueError("k must be >= 1")
    nodes, idx = Q_.index_nodes(G)
    n = len(nodes)
    if n == 0:
        return 0, {}, _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0)
    Q = Q_.graph_coloring_qubo(G, nodes, idx, k)
    res = _run(Q, backend, f"graph_coloring_k{k}")
    x = res.x.reshape(n, k)
    coloring = {}
    for v, i in idx.items():
        ones = np.where(x[i] == 1)[0]
        coloring[v] = int(ones[0]) if len(ones) > 0 else 0
    coloring = _repair_coloring(G, coloring, k)
    conflicts = sum(1 for u, v in G.edges() if u != v and coloring[u] == coloring[v])
    return conflicts, coloring, _receipt([res], n * k)


# ---------------------------------------------- Traveling Salesperson (TSP)
def tsp(G: nx.Graph, weight: Optional[str] = "weight", backend=None):
    """Traveling Salesperson Problem on Planck 2. Returns (tour_length, tour_list, Receipt)."""
    validate_graph(G)
    nodes, idx = Q_.index_nodes(G)
    n = len(nodes)
    if n < 2:
        return 0.0, list(nodes), _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], n)
    Q, W = Q_.tsp_qubo(G, nodes, idx, weight)
    res = _run(Q, backend, "tsp")
    x = res.x.reshape(n, n)
    tour_idx: list[int] = []
    used = set()
    for t in range(n):
        candidates = [i for i in range(n) if x[i, t] == 1 and i not in used]
        chosen = candidates[0] if candidates else next(i for i in range(n) if i not in used)
        tour_idx.append(chosen)
        used.add(chosen)
    length = float(sum(W[tour_idx[t], tour_idx[(t + 1) % n]] for t in range(n)))
    return length, [nodes[i] for i in tour_idx], _receipt([res], n * n)


# --------------------------------------------------------- Directed Max-Cut
def max_dicut(G: nx.DiGraph, weight: Optional[str] = "weight", backend=None):
    """Directed Max-Cut on Planck 2. Maximizes edges from S to T."""
    if not isinstance(G, nx.DiGraph) or G.is_multigraph():
        raise TypeError("Expected a simple networkx.DiGraph")
    nodes, idx = Q_.index_nodes(G)
    if not nodes:
        return 0.0, (set(), set()), _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0)
    Q, W = Q_.max_dicut_qubo(G, nodes, idx, weight)
    res = _run(Q, backend, "max_dicut")
    x = res.x
    S = {v for v, i in idx.items() if x[i] == 1}
    cut = float(
        sum(
            W[i, j]
            for i in range(len(nodes))
            for j in range(len(nodes))
            if x[i] == 1 and x[j] == 0
        )
    )
    return cut, (S, set(nodes) - S), _receipt([res], len(nodes))


# --------------------------------------------------------------- Max-k-Cut
def max_k_cut(G: nx.Graph, k: int = 3, weight: Optional[str] = "weight", backend=None):
    """Partition nodes into k sets to maximize crossing edge weight."""
    validate_graph(G)
    if k < 2:
        raise ValueError("k must be >= 2")
    nodes, idx = Q_.index_nodes(G)
    n = len(nodes)
    if n == 0:
        return (
            0.0,
            [set() for _ in range(k)],
            _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0),
        )
    Q, W = Q_.max_k_cut_qubo(G, nodes, idx, k, weight)
    res = _run(Q, backend, f"max_{k}_cut")
    x = res.x.reshape(n, k)
    assign = {}
    for v, i in idx.items():
        ones = np.where(x[i] == 1)[0]
        assign[v] = int(ones[0]) if len(ones) > 0 else 0
    parts = [{v for v, c in assign.items() if c == ci} for ci in range(k)]
    cut = float(
        sum(
            W[idx[u], idx[v]]
            for u, v in G.edges()
            if u != v and assign[u] != assign[v]
        )
    )
    return cut, parts, _receipt([res], n * k)


# ------------------------------------------- Minimum Feedback Vertex Set
def minimum_feedback_vertex_set(G: nx.DiGraph, weight: Optional[str] = None, backend=None):
    """Minimum Feedback Vertex Set on a directed graph (smallest node set breaking all cycles)."""
    if not isinstance(G, nx.DiGraph) or G.is_multigraph():
        raise TypeError("Expected a simple networkx.DiGraph")
    nodes, idx = Q_.index_nodes(G)
    if not nodes:
        return 0.0, set(), _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0)
    # Formulate via undirected conflict graph of 2-cycles and directed cycles
    # Use MIS on the undirected skeleton as initial QUBO, then repair to ensure DAG
    G_undir = G.to_undirected()
    Q, w = Q_.mis_qubo(G_undir, nodes, idx, weight)
    res = _run(Q, backend, "min_feedback_vertex_set")
    # Nodes with x_i == 0 are candidates for removal; repair to guarantee remaining graph is a DAG
    keep = {v for v in nodes if res.x[idx[v]] == 1}
    sub = G.subgraph(keep).copy()
    while not nx.is_directed_acyclic_graph(sub):
        cycle = nx.find_cycle(sub)
        u = min((edge[0] for edge in cycle), key=lambda v: w[idx[v]])
        keep.discard(u)
        sub.remove_node(u)
    fvs = set(nodes) - keep
    value = float(sum(w[idx[v]] for v in fvs))
    return value, fvs, _receipt([res], len(nodes))


# ------------------------------------------------------- Chromatic Number
def chromatic_number(G: nx.Graph, backend=None):
    """Find minimum k with 0 conflicts via binary search over graph_coloring."""
    validate_graph(G)
    if G.number_of_nodes() == 0:
        return 0, {}, _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0)
    if G.number_of_edges() == 0:
        col = {v: 0 for v in G.nodes()}
        return 1, col, _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], 0)
    max_deg = max(deg for _, deg in G.degree())
    lo, hi = 2, max_deg + 1
    best_k, best_col, best_r = hi, {}, None
    while lo <= hi:
        mid = (lo + hi) // 2
        conflicts, col, r = graph_coloring(G, k=mid, backend=backend)
        if conflicts == 0:
            best_k, best_col, best_r = mid, col, r
            hi = mid - 1
        else:
            lo = mid + 1
    if best_r is None:
        _, best_col, best_r = graph_coloring(G, k=best_k, backend=backend)
    return best_k, best_col, best_r


# ------------------------------------------------------- Hamiltonian Path
def hamiltonian_path(G: nx.Graph, backend=None):
    """Find a Hamiltonian path on Planck 2. Returns (is_valid, path_list, Receipt)."""
    validate_graph(G)
    n = G.number_of_nodes()
    if n < 2:
        return True, list(G.nodes()), _receipt([BackendResult(np.zeros(0), 0.0, "planck2", 0.0)], n)
    _, tour, r = tsp(G, weight=None, backend=backend)
    valid = all(G.has_edge(tour[i], tour[i + 1]) for i in range(n - 1))
    return valid, tour, r
