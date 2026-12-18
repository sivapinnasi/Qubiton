# Research Papers & Public Benchmarks

This document collects the foundational research papers behind `ojanvu-nx`'s QUBO formulations and the standard public benchmark suites used to evaluate NP-hard graph solvers.

---

## 1. Foundational Research Papers

### 1.1 Ising / QUBO Formulations of NP-Hard Graph Problems
- **Title:** *Ising formulations of many NP problems*
- **Author:** Andrew Lucas
- **Venue:** *Frontiers in Physics*, 2:5 (2014) | Preprint: `arXiv:1302.5843`
- **DOI:** [10.3389/fphy.2014.00005](https://doi.org/10.3389/fphy.2014.00005)
- **Relevance to `ojanvu-nx`:** Provides the explicit QUBO/Ising penalty-method reductions used in `qubo.py` for Maximum Independent Set, Minimum Vertex Cover, Maximum Clique, Minimum Dominating Set, and $k$-Graph Coloring.

### 1.2 Modularity & Divisive Bisection
- **Title:** *Modularity and community structure in networks*
- **Author:** M. E. J. Newman
- **Venue:** *Proceedings of the National Academy of Sciences (PNAS)*, Vol. 103, No. 23, pp. 8577–8582 (June 2006)
- **DOI:** [10.1073/pnas.0601602103](https://doi.org/10.1073/pnas.0601602103)
- **Relevance to `ojanvu-nx`:** Introduces the modularity matrix $B_{ij} = A_{ij} - \frac{k_i k_j}{2m}$ and divisive bisection, which `modularity_communities` formulates as a dense QUBO at each split.

### 1.3 QUBO Modeling & Exact Penalty Methods
- **Title:** *Quantum Bridge Analytics I: A Tutorial on Formulating and Using QUBO Models*
- **Authors:** Fred Glover, Gary Kochenberger, and Yu Du
- **Venue:** *4OR: A Quarterly Journal of Operations Research*, Vol. 17, pp. 335–371 (2019) | Preprint: `arXiv:1811.11538`
- **Relevance to `ojanvu-nx`:** Standardizes the upper-triangular $\min x^T Q x$ ($x \in \{0,1\}^n$) convention and exact penalty selection used across all `ojanvu-nx` reductions.

---

## 2. Public Benchmark Suites

| Benchmark Suite | Primary Problems | Scale & Structure | How `ojanvu-nx` Runs It |
| --- | --- | --- | --- |
| **G-Set (Gset)** | Max-Cut / QUBO / Ising | `G1`–`G81`, 800–20,000 vertices (sparse & dense, $+1$ / $\pm 1$ weights) | `onx.max_cut(G)` automatically routes `> 512` variables to `solve_hybrid_qubo` |
| **DIMACS (2nd Challenge)** | Max-Clique, Max Independent Set, Graph Coloring | `.clq` and `.col` instances (`brock*`, `MANN*`, `p_hat*`, `myciel*`, `le450_*`) | `onx.max_clique(G)`, `onx.maximum_independent_set(G)`, `onx.graph_coloring(G, k)` |
| **Network Science Classics** | Community Detection (Modularity) | Zachary's Karate Club (`nx.karate_club_graph()`), Planted Partition | `onx.modularity_communities(G)` |

---

## 3. Running Public Benchmarks on Planck 2

You can benchmark any NetworkX graph or loaded DIMACS/G-Set graph against NetworkX heuristics with:

```python
import networkx as nx
import ojanvu_nx as onx

# Example: Zachary's Karate Club (34 nodes)
G = nx.karate_club_graph()
onx.compare(G)
```
