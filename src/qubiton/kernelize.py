"""Graph kernelization helpers to reduce QUBO variable count before Planck 2."""
from __future__ import annotations

import networkx as nx


def peel_isolated(G: nx.Graph) -> tuple[nx.Graph, list]:
    """Return (subgraph_without_isolated_nodes, list_of_isolated_nodes)."""
    isolated = [v for v, deg in G.degree() if deg == 0]
    if not isolated:
        return G, []
    core = G.subgraph([v for v in G.nodes() if v not in set(isolated)]).copy()
    return core, isolated
