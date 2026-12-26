"""Kampüs bilgisi ve profile göre rota hesaplama."""

import logging
from enum import StrEnum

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
from src.routing.search import a_star, route_points

# Bina ortası yola uzak olabilir; kampüste en uzak bina yaklaşık 40 metredir.
MAX_DISTANCE_TO_ROAD_M = 60

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["rota"])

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


@router.post("/routes")
def find_route(request: RouteRequest, session: SessionDep) -> RouteRead:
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

    kinds_by_edge = {edge_id: {o.type for o in found} for edge_id, found in by_edge.items()}
    route = a_star(graph, start, end, costs.for_profile(request.profile, kinds_by_edge))
    if route is None:
        without_reports = a_star(graph, start, end, costs.for_profile(request.profile, {}))
        reason = (
            "merdivensiz yol yok" if without_reports is None else "bildirilen engel yolu kapatıyor"
        )
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"Bu profil için uygun yol bulunamadı: {reason}."
        )
    # Graf tek parça olduğu için uzunluğa göre arama her zaman sonuç verir.
    shortest = a_star(graph, start, end, costs.shortest)
    return RouteRead(
        points=route_points(graph, route),
        length_m=round(route.length_m),
        shortest_length_m=round(shortest.length_m),
        stairs=sum(edge.is_steps for edge in route.edges),
        obstacles=[
            ObstacleRead.model_validate(o) for e in route.edges for o in by_edge.get(e.id, [])
        ],
        obstacles_available=known is not None,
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
