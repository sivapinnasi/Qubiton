"""NetworkX 3.x backend plugin interface for qubiton."""
from __future__ import annotations

from . import solvers


class BackendInterface:
    """NetworkX backend entry point (`backend="ojanvu"`)."""

    @staticmethod
    def convert_from_nx(G, *_, **__):
        return G

    @staticmethod
    def convert_to_nx(result, *_, **__):
        return result

    @staticmethod
    def can_run(name: str, args, kwargs) -> bool:
        return name in {
            "one_exchange",
            "maximum_independent_set",
            "min_weighted_vertex_cover",
            "greedy_modularity_communities",
        }

    def __getattr__(self, name: str):
        if name == "one_exchange":
            return lambda G, **kw: solvers.max_cut(G, weight=kw.get("weight", "weight"))[:2]
        if name == "maximum_independent_set":
            return lambda G, **kw: solvers.maximum_independent_set(G)[1]
        if name == "min_weighted_vertex_cover":
            return lambda G, **kw: solvers.min_vertex_cover(G, weight=kw.get("weight"))[1]
        if name == "greedy_modularity_communities":
            return lambda G, **kw: solvers.modularity_communities(
                G, weight=kw.get("weight", "weight")
            )[1]
        raise AttributeError(name)
