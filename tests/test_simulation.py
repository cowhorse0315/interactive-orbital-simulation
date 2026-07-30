import math

import rebound

from src.solar_system.simulation import create_simulation


def test_returns_rebound_simulation():
    sim = create_simulation()
    assert isinstance(sim, rebound.Simulation)


def test_correct_particle_count():
    sim = create_simulation()
    assert sim.N == 10  # Sun + 9 bodies


def test_earth_at_roughly_one_au():
    sim = create_simulation()
    # Sun=0, Mercury=1, Venus=2, Earth=3
    earth = sim.particles[3]
    r = math.sqrt(earth.x**2 + earth.y**2 + earth.z**2)
    assert 0.9 < r < 1.1, f"Earth should start near 1 AU, got {r:.3f}"


def test_integration_advances_time():
    sim = create_simulation()
    sim.integrate(1.0)
    assert abs(sim.t - 1.0) < 1e-10


def test_pluto_has_nonzero_z_after_integration():
    sim = create_simulation()
    sim.integrate(0.5)
    pluto = sim.particles[9]
    # Pluto's 17.1° inclination gives z > 0 immediately (starts off the ecliptic)
    assert abs(pluto.z) > 0.1, f"Expected |z| > 0.1 AU for Pluto, got {pluto.z:.3f}"
