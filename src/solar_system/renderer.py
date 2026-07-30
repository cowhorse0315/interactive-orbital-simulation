import math

from vpython import canvas, sphere, curve, slider, button, vector, rate

from src.common.colors import PLANET_COLORS
from src.solar_system.bodies import SOLAR_BODIES
from src.solar_system.simulation import create_simulation

_DOT_R   = 0.08   # uniform visual radius for all planets (AU, display only)
_SUN_R   = 0.20
_ORBIT_W = 0.004  # orbit curve tube radius (AU)
_N_PTS   = 300    # points sampled per orbit ellipse


def _rgb_to_vec(rgb):
    return vector(*rgb)


def _draw_orbit(a, e, inc_rad, col):
    """Pre-draw a static elliptical orbit curve in 3-D space."""
    orb = curve(color=col, radius=_ORBIT_W)
    for k in range(_N_PTS + 1):
        theta = 2 * math.pi * k / _N_PTS
        r     = a * (1 - e ** 2) / (1 + e * math.cos(theta))
        x     = r * math.cos(theta)
        y_op  = r * math.sin(theta)
        orb.append(vector(x,
                          y_op * math.cos(inc_rad),
                          y_op * math.sin(inc_rad)))
    return orb


def run():
    scene = canvas(
        title="<b>Solar System Orbit Viewer</b>",
        width=1200,
        height=700,
        background=vector(0.05, 0.05, 0.12),
    )
    # z is the out-of-ecliptic axis; tilt camera for a nice 3-D perspective
    scene.up      = vector(0, 0, 1)
    scene.forward = vector(0, 1, -0.55).norm()
    scene.range   = 45  # half-width of view in AU

    sim = create_simulation()

    # Sun
    sphere(pos=vector(0, 0, 0), radius=_SUN_R,
           color=vector(1.0, 0.9, 0.2), emissive=True)

    # Planets — draw static orbit line then a moving dot
    planet_dots = []
    for body in SOLAR_BODIES[1:]:
        col = _rgb_to_vec(PLANET_COLORS[body["name"]])
        _draw_orbit(body["a"], body["e"], math.radians(body["inc"]), col)
        dot = sphere(pos=vector(0, 0, 0), radius=_DOT_R, color=col)
        planet_dots.append(dot)

    # ── UI controls ────────────────────────────────────────────────────────
    state = {"running": True, "dt": 0.005}  # dt in years per frame

    def toggle(b):
        state["running"] = not state["running"]
        b.text = "⏸  Pause" if state["running"] else "▶  Play"

    def set_speed(s):
        state["dt"] = s.value

    scene.append_to_caption("\n\n")
    button(text="⏸  Pause", bind=toggle)
    scene.append_to_caption("    Speed: ")
    slider(min=0.0005, max=0.05, value=0.005, length=220,
           left=8, right=8, bind=set_speed)
    scene.append_to_caption("  (years / frame)\n\n")
    scene.append_to_caption(
        "Drag to rotate  |  Scroll to zoom  |  Right-drag to pan\n"
        "Color scheme: Wong (2011) colorblind-safe palette"
    )

    # ── Animation loop ─────────────────────────────────────────────────────
    t = 0.0
    while True:
        rate(60)
        if state["running"]:
            t += state["dt"]
            sim.integrate(t)
            for i, dot in enumerate(planet_dots):
                p = sim.particles[i + 1]
                dot.pos = vector(p.x, p.y, p.z)
