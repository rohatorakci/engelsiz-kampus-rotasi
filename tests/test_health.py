from fastapi.testclient import TestClient

from src.main import app


def test_health_reports_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_app_starts_and_logs_when_database_is_down(broken_database, caplog):
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "error"}
    assert "Tablolar oluşturulamadı" in caplog.text
    assert "Veritabanına ulaşılamadı" in caplog.text


def test_home_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Engelsiz Kampüs Rotası" in response.text
