import math

import pytest

from src.routing.profiles import OBSTACLE_KINDS, PROFILES, penalty

EXPECTED_PENALTIES = [
    ("wheelchair", "steps", math.inf),
    ("wheelchair", "construction", math.inf),
    ("wheelchair", "pothole", 80.0),
    ("wheelchair", "rough_surface", 100.0),
    ("wheelchair", "parked_vehicle", math.inf),
    ("visually_impaired", "steps", 30.0),
    ("visually_impaired", "construction", 200.0),
    ("visually_impaired", "pothole", 80.0),
    ("visually_impaired", "rough_surface", 30.0),
    ("visually_impaired", "parked_vehicle", 60.0),
    ("walking_difficulty", "steps", 150.0),
    ("walking_difficulty", "construction", 150.0),
    ("walking_difficulty", "pothole", 50.0),
    ("walking_difficulty", "rough_surface", 50.0),
    ("walking_difficulty", "parked_vehicle", 40.0),
]

IMPASSABLE_CASES = {
    ("wheelchair", "steps"),
    ("wheelchair", "construction"),
    ("wheelchair", "parked_vehicle"),
}


@pytest.mark.parametrize(("profile", "kind", "expected"), EXPECTED_PENALTIES)
def test_penalty_matches_architecture_table(profile, kind, expected):
    result = penalty(profile, kind)
    assert isinstance(result, float)
    assert result == expected


def test_impassable_and_finite_cases():
    for profile, kind, _ in EXPECTED_PENALTIES:
        value = penalty(profile, kind)
        if (profile, kind) in IMPASSABLE_CASES:
            assert math.isinf(value) and value > 0
        else:
            assert math.isfinite(value)


def test_all_fifteen_combinations_are_covered_and_non_negative():
    assert len(PROFILES) * len(OBSTACLE_KINDS) == 15
    covered = {(profile, kind) for profile, kind, _ in EXPECTED_PENALTIES}
    assert covered == {(profile, kind) for profile in PROFILES for kind in OBSTACLE_KINDS}
    for profile in PROFILES:
        for kind in OBSTACLE_KINDS:
            value = penalty(profile, kind)
            assert isinstance(value, float)
            assert value >= 0


@pytest.mark.parametrize("profile", ["cyclist", "", "WHEELCHAIR"])
def test_unknown_profile_raises_value_error(profile):
    with pytest.raises(ValueError, match="Bilinmeyen profil"):
        penalty(profile, "steps")


@pytest.mark.parametrize("kind", ["ice", "", "STEPS"])
def test_unknown_obstacle_kind_raises_value_error(kind):
    with pytest.raises(ValueError, match="Bilinmeyen engel türü"):
        penalty("wheelchair", kind)


def test_unknown_profile_and_kind_raises_value_error():
    with pytest.raises(ValueError, match="Bilinmeyen profil"):
        penalty("cyclist", "ice")
