"""Command-line interface for qubiton."""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional, Sequence

import networkx as nx

from .backends import configure
from .compare import compare
from .io import load_dimacs, load_gset
from . import solvers


def _load_graph(path: str) -> nx.Graph:
    p = Path(path)
    ext = p.suffix.lower()
    if ext in (".clq", ".col"):
        return load_dimacs(p)
    if ext in (".gset", ".txt"):
        return load_gset(p)
    if ext == ".gml":
        return nx.read_gml(p)
    if ext == ".graphml":
        return nx.read_graphml(p)
    return nx.read_edgelist(p, nodetype=int)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="qubiton",
        description="Run NP-hard NetworkX graph solvers on Ojanvu Planck 2.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_solve = sub.add_parser("solve", help="Solve a single NP-hard graph problem.")
    p_solve.add_argument(
        "graph",
        help="Path to graph file (.edgelist, .clq, .col, .gset, .gml, .graphml)",
    )
    p_solve.add_argument(
        "--problem",
        default="max_cut",
        choices=[
            "max_cut",
            "maximum_independent_set",
            "min_vertex_cover",
            "modularity_communities",
            "max_clique",
            "min_dominating_set",
            "graph_coloring",
            "tsp",
        ],
    )
    p_solve.add_argument("--k", type=int, default=4, help="Number of colors for graph_coloring")
    p_solve.add_argument("--shots", type=int, default=None, help="Override Planck 2 shots")

    p_cmp = sub.add_parser("compare", help="Compare NetworkX heuristics vs Ojanvu Planck 2.")
    p_cmp.add_argument("graph", help="Path to graph file")
    p_cmp.add_argument("--shots", type=int, default=None, help="Override Planck 2 shots")

    args = parser.parse_args(argv)
    if args.shots is not None:
        configure(shots=args.shots)

    G = _load_graph(args.graph)
    if args.command == "compare":
        compare(G, verbose=True)
        return 0

    if args.problem == "graph_coloring":
        val, sol, receipt = solvers.graph_coloring(G, k=args.k)
    else:
        val, sol, receipt = getattr(solvers, args.problem)(G)

    print(f"problem={args.problem} value={val}")
    print(receipt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
