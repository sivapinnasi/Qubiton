"""Optional matplotlib visualization helpers for ojanvu-nx solutions."""
from __future__ import annotations

import networkx as nx


def _plt():
    try:
        import matplotlib.pyplot as plt
    except ImportError as e:
        raise ImportError("Visualization helpers require `pip install matplotlib`") from e
    return plt


def plot_cut(G: nx.Graph, S: set, T: set, ax=None):
    """Plot a Max-Cut partition (S vs T) with cut edges highlighted."""
    plt = _plt()
    if ax is None:
        _, ax = plt.subplots()
    pos = nx.spring_layout(G, seed=42)
    colors = ["#2563eb" if v in S else "#dc2626" for v in G.nodes()]
    cut_edges = [(u, v) for u, v in G.edges() if (u in S) != (v in S)]
    other_edges = [(u, v) for u, v in G.edges() if (u in S) == (v in S)]
    nx.draw_networkx_nodes(G, pos, node_color=colors, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=other_edges, alpha=0.25, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=cut_edges, edge_color="#16a34a", width=1.8, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=8, ax=ax)
    ax.set_title(f"Max-Cut (|S|={len(S)}, |T|={len(T)})")
    ax.axis("off")
    return ax


def plot_communities(G: nx.Graph, communities: list[set], ax=None):
    """Plot detected communities with distinct node colors."""
    plt = _plt()
    if ax is None:
        _, ax = plt.subplots()
    pos = nx.spring_layout(G, seed=42)
    cmap = {}
    for idx, comm in enumerate(communities):
        for v in comm:
            cmap[v] = idx
    colors = [cmap.get(v, 0) for v in G.nodes()]
    nx.draw(G, pos, node_color=colors, with_labels=True, font_size=8, ax=ax)
    ax.set_title(f"Communities ({len(communities)})")
    return ax


def plot_coloring(G: nx.Graph, coloring: dict, ax=None):
    """Plot a k-coloring solution."""
    plt = _plt()
    if ax is None:
        _, ax = plt.subplots()
    pos = nx.spring_layout(G, seed=42)
    colors = [coloring.get(v, 0) for v in G.nodes()]
    nx.draw(G, pos, node_color=colors, with_labels=True, font_size=8, ax=ax)
    ax.set_title("Graph Coloring")
    return ax
