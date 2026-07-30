# Approximate orbital elements for educational use.
# Units: mass in solar masses, a (semi-major axis) in AU,
#        e (eccentricity) dimensionless, inc (inclination) in degrees.
SOLAR_BODIES = [
    {"name": "Sun",     "mass": 1.0,       "a": 0.0,   "e": 0.0,   "inc":  0.0, "is_star": True},
    {"name": "Mercury", "mass": 1.651e-7,  "a": 0.387, "e": 0.206, "inc":  7.0, "is_star": False},
    {"name": "Venus",   "mass": 2.448e-6,  "a": 0.723, "e": 0.007, "inc":  3.4, "is_star": False},
    {"name": "Earth",   "mass": 3.003e-6,  "a": 1.000, "e": 0.017, "inc":  0.0, "is_star": False},
    {"name": "Mars",    "mass": 3.213e-7,  "a": 1.524, "e": 0.093, "inc":  1.8, "is_star": False},
    {"name": "Jupiter", "mass": 9.543e-4,  "a": 5.203, "e": 0.049, "inc":  1.3, "is_star": False},
    {"name": "Saturn",  "mass": 2.857e-4,  "a": 9.537, "e": 0.057, "inc":  2.5, "is_star": False},
    {"name": "Uranus",  "mass": 4.366e-5,  "a": 19.19, "e": 0.046, "inc":  0.8, "is_star": False},
    {"name": "Neptune", "mass": 5.151e-5,  "a": 30.07, "e": 0.010, "inc":  1.8, "is_star": False},
    {"name": "Pluto",   "mass": 6.571e-9,  "a": 39.48, "e": 0.249, "inc": 17.1, "is_star": False},
]
