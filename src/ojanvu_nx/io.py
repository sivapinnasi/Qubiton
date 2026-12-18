"""Graph loaders for standard DIMACS (.clq, .col) and G-Set (.txt) benchmarks."""
from __future__ import annotations

from pathlib import Path

import networkx as nx


def load_dimacs(path: str | Path) -> nx.Graph:
    """Load a DIMACS .clq or .col graph file into an undirected networkx.Graph."""
    G = nx.Graph()
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("c"):
                continue
            parts = line.split()
            if parts[0] == "p" and len(parts) >= 3:
                n = int(parts[2])
                G.add_nodes_from(range(1, n + 1))
            elif parts[0] == "e" and len(parts) >= 3:
                u, v = int(parts[1]), int(parts[2])
                G.add_edge(u, v)
    return G


def load_gset(path: str | Path) -> nx.Graph:
    """Load a G-Set benchmark file (header: n m, then u v weight) into a networkx.Graph."""
    G = nx.Graph()
    with open(path, "r", encoding="utf-8") as f:
        header_seen = False
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or line.startswith("%"):
                continue
            parts = line.split()
            if not header_seen:
                n = int(parts[0])
                G.add_nodes_from(range(1, n + 1))
                header_seen = True
                continue
            u, v = int(parts[0]), int(parts[1])
            w = float(parts[2]) if len(parts) >= 3 else 1.0
            G.add_edge(u, v, weight=w)
    return G
