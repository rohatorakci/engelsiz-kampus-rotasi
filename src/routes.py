"""Kampüs bilgisi ve profile göre rota hesaplama."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from statistics import median
from time import perf_counter
from typing import Literal

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from src.database import Obstacle
from src.obstacles import ObstacleRead, SessionDep, active_obstacles
from src.routing import costs
from src.routing.geo import Point
from src.routing.graph import Graph, load_campus
from src.routing.profiles import PROFILES
from src.routing.search import CostFunction, Route, a_star, dijkstra, route_points

# Bina ortası yola uzak olabilir; kampüste en uzak bina yaklaşık 40 metredir.
MAX_DISTANCE_TO_ROAD_M = 60
# Tek ölçüm sunucunun anlık yükünden etkilenir; ortanca değer daha kararlıdır.
TIMING_RUNS = 5

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["rota"])

SearchFunction = Callable[[Graph, int, int, CostFunction], Route | None]
Profile = StrEnum("Profile", {name.upper(): name for name in PROFILES})


class Location(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)


class PlaceRead(Location):
    name: str


class CampusRead(BaseModel):
    name: str
    south_west: Location
    north_east: Location
    places: list[PlaceRead]


class RouteRequest(BaseModel):
    start: Location
    end: Location
    profile: Profile


class RouteRead(BaseModel):
    points: list[Point]
    length_m: int
    # Engeller ve merdiven hiç sayılmasaydı yürünecek mesafe.
    shortest_length_m: int
    stairs: int
    obstacles: list[ObstacleRead]
    # False ise veritabanına ulaşılamadı, rota bildirilen engelleri içermiyor.
    obstacles_available: bool


class SearchRead(BaseModel):
    algorithm: Literal["dijkstra", "a_star"]
    visited: list[Point]
    duration_ms: float
    length_m: int


class ComparisonRead(BaseModel):
    total_nodes: int
    results: list[SearchRead]


@router.get("/campus")
def campus() -> CampusRead:
    data = load_campus()
    lats, lons = zip(*data.graph.nodes, strict=True)
    return CampusRead(
        name=data.name,
        south_west=Location(lat=min(lats), lon=min(lons)),
        north_east=Location(lat=max(lats), lon=max(lons)),
        places=[PlaceRead(name=p.name, lat=p.location[0], lon=p.location[1]) for p in data.places],
    )


@dataclass(frozen=True, slots=True)
class Query:
    """İsteğin graf üzerindeki karşılığı."""

    graph: Graph
    start: int
    end: int
    profile: str
    obstacles_by_edge: dict[int, list[Obstacle]]
    obstacles_available: bool

    def cost(self) -> CostFunction:
        kinds = {edge: {o.type for o in found} for edge, found in self.obstacles_by_edge.items()}
        return costs.for_profile(self.profile, kinds)


@router.post("/routes")
def find_route(request: RouteRequest, session: SessionDep) -> RouteRead:
    query = resolve(request, session)
    route = a_star(query.graph, query.start, query.end, query.cost())
    if route is None:
        raise no_route(query)
    # Graf tek parça olduğu için uzunluğa göre arama her zaman sonuç verir.
    shortest = a_star(query.graph, query.start, query.end, costs.shortest)
    return RouteRead(
        points=route_points(query.graph, route),
        length_m=round(route.length_m),
        shortest_length_m=round(shortest.length_m),
        stairs=sum(edge.is_steps for edge in route.edges),
        obstacles=[
            ObstacleRead.model_validate(obstacle)
            for edge in route.edges
            for obstacle in query.obstacles_by_edge.get(edge.id, [])
        ],
        obstacles_available=query.obstacles_available,
    )


@router.post("/routes/compare")
def compare_algorithms(request: RouteRequest, session: SessionDep) -> ComparisonRead:
    """Aynı sorguyu iki algoritmayla çözer; gezilen düğümleri ve süreyi döner."""
    query = resolve(request, session)
    results = [
        measure(query, name, search)
        for name, search in (("dijkstra", dijkstra), ("a_star", a_star))
    ]
    return ComparisonRead(total_nodes=len(query.graph.nodes), results=results)


def measure(query: Query, name: str, search: SearchFunction) -> SearchRead:
    cost = query.cost()
    durations = []
    for _ in range(TIMING_RUNS):
        started = perf_counter()
        route = search(query.graph, query.start, query.end, cost)
        durations.append((perf_counter() - started) * 1000)
        if route is None:
            raise no_route(query)
    return SearchRead(
        algorithm=name,
        visited=[query.graph.nodes[node] for node in route.visited],
        duration_ms=round(median(durations), 2),
        length_m=round(route.length_m),
    )


def resolve(request: RouteRequest, session: Session) -> Query:
    graph = load_campus().graph
    start = nearest_node(graph, request.start, "Başlangıç")
    end = nearest_node(graph, request.end, "Varış")
    if start == end:
        raise unprocessable("Başlangıç ve varış aynı yer.")
    known = read_obstacles(session)
    by_edge: dict[int, list[Obstacle]] = {}
    for obstacle in known or []:
        edge, _ = graph.nearest_edge((obstacle.lat, obstacle.lon))
        by_edge.setdefault(edge.id, []).append(obstacle)
    return Query(graph, start, end, request.profile, by_edge, known is not None)


def no_route(query: Query) -> HTTPException:
    without_reports = costs.for_profile(query.profile, {})
    blocked = a_star(query.graph, query.start, query.end, without_reports) is not None
    reason = "bildirilen engel yolu kapatıyor" if blocked else "merdivensiz yol yok"
    return HTTPException(
        status.HTTP_404_NOT_FOUND, f"Bu profil için uygun yol bulunamadı: {reason}."
    )


def unprocessable(message: str) -> HTTPException:
    return HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, message)


def nearest_node(graph: Graph, location: Location, label: str) -> int:
    node, distance = graph.nearest_node((location.lat, location.lon))
    if distance > MAX_DISTANCE_TO_ROAD_M:
        raise unprocessable(f"{label} noktası kampüs yollarına çok uzak.")
    return node


def read_obstacles(session: Session) -> list[Obstacle] | None:
    """Veritabanı kapalıysa None döner; rota engelsiz de hesaplanabilir."""
    try:
        return active_obstacles(session)
    except OperationalError:
        logger.exception("Engeller okunamadı, rota onlarsız hesaplanıyor")
        return None
