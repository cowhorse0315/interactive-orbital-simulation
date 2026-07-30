from src.common.colors import PLANET_COLORS

EXPECTED = {"Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"}


def test_all_planets_have_colors():
    assert set(PLANET_COLORS.keys()) == EXPECTED


def test_colors_are_valid_rgb():
    for name, rgb in PLANET_COLORS.items():
        assert len(rgb) == 3, f"{name}: expected 3 components"
        assert all(0.0 <= v <= 1.0 for v in rgb), f"{name}: values must be in [0, 1]"


def test_all_colors_unique():
    vals = list(PLANET_COLORS.values())
    assert len(vals) == len(set(vals)), "every planet must have a distinct color"
