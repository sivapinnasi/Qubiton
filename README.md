# qubiton

Drop-in NP-hard graph solvers for **NetworkX**, backed by **Ojanvu Planck 2** quantum hardware (`ojanvu`).

---

## Features

- **Drop-in NetworkX API**: Pass any `nx.Graph` and get domain-level results (`max_cut`, `maximum_independent_set`, `min_vertex_cover`, `modularity_communities`).
- **Automatic Hardware Routing**:
  - `<= 512` variables: solved natively on Planck 2 via `client.solve_qubo(...)`.
  - `> 512` variables: solved via `client.solve_hybrid_qubo(...)` (sparse BQM decomposition).
- **Verifiable Receipts**: Every hardware run returns a `Receipt` with job IDs and verification URLs (`https://cloud.ojanvu.com/verify?job=...`).
- **Side-by-Side Benchmarking**: `qb.compare(G)` compares NetworkX heuristics against Ojanvu Planck 2.

---

## Installation

```bash
pip install qubiton
```

For local development from source:

```bash
git clone https://github.com/sivapinnasi/qubiton.git
cd qubiton
pip install -e ".[dev]"
```

---

## Authentication

Get your API key from [cloud.ojanvu.com](https://cloud.ojanvu.com/) (API & SDK tab) and set it as an environment variable:

**Linux / macOS**
```bash
export OJANVU_API_KEY="oj_live_your_key_here"
```

**Windows (PowerShell)**
```powershell
$env:OJANVU_API_KEY="oj_live_your_key_here"
```

Or configure it in Python:

```python
import qubiton as qb

qb.configure(api_key="oj_live_your_key_here")
```

---

## Quickstart

```python
import networkx as nx
import qubiton as qb

# Uses OJANVU_API_KEY from environment, or call qb.configure(api_key="...")
G = nx.gnp_random_graph(32, 0.5, seed=1)

cut_value, (S, T), receipt = qb.max_cut(G)
print(f"Max-Cut: {cut_value}, |S|={len(S)}, |T|={len(T)}")
print(receipt)
```

---

## Complete Usage Guide & Code Snippets

### 1. Max-Cut (`qb.max_cut`)

Partitions nodes into two sets `(S, T)` to maximize the total weight of edges crossing the cut.

```python
import networkx as nx
import qubiton as qb

G = nx.karate_club_graph()
cut_value, (S, T), receipt = qb.max_cut(G)

print("Cut value:", cut_value)
print("Partition S:", S)
print("Partition T:", T)
print("Verified on hardware:", receipt.verified_on_hardware)
print("Verify URLs:", receipt.verify_urls)
```

**Weighted Max-Cut:**
```python
G = nx.Graph()
G.add_edge("A", "B", weight=3.5)
G.add_edge("B", "C", weight=1.2)
G.add_edge("A", "C", weight=2.0)

cut_value, (S, T), receipt = qb.max_cut(G, weight="weight")
```

---

### 2. Maximum Independent Set (`qb.maximum_independent_set`)

Finds the largest set of mutually non-adjacent nodes.

```python
import networkx as nx
import qubiton as qb

G = nx.gnp_random_graph(24, 0.4, seed=42)
size, iset, receipt = qb.maximum_independent_set(G)

print("Independent set size:", size)
print("Nodes:", iset)
print(receipt)
```

**Weighted Maximum Independent Set** (pass node weight attribute name):
```python
G = nx.path_graph(5)
for node in G.nodes():
    G.nodes[node]["priority"] = float(node + 1)

total_weight, iset, receipt = qb.maximum_independent_set(G, weight="priority")
print("Total weight:", total_weight, "Selected:", iset)
```

---

### 3. Minimum Vertex Cover (`qb.min_vertex_cover`)

Finds the smallest set of nodes such that every edge in `G` has at least one endpoint in the set.

```python
import networkx as nx
import qubiton as qb

G = nx.gnp_random_graph(24, 0.4, seed=42)
size, cover, receipt = qb.min_vertex_cover(G)

print("Vertex cover size:", size)
print("Cover nodes:", cover)
print(receipt)
```

**Weighted Minimum Vertex Cover:**
```python
total_weight, cover, receipt = qb.min_vertex_cover(G, weight="cost")
```

---

### 4. Community Detection (`qb.modularity_communities`)

Uses Newman divisive bisection—each split is solved as a dense QUBO on Planck 2.

```python
import networkx as nx
import qubiton as qb

G = nx.planted_partition_graph(4, 10, 0.6, 0.05, seed=3)
modularity, communities, receipt = qb.modularity_communities(G, max_communities=4)

print(f"Modularity Q = {modularity:.4f}")
print(f"Found {len(communities)} communities")
print("Job IDs:", receipt.job_ids)
```

---

### 5. Maximum Clique, Minimum Dominating Set, Graph Coloring & TSP

```python
# Maximum Clique
size, clique, receipt = qb.max_clique(G)

# Minimum Dominating Set
size, dom, receipt = qb.min_dominating_set(G)

# k-Graph Coloring (with greedy conflict repair)
conflicts, coloring, receipt = qb.graph_coloring(G, k=5)

# Traveling Salesperson Problem (TSP)
length, tour, receipt = qb.tsp(G, weight="weight")
```

### 6. Async & Batch Execution

```python
backend = qb.PlanckBackend(shots=200)
job = backend.submit(Q, name="async-qubo")
result = job.result(timeout_sec=120)

results = backend.solve_batch([Q1, Q2], names=["job-1", "job-2"])
```

---

## Documentation & Benchmarks

- [Validation & Live Benchmarks](docs/VALIDATION_AND_BENCHMARKS.md)
- [Research Papers & Public Benchmarks](docs/RESEARCH_AND_BENCHMARKS.md)

---

### 7. Side-by-Side Benchmarking (`qb.compare`)

Compare NetworkX's built-in heuristics against Ojanvu Planck 2 across all four problems:

```python
import networkx as nx
import qubiton as qb

G = nx.gnp_random_graph(32, 0.5, seed=1)
rows = qb.compare(G)
```

Sample output:
```text
problem                     NetworkX    ojanvu    vs NX  backend
max_cut                          ...       ...    +...%  planck2
maximum_independent_set          ...       ...    +...%  planck2
min_vertex_cover                 ...       ...    +...%  planck2
modularity_communities           ...       ...    +...%  planck2
  receipt max_cut: https://cloud.ojanvu.com/verify?job=...
```

---

### 6. Configuration & Custom Backend (`qb.configure`, `PlanckBackend`)

You can customize shots, hybrid block shots, dense variable limit, or pass a custom `PlanckBackend` instance:

```python
import qubiton as qb

# Global defaults
qb.configure(
    api_key="oj_live_your_key_here",
    shots=400,
    shots_per_block=64,
    native_dense_limit=512,
)

# Or per-call backend
backend = qb.PlanckBackend(shots=1000)
cut, (S, T), receipt = qb.max_cut(G, backend=backend)
```

---

### 7. Inspecting `Receipt`

Every solver returns `(value, solution, receipt)`:

```python
print(receipt.backend)              # "planck2"
print(receipt.job_ids)              # ["oj_job_..."]
print(receipt.verify_urls)          # ["https://cloud.ojanvu.com/verify?job=..."]
print(receipt.verified_on_hardware) # True
print(receipt.n_vars)               # number of QUBO variables
print(receipt.qubo_energy)          # x^T Q x
print(receipt.elapsed)              # execution time in seconds
print(receipt.meta)                 # {"route": "native-dense" | "hybrid-bqm", "shots": ...}
```

---

## Running Tests

Unit tests (no API key required):
```bash
pytest -v
```

Full live hardware test suite (requires `OJANVU_API_KEY`):
```bash
export OJANVU_API_KEY="oj_live_your_key_here"
pytest -v
```

---

## Credits

`qubiton` is developed independently by **Pinnasi Siva Kumar** with the support of **Ojanvu Quantum Labs** ([ojanvu.com](https://ojanvu.com) · [cloud.ojanvu.com](https://cloud.ojanvu.com)), creators of the **Planck 2** 336-qubit room-temperature optical quantum computer with all-to-all connectivity.

---

## License

Apache-2.0 — see [LICENSE](LICENSE).
