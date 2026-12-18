import os

import networkx as nx
import numpy as np
import pytest

import qubiton as qb
from qubiton import qubo as Q_

LIVE_PLANCK = pytest.mark.skipif(
    not os.environ.get("OJANVU_API_KEY"),
    reason="OJANVU_API_KEY not set; skipping live Planck 2 hardware tests",
)


@pytest.fixture
def G():
    return nx.gnp_random_graph(16, 0.5, seed=1)


def test_maxcut_qubo_energy_equals_negative_cut():
    G = nx.gnp_random_graph(12, 0.5, seed=5)
    nodes, idx = Q_.index_nodes(G)
    W = Q_.weight_matrix(G, nodes, idx, None)
    Q = Q_.maxcut_qubo(W)
    for s in range(5):
        x = np.random.default_rng(s).integers(0, 2, 12)
        assert Q_.energy(Q, x) == pytest.approx(-Q_.cut_value(W, x))


def test_mis_qubo_penalizes_edges():
    G = nx.path_graph(4)
    nodes, idx = Q_.index_nodes(G)
    Q, w = Q_.mis_qubo(G, nodes, idx, None)
    valid = np.array([1, 0, 1, 0])
    invalid = np.array([1, 1, 0, 0])
    assert Q_.energy(Q, valid) < Q_.energy(Q, invalid)


@LIVE_PLANCK
def test_maxcut_live(G):
    cut, (S, T), r = qb.max_cut(G)
    assert S | T == set(G) and not S & T
    assert cut == nx.cut_size(G, S, T)
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_independent_set_live(G):
    val, iset, r = qb.maximum_independent_set(G)
    assert all(not G.has_edge(u, v) for u in iset for v in iset if u != v)
    assert val == len(iset) and val >= 1
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_vertex_cover_live(G):
    val, cover, r = qb.min_vertex_cover(G)
    assert all(u in cover or v in cover for u, v in G.edges())
    assert val == len(cover)
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_modularity_live():
    G = nx.planted_partition_graph(4, 10, 0.6, 0.05, seed=3)
    q, comms, r = qb.modularity_communities(G)
    assert sorted(v for c in comms for v in c) == sorted(G)
    assert abs(q - nx.community.modularity(G, comms)) < 1e-9
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_compare_live(G):
    rows = qb.compare(G, verbose=False)
    assert len(rows) == 4
    assert all(r["backend"] == "planck2" for r in rows)


@LIVE_PLANCK
def test_max_clique_live(G):
    size, clique, r = qb.max_clique(G)
    assert all(G.has_edge(u, v) for u in clique for v in clique if u != v)
    assert size == len(clique) and size >= 1
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_min_dominating_set_live(G):
    size, dom, r = qb.min_dominating_set(G)
    covered = set(dom)
    for v in dom:
        covered.update(G[v])
    assert covered == set(G)
    assert size == len(dom)
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_graph_coloring_live():
    G = nx.cycle_graph(5)
    conflicts, coloring, r = qb.graph_coloring(G, k=3)
    assert set(coloring.keys()) == set(G)
    assert conflicts == 0
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_async_and_batch_live():
    b = qb.PlanckBackend(shots=100)
    Q1 = Q_.maxcut_qubo(Q_.weight_matrix(nx.path_graph(4), *Q_.index_nodes(nx.path_graph(4)), None))
    job = b.submit(Q1, name="async-test")
    assert job.job_id is not None
    res = job.result()
    assert res.x.size == 4

    batch_res = b.solve_batch([Q1, Q1], names=["b1", "b2"])
    assert len(batch_res) == 2
    assert all(r.job_id is not None for r in batch_res)


@LIVE_PLANCK
def test_tsp_live():
    G = nx.complete_graph(5)
    for u, v in G.edges():
        G[u][v]["weight"] = 1.0
    length, tour, r = qb.tsp(G)
    assert len(tour) == 5 and set(tour) == set(G)
    assert length == pytest.approx(5.0)
    assert r.verified_on_hardware


def test_load_dimacs_and_gset(tmp_path):
    dimacs = tmp_path / "sample.clq"
    dimacs.write_text("c comment\np edge 3 2\ne 1 2\ne 2 3\n", encoding="utf-8")
    G1 = qb.load_dimacs(dimacs)
    assert G1.number_of_nodes() == 3 and G1.number_of_edges() == 2

    gset = tmp_path / "sample.txt"
    gset.write_text("3 2\n1 2 1.0\n2 3 -1.0\n", encoding="utf-8")
    G2 = qb.load_gset(gset)
    assert G2.number_of_nodes() == 3 and G2[2][3]["weight"] == -1.0


def test_receipt_cache(tmp_path):
    r = qb.Receipt(
        "planck2",
        ["oj_job_123"],
        ["https://cloud.ojanvu.com/verify?job=oj_job_123"],
        4,
        -2.0,
        0.5,
        {"shots": 400},
    )
    p = qb.save_receipt(r, tmp_path / "receipt.json")
    loaded = qb.load_receipt(p)
    assert loaded == r


@LIVE_PLANCK
def test_max_dicut_live():
    G = nx.DiGraph([(0, 1), (1, 2), (2, 0), (0, 2)])
    cut, (S, T), r = qb.max_dicut(G)
    assert S | T == set(G) and not S & T
    assert cut >= 2.0
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_max_k_cut_live():
    G = nx.complete_graph(6)
    cut, parts, r = qb.max_k_cut(G, k=3)
    assert len(parts) == 3
    assert set().union(*parts) == set(G)
    assert cut > 0
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_min_fvs_live():
    G = nx.DiGraph([(0, 1), (1, 2), (2, 0), (2, 3), (3, 0)])
    val, fvs, r = qb.minimum_feedback_vertex_set(G)
    rem = G.subgraph(set(G) - fvs)
    assert nx.is_directed_acyclic_graph(rem)
    assert val == len(fvs)
    assert r.verified_on_hardware


def test_peel_isolated():
    G = nx.path_graph(4)
    G.add_node(99)
    core, isolated = qb.peel_isolated(G)
    assert isolated == [99] and 99 not in core


@LIVE_PLANCK
def test_chromatic_number_live():
    G = nx.cycle_graph(4)
    k, col, r = qb.chromatic_number(G)
    assert k == 2 and qb.is_valid_coloring(G, col, k)
    assert r.verified_on_hardware


@LIVE_PLANCK
def test_hamiltonian_path_live():
    G = nx.complete_graph(5)
    valid, path, r = qb.hamiltonian_path(G)
    assert valid and len(path) == 5 and set(path) == set(G)
    assert r.verified_on_hardware
