"""onx.compare(G): NetworkX heuristics vs Ojanvu Planck 2, side by side."""
from __future__ import annotations

import time

import networkx as nx

from . import solvers
from .backends import get_backend

PROBLEMS = ("max_cut", "maximum_independent_set", "min_vertex_cover", "modularity_communities")


def _nx_baseline(G: nx.Graph, problem: str):
    A = nx.algorithms
    t = time.perf_counter()
    if problem == "max_cut":
        val, _ = A.approximation.one_exchange(G)
    elif problem == "maximum_independent_set":
        val = len(A.approximation.maximum_independent_set(G))
    elif problem == "min_vertex_cover":
        val = len(A.approximation.min_weighted_vertex_cover(G))
    else:
        val = nx.community.modularity(G, nx.community.greedy_modularity_communities(G))
    return float(val), time.perf_counter() - t


def compare(G: nx.Graph, problems=PROBLEMS, backend=None, verbose: bool = True):
    """Run all problems on NetworkX heuristics and Ojanvu Planck 2, returning comparison rows."""
    planck = get_backend(backend)
    higher_better = {
        "max_cut": True,
        "maximum_independent_set": True,
        "min_vertex_cover": False,
        "modularity_communities": True,
    }
    rows = []
    for p in problems:
        fn = getattr(solvers, p)
        nx_val, nx_t = _nx_baseline(G, p)
        q_val, _, q_r = fn(G, backend=planck)
        if nx_val == 0:
            gain_pct = float("nan")
        else:
            g = (q_val - nx_val) / abs(nx_val) * 100
            gain_pct = g if higher_better[p] else -g
        rows.append(
            dict(
                problem=p,
                networkx=nx_val,
                ojanvu=q_val,
                gain_vs_networkx_pct=gain_pct,
                backend=q_r.backend,
                receipt=q_r,
                nx_time=nx_t,
                ojanvu_time=q_r.elapsed,
            )
        )
    if verbose:
        print(f"{'problem':26}{'NetworkX':>10}{'ojanvu':>10}{'vs NX':>9}  backend")
        for r in rows:
            print(
                f"{r['problem']:26}{r['networkx']:>10.4g}{r['ojanvu']:>10.4g}"
                f"{r['gain_vs_networkx_pct']:>+8.1f}%  {r['backend']}"
            )
        for r in rows:
            for u in r["receipt"].verify_urls:
                print(f"  receipt {r['problem']}: {u}")
    return rows
