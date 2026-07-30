"""Real-world orbital phase for each planet, so the simulation can start
showing today's actual arrangement instead of an arbitrary "all planets at
perihelion simultaneously" configuration.

Mean longitude (L) and longitude of perihelion (varpi) at the J2000.0 epoch,
plus their secular rates in degrees per Julian century, from the standard
JPL "Keplerian Elements for Approximate Positions of the Major Planets"
reference table (valid 1800-2050 AD). Only L and varpi are used: mean
anomaly M = L - varpi. This project's own (simplified, common-reference-
plane) a/e/inc values in bodies.py are used for everything else, so the
computed position lands exactly on the orbit ellipse already drawn on
screen.
"""
import math
from datetime import date, datetime, timezone

_J2000_JD          = 2451545.0  # Julian Date of 2000-01-01 12:00 TT
_DAYS_PER_CENTURY  = 36525.0

# name: (L0 deg, L_rate deg/century, varpi0 deg, varpi_rate deg/century)
_ELEMENTS = {
    "Mercury": (252.25032350, 149472.67411175,  77.45779628,   0.16047689),
    "Venus":   (181.97909950,  58517.81538729, 131.60246718,   0.00268329),
    "Earth":   (100.46457166,  35999.37244981, 102.93768193,   0.32327364),
    "Mars":    ( -4.55343205,  19140.30268499, -23.94362959,   0.44441088),
    "Jupiter": ( 34.39644051,   3034.74612775,  14.72847983,   0.21252668),
    "Saturn":  ( 49.95424423,   1222.49362201,  92.59887831,  -0.41897216),
    "Uranus":  (313.23810451,    428.48202785, 170.95427630,   0.40805281),
    "Neptune": (-55.12002969,    218.45945325,  44.96476227,  -0.32241464),
    "Pluto":   (238.92903833,    145.20780515, 224.06891629,  -0.04062942),
}


def _julian_date(d: date) -> float:
    """Julian Date at 0h UTC for a calendar date (standard Fliegel-Van Flandern algorithm)."""
    a = (14 - d.month) // 12
    y = d.year + 4800 - a
    m = d.month + 12 * a - 3
    jdn = (d.day + (153 * m + 2) // 5 + 365 * y
           + y // 4 - y // 100 + y // 400 - 32045)
    return jdn - 0.5


def mean_anomaly_now(name: str, today: date = None) -> float:
    """Current mean anomaly (radians) for `name`, based on a calendar date
    (defaults to today's real UTC date)."""
    if today is None:
        today = datetime.now(timezone.utc).date()

    T = (_julian_date(today) - _J2000_JD) / _DAYS_PER_CENTURY
    L0, L_rate, peri0, peri_rate = _ELEMENTS[name]
    L    = L0 + L_rate * T
    peri = peri0 + peri_rate * T
    return math.radians((L - peri) % 360.0)


def true_anomaly_from_mean(M: float, e: float) -> float:
    """Solve Kepler's equation E - e*sin(E) = M for eccentric anomaly E,
    then convert to true anomaly f."""
    E = M
    for _ in range(50):
        dE = (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        E -= dE
        if abs(dE) < 1e-12:
            break
    return 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2),
                          math.sqrt(1 - e) * math.cos(E / 2))


def true_anomaly_now(name: str, e: float, today: date = None) -> float:
    """Current true anomaly (radians) for `name` at eccentricity `e`,
    based on a calendar date (defaults to today's real UTC date)."""
    return true_anomaly_from_mean(mean_anomaly_now(name, today), e)
