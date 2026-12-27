"""En kısa yol algoritmaları: Dijkstra ve A*."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from heapq import heappop, heappush

from src.routing.geo import Point, distance_m
from src.routing.graph import Edge, Graph

# Bir kenarı geçmenin metre cinsinden maliyeti. Geçilemeyen kenar için math.inf döner.
CostFunction = Callable[[Edge], float]


@dataclass(frozen=True, slots=True)
class Route:
    nodes: tuple[int, ...]
    edges: tuple[Edge, ...]
    cost: float
    length_m: float
    # Algoritmanın sırayla kesinleştirdiği düğümler; iki algoritmayı karşılaştırmak için tutulur.
    visited: tuple[int, ...]


def dijkstra(graph: Graph, start: int, goal: int, cost: CostFunction) -> Route | None:
    """Varışın yönünü bilmeden, başlangıçtan her yöne genişleyerek arar."""
    return _search(graph, start, goal, cost, lambda node: 0.0)


def a_star(graph: Graph, start: int, goal: int, cost: CostFunction) -> Route | None:
    """Varışa kuş uçuşu uzaklığı kullanarak önce varışa yaklaşan düğümlere bakar.

    Kenar maliyeti uzunluktan, uzunluk da kuş uçuşu uzaklıktan küçük olamaz. Bu yüzden tahmin
    gerçek maliyeti aşmaz ve sonuç Dijkstra'nınki kadar iyidir.
    """
    target = graph.nodes[goal]
    return _search(graph, start, goal, cost, lambda node: distance_m(graph.nodes[node], target))


def _search(
    graph: Graph,
    start: int,
    goal: int,
    cost: CostFunction,
    estimate: Callable[[int], float],
) -> Route | None:
    best = {start: 0.0}
    arrived_by: dict[int, Edge] = {}
    # Sözlük, düğümlerin kesinleşme sırasını da korur.
    settled: dict[int, None] = {}
    queue = [(estimate(start), start)]
    while queue:
        _, node = heappop(queue)
        if node in settled:
            continue  # Daha ucuz bir yolla zaten kesinleşti.
        settled[node] = None
        if node == goal:
            return _build_route(start, goal, best[goal], arrived_by, tuple(settled))
        for edge in graph.neighbours[node]:
            neighbour = edge.other_end(node)
            if neighbour in settled:
                continue
            edge_cost = cost(edge)
            if edge_cost < edge.length_m:
                raise ValueError("Kenar maliyeti uzunluğundan küçük olamaz")
            total = best[node] + edge_cost
            # Geçilemeyen kenarın toplamı sonsuzdur, bu koşulu hiç sağlamaz.
            if total < best.get(neighbour, math.inf):
                best[neighbour] = total
                arrived_by[neighbour] = edge
                heappush(queue, (total + estimate(neighbour), neighbour))
    return None


def _build_route(
    start: int, goal: int, cost: float, arrived_by: dict[int, Edge], visited: tuple[int, ...]
) -> Route:
    nodes, edges = [goal], []
    while nodes[-1] != start:
        edge = arrived_by[nodes[-1]]
        edges.append(edge)
        nodes.append(edge.other_end(nodes[-1]))
    return Route(
        nodes=tuple(reversed(nodes)),
        edges=tuple(reversed(edges)),
        cost=cost,
        length_m=sum(edge.length_m for edge in edges),
        visited=visited,
    )


def route_points(graph: Graph, route: Route) -> list[Point]:
    """Rotanın haritada çizilecek noktaları; merdivenlerin kıvrımları da dahildir."""
    points = [graph.nodes[route.nodes[0]]]
    for node, edge in zip(route.nodes[1:], route.edges, strict=True):
        points += edge.via if edge.to_node == node else reversed(edge.via)
        points.append(graph.nodes[node])
    return points
