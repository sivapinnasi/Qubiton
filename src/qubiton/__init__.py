"""qubiton: NP-hard graph solvers for NetworkX graphs, backed by Ojanvu Planck 2."""
from .backends import configure, PlanckBackend, PlanckJob
from .solvers import (
    max_cut,
    maximum_independent_set,
    min_vertex_cover,
    modularity_communities,
    max_clique,
    min_dominating_set,
    graph_coloring,
    tsp,
    max_dicut,
    max_k_cut,
    minimum_feedback_vertex_set,
    chromatic_number,
    hamiltonian_path,
    Receipt,
)
from .compare import compare
from .validate import (
    validate_graph,
    is_valid_cut,
    is_valid_independent_set,
    is_valid_vertex_cover,
    is_valid_clique,
    is_valid_dominating_set,
    is_valid_coloring,
)
from .io import load_dimacs, load_gset
from .plot import plot_cut, plot_communities, plot_coloring
from .cache import save_receipt, load_receipt
from .kernelize import peel_isolated

__version__ = "0.4.0"
__all__ = [
    "configure",
    "max_cut",
    "maximum_independent_set",
    "min_vertex_cover",
    "modularity_communities",
    "max_clique",
    "min_dominating_set",
    "graph_coloring",
    "tsp",
    "max_dicut",
    "max_k_cut",
    "minimum_feedback_vertex_set",
    "chromatic_number",
    "hamiltonian_path",
    "peel_isolated",
    "compare",
    "Receipt",
    "PlanckBackend",
    "PlanckJob",
    "validate_graph",
    "is_valid_cut",
    "is_valid_independent_set",
    "is_valid_vertex_cover",
    "is_valid_clique",
    "is_valid_dominating_set",
    "is_valid_coloring",
    "load_dimacs",
    "load_gset",
    "plot_cut",
    "plot_communities",
    "plot_coloring",
    "save_receipt",
    "load_receipt",
]
