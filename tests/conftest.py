import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from src import database
from src.main import app


@pytest.fixture
def client(monkeypatch, tmp_path):
    """Her test boş bir veritabanıyla başlar."""
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setattr(database, "engine", engine)
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()


@pytest.fixture
def broken_database(monkeypatch, tmp_path):
    missing = tmp_path / "yok" / "app.db"
    monkeypatch.setattr(database, "engine", create_engine(f"sqlite:///{missing}"))
