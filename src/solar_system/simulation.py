import math

import rebound

from src.solar_system.bodies import SOLAR_BODIES


def create_simulation() -> rebound.Simulation:
    sim = rebound.Simulation()
    # G = 4π² gives period = 1 year for a 1 AU orbit around 1 solar mass
    sim.G = 4 * math.pi ** 2

    # Sun at origin
    sim.add(m=SOLAR_BODIES[0]["mass"])

    # Planets via Keplerian elements relative to the Sun
    for body in SOLAR_BODIES[1:]:
        sim.add(
            m=body["mass"],
            a=body["a"],
            e=body["e"],
            inc=math.radians(body["inc"]),
            primary=sim.particles[0],
        )

    sim.move_to_com()
    return sim
