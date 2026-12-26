"""Coğrafi hesaplar. Noktalar (enlem, boylam) çiftidir."""

import math

Point = tuple[float, float]

EARTH_RADIUS_M = 6_371_000


def distance_m(a: Point, b: Point) -> float:
    """İki nokta arasındaki kuş uçuşu uzaklık (haversine)."""
    lat_a, lat_b = math.radians(a[0]), math.radians(b[0])
    half_lat = (lat_b - lat_a) / 2
    half_lon = math.radians(b[1] - a[1]) / 2
    h = math.sin(half_lat) ** 2 + math.cos(lat_a) * math.cos(lat_b) * math.sin(half_lon) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def is_inside(point: Point, polygon: list[Point]) -> bool:
    """Noktanın kapalı çokgenin içinde olup olmadığı (ışın yöntemi)."""
    lat, lon = point
    inside = False
    for (lat_a, lon_a), (lat_b, lon_b) in zip(polygon, polygon[1:], strict=False):
        crosses = (lat_a > lat) != (lat_b > lat)
        if crosses and lon < (lon_b - lon_a) * (lat - lat_a) / (lat_b - lat_a) + lon_a:
            inside = not inside
    return inside
