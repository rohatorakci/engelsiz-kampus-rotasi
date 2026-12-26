import math
import random

import pytest

from src.routing.geo import distance_m
from src.routing.graph import Edge, Graph, load_campus
from src.routing.search import a_star, dijkstra

ALGORITHMS = [dijkstra, a_star]


def by_length(edge):
    return edge.length_m


def without_steps(edge):
    return math.inf if edge.is_steps else edge.length_m


def make_graph(nodes, links):
    """links: (düğüm, düğüm, uzunluk çarpanı, merdiven mi)"""
    edges = [
        Edge(i, a, b, distance_m(nodes[a], nodes[b]) * factor, steps)
        for i, (a, b, factor, steps) in enumerate(links)
    ]
    return Graph(nodes, edges)


def random_graph(rng, node_count=12, link_count=20):
    nodes = [(38.67 + rng.random() / 100, 27.30 + rng.random() / 100) for _ in range(node_count)]
    links = [
        (*rng.sample(range(node_count), 2), rng.uniform(1, 2), rng.random() < 0.2)
        for _ in range(link_count)
    ]
    return make_graph(nodes, links)


def all_costs(graph, cost):
    """Floyd-Warshall: sınanan koddan bağımsız, yavaş ama basit doğrulama."""
    size = range(len(graph.nodes))
    table = [[0.0 if i == j else math.inf for j in size] for i in size]
    for edge in graph.edges:
        a, b = edge.from_node, edge.to_node
        table[a][b] = table[b][a] = min(table[a][b], cost(edge))
    for k in size:
        for i in size:
            for j in size:
                table[i][j] = min(table[i][j], table[i][k] + table[k][j])
    return table


@pytest.fixture
def square():
    """0'dan 2'ye kısa yol merdivenli (0-1-2), uzun yol düz (0-3-2)."""
    nodes = [(38.6780, 27.3000), (38.6785, 27.3005), (38.6790, 27.3010), (38.6800, 27.2990)]
    return make_graph(
        nodes, [(0, 1, 1, False), (1, 2, 1, True), (0, 3, 1, False), (3, 2, 1, False)]
    )


@pytest.fixture(scope="module")
def campus():
    return load_campus()


@pytest.mark.parametrize("search", ALGORITHMS)
def test_shortest_path_uses_the_stairs(square, search):
    route = search(square, 0, 2, by_length)
    assert route.nodes == (0, 1, 2)
    assert route.length_m == pytest.approx(route.cost)


@pytest.mark.parametrize("search", ALGORITHMS)
def test_impassable_stairs_force_the_longer_path(square, search):
    assert search(square, 0, 2, without_steps).nodes == (0, 3, 2)


@pytest.mark.parametrize("search", ALGORITHMS)
def test_penalty_changes_the_route_only_when_it_exceeds_the_detour(square, search):
    detour = search(square, 0, 2, without_steps).length_m - search(square, 0, 2, by_length).length_m

    def with_penalty(metres):
        return lambda edge: edge.length_m + (metres if edge.is_steps else 0)

    assert search(square, 0, 2, with_penalty(detour - 1)).nodes == (0, 1, 2)
    assert search(square, 0, 2, with_penalty(detour + 1)).nodes == (0, 3, 2)


@pytest.mark.parametrize("search", ALGORITHMS)
def test_no_route_returns_none(square, search):
    assert search(square, 0, 2, lambda edge: math.inf) is None


@pytest.mark.parametrize("search", ALGORITHMS)
def test_start_equal_to_goal_is_an_empty_route(square, search):
    route = search(square, 1, 1, by_length)
    assert (route.nodes, route.edges, route.cost) == ((1,), (), 0)


@pytest.mark.parametrize("search", ALGORITHMS)
def test_cost_below_length_is_rejected(square, search):
    with pytest.raises(ValueError, match="uzunluğundan küçük"):
        search(square, 0, 2, lambda edge: edge.length_m / 2)


@pytest.mark.parametrize("search", ALGORITHMS)
def test_random_graphs_match_floyd_warshall(search):
    rng = random.Random(2026)
    for _ in range(40):
        graph = random_graph(rng)
        expected = all_costs(graph, without_steps)
        for goal in range(1, len(graph.nodes)):
            route = search(graph, 0, goal, without_steps)
            cost = math.inf if route is None else route.cost
            assert cost == pytest.approx(expected[0][goal])


def test_a_star_is_as_good_as_dijkstra_on_campus_and_visits_fewer_nodes(campus):
    rng = random.Random(2026)
    visited = {"dijkstra": 0, "a_star": 0}
    for _ in range(50):
        start, goal = rng.sample(range(len(campus.graph.nodes)), 2)
        slow = dijkstra(campus.graph, start, goal, by_length)
        fast = a_star(campus.graph, start, goal, by_length)
        assert fast.cost == pytest.approx(slow.cost)
        visited["dijkstra"] += len(slow.visited)
        visited["a_star"] += len(fast.visited)
    assert visited["a_star"] < visited["dijkstra"]


@pytest.mark.parametrize("search", ALGORITHMS)
def test_visited_nodes_start_and_end_with_the_route(campus, search):
    route = search(campus.graph, 0, 100, by_length)
    assert (route.visited[0], route.visited[-1]) == (0, 100)
    assert len(set(route.visited)) == len(route.visited)
    assert set(route.nodes) <= set(route.visited)


def test_route_edges_connect_its_nodes(campus):
    route = a_star(campus.graph, 0, len(campus.graph.nodes) - 1, by_length)
    for node, edge, following in zip(route.nodes, route.edges, route.nodes[1:], strict=False):
        assert edge.other_end(node) == following
