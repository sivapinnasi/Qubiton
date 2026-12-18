"""Live benchmark script comparing NetworkX heuristics vs Ojanvu Planck 2."""
import os
import networkx as nx
import ojanvu_nx as onx


def main():
    if not os.environ.get("OJANVU_API_KEY"):
        raise RuntimeError("Set OJANVU_API_KEY before running benchmarks.")

    graphs = [
        ("gnp_16_0.5", nx.gnp_random_graph(16, 0.5, seed=1)),
        ("gnp_32_0.5", nx.gnp_random_graph(32, 0.5, seed=1)),
    ]
    for name, G in graphs:
        print(f"\n=== {name} (n={G.number_of_nodes()}, m={G.number_of_edges()}) ===")
        onx.compare(G, verbose=True)


if __name__ == "__main__":
    main()
