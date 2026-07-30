# Solar System Orbit Viewer — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a locally-running, interactive 3D solar system orbit viewer (8 planets + Pluto) using VPython for rendering and REBOUND for N-body physics.

**Architecture:** Pure-data modules (`colors.py`, `bodies.py`) are kept VPython-free so they can be unit-tested headlessly. REBOUND physics lives in `simulation.py` (also testable). VPython rendering is isolated in `renderer.py` and the top-level entry point `run_solar_system.py`. This separation means every layer except the renderer has automated tests.

**Tech Stack:** Python 3.13, VPython 7+, REBOUND, pytest

---

## File Map

| Path | Responsibility |
|---|---|
| `src/common/colors.py` | Wong (2011) colorblind-safe palette as plain RGB tuples |
| `src/solar_system/bodies.py` | Hard-coded planet/Pluto orbital elements |
| `src/solar_system/simulation.py` | REBOUND sim factory (`create_simulation()`) |
| `src/solar_system/renderer.py` | VPython canvas, orbit curves, animation loop |
| `run_solar_system.py` | Entry point — calls `renderer.run()` |
| `tests/test_colors.py` | Palette data tests |
| `tests/test_solar_bodies.py` | Body data integrity tests |
| `tests/test_simulation.py` | REBOUND integration tests |
| `requirements.txt` | `vpython`, `rebound`, `pytest` |

---

## Task 1 — Project Scaffold

**Files:**
- Create: `requirements.txt`
- Create: `src/__init__.py`, `src/common/__init__.py`, `src/solar_system/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Write requirements.txt**
```
vpython
rebound
pytest
```

- [ ] **Step 2: Touch all `__init__.py` files**
```bash
touch src/__init__.py src/common/__init__.py src/solar_system/__init__.py tests/__init__.py
```

- [ ] **Step 3: Commit**
```bash
git add .
git commit -m "chore: initial project scaffold"
```

---

## Task 2 — Color Palette

**Files:**
- Create: `src/common/colors.py`
- Create: `tests/test_colors.py`

- [ ] **Step 1: Write failing test**
```python
# tests/test_colors.py
from src.common.colors import PLANET_COLORS

EXPECTED = {"Mercury","Venus","Earth","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto"}

def test_all_planets_have_colors():
    assert set(PLANET_COLORS.keys()) == EXPECTED

def test_colors_are_valid_rgb():
    for name, rgb in PLANET_COLORS.items():
        assert len(rgb) == 3, f"{name}: expected 3 components"
        assert all(0.0 <= v <= 1.0 for v in rgb), f"{name}: values must be in [0,1]"

def test_all_colors_unique():
    vals = list(PLANET_COLORS.values())
    assert len(vals) == len(set(vals)), "every planet must have a distinct color"
```

- [ ] **Step 2: Run — expect FAIL (ImportError)**
```bash
pytest tests/test_colors.py -v
```

- [ ] **Step 3: Implement `colors.py`**
```python
# src/common/colors.py
# Wong (2011) colorblind-safe 8-color palette, components in [0, 1]
ORANGE   = (230/255, 159/255,   0/255)
SKY_BLUE = ( 86/255, 180/255, 233/255)
TEAL     = (  0/255, 158/255, 115/255)
YELLOW   = (240/255, 228/255,  66/255)
BLUE     = (  0/255, 114/255, 178/255)
VERMIL   = (213/255,  94/255,   0/255)
PINK     = (204/255, 121/255, 167/255)
WHITE    = (1.0, 1.0, 1.0)
NAVY     = (  0/255,  60/255, 140/255)

PLANET_COLORS = {
    "Mercury": ORANGE,
    "Venus":   YELLOW,
    "Earth":   SKY_BLUE,
    "Mars":    VERMIL,
    "Jupiter": PINK,
    "Saturn":  TEAL,
    "Uranus":  BLUE,
    "Neptune": NAVY,
    "Pluto":   WHITE,
}
```

- [ ] **Step 4: Run — expect PASS**
```bash
pytest tests/test_colors.py -v
```

- [ ] **Step 5: Commit**
```bash
git add src/common/colors.py tests/test_colors.py
git commit -m "feat: add colorblind-safe planet color palette"
```

---

## Task 3 — Solar System Body Data

**Files:**
- Create: `src/solar_system/bodies.py`
- Create: `tests/test_solar_bodies.py`

- [ ] **Step 1: Write failing tests**
```python
# tests/test_solar_bodies.py
from src.solar_system.bodies import SOLAR_BODIES

REQUIRED_FIELDS = {"name", "mass", "a", "e", "inc", "is_star"}
PLANET_NAMES = {"Mercury","Venus","Earth","Mars","Jupiter","Saturn","Uranus","Neptune","Pluto"}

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
        assert 0.0 < body["a"] < 100.0,  f"{body['name']}: semi-major axis out of range"
        assert 0.0 <= body["e"] < 1.0,   f"{body['name']}: eccentricity must be in [0,1)"
        assert 0.0 <= body["inc"] < 90.0, f"{body['name']}: inclination must be in [0,90)"
        assert body["mass"] > 0,          f"{body['name']}: mass must be positive"
```

- [ ] **Step 2: Run — expect FAIL (ImportError)**
```bash
pytest tests/test_solar_bodies.py -v
```

- [ ] **Step 3: Implement `bodies.py`**
```python
# src/solar_system/bodies.py
# Approximate orbital elements, sufficient for educational use.
# Units: mass in solar masses, a in AU, e dimensionless, inc in degrees.
SOLAR_BODIES = [
    {"name": "Sun",     "mass": 1.0,       "a": 0.0,   "e": 0.0,   "inc": 0.0,  "is_star": True},
    {"name": "Mercury", "mass": 1.651e-7,  "a": 0.387, "e": 0.206, "inc": 7.0,  "is_star": False},
    {"name": "Venus",   "mass": 2.448e-6,  "a": 0.723, "e": 0.007, "inc": 3.4,  "is_star": False},
    {"name": "Earth",   "mass": 3.003e-6,  "a": 1.000, "e": 0.017, "inc": 0.0,  "is_star": False},
    {"name": "Mars",    "mass": 3.213e-7,  "a": 1.524, "e": 0.093, "inc": 1.8,  "is_star": False},
    {"name": "Jupiter", "mass": 9.543e-4,  "a": 5.203, "e": 0.049, "inc": 1.3,  "is_star": False},
    {"name": "Saturn",  "mass": 2.857e-4,  "a": 9.537, "e": 0.057, "inc": 2.5,  "is_star": False},
    {"name": "Uranus",  "mass": 4.366e-5,  "a": 19.19, "e": 0.046, "inc": 0.8,  "is_star": False},
    {"name": "Neptune", "mass": 5.151e-5,  "a": 30.07, "e": 0.010, "inc": 1.8,  "is_star": False},
    {"name": "Pluto",   "mass": 6.571e-9,  "a": 39.48, "e": 0.249, "inc": 17.1, "is_star": False},
]
```

- [ ] **Step 4: Run — expect PASS**
```bash
pytest tests/test_solar_bodies.py -v
```

- [ ] **Step 5: Commit**
```bash
git add src/solar_system/bodies.py tests/test_solar_bodies.py
git commit -m "feat: add hard-coded solar system body data"
```

---

## Task 4 — REBOUND Simulation

**Files:**
- Create: `src/solar_system/simulation.py`
- Create: `tests/test_simulation.py`

- [ ] **Step 1: Write failing tests**
```python
# tests/test_simulation.py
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
    # Earth is particle index 3 (Sun=0, Mercury=1, Venus=2, Earth=3)
    earth = sim.particles[3]
    r = math.sqrt(earth.x**2 + earth.y**2 + earth.z**2)
    assert 0.9 < r < 1.1, f"Earth should start near 1 AU, got {r:.3f}"

def test_integration_advances_time():
    sim = create_simulation()
    sim.integrate(1.0)  # 1 year
    assert abs(sim.t - 1.0) < 1e-10

def test_pluto_has_nonzero_z_after_integration():
    sim = create_simulation()
    sim.integrate(0.5)
    pluto = sim.particles[9]
    # Pluto's 17.1° inclination should produce a z component
    assert abs(pluto.z) > 0.5, "Pluto should have z displacement due to inclination"
```

- [ ] **Step 2: Run — expect FAIL (ImportError)**
```bash
pytest tests/test_simulation.py -v
```

- [ ] **Step 3: Implement `simulation.py`**
```python
# src/solar_system/simulation.py
import math
import rebound
from src.solar_system.bodies import SOLAR_BODIES

def create_simulation() -> rebound.Simulation:
    sim = rebound.Simulation()
    sim.G = 4 * math.pi ** 2  # G in AU³ / (Msun · yr²) → period of 1 AU orbit = 1 yr

    # Add Sun at origin
    sim.add(m=SOLAR_BODIES[0]["mass"])

    # Add planets using Keplerian elements relative to Sun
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
```

- [ ] **Step 4: Run — expect PASS**
```bash
pytest tests/test_simulation.py -v
```

- [ ] **Step 5: Commit**
```bash
git add src/solar_system/simulation.py tests/test_simulation.py
git commit -m "feat: REBOUND solar system simulation factory"
```

---

## Task 5 — VPython Renderer

**Files:**
- Create: `src/solar_system/renderer.py`

No unit tests (VPython requires a live browser). Verified manually via `run_solar_system.py`.

- [ ] **Step 1: Implement `renderer.py`**
```python
# src/solar_system/renderer.py
import math
from vpython import canvas, sphere, curve, slider, button, vector, color, rate, wtext
from src.common.colors import PLANET_COLORS
from src.solar_system.bodies import SOLAR_BODIES
from src.solar_system.simulation import create_simulation

_DOT_R    = 0.08   # uniform visual radius for planets (AU, not physical)
_SUN_R    = 0.20
_ORBIT_W  = 0.004  # orbit curve tube radius
_N_PTS    = 300    # orbit resolution

def _vec(rgb):
    return vector(*rgb)

def _orbit_curve(a, e, inc_rad):
    pts = []
    for k in range(_N_PTS + 1):
        theta = 2 * math.pi * k / _N_PTS
        r = a * (1 - e**2) / (1 + e * math.cos(theta))
        x    = r * math.cos(theta)
        y_op = r * math.sin(theta)
        pts.append(vector(x,
                          y_op * math.cos(inc_rad),
                          y_op * math.sin(inc_rad)))
    c = curve(radius=_ORBIT_W)
    for p in pts:
        c.append(p)
    return c

def run():
    scene = canvas(
        title="<b>Solar System Orbit Viewer</b>",
        width=1200, height=700,
        background=vector(0.05, 0.05, 0.12),
    )
    scene.up      = vector(0, 0, 1)
    scene.forward = vector(0, 1, -0.6).norm()
    scene.range   = 45

    sim = create_simulation()

    # Sun
    sphere(pos=vector(0, 0, 0), radius=_SUN_R,
           color=vector(1.0, 0.9, 0.2), emissive=True)

    # Planets — draw static orbit curve then moving dot
    planet_dots = []
    for body in SOLAR_BODIES[1:]:
        col = _vec(PLANET_COLORS[body["name"]])
        orb = _orbit_curve(body["a"], body["e"], math.radians(body["inc"]))
        orb.color = col
        dot = sphere(pos=vector(0, 0, 0), radius=_DOT_R, color=col)
        planet_dots.append(dot)

    # --- UI ---
    state = {"running": True, "dt": 0.005}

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
        "🖱  Drag to rotate  |  Scroll to zoom  |  Right-drag to pan\n"
        "Color scheme: Wong (2011) colorblind-safe palette"
    )

    t = 0.0
    while True:
        rate(60)
        if state["running"]:
            t += state["dt"]
            sim.integrate(t)
            for i, dot in enumerate(planet_dots):
                p = sim.particles[i + 1]
                dot.pos = vector(p.x, p.y, p.z)
```

- [ ] **Step 2: Commit**
```bash
git add src/solar_system/renderer.py
git commit -m "feat: VPython solar system renderer with orbit curves and UI"
```

---

## Task 6 — Entry Point

**Files:**
- Create: `run_solar_system.py`

- [ ] **Step 1: Write entry point**
```python
# run_solar_system.py
from src.solar_system.renderer import run

if __name__ == "__main__":
    run()
```

- [ ] **Step 2: Manual smoke test — run and verify browser opens**
```bash
python run_solar_system.py
```
Expected: browser tab opens with 3D scene, planets orbit, Pause/Play + Speed slider work, mouse drag rotates view.

- [ ] **Step 3: Commit**
```bash
git add run_solar_system.py
git commit -m "feat: add solar system viewer entry point"
```

---

## Verification

```bash
pytest tests/ -v          # all 3 test files should pass (12 tests)
python run_solar_system.py  # manual visual check
```

Expected test output:
```
tests/test_colors.py::test_all_planets_have_colors   PASSED
tests/test_colors.py::test_colors_are_valid_rgb      PASSED
tests/test_colors.py::test_all_colors_unique         PASSED
tests/test_solar_bodies.py::test_sun_is_first        PASSED
tests/test_solar_bodies.py::test_all_required_fields_present PASSED
tests/test_solar_bodies.py::test_all_nine_planets_present   PASSED
tests/test_solar_bodies.py::test_physical_values_in_range   PASSED
tests/test_simulation.py::test_returns_rebound_simulation   PASSED
tests/test_simulation.py::test_correct_particle_count       PASSED
tests/test_simulation.py::test_earth_at_roughly_one_au      PASSED
tests/test_simulation.py::test_integration_advances_time    PASSED
tests/test_simulation.py::test_pluto_has_nonzero_z_after_integration PASSED
```
