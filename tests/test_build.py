import pytest

from src.routing.build import CAMPUS_WAY_ID, MAX_SEGMENT_M, build_campus, is_walkable


def way(way_id, points, **tags):
    return {
        "id": way_id,
        "tags": tags,
        "geometry": [{"lat": lat, "lon": lon} for lat, lon in points],
    }


BOUNDARY = way(
    CAMPUS_WAY_ID, [(38.0, 27.0), (38.0, 27.01), (38.01, 27.01), (38.01, 27.0), (38.0, 27.0)]
)


@pytest.mark.parametrize(
    ("tags", "expected"),
    [
        ({"highway": "footway"}, True),
        ({"highway": "steps"}, True),
        ({"highway": "motorway"}, False),
        ({"building": "yes"}, False),
        ({"highway": "service", "access": "private"}, False),
        ({"highway": "service", "access": "private", "foot": "yes"}, True),
        ({"highway": "footway", "foot": "no"}, False),
    ],
)
def test_walkable_roads(tags, expected):
    assert is_walkable(tags) is expected


def test_long_roads_are_split_but_stairs_are_not():
    road = way(1, [(38.001, 27.001), (38.002, 27.001)], highway="footway")  # yaklaşık 111 m
    stairs = way(2, [(38.002, 27.001), (38.0025, 27.0012), (38.003, 27.001)], highway="steps")
    edges = build_campus([BOUNDARY, road, stairs])["edges"]
    roads = [e for e in edges if not e[3]]
    steps = [e for e in edges if e[3]]
    assert len(roads) == 6
    assert all(length <= MAX_SEGMENT_M for _, _, length, _, _ in roads)
    assert len(steps) == 1
    assert steps[0][4] == [(38.0025, 27.0012)]


def test_stairs_are_split_at_a_junction():
    stairs = way(1, [(38.001, 27.001), (38.0015, 27.001), (38.002, 27.001)], highway="steps")
    path = way(2, [(38.0015, 27.001), (38.0015, 27.0011)], highway="footway")
    edges = build_campus([BOUNDARY, stairs, path])["edges"]
    assert sum(e[3] for e in edges) == 2


def test_roads_outside_or_disconnected_are_dropped():
    main = way(1, [(38.001, 27.001), (38.002, 27.001)], highway="footway")
    island = way(2, [(38.008, 27.008), (38.0081, 27.008)], highway="footway")
    outside = way(3, [(38.02, 27.02), (38.03, 27.02)], highway="footway")
    nodes = build_campus([BOUNDARY, main, island, outside])["nodes"]
    assert len(nodes) == 7
    assert all(lat <= 38.002 for lat, _ in nodes)


def test_places_with_repeated_names_are_skipped():
    corners = [(38.001, 27.001), (38.001, 27.002), (38.002, 27.002), (38.002, 27.001)]
    elements = [
        BOUNDARY,
        way(1, [(38.001, 27.001), (38.002, 27.001)], highway="footway"),
        way(2, corners, building="yes", name="A Blok"),
        way(3, corners, building="yes", name="A Blok"),
        way(4, corners, building="yes", name="Kütüphane"),
    ]
    assert build_campus(elements)["places"] == [
        {"name": "Kütüphane", "lat": 38.0015, "lon": 27.0015}
    ]
