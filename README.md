<div align="center">

# qubiton

**Drop-in NP-hard graph optimization solvers for NetworkX, backed by Ojanvu Planck 2 quantum hardware.**

[![PyPI](https://img.shields.io/badge/PyPI-qubiton-0ea5e9?style=flat-square&logo=pypi&logoColor=white)](https://pypi.org/project/qubiton/)
[![GitHub](https://img.shields.io/badge/GitHub-sivapinnasi%2FQubiton-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/sivapinnasi/Qubiton)
[![CI](https://github.com/sivapinnasi/Qubiton/actions/workflows/ci.yml/badge.svg)](https://github.com/sivapinnasi/Qubiton/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-Apache--2.0-22c55e?style=flat-square)](LICENSE)

[Installation](#installation) · [Quickstart](#quickstart) · [Live Benchmarks](#live-hardware-benchmarks) · [API Guide](#api-guide) · [Docs](docs/VALIDATION_AND_BENCHMARKS.md)

</div>

---

## Overview

`qubiton` brings quantum-accelerated combinatorial optimization to **NetworkX** graphs. Pass any `nx.Graph` or `nx.DiGraph` and receive domain-level solutions with cryptographic hardware verification receipts—without writing QUBO matrices or quantum circuits manually.

| Capability | Details |
| --- | --- |
| **Native Dense QUBO** | `<= 512` variables routed directly to Planck 2 via `client.solve_qubo(...)` |
| **Hybrid BQM** | `> 512` variables decomposed automatically via `client.solve_hybrid_qubo(...)` |
| **Hardware Receipts** | Every run returns a `Receipt` with job IDs and `cloud.ojanvu.com/verify?job=...` |
| **NetworkX Backend** | Registered as a NetworkX 3.x backend (`qubiton.nx_backend:BackendInterface`) |

---

## Installation

```bash
pip install qubiton
```

For local development from source:

```bash
git clone https://github.com/sivapinnasi/Qubiton.git
cd Qubiton
pip install -e ".[dev]"
```

---

## Authentication

Obtain an API key from [cloud.ojanvu.com](https://cloud.ojanvu.com/) and set it in your environment:

**Linux / macOS**
```bash
export OJANVU_API_KEY="oj_live_your_key_here"
```

**Windows (PowerShell)**
```powershell
$env:OJANVU_API_KEY="oj_live_your_key_here"
```

Or configure it directly in Python:

```python
import qubiton as qb

qb.configure(api_key="oj_live_your_key_here")
```

---

## Quickstart

```python
import networkx as nx
import qubiton as qb

G = nx.karate_club_graph()
cut_value, (S, T), receipt = qb.max_cut(G)

print(f"Max-Cut: {cut_value}, |S|={len(S)}, |T|={len(T)}")
print(receipt)
```

---

## Live Hardware Benchmarks

All results below were executed directly on **Ojanvu Planck 2** hardware and include clickable verification URLs.

### Zachary's Karate Club (`n=34, m=78`)

| Problem | NetworkX | qubiton (Planck 2) | Gain vs NX | Verification |
| --- | ---: | ---: | ---: | --- |
| `max_cut` | 61 | 179 | **+193.4%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_4a78f839e95443f3) |
| `maximum_independent_set` | 19 | 20 | **+5.3%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_4d003e3a76244a5d) |
| `min_vertex_cover` | 17 | 14 | **+17.6%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_ac26c8dbb5e74b8e) |
| `modularity_communities` | 0.411 | 0.4449 | **+8.3%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_5b00f60a25c244db) |

```mermaid
xychart-beta
    title "Zachary's Karate Club: qubiton (Planck 2) Gain Over NetworkX (%)"
    x-axis ["Max-Cut", "Max Independent Set", "Min Vertex Cover", "Modularity"]
    y-axis "Gain (%)" 0 --> 200
    bar [193.4, 5.3, 17.6, 8.3]
```

### `gnp_32_0.5` (`n=32, m=244`) & Large-Scale Hybrid BQM (`n=600`)

| Graph | Problem | Route | NetworkX | qubiton (Planck 2) | Gain vs NX | Verification |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `gnp_32_0.5` | `max_cut` | `native-dense` | 154 | 159 | **+3.2%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_8b49d949735241b1) |
| `gnp_32_0.5` | `maximum_independent_set` | `native-dense` | 5 | 6 | **+20.0%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_6edbb0c09f884742) |
| `gnp_32_0.5` | `min_vertex_cover` | `native-dense` | 29 | 26 | **+10.3%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_7a416c17ffe84c45) |
| `gnp_32_0.5` | `modularity_communities` | `native-dense` | 0.09834 | 0.1247 | **+26.9%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_f1494abdcd8f479e) |
| `gnp_600_0.05` | `max_cut` | `hybrid-bqm` | 5495 | 5632 | **+2.5%** | [Verify](https://cloud.ojanvu.com/verify?job=oj_job_16eeb38a1fee4258) |

```mermaid
xychart-beta
    title "gnp_32_0.5: qubiton (Planck 2) Gain Over NetworkX (%)"
    x-axis ["Max-Cut", "Max Independent Set", "Min Vertex Cover", "Modularity"]
    y-axis "Gain (%)" 0 --> 30
    bar [3.2, 20.0, 10.3, 26.9]
```

---

## API Guide

<details>
<summary><strong>1. Max-Cut & Directed Max-Cut</strong></summary>

```python
import networkx as nx
import qubiton as qb

G = nx.karate_club_graph()
cut_value, (S, T), receipt = qb.max_cut(G)

# Weighted Max-Cut
WG = nx.Graph()
WG.add_edge("A", "B", weight=3.5)
WG.add_edge("B", "C", weight=1.2)
cut_value, (S, T), receipt = qb.max_cut(WG, weight="weight")

# Directed Max-Cut
DG = nx.DiGraph([(0, 1), (1, 2), (2, 0)])
cut_value, (S, T), receipt = qb.max_dicut(DG)
```

</details>

<details>
<summary><strong>2. Maximum Independent Set & Minimum Vertex Cover</strong></summary>

```python
import networkx as nx
import qubiton as qb

G = nx.gnp_random_graph(24, 0.4, seed=42)

size, iset, receipt = qb.maximum_independent_set(G)
size, cover, receipt = qb.min_vertex_cover(G)

# Weighted node attributes
for node in G.nodes():
    G.nodes[node]["priority"] = float(node + 1)
total_weight, iset, receipt = qb.maximum_independent_set(G, weight="priority")
```

</details>

<details>
<summary><strong>3. Community Detection (Modularity)</strong></summary>

```python
import networkx as nx
import qubiton as qb

G = nx.planted_partition_graph(4, 10, 0.6, 0.05, seed=3)
modularity, communities, receipt = qb.modularity_communities(G, max_communities=4)
```

</details>

<details>
<summary><strong>4. Max-Clique, Min Dominating Set, Graph Coloring & TSP</strong></summary>

```python
size, clique, receipt = qb.max_clique(G)
size, dom, receipt = qb.min_dominating_set(G)
conflicts, coloring, receipt = qb.graph_coloring(G, k=5)
length, tour, receipt = qb.tsp(G, weight="weight")
```

</details>

<details>
<summary><strong>5. Async & Batch Execution</strong></summary>

```python
backend = qb.PlanckBackend(shots=200)
job = backend.submit(Q, name="async-qubo")
result = job.result(timeout_sec=120)

results = backend.solve_batch([Q1, Q2], names=["job-1", "job-2"])
```

</details>

<details>
<summary><strong>6. Configuration & Receipt Inspection</strong></summary>

```python
import qubiton as qb

qb.configure(
    api_key="oj_live_your_key_here",
    shots=400,
    shots_per_block=64,
    block_size=512,
    sweeps=2,
    annealing_steps=60,
    native_dense_limit=512,
)

print(receipt.backend)              # "planck2"
print(receipt.job_ids)              # ["oj_job_..."]
print(receipt.verify_urls)          # ["https://cloud.ojanvu.com/verify?job=..."]
print(receipt.verified_on_hardware) # True
print(receipt.qubo_energy)          # x^T Q x
```

</details>

---

## Documentation

- [Validation & Live Benchmarks](docs/VALIDATION_AND_BENCHMARKS.md)
- [Research Papers & Public Benchmarks](docs/RESEARCH_AND_BENCHMARKS.md)
- [Quickstart Notebook](examples/quickstart_planck2.ipynb)

---

## Running Tests

```bash
# Unit tests (no API key required)
pytest -v

# Full live hardware test suite
export OJANVU_API_KEY="oj_live_your_key_here"
pytest -v
```

---

## Credits

`qubiton` is developed independently by **Pinnasi Siva Kumar** with the support of **Ojanvu Quantum Labs** ([ojanvu.com](https://ojanvu.com) · [cloud.ojanvu.com](https://cloud.ojanvu.com)), creators of the **Planck 2** 336-qubit room-temperature optical quantum computer with all-to-all connectivity.

---

## License

Apache-2.0 — see [LICENSE](LICENSE).
