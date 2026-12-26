"""Profil ve bildirilen engellerden kenar maliyeti üretir."""

from collections.abc import Collection, Mapping

from src.routing.graph import Edge
from src.routing.profiles import penalty
from src.routing.search import CostFunction


def shortest(edge: Edge) -> float:
    """Yalnızca uzunluk: engelleri ve merdiveni hiç hesaba katmaz."""
    return edge.length_m


def for_profile(profile: str, kinds_by_edge: Mapping[int, Collection[str]]) -> CostFunction:
    """kinds_by_edge: kenar kimliği ve o kenarda bildirilmiş engel türleri (yinelenmeden)."""

    def cost(edge: Edge) -> float:
        kinds = [*kinds_by_edge.get(edge.id, ()), *(["steps"] if edge.is_steps else [])]
        return edge.length_m + sum(penalty(profile, kind) for kind in kinds)

    return cost
