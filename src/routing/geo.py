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


def segment_distance_m(point: Point, a: Point, b: Point) -> float:
    """Noktanın a-b doğru parçasına uzaklığı. Kampüs ölçeğinde düzlem yaklaşımı yeterlidir."""
    metres_per_degree = math.radians(EARTH_RADIUS_M)
    lon_scale = metres_per_degree * math.cos(math.radians(point[0]))
    ax, ay = (a[1] - point[1]) * lon_scale, (a[0] - point[0]) * metres_per_degree
    bx, by = (b[1] - point[1]) * lon_scale, (b[0] - point[0]) * metres_per_degree
    dx, dy = bx - ax, by - ay
    squared = dx * dx + dy * dy
    t = 0 if squared == 0 else max(0, min(1, -(ax * dx + ay * dy) / squared))
    return math.hypot(ax + t * dx, ay + t * dy)
