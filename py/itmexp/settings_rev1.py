"""Fixed harness settings. Python mirror of eval/settings_rev1.m. Read-only.

Changing these changes the inputs, not the model, so contributors may not
edit this file. A test checks it against eval/settings_rev1.m.
"""
import math

EPSILON = 25.0            # ground relative permittivity
SIGMA = 0.02              # ground conductivity, S/m
MDVAR = 13                # mode of variability: broadcast
CONFIDENCE = 50.0         # percent of situations
LOCATION = 50.0           # percent of locations
PROFILE_SPACING_M = 30.0  # terrain profile spacing; terrain source never changes

# Time percentages scored on the long-term set, and the full set stored
P_SCORED = [1, 10, 50, 90, 99]
P_ALL = [0.01, 0.1, 1, 10, 50, 90, 99, 99.9, 99.99]
P_TAGS = ["0_01", "0_1", "1", "10", "50", "90", "99", "99_9", "99_99"]

# Score cells
BAND_EDGES_MHZ = [0, 300, 1000, 3000, 6000, math.inf]
BAND_NAMES = ["<0.3", "0.3-1", "1-3", "3-6", "6-10"]
LT_BAND_EDGES_MHZ = [0, 300, 1000, 3000, math.inf]
LT_BAND_NAMES = ["<0.3", "0.3-1", "1-3", "3-10"]
LT_DIST_EDGES_KM = [0, 100, 300, math.inf]
LT_DIST_NAMES = ["<100", "100-300", ">=300"]


def p_tag(p):
    """Return the column tag for time percentage p, for example 0.01 -> '0_01'."""
    return P_TAGS[P_ALL.index(p)]
