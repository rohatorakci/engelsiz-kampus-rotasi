"""Kampüs grafını OpenStreetMap verisinden üretir.

Yalnızca yol verisi yenilenmek istendiğinde elle çalıştırılır:

    python -m src.routing.build
"""

import json
import math
import urllib.parse
import urllib.request
from collections import Counter

from src.routing.geo import Point, distance_m, is_inside
from src.routing.graph import CAMPUS_FILE

CAMPUS_NAME = "Manisa Celal Bayar Üniversitesi Muradiye Kampüsü"
CAMPUS_WAY_ID = 261806946
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
QUERY = f"""
[out:json][timeout:30][bbox:38.6735,27.2993,38.6845,27.3186];
way({CAMPUS_WAY_ID});
out body geom;
(way["highway"];way["building"]["name"];);
out body geom;
"""

WALKABLE = {
    "cycleway",
    "footway",
    "living_street",
    "path",
    "pedestrian",
    "residential",
    "service",
    "steps",
    "tertiary",
    "unclassified",
}
CLOSED = {"no", "private"}
# Uzun yollar bölünür; böylece seçilen nokta ve bildirilen engel yolun doğru yerine düşer.
MAX_SEGMENT_M = 20


def download() -> list[dict]:
    request = urllib.request.Request(
        OVERPASS_URL,
        data=urllib.parse.urlencode({"data": QUERY}).encode(),
        headers={"User-Agent": "campus-graph-builder/1.0"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)["elements"]


def is_walkable(tags: dict[str, str]) -> bool:
    if tags.get("highway") not in WALKABLE or tags.get("foot") in CLOSED:
        return False
    return tags.get("access") not in CLOSED or tags.get("foot") == "yes"


def points_of(way: dict) -> list[Point]:
    return [(p["lat"], p["lon"]) for p in way["geometry"]]


def split(a: Point, b: Point) -> list[Point]:
    """a ile b arasına, parçalar MAX_SEGMENT_M'yi aşmayacak şekilde eklenecek noktalar."""
    count = math.ceil(distance_m(a, b) / MAX_SEGMENT_M)
    return [
        (round(a[0] + (b[0] - a[0]) * i / count, 7), round(a[1] + (b[1] - a[1]) * i / count, 7))
        for i in range(1, count)
    ]


def path_length_m(points: list[Point]) -> float:
    """Yukarı yuvarlanır: uzunluk kuş uçuşundan kısa olursa A* en iyi yolu kaçırabilir."""
    total = sum(distance_m(a, b) for a, b in zip(points, points[1:], strict=False))
    return math.ceil(total * 100) / 100


def largest_component(edges: list[dict]) -> list[dict]:
    """Ana yol ağından kopuk parçaları atar."""
    links: dict[Point, list[Point]] = {}
    for edge in edges:
        links.setdefault(edge["a"], []).append(edge["b"])
        links.setdefault(edge["b"], []).append(edge["a"])
    best: set[Point] = set()
    unseen = set(links)
    while unseen:
        stack = [unseen.pop()]
        component = set(stack)
        while stack:
            for neighbour in links[stack.pop()]:
                if neighbour not in component:
                    component.add(neighbour)
                    stack.append(neighbour)
        unseen -= component
        best = max(best, component, key=len)
    return [edge for edge in edges if edge["a"] in best]


def build_edges(ways: list[dict], boundary: list[Point]) -> list[dict]:
    usage = Counter(point for way in ways for point in set(points_of(way)))
    edges = []

    def add(points: list[Point], steps: bool) -> None:
        if points[0] != points[-1] and all(is_inside(p, boundary) for p in points):
            edges.append({"a": points[0], "b": points[-1], "via": points[1:-1], "steps": steps})

    for way in ways:
        points = points_of(way)
        if way["tags"]["highway"] == "steps":
            # Merdiven bölünmez: cezası bir kez uygulanmalıdır. Yalnız kavşakta ayrılır.
            start = 0
            for i in range(1, len(points)):
                if usage[points[i]] > 1 or i == len(points) - 1:
                    add(points[start : i + 1], True)
                    start = i
        else:
            for a, b in zip(points, points[1:], strict=False):
                chain = [a, *split(a, b), b]
                for pair in zip(chain, chain[1:], strict=False):
                    add(list(pair), False)
    return largest_component(edges)


def build_places(elements: list[dict], boundary: list[Point]) -> list[dict]:
    """Adı kampüste tek olan binalar. 'A Blok' gibi yinelenen adlar karışıklık yaratır."""
    buildings = [e for e in elements if "building" in e["tags"] and "name" in e["tags"]]
    names = Counter(b["tags"]["name"] for b in buildings)
    places = []
    for building in buildings:
        corners = points_of(building)
        lat = (min(p[0] for p in corners) + max(p[0] for p in corners)) / 2
        lon = (min(p[1] for p in corners) + max(p[1] for p in corners)) / 2
        name = building["tags"]["name"]
        if names[name] == 1 and is_inside((lat, lon), boundary):
            places.append({"name": name, "lat": round(lat, 7), "lon": round(lon, 7)})
    return sorted(places, key=lambda place: place["name"])


def build_campus(elements: list[dict]) -> dict:
    boundary = points_of(next(e for e in elements if e["id"] == CAMPUS_WAY_ID))
    edges = build_edges([e for e in elements if is_walkable(e["tags"])], boundary)
    index: dict[Point, int] = {}
    for edge in edges:
        for point in (edge["a"], edge["b"]):
            index.setdefault(point, len(index))
    return {
        "name": CAMPUS_NAME,
        "source": "© OpenStreetMap katkıcıları, ODbL",
        "nodes": list(index),
        "edges": [
            [
                index[e["a"]],
                index[e["b"]],
                path_length_m([e["a"], *e["via"], e["b"]]),
                int(e["steps"]),
                e["via"],
            ]
            for e in edges
        ],
        "places": build_places(elements, boundary),
    }


def main() -> None:
    campus = build_campus(download())
    CAMPUS_FILE.parent.mkdir(exist_ok=True)
    text = json.dumps(campus, ensure_ascii=False, separators=(",", ":"))
    # Her düğüm ve kenar ayrı satırda dursun ki değişiklikler Git'te okunabilsin.
    text = text.replace("],[", "],\n[").replace("},{", "},\n{") + "\n"
    CAMPUS_FILE.write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(campus['nodes'])} düğüm, {len(campus['edges'])} kenar, ", end="")
    print(f"{len(campus['places'])} yer: {CAMPUS_FILE}")


if __name__ == "__main__":
    main()
