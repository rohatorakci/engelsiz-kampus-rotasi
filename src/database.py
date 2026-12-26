"""Veritabanı bağlantısı."""

import logging

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

from src.config import database_url

logger = logging.getLogger(__name__)

# pool_pre_ping: Neon boştayken bağlantıyı kapatır, kopuk bağlantı kullanılmadan yenilenir.
engine = create_engine(database_url(), pool_pre_ping=True)


def is_database_ready(db_engine: Engine) -> bool:
    try:
        with db_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Veritabanına ulaşılamadı")
        return False
    return True
