"""Graph -> QUBO reductions. Convention everywhere: minimize x^T Q x, x in {0,1}^n,
Q upper-triangular (diagonal = linear terms)."""
from __future__ import annotations

import numpy as np
import networkx as nx


def index_nodes(G: nx.Graph):
    nodes = list(G.nodes())
    return nodes, {v: i for i, v in enumerate(nodes)}


def energy(Q: np.ndarray, x: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    return float(x @ Q @ x)


def weight_matrix(G: nx.Graph, nodes, idx, weight: str | None) -> np.ndarray:
    n = len(nodes)
    W = np.zeros((n, n))
    for u, v, d in G.edges(data=True):
        if u == v:
            continue
        w = 1.0 if weight is None else float(d.get(weight, 1.0))
        W[idx[u], idx[v]] += w
        W[idx[v], idx[u]] += w
    return W


def maxcut_qubo(W: np.ndarray) -> np.ndarray:
    """maximize sum_{i<j} w_ij (x_i + x_j - 2 x_i x_j)  ==  minimize its negative."""
    Q = np.triu(2.0 * W, k=1)
    Q[np.diag_indices_from(Q)] = -W.sum(axis=1)
    return Q


def cut_value(W: np.ndarray, x: np.ndarray) -> float:
    x = np.asarray(x, dtype=float)
    return float(0.5 * np.sum(W * (x[:, None] != x[None, :])))


def mis_qubo(G: nx.Graph, nodes, idx, node_weight: str | None) -> tuple[np.ndarray, np.ndarray]:
    """minimize -sum w_i x_i + P sum_{(i,j) in E} x_i x_j,  P > max w."""
    n = len(nodes)
    w = np.array([1.0 if node_weight is None else float(G.nodes[v].get(node_weight, 1.0))
                  for v in nodes])
    P = 2.0 * float(w.max()) if n else 2.0
    Q = np.zeros((n, n))
    Q[np.diag_indices(n)] = -w
    for u, v in G.edges():
        if u == v:
            continue
        i, j = sorted((idx[u], idx[v]))
        Q[i, j] += P
    return Q, w


def modularity_matrix(G: nx.Graph, nodes, idx, weight: str | None):
    W = weight_matrix(G, nodes, idx, weight)
    k = W.sum(axis=1)
    two_m = k.sum()
    if two_m == 0:
        return np.zeros_like(W), W, 0.0
    B = W - np.outer(k, k) / two_m
    return B, W, two_m


def bisection_qubo(B: np.ndarray, group: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Newman divisive step. Maximize s^T B^(g) s with s = 2x-1 over nodes in `group`.
    s^T M s = 4 x^T M x - 4 (M 1)^T x + 1^T M 1  ->  minimize -(x^T M x - (M1)^T x)."""
    Bg = B[np.ix_(group, group)].copy()
    Bg[np.diag_indices_from(Bg)] -= Bg.sum(axis=1)
    r = Bg.sum(axis=1)
    Q = -np.triu(Bg + Bg.T - np.diag(np.diag(Bg)), k=1)
    Q[np.diag_indices_from(Q)] = -(np.diag(Bg) - r)
    return Q, Bg


def dominating_set_qubo(G: nx.Graph, nodes, idx, node_weight: str | None):
    """minimize sum w_i x_i + P sum_v (1 - x_v - sum_{u in N(v)} x_u)^2, upper-triangular."""
    n = len(nodes)
    w = np.array([
        1.0 if node_weight is None else float(G.nodes[v].get(node_weight, 1.0))
        for v in nodes
    ])
    P = 2.0 * float(w.max()) if n else 2.0
    Q = np.zeros((n, n))
    Q[np.diag_indices(n)] = w
    for v in nodes:
        closed_nb = sorted({idx[v]} | {idx[u] for u in G[v] if u != v})
        for i in closed_nb:
            Q[i, i] -= P
        for a in range(len(closed_nb)):
            for b in range(a + 1, len(closed_nb)):
                Q[closed_nb[a], closed_nb[b]] += 2.0 * P
    return Q, w


def graph_coloring_qubo(G: nx.Graph, nodes, idx, k: int) -> np.ndarray:
    """k-coloring QUBO over n*k binary variables x_{v,c}:
    P * sum_v (1 - sum_c x_{v,c})^2 + sum_{(u,v) in E} sum_c x_{u,c} x_{v,c}."""
    n = len(nodes)
    N = n * k
    P = max(2.0, float(G.number_of_edges()) + 1.0)
    Q = np.zeros((N, N))
    for i in range(n):
        base = i * k
        for c1 in range(k):
            Q[base + c1, base + c1] -= P
            for c2 in range(c1 + 1, k):
                Q[base + c1, base + c2] += 2.0 * P
    for u, v in G.edges():
        if u == v:
            continue
        iu, iv = sorted((idx[u], idx[v]))
        for c in range(k):
            Q[iu * k + c, iv * k + c] += 1.0
    return Q


def tsp_qubo(G: nx.Graph, nodes, idx, weight: str | None) -> tuple[np.ndarray, np.ndarray]:
    """TSP QUBO over n*n variables x_{i,t} (node i at tour position t)."""
    n = len(nodes)
    W = weight_matrix(G, nodes, idx, weight)
    max_w = float(W.max()) if n else 1.0
    P = 2.0 * max(max_w, 1.0) * max(n, 1)
    N = n * n
    Q = np.zeros((N, N))

    # Each node visited once + each time step has one node
    for i in range(n):
        for t1 in range(n):
            Q[i * n + t1, i * n + t1] -= 2.0 * P
            for t2 in range(t1 + 1, n):
                Q[i * n + t1, i * n + t2] += 2.0 * P
    for t in range(n):
        for i1 in range(n):
            for i2 in range(i1 + 1, n):
                Q[i1 * n + t, i2 * n + t] += 2.0 * P

    # Tour edge costs (or missing-edge penalty)
    for t in range(n):
        t_next = (t + 1) % n
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                cost = W[i, j] if W[i, j] > 0 else P
                a, b = sorted((i * n + t, j * n + t_next))
                Q[a, b] += cost
    return Q, W


def max_dicut_qubo(G: nx.DiGraph, nodes, idx, weight: str | None) -> tuple[np.ndarray, np.ndarray]:
    """maximize sum_{(u,v) in E} w_uv x_u (1 - x_v) == minimize sum w_uv (-x_u + x_u x_v)."""
    n = len(nodes)
    W = np.zeros((n, n))
    Q = np.zeros((n, n))
    for u, v, d in G.edges(data=True):
        if u == v:
            continue
        w = 1.0 if weight is None else float(d.get(weight, 1.0))
        iu, iv = idx[u], idx[v]
        W[iu, iv] += w
        Q[iu, iu] -= w
        a, b = sorted((iu, iv))
        Q[a, b] += w
    return Q, W


def max_k_cut_qubo(
    G: nx.Graph, nodes, idx, k: int, weight: str | None
) -> tuple[np.ndarray, np.ndarray]:
    """Max-k-Cut QUBO over n*k binary variables x_{v,c}:
    P * sum_v (1 - sum_c x_{v,c})^2 + sum_{(u,v) in E} w_uv sum_c x_{u,c} x_{v,c}."""
    n = len(nodes)
    W = weight_matrix(G, nodes, idx, weight)
    N = n * k
    P = 2.0 * max(float(W.sum()), 1.0)
    Q = np.zeros((N, N))
    for i in range(n):
        base = i * k
        for c1 in range(k):
            Q[base + c1, base + c1] -= P
            for c2 in range(c1 + 1, k):
                Q[base + c1, base + c2] += 2.0 * P
    for u, v, d in G.edges(data=True):
        if u == v:
            continue
        w = 1.0 if weight is None else float(d.get(weight, 1.0))
        iu, iv = sorted((idx[u], idx[v]))
        for c in range(k):
            Q[iu * k + c, iv * k + c] += w
    return Q, W
