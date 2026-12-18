"""Solution validators for ojanvu-nx graph solvers."""
from __future__ import annotations

import networkx as nx


def validate_graph(G: nx.Graph) -> None:
    if not isinstance(G, nx.Graph) or G.is_directed() or G.is_multigraph():
        raise TypeError("Expected an undirected simple networkx.Graph")


def is_valid_cut(G: nx.Graph, S: set, T: set) -> bool:
    nodes = set(G.nodes())
    return (S | T) == nodes and not (S & T)


def is_valid_independent_set(G: nx.Graph, iset: set) -> bool:
    return iset.issubset(G.nodes()) and all(
        not G.has_edge(u, v) for u in iset for v in iset if u != v
    )


def is_valid_vertex_cover(G: nx.Graph, cover: set) -> bool:
    return cover.issubset(G.nodes()) and all(
        u in cover or v in cover for u, v in G.edges() if u != v
    )


def is_valid_clique(G: nx.Graph, clique: set) -> bool:
    return clique.issubset(G.nodes()) and all(
        G.has_edge(u, v) for u in clique for v in clique if u != v
    )


def is_valid_dominating_set(G: nx.Graph, dom: set) -> bool:
    if not dom.issubset(G.nodes()):
        return False
    covered = set(dom)
    for v in dom:
        covered.update(G[v])
    return covered == set(G.nodes())


def is_valid_coloring(G: nx.Graph, coloring: dict, k: int) -> bool:
    if set(coloring.keys()) != set(G.nodes()):
        return False
    if any(not isinstance(c, int) or c < 0 or c >= k for c in coloring.values()):
        return False
    return all(coloring[u] != coloring[v] for u, v in G.edges() if u != v)
