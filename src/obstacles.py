"""Engel bildirme, listeleme ve kaldırma."""

import secrets
from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Path, status
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.config import admin_key
from src.database import Obstacle, get_session
from src.routing.geo import distance_m
from src.routing.graph import load_campus

MAX_DISTANCE_TO_ROAD_M = 30
# Aynı engeli iki kişi bildirirse cezası rotada iki kez sayılmasın.
DUPLICATE_DISTANCE_M = 10
MAX_ID = 2**31 - 1  # PostgreSQL integer sınırı

router = APIRouter(prefix="/api/obstacles", tags=["engeller"])
SessionDep = Annotated[Session, Depends(get_session)]


class ObstacleType(StrEnum):
    CONSTRUCTION = "construction"
    POTHOLE = "pothole"
    ROUGH_SURFACE = "rough_surface"
    PARKED_VEHICLE = "parked_vehicle"


def as_utc(value: datetime) -> datetime:
    """SQLite saat dilimini saklamaz; kayıtlar her zaman UTC'dir."""
    return value if value.tzinfo else value.replace(tzinfo=UTC)


class ObstacleCreate(BaseModel):
    type: ObstacleType
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    # PostgreSQL metinde NUL karakterini kabul etmez.
    note: Annotated[
        str, StringConstraints(strip_whitespace=True, max_length=200, pattern=r"^[^\x00]*$")
    ] = ""


class ObstacleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: ObstacleType
    lat: float
    lon: float
    note: str
    created_at: Annotated[datetime, AfterValidator(as_utc)]


def active_obstacles(session: Session) -> list[Obstacle]:
    query = select(Obstacle).where(Obstacle.resolved_at.is_(None)).order_by(Obstacle.id)
    return list(session.scalars(query))


def require_admin(x_admin_key: Annotated[str, Header()] = "") -> None:
    expected = admin_key()
    if not expected or not secrets.compare_digest(x_admin_key.encode(), expected.encode()):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Yönetici anahtarı hatalı.")


@router.get("")
def list_obstacles(session: SessionDep) -> list[ObstacleRead]:
    return [ObstacleRead.model_validate(o) for o in active_obstacles(session)]


@router.post("", status_code=status.HTTP_201_CREATED)
def report_obstacle(report: ObstacleCreate, session: SessionDep) -> ObstacleRead:
    location = (report.lat, report.lon)
    _, distance = load_campus().graph.nearest_edge(location)
    if distance > MAX_DISTANCE_TO_ROAD_M:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            "Seçilen nokta kampüsteki bir yolun üzerinde değil.",
        )
    for known in active_obstacles(session):
        is_near = distance_m(location, (known.lat, known.lon)) <= DUPLICATE_DISTANCE_M
        if known.type == report.type and is_near:
            raise HTTPException(status.HTTP_409_CONFLICT, "Bu engel zaten bildirilmiş.")
    obstacle = Obstacle(**report.model_dump(mode="json"))
    session.add(obstacle)
    session.commit()
    return ObstacleRead.model_validate(obstacle)


@router.delete(
    "/{obstacle_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
def resolve_obstacle(obstacle_id: Annotated[int, Path(le=MAX_ID)], session: SessionDep) -> None:
    """Kayıt silinmez, giderildiği zaman yazılır."""
    obstacle = session.get(Obstacle, obstacle_id)
    if obstacle is None or obstacle.resolved_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Etkin engel bulunamadı.")
    obstacle.resolved_at = datetime.now(UTC)
    session.commit()
