"""Kullanıcı profillerine göre engel ceza değerleri (metre cinsinden)."""

import math

PENALTIES: dict[str, dict[str, float]] = {
    "wheelchair": {
        "steps": math.inf,
        "construction": math.inf,
        "pothole": 80.0,
        "rough_surface": 100.0,
        "parked_vehicle": math.inf,
    },
    "visually_impaired": {
        "steps": 30.0,
        "construction": 200.0,
        "pothole": 80.0,
        "rough_surface": 30.0,
        "parked_vehicle": 60.0,
    },
    "walking_difficulty": {
        "steps": 150.0,
        "construction": 150.0,
        "pothole": 50.0,
        "rough_surface": 50.0,
        "parked_vehicle": 40.0,
    },
}

PROFILES: tuple[str, ...] = tuple(PENALTIES)
OBSTACLE_KINDS: tuple[str, ...] = tuple(next(iter(PENALTIES.values())))


def penalty(profile: str, kind: str) -> float:
    """Verilen profil ve engel türü için metre cinsinden ceza döndürür.

    Geçilemeyen engellerde ``math.inf`` döner. Bilinmeyen profil veya engel türü için
    ``ValueError`` fırlatır.
    """
    profile_penalties = PENALTIES.get(profile)
    if profile_penalties is None:
        raise ValueError(f"Bilinmeyen profil: {profile}")
    value = profile_penalties.get(kind)
    if value is None:
        raise ValueError(f"Bilinmeyen engel türü: {kind}")
    return value
