"""Uygulamanın giriş noktası."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import OperationalError

from src import database, obstacles, routes

STATIC_DIR = Path(__file__).parent / "static"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    database.create_tables(database.engine)
    yield


app = FastAPI(title="Engelsiz Kampüs Rotası", version="0.1.0", lifespan=lifespan)
app.include_router(obstacles.router)
app.include_router(routes.router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.exception_handler(OperationalError)
def database_unavailable(request: Request, error: OperationalError) -> JSONResponse:
    logger.error("%s %s: veritabanı hatası", request.method, request.url.path, exc_info=error)
    return JSONResponse({"detail": "Veritabanına şu anda ulaşılamıyor."}, status_code=503)


@app.get("/health")
def health() -> dict[str, str]:
    """Uygulama ayaktaysa 200 döner; veritabanının durumu ayrı alanda bildirilir."""
    ready = database.is_database_ready(database.engine)
    return {"status": "ok", "database": "ok" if ready else "error"}


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
