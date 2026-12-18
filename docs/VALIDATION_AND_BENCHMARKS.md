# Validation & Live Benchmarks

## 1. Input & Solution Validation

`qubiton` validates both inputs and hardware-returned solutions:

- **Graph Input Validation (`qb.validate_graph(G)`)**:
  - Enforces that `G` is an undirected, simple `networkx.Graph` (raises `TypeError` for directed graphs, multigraphs, or non-NetworkX objects).
- **Parameter Validation**:
  - `graph_coloring(G, k)` requires `k >= 1`.
  - `modularity_communities(G, max_communities=...)` requires `max_communities >= 1` when specified.
- **Solution Validators** (exported from `qubiton`):
  - `is_valid_cut(G, S, T)` — verifies `S` and `T` form a disjoint partition of `G.nodes()`.
  - `is_valid_independent_set(G, iset)` — verifies no two selected nodes share an edge.
  - `is_valid_vertex_cover(G, cover)` — verifies every edge has at least one endpoint in `cover`.
  - `is_valid_clique(G, clique)` — verifies every pair of selected nodes is connected by an edge.
  - `is_valid_dominating_set(G, dom)` — verifies every node in `G` is either in `dom` or adjacent to a node in `dom`.
  - `is_valid_coloring(G, coloring, k)` — verifies all nodes have a color in `0..k-1` with no monochromatic edges.

---

## 2. Live Planck 2 Benchmark Results

Executed via `python scripts/benchmark.py` on **Ojanvu Planck 2** hardware (`backend="planck2"`).

### `gnp_16_0.5` ($n = 16$, $m = 56$, `seed=1`)

| Problem | NetworkX | qubiton (Planck 2) | Gain vs NX | Verification URL |
| --- | ---: | ---: | ---: | --- |
| `max_cut` | 40 | 40 | +0.0% | https://cloud.ojanvu.com/verify?job=oj_job_13ba84e614c5412e |
| `maximum_independent_set` | 5 | 5 | +0.0% | https://cloud.ojanvu.com/verify?job=oj_job_4c4bf0218b7849b1 |
| `min_vertex_cover` | 12 | 11 | +8.3% | https://cloud.ojanvu.com/verify?job=oj_job_c42a69ab8a1949ab |
| `modularity_communities` | 0.128 | 0.1386 | +8.2% | https://cloud.ojanvu.com/verify?job=oj_job_29d48a1b6c054f3e |

### `gnp_32_0.5` ($n = 32$, $m = 244$, `seed=1`)

| Problem | NetworkX | qubiton (Planck 2) | Gain vs NX | Verification URL |
| --- | ---: | ---: | ---: | --- |
| `max_cut` | 154 | 159 | +3.2% | https://cloud.ojanvu.com/verify?job=oj_job_8b49d949735241b1 |
| `maximum_independent_set` | 5 | 6 | +20.0% | https://cloud.ojanvu.com/verify?job=oj_job_6edbb0c09f884742 |
| `min_vertex_cover` | 29 | 26 | +10.3% | https://cloud.ojanvu.com/verify?job=oj_job_7a416c17ffe84c45 |
| `modularity_communities` | 0.09834 | 0.1247 | +26.9% | https://cloud.ojanvu.com/verify?job=oj_job_f1494abdcd8f479e |

```mermaid
xychart-beta
    title "gnp_32_0.5: qubiton (Planck 2) Gain Over NetworkX (%)"
    x-axis ["Max-Cut", "Max Independent Set", "Min Vertex Cover", "Modularity"]
    y-axis "Gain (%)" 0 --> 30
    bar [3.2, 20.0, 10.3, 26.9]
```

### Zachary's Karate Club ($n = 34$, $m = 78$)

| Problem | NetworkX | qubiton (Planck 2) | Gain vs NX | Verification URL |
| --- | ---: | ---: | ---: | --- |
| `max_cut` | 61 | 179 | **+193.4%** | https://cloud.ojanvu.com/verify?job=oj_job_4a78f839e95443f3 |
| `maximum_independent_set` | 19 | 20 | **+5.3%** | https://cloud.ojanvu.com/verify?job=oj_job_4d003e3a76244a5d |
| `min_vertex_cover` | 17 | 14 | **+17.6%** | https://cloud.ojanvu.com/verify?job=oj_job_ac26c8dbb5e74b8e |
| `modularity_communities` | 0.411 | 0.4449 | **+8.3%** | https://cloud.ojanvu.com/verify?job=oj_job_5b00f60a25c244db |

```mermaid
xychart-beta
    title "Zachary's Karate Club: qubiton (Planck 2) Gain Over NetworkX (%)"
    x-axis ["Max-Cut", "Max Independent Set", "Min Vertex Cover", "Modularity"]
    y-axis "Gain (%)" 0 --> 200
    bar [193.4, 5.3, 17.6, 8.3]
```

Additional `0.2.0` solvers on Zachary's Karate Club (all verified on hardware):
- `max_clique`: **5.0** (`valid=True`)
- `min_dominating_set`: **4.0** (`valid=True`)
- `graph_coloring(k=5)`: `conflicts=11` (`valid=False`)

### Large-Scale Hybrid BQM (`gnp_600_0.05`, $n = 600 > 512$, `seed=1`)

| Problem | Route | NetworkX | qubiton (Planck 2) | Gain vs NX | Verification URL |
| --- | --- | ---: | ---: | ---: | --- |
| `max_cut` | `hybrid-bqm` | 5495 | 5632 | **+2.5%** | https://cloud.ojanvu.com/verify?job=oj_job_16eeb38a1fee4258 |
