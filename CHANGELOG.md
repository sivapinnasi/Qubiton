# Changelog

All notable changes to `qubiton` are documented in this file.

## [0.4.0] - 2026-12-18

### Added
- Graph kernelization (`peel_isolated`) integrated into `max_cut` to save QPU qubits on isolated nodes.
- `qb.chromatic_number(G)` for exact chromatic number search via `graph_coloring`.
- `qb.hamiltonian_path(G)` for Hamiltonian path detection on Planck 2.
- `CONTRIBUTING.md`, `CITATION.cff`, and GitHub issue templates.

## [0.3.0] - 2026-12-18

### Added
- `qb.max_k_cut(G, k=3, weight="weight")` for k-way graph partitioning on Planck 2.
- `qb.minimum_feedback_vertex_set(G, weight=None)` for breaking directed cycles in `nx.DiGraph`.
- Live Planck 2 hardware tests for `max_k_cut` and `minimum_feedback_vertex_set`.

## [0.2.0] - 2026-12-18

### Added
- `max_clique`, `min_dominating_set`, `graph_coloring` (with greedy conflict repair), `tsp`, and `max_dicut`.
- Non-blocking `PlanckBackend.submit()` (`PlanckJob`) and `PlanckBackend.solve_batch()`.
- Hybrid BQM tuning parameters (`block_size`, `sweeps`, `annealing_steps`) in `qb.configure()`.
- Input and solution validators (`validate_graph`, `is_valid_cut`, `is_valid_independent_set`, `is_valid_vertex_cover`, `is_valid_clique`, `is_valid_dominating_set`, `is_valid_coloring`).
- DIMACS (`.clq`, `.col`) and G-Set (`.txt`) loaders (`load_dimacs`, `load_gset`).
- CLI entry point (`qubiton solve` / `qubiton compare`), `matplotlib` plotting helpers (`plot_cut`, `plot_communities`, `plot_coloring`), JSON receipt cache (`save_receipt`, `load_receipt`), and NetworkX 3.x backend entry point.
- Live hardware benchmarks, Mermaid charts, and research documentation.

## [0.1.1] - 2026-12-18

### Changed
- Documentation, licensing, and packaging refinements for GitHub and PyPI.

## [0.1.0] - 2026-12-18

### Added
- Initial release with `max_cut`, `maximum_independent_set`, `min_vertex_cover`, `modularity_communities`, and `compare` backed by Ojanvu Planck 2.
