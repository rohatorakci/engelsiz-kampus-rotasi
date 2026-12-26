"""Veritabanı bağlantısı ve tablolar."""

import logging
from collections.abc import Iterator
from datetime import UTC, datetime

from sqlalchemy import DateTime, Engine, String, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from src.config import database_url

logger = logging.getLogger(__name__)

# pool_pre_ping: Neon boştayken bağlantıyı kapatır, kopuk bağlantı kullanılmadan yenilenir.
engine = create_engine(database_url(), pool_pre_ping=True)


class Base(DeclarativeBase):
    pass


class Obstacle(Base):
    __tablename__ = "obstacles"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(30))
    lat: Mapped[float]
    lon: Mapped[float]
    note: Mapped[str] = mapped_column(String(200), default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC)
    )
    # Boşsa engel hâlâ yerindedir.
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


def create_tables(db_engine: Engine) -> None:
    """Veritabanı kapalıysa uygulama yine açılır: harita ve rota onsuz da çalışır."""
    try:
        Base.metadata.create_all(db_engine)
    except SQLAlchemyError:
        logger.exception("Tablolar oluşturulamadı")


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def is_database_ready(db_engine: Engine) -> bool:
    try:
        with db_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Veritabanına ulaşılamadı")
        return False
    return True
