import math

import rebound

from src.solar_system.bodies import SOLAR_BODIES
from src.solar_system.ephemeris import true_anomaly_now


def create_simulation() -> rebound.Simulation:
    sim = rebound.Simulation()
    # G = 4π² gives period = 1 year for a 1 AU orbit around 1 solar mass
    sim.G = 4 * math.pi ** 2

    # Sun at origin
    sim.add(m=SOLAR_BODIES[0]["mass"])

    # Planets via Keplerian elements relative to the Sun. Added as massless
    # test particles (m=0) rather than with their real mass: this is a
    # teaching tool for first-year students, and mutual planet-planet
    # gravity causes real but small perturbations (e.g. Pluto's 3:2
    # resonance with Neptune) that slowly precess each orbit off the fixed
    # ellipse drawn on screen — accurate, but reads as a bug to students,
    # since the moving dot visibly drifts off its own orbit line. Zero mass
    # makes every planet an independent two-body Kepler orbit around the
    # Sun, so the dot always traces its drawn ellipse exactly.
    # sim.t = 0 is pinned to today's real UTC date (day precision): each
    # planet's starting true anomaly comes from its actual current mean
    # anomaly (JPL J2000 mean elements, see ephemeris.py) rather than
    # defaulting to f=0 (perihelion) for every planet at once.
    for body in SOLAR_BODIES[1:]:
        sim.add(
            m=0.0,
            a=body["a"],
            e=body["e"],
            inc=math.radians(body["inc"]),
            f=true_anomaly_now(body["name"], body["e"]),
            primary=sim.particles[0],
        )

    sim.move_to_com()
    return sim
