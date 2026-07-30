import math
import os

import vpython.no_notebook as _vp_nb  # gives access to websocketserving flag
from vpython import canvas, sphere, curve, button, menu, vector, rate, wtext

from src.common.colors import PLANET_COLORS
from src.solar_system.bodies import SOLAR_BODIES
from src.solar_system.simulation import create_simulation

_DOT_R   = 0.08   # uniform visual radius for all planets (AU, display only)
_SUN_R   = 0.20
_ORBIT_W = 0.004  # orbit curve tube radius (AU)
_N_PTS   = 300    # points sampled per orbit ellipse

# Step size options — all converted to years (REBOUND time unit)
_HR = 1 / (365.25 * 24)
_STEP_LABELS = [
    "1 hour", "6 hours", "1 day", "3 days",
    "1 week", "10 days", "1 month", "3 months", "6 months", "1 year",
]
_STEP_SIZES_YR = [
    1      * _HR,   # 1 hour
    6      * _HR,   # 6 hours
    24     * _HR,   # 1 day
    72     * _HR,   # 3 days
    168    * _HR,   # 1 week
    240    * _HR,   # 10 days
    730.5  * _HR,   # 1 month  (365.25/12 days)
    2191.5 * _HR,   # 3 months
    4383.0 * _HR,   # 6 months
    1.0,            # 1 year
]
_DEFAULT_STEP_IDX = 2  # "1 day"


def _rgb_to_vec(rgb):
    return vector(*rgb)


def _draw_orbit(a, e, inc_rad, col):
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
    scene.up      = vector(0, 0, 1)
    scene.forward = vector(0, 1, -0.55).norm()
    scene.range   = 45

    sim = create_simulation()

    sphere(pos=vector(0, 0, 0), radius=_SUN_R,
           color=vector(1.0, 0.9, 0.2), emissive=True)

    planet_dots = []
    for body in SOLAR_BODIES[1:]:
        col = _rgb_to_vec(PLANET_COLORS[body["name"]])
        _draw_orbit(body["a"], body["e"], math.radians(body["inc"]), col)
        dot = sphere(pos=vector(0, 0, 0), radius=_DOT_R, color=col)
        planet_dots.append(dot)

    # ── State ─────────────────────────────────────────────────────────────
    state = {
        "direction": 0,                              # -1 backward | 0 stopped | 1 forward
        "step_size": _STEP_SIZES_YR[_DEFAULT_STEP_IDX],
        "t":         0.0,                            # simulation time in years
        "time_label": None,                          # wtext widget, set after UI build
    }

    # ── Helpers ───────────────────────────────────────────────────────────
    def _update_positions():
        for i, dot in enumerate(planet_dots):
            p = sim.particles[i + 1]
            dot.pos = vector(p.x, p.y, p.z)

    def _update_display():
        t_yr = state["t"]
        lbl  = state["time_label"]
        if lbl is None:
            return
        if abs(t_yr) < 1.0:
            lbl.text = f"  t = {t_yr * 365.25:+.1f} d"
        else:
            lbl.text = f"  t = {t_yr:+.2f} yr"

    def _seek(new_t):
        state["t"] = new_t
        sim.integrate(state["t"])
        _update_positions()
        _update_display()

    # ── Callbacks ─────────────────────────────────────────────────────────
    def on_step_back(b):
        state["direction"] = 0
        _seek(state["t"] - state["step_size"])

    def on_play_back(b):
        state["direction"] = -1

    def on_stop(b):
        state["direction"] = 0

    def on_play_fwd(b):
        state["direction"] = 1

    def on_step_fwd(b):
        state["direction"] = 0
        _seek(state["t"] + state["step_size"])

    def on_step_menu(m):
        state["step_size"] = _STEP_SIZES_YR[_STEP_LABELS.index(m.selected)]

    # ── UI ────────────────────────────────────────────────────────────────
    scene.append_to_caption("\n\n")
    button(text=" ⏮ ", bind=on_step_back,  background=vector(0.25, 0.25, 0.25))
    scene.append_to_caption(" ")
    button(text=" ◀◀ ", bind=on_play_back, background=vector(0.25, 0.25, 0.25))
    scene.append_to_caption(" ")
    button(text=" ⏹ ", bind=on_stop,       background=vector(0.25, 0.25, 0.25))
    scene.append_to_caption(" ")
    button(text=" ▶▶ ", bind=on_play_fwd,  background=vector(0.25, 0.25, 0.25))
    scene.append_to_caption(" ")
    button(text=" ⏭ ", bind=on_step_fwd,   background=vector(0.25, 0.25, 0.25))
    scene.append_to_caption("    Step: ")
    menu(choices=_STEP_LABELS, index=_DEFAULT_STEP_IDX, bind=on_step_menu)
    state["time_label"] = wtext(text="  t = 0.0 d")
    scene.append_to_caption(
        "\n\nDrag to rotate  |  Scroll to zoom  |  Right-drag to pan\n"
        "Color scheme: Wong (2011) colorblind-safe palette"
    )

    # ── Animation loop ─────────────────────────────────────────────────────
    # VPython sets _vp_nb.websocketserving = False in onClose() when the
    # browser tab is closed. os._exit(0) kills all background server threads
    # immediately (sys.exit would not reach the daemon Tornado thread).
    while True:
        rate(60)
        if not _vp_nb.websocketserving:
            os._exit(0)
        if state["direction"] != 0:
            _seek(state["t"] + state["direction"] * state["step_size"])
