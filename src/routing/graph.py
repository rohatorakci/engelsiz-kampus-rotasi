"""Kampüs yol grafı ve dosyadan okunması."""

import json
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from src.routing.geo import Point, distance_m, segment_distance_m

CAMPUS_FILE = Path(__file__).parent.parent / "data" / "muradiye.json"


@dataclass(frozen=True, slots=True)
class Edge:
    """İki düğüm arasındaki, iki yönde de yürünebilen yol parçası."""

    id: int
    from_node: int
    to_node: int
    length_m: float
    is_steps: bool = False
    # Kıvrılan merdivenin haritada doğru çizilmesi için uçlar arasındaki noktalar.
    via: tuple[Point, ...] = ()

    def other_end(self, node: int) -> int:
        return self.to_node if node == self.from_node else self.from_node


class Graph:
    def __init__(self, nodes: list[Point], edges: list[Edge]) -> None:
        self.nodes = nodes
        self.edges = edges
        self.neighbours: list[list[Edge]] = [[] for _ in nodes]
        for edge in edges:
            self.neighbours[edge.from_node].append(edge)
            self.neighbours[edge.to_node].append(edge)

    def nearest_node(self, point: Point) -> tuple[int, float]:
        """Noktaya en yakın düğüm ve metre cinsinden uzaklığı."""
        distances = (distance_m(point, node) for node in self.nodes)
        distance, node = min((d, i) for i, d in enumerate(distances))
        return node, distance

    def nearest_edge(self, point: Point) -> tuple[Edge, float]:
        """Noktaya en yakın yol parçası ve metre cinsinden uzaklığı."""
        distance, edge_id = min((self._edge_distance(point, e), e.id) for e in self.edges)
        return self.edges[edge_id], distance

    def _edge_distance(self, point: Point, edge: Edge) -> float:
        line = [self.nodes[edge.from_node], *edge.via, self.nodes[edge.to_node]]
        return min(segment_distance_m(point, a, b) for a, b in zip(line, line[1:], strict=False))


@dataclass(frozen=True, slots=True)
class Place:
    name: str
    location: Point


@dataclass(frozen=True, slots=True)
class Campus:
    name: str
    graph: Graph
    places: tuple[Place, ...]


@cache
def load_campus(path: Path = CAMPUS_FILE) -> Campus:
    data = json.loads(path.read_text(encoding="utf-8"))
    edges = [
        Edge(i, a, b, length, bool(steps), tuple((lat, lon) for lat, lon in via))
        for i, (a, b, length, steps, via) in enumerate(data["edges"])
    ]
    graph = Graph([(lat, lon) for lat, lon in data["nodes"]], edges)
    places = tuple(Place(p["name"], (p["lat"], p["lon"])) for p in data["places"])
    return Campus(data["name"], graph, places)
