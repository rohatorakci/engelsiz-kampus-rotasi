import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.routing import costs
from src.routing.geo import distance_m
from src.routing.graph import load_campus
from src.routing.search import a_star, route_points

URL = "/api/routes"
CAMPUS = load_campus()
PLACES = {place.name: place.location for place in CAMPUS.places}
CANTEEN, SOCIAL = "Yurt Yemekhanesi", "Öğrenci Sosyal Tesisleri"


def as_json(point):
    return {"lat": point[0], "lon": point[1]}


def find(client, profile="wheelchair", start=PLACES[CANTEEN], end=PLACES[SOCIAL]):
    return client.post(URL, json={"start": as_json(start), "end": as_json(end), "profile": profile})


def report_on(client, point, kind):
    response = client.post("/api/obstacles", json={"type": kind, **as_json(point)})
    assert response.status_code == 201
    return response.json()


def middle_of(route):
    """Rotanın ortasındaki bir yol parçasının tam üstü."""
    a, b = route["points"][len(route["points"]) // 2 :][:2]
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def test_campus_lists_places_inside_its_bounds(client):
    body = client.get("/api/campus").json()
    assert "Muradiye" in body["name"]
    assert {CANTEEN, SOCIAL} <= {place["name"] for place in body["places"]}
    for place in body["places"]:
        assert body["south_west"]["lat"] < place["lat"] < body["north_east"]["lat"]
        assert body["south_west"]["lon"] < place["lon"] < body["north_east"]["lon"]


def test_wheelchair_route_avoids_stairs_even_if_longer(client):
    body = find(client).json()
    assert body["stairs"] == 0
    assert body["length_m"] > body["shortest_length_m"]
    assert body["obstacles"] == []
    assert body["obstacles_available"] is True


def test_visually_impaired_route_may_use_stairs(client):
    body = find(client, "visually_impaired").json()
    assert body["stairs"] > 0
    assert body["length_m"] < find(client).json()["length_m"]


def test_reported_obstacle_changes_the_route(client):
    before = find(client).json()
    report_on(client, middle_of(before), "construction")
    after = find(client).json()
    assert after["points"] != before["points"]
    assert after["obstacles"] == []


def dead_end():
    """Tek bir düz yolla bağlı düğüm ve o yolun ortası."""
    graph = CAMPUS.graph
    node = next(n for n, e in enumerate(graph.neighbours) if len(e) == 1 and not e[0].is_steps)
    edge = graph.neighbours[node][0]
    a, b = graph.nodes[edge.from_node], graph.nodes[edge.to_node]
    return graph.nodes[node], ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def test_unavoidable_obstacle_is_listed_on_the_route(client):
    start, only_way = dead_end()
    pothole = report_on(client, only_way, "pothole")
    assert find(client, start=start).json()["obstacles"] == [pothole]


def test_no_route_explains_that_a_report_blocks_the_way(client):
    start, only_way = dead_end()
    report_on(client, only_way, "construction")
    response = find(client, start=start)
    assert response.status_code == 404
    assert "bildirilen engel yolu kapatıyor" in response.json()["detail"]


def test_no_route_explains_that_there_are_only_stairs(client):
    graph = CAMPUS.graph
    only_stairs = next(
        n for n, edges in enumerate(graph.neighbours) if edges and all(e.is_steps for e in edges)
    )
    response = find(client, start=graph.nodes[only_stairs])
    assert response.status_code == 404
    assert "merdivensiz yol yok" in response.json()["detail"]


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"start": (38.70, 27.30)}, "Başlangıç noktası kampüs yollarına çok uzak."),
        ({"end": (38.70, 27.30)}, "Varış noktası kampüs yollarına çok uzak."),
        ({"end": PLACES[CANTEEN]}, "Başlangıç ve varış aynı yer."),
    ],
)
def test_unusable_points_are_rejected(client, changes, message):
    response = find(client, **changes)
    assert (response.status_code, response.json()["detail"]) == (422, message)


def test_unknown_profile_is_rejected(client):
    assert find(client, "cyclist").status_code == 422


def test_route_works_without_the_database_and_says_so(broken_database):
    with TestClient(app) as client:
        response = find(client)
    assert response.status_code == 200
    assert response.json()["obstacles_available"] is False


def test_same_kind_of_obstacle_is_penalised_once():
    edge = CAMPUS.graph.edges[0]
    cost = costs.for_profile("wheelchair", {edge.id: {"pothole", "rough_surface"}})
    assert cost(edge) == pytest.approx(edge.length_m + 80 + 100)


def test_drawn_points_follow_the_route_in_both_directions():
    """Merdiven kıvrımları ters yönde de doğru sırada çizilmeli."""
    graph = CAMPUS.graph
    edge = max(graph.edges, key=lambda e: len(e.via))
    for start, end in [(edge.from_node, edge.to_node), (edge.to_node, edge.from_node)]:
        route = a_star(graph, start, end, costs.shortest)
        points = route_points(graph, route)
        assert (points[0], points[-1]) == (graph.nodes[start], graph.nodes[end])
        drawn = sum(distance_m(a, b) for a, b in zip(points, points[1:], strict=False))
        assert drawn == pytest.approx(route.length_m, abs=0.01 * len(route.edges))


def compare(client, start=PLACES[CANTEEN], end=PLACES[SOCIAL]):
    body = {"start": as_json(start), "end": as_json(end), "profile": "wheelchair"}
    return client.post(f"{URL}/compare", json=body)


def test_comparison_solves_the_same_query_with_both_algorithms(client):
    body = compare(client).json()
    dijkstra, a_star_result = body["results"]
    assert (dijkstra["algorithm"], a_star_result["algorithm"]) == ("dijkstra", "a_star")
    assert dijkstra["length_m"] == a_star_result["length_m"] == find(client).json()["length_m"]
    assert len(a_star_result["visited"]) < len(dijkstra["visited"]) <= body["total_nodes"]
    assert all(result["duration_ms"] > 0 for result in body["results"])


def test_comparison_takes_reported_obstacles_into_account(client):
    before = compare(client).json()["results"][0]["length_m"]
    report_on(client, middle_of(find(client).json()), "construction")
    assert compare(client).json()["results"][0]["length_m"] > before


def test_comparison_explains_why_there_is_no_route(client):
    start, only_way = dead_end()
    report_on(client, only_way, "construction")
    response = compare(client, start=start)
    assert response.status_code == 404
    assert "bildirilen engel yolu kapatıyor" in response.json()["detail"]
