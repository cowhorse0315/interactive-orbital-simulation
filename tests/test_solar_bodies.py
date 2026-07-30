from src.solar_system.bodies import SOLAR_BODIES

REQUIRED_FIELDS = {"name", "mass", "a", "e", "inc", "is_star"}
PLANET_NAMES = {"Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"}


def test_sun_is_first():
    assert SOLAR_BODIES[0]["name"] == "Sun"
    assert SOLAR_BODIES[0]["is_star"] is True


def test_all_required_fields_present():
    for body in SOLAR_BODIES:
        assert REQUIRED_FIELDS.issubset(body.keys()), f"{body.get('name')} missing fields"


def test_all_nine_planets_present():
    names = {b["name"] for b in SOLAR_BODIES if not b["is_star"]}
    assert names == PLANET_NAMES


def test_physical_values_in_range():
    for body in SOLAR_BODIES:
        if body["is_star"]:
            continue
        assert 0.0 < body["a"] < 100.0,   f"{body['name']}: semi-major axis out of range"
        assert 0.0 <= body["e"] < 1.0,    f"{body['name']}: eccentricity must be in [0, 1)"
        assert 0.0 <= body["inc"] < 90.0, f"{body['name']}: inclination must be in [0, 90)"
        assert body["mass"] > 0,           f"{body['name']}: mass must be positive"
