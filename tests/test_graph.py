import pytest

from src.routing.geo import distance_m, is_inside, segment_distance_m
from src.routing.graph import Edge, Graph, load_campus


@pytest.fixture(scope="module")
def campus():
    return load_campus()


def test_distance_matches_known_value():
    # Bir enlem derecesi yaklaşık 111,2 km'dir.
    assert distance_m((38.0, 27.0), (39.0, 27.0)) == pytest.approx(111_195, abs=1)


def test_point_inside_and_outside_polygon():
    square = [(0, 0), (0, 2), (2, 2), (2, 0), (0, 0)]
    assert is_inside((1, 1), square)
    assert not is_inside((3, 1), square)


def test_distance_to_a_road_segment():
    a, b = (38.68, 27.30), (38.68, 27.31)
    beside = segment_distance_m((38.681, 27.305), a, b)
    assert beside == pytest.approx(distance_m((38.681, 27.305), (38.68, 27.305)), abs=0.1)
    beyond_the_end = segment_distance_m((38.68, 27.311), a, b)
    assert beyond_the_end == pytest.approx(distance_m((38.68, 27.311), b), abs=0.1)
    assert segment_distance_m((38.681, 27.30), a, a) == pytest.approx(111.2, abs=0.1)


def test_nearest_edge_follows_the_bend_of_the_stairs():
    nodes = [(38.68, 27.300), (38.68, 27.302), (38.6805, 27.300), (38.6805, 27.302)]
    bend = (38.6809, 27.301)
    stairs = Edge(0, 0, 1, 300, is_steps=True, via=(bend,))
    road = Edge(1, 2, 3, 180)
    edge, distance = Graph(nodes, [stairs, road]).nearest_edge(bend)
    assert (edge, distance) == (stairs, pytest.approx(0, abs=0.01))


def test_edges_are_never_shorter_than_a_straight_line(campus):
    """A*'ın en iyi yolu bulması bu koşula bağlıdır."""
    nodes = campus.graph.nodes
    for edge in campus.graph.edges:
        assert edge.length_m >= distance_m(nodes[edge.from_node], nodes[edge.to_node])


def test_campus_is_one_connected_network(campus):
    seen, stack = {0}, [0]
    while stack:
        node = stack.pop()
        for edge in campus.graph.neighbours[node]:
            neighbour = edge.other_end(node)
            if neighbour not in seen:
                seen.add(neighbour)
                stack.append(neighbour)
    assert len(seen) == len(campus.graph.nodes)


def test_campus_has_stairs_and_known_places(campus):
    assert any(edge.is_steps for edge in campus.graph.edges)
    names = [place.name for place in campus.places]
    assert {"Kütüphane", "Rektörlük", "İnsan ve Toplum Bilimleri Fakültesi"} <= set(names)
    assert len(names) == len(set(names))


def test_every_place_is_close_to_a_road(campus):
    for place in campus.places:
        assert campus.graph.nearest_node(place.location)[1] < 100, place.name


def test_nearest_node_of_a_node_is_itself(campus):
    node, distance = campus.graph.nearest_node(campus.graph.nodes[10])
    assert (node, distance) == (10, 0)
