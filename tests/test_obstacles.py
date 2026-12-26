from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.routing.graph import load_campus

URL = "/api/obstacles"
ADMIN_KEY = "test-anahtari"
HEADERS = {"X-Admin-Key": ADMIN_KEY}
LAT, LON = load_campus().graph.nodes[0]


def report(client, **changes):
    return client.post(URL, json={"type": "pothole", "lat": LAT, "lon": LON} | changes)


@pytest.fixture
def admin_key(monkeypatch):
    monkeypatch.setenv("ADMIN_KEY", ADMIN_KEY)


def test_reported_obstacle_is_listed(client):
    created = report(client, note="  Rögar kapağı açık  ")
    assert created.status_code == 201
    body = created.json()
    assert (body["type"], body["lat"], body["lon"]) == ("pothole", LAT, LON)
    assert body["note"] == "Rögar kapağı açık"
    age = datetime.now(UTC) - datetime.fromisoformat(body["created_at"])
    assert timedelta(0) <= age < timedelta(minutes=1)
    assert client.get(URL).json() == [body]


def test_point_away_from_roads_is_rejected(client):
    response = report(client, lat=LAT + 0.1)
    assert response.status_code == 422
    assert response.json()["detail"] == "Seçilen nokta kampüsteki bir yolun üzerinde değil."
    assert client.get(URL).json() == []


@pytest.mark.parametrize(
    "changes",
    [{"type": "steps"}, {"lat": 91}, {"lon": "abc"}, {"note": "a" * 201}, {"note": "a\x00b"}],
)
def test_invalid_reports_are_rejected(client, changes):
    assert report(client, **changes).status_code == 422


def test_same_obstacle_nearby_is_a_conflict(client):
    report(client)
    duplicate = report(client, lat=LAT + 0.00005)  # yaklaşık 5,6 m
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "Bu engel zaten bildirilmiş."
    assert report(client, type="construction").status_code == 201


def test_admin_resolves_an_obstacle(client, admin_key):
    obstacle_id = report(client).json()["id"]
    assert client.delete(f"{URL}/{obstacle_id}", headers=HEADERS).status_code == 204
    assert client.get(URL).json() == []
    assert client.delete(f"{URL}/{obstacle_id}", headers=HEADERS).status_code == 404
    assert report(client).status_code == 201, "giderilen engel yeniden bildirilebilmeli"


@pytest.mark.parametrize(
    "headers", [{}, {"X-Admin-Key": "yanlis"}, {"X-Admin-Key": "yanlış".encode()}]
)
def test_wrong_admin_key_is_rejected(client, admin_key, headers):
    obstacle_id = report(client).json()["id"]
    assert client.delete(f"{URL}/{obstacle_id}", headers=headers).status_code == 401
    assert len(client.get(URL).json()) == 1


def test_resolving_is_closed_without_a_configured_key(client, monkeypatch):
    monkeypatch.delenv("ADMIN_KEY", raising=False)
    assert client.delete(f"{URL}/1", headers={"X-Admin-Key": ""}).status_code == 401


@pytest.mark.parametrize(("obstacle_id", "expected"), [(999, 404), (2**31, 422)])
def test_unknown_obstacle(client, admin_key, obstacle_id, expected):
    assert client.delete(f"{URL}/{obstacle_id}", headers=HEADERS).status_code == expected


def test_database_failure_returns_503(broken_database):
    with TestClient(app) as client:
        response = client.get(URL)
    assert response.status_code == 503
    assert response.json() == {"detail": "Veritabanına şu anda ulaşılamıyor."}
