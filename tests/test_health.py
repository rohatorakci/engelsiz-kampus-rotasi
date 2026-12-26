import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from src import database
from src.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health_reports_ok(client, monkeypatch):
    monkeypatch.setattr(database, "engine", create_engine("sqlite://"))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_stays_up_and_logs_when_database_is_down(client, monkeypatch, tmp_path, caplog):
    missing = tmp_path / "yok" / "app.db"
    monkeypatch.setattr(database, "engine", create_engine(f"sqlite:///{missing}"))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "error"}
    assert "Veritabanına ulaşılamadı" in caplog.text


def test_home_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Engelsiz Kampüs Rotası" in response.text
