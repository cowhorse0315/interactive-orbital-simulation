import math
import os
import threading
from datetime import datetime, timedelta, timezone

import vpython.no_notebook as _vp_nb  # gives access to websocketserving flag
from vpython import canvas, sphere, curve, button, menu, vector, rate, wtext, mag

from scripts.patch_vpython_mouse_controls import patch_glow_mouse_controls
from src.common.colors import PLANET_COLORS
from src.solar_system.bodies import SOLAR_BODIES
from src.solar_system.simulation import create_simulation

_DOT_R   = 0.05   # uniform visual radius for all planets (display only)
_SUN_R   = 0.15
_ORBIT_W = 0.012  # orbit curve tube radius (display only)
_N_PTS   = 300    # points sampled per orbit ellipse

_MIN_RANGE = 0.3   # zoom-in limit — close enough to see a planet without clipping through the Sun
_MAX_RANGE = 25.0  # zoom-out limit — ~3.5x the initial view, keeps the system from shrinking to a speck

# Real semi-major axes span ~0.39 AU (Mercury) to ~39.5 AU (Pluto) — plotted at
# true scale the inner planets collapse into an unreadable clump next to the
# Sun while the outer planets sit far off in empty space, forcing constant
# zooming. REBOUND still integrates the real physics in AU; only the on-screen
# radial distance is compressed, via r_display = r_real ** _SCALE_POWER, so
# every orbit is visible at once while planets stay in their correct order and
# still get proportionally farther apart the farther out they are.
_SCALE_POWER = 0.6


def _display_r(r_real):
    return r_real ** _SCALE_POWER if r_real > 0 else 0.0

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
        theta  = 2 * math.pi * k / _N_PTS
        r_real = a * (1 - e ** 2) / (1 + e * math.cos(theta))
        r      = _display_r(r_real)
        x      = r * math.cos(theta)
        y_op   = r * math.sin(theta)
        orb.append(vector(x,
                          y_op * math.cos(inc_rad),
                          y_op * math.sin(inc_rad)))
    return orb


def run():
    patch_glow_mouse_controls()

    scene = canvas(
        title="<b>Solar System Orbit Viewer</b>",
        width=1200,
        height=700,
        background=vector(0.05, 0.05, 0.12),
    )
    scene.up      = vector(0.0, 0.0, 1.0)
    scene.forward = vector(-0.9008433324969752, 0.22121188438357067, -0.3735593560643456)
    scene.range   = 7.019265799395223
    scene.center  = vector(0.7140790127193546, 0.23766724352000912, -1.581270791641464)

    sim = create_simulation()
    # REBOUND's Simulation is not thread-safe. Button clicks are handled on a
    # VPython executor thread while the animation loop below runs on the main
    # thread — without this lock, e.g. clicking Step Back while Play Forward
    # is running lets both threads call sim.integrate() concurrently, which
    # REBOUND detects and aborts by raising KeyboardInterrupt (a BaseException,
    # so it kills the websocket server thread outright instead of just failing
    # the one call).
    sim_lock = threading.Lock()

    sphere(pos=vector(0, 0, 0), radius=_SUN_R,
           color=vector(1.0, 0.9, 0.2), emissive=True)

    planet_dots = []
    for body in SOLAR_BODIES[1:]:
        col = _rgb_to_vec(PLANET_COLORS[body["name"]])
        _draw_orbit(body["a"], body["e"], math.radians(body["inc"]), col)
        pdot = sphere(pos=vector(0, 0, 0), radius=_DOT_R, color=col)
        planet_dots.append(pdot)

    # sim.t = 0 corresponds to this real UTC calendar date (see simulation.py),
    # so the displayed date is just this plus the elapsed simulated time.
    _epoch_date = datetime.now(timezone.utc).date()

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
            p        = sim.particles[i + 1]
            real_pos = vector(p.x, p.y, p.z)
            r_real   = mag(real_pos)
            if r_real > 1e-9:
                dot.pos = real_pos * (_display_r(r_real) / r_real)
            else:
                dot.pos = vector(0, 0, 0)

    def _update_display():
        t_yr = state["t"]
        lbl  = state["time_label"]
        if lbl is None:
            return
        display_date = _epoch_date + timedelta(days=t_yr * 365.25)
        if abs(t_yr) < 1.0:
            lbl.text = f"  {display_date.isoformat()} UTC  (t = {t_yr * 365.25:+.1f} d)"
        else:
            lbl.text = f"  {display_date.isoformat()} UTC  (t = {t_yr:+.2f} yr)"

    def _seek(new_t):
        with sim_lock:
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

    # Free camera rotation is handled entirely by VPython's native, client-side
    # mouse controls (no Python round-trip, hence perfectly smooth). Natively
    # VPython requires Ctrl+left-drag to rotate (plain left-drag does nothing),
    # which reads as a broken trackpad/OS bug — patch_glow_mouse_controls()
    # above rewrites the installed glow.min.js so plain left-drag rotates and
    # right-drag pans instead.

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
    state["time_label"] = wtext(text="  ")
    scene.append_to_caption(
        "\n\nLeft-drag to rotate  |  Scroll to zoom  |  Right-drag to pan\n"
        "Color scheme: Wong (2011) colorblind-safe palette"
    )

    # Planets are otherwise left sitting at (0,0,0) until the first button
    # press — show today's real starting positions immediately.
    _update_positions()
    _update_display()

    # ── Animation loop ─────────────────────────────────────────────────────
    # VPython sets _vp_nb.websocketserving = False in onClose() when the
    # browser tab is closed. os._exit(0) kills all background server threads
    # immediately (sys.exit would not reach the daemon Tornado thread).
    while True:
        rate(60)
        if not _vp_nb.websocketserving:
            os._exit(0)

        # Zoom (scroll/pinch) is handled client-side like rotate/pan, so clamp
        # it here each tick rather than patching glow.min.js.
        if scene.range < _MIN_RANGE:
            scene.range = _MIN_RANGE
        elif scene.range > _MAX_RANGE:
            scene.range = _MAX_RANGE

        if state["direction"] != 0:
            _seek(state["t"] + state["direction"] * state["step_size"])
