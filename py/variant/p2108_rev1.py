"""Terminal clutter loss, ITU-R P.2108-2 section 3.1. CONTRIBUTORS MAY EDIT THIS FILE.

Python port of itm_variant/p2108_height_gain_rev1.m. See that header for the
equations, Table 3 heights and the frequency-range rules.
"""
import math

TABLE3 = {  # clutter type: (R in m, uses eq. (2b))
    "water_sea": (10.0, True),
    "open_rural": (10.0, True),
    "suburban": (10.0, False),
    "urban": (15.0, False),
    "trees_forest": (15.0, False),
    "dense_urban": (20.0, False),
}


def p2108_height_gain(f_mhz, h_m, clutter, frange="recommendation", R_m=None, w_s_m=27.0):
    """Return (A_h in dB, R in m) for a terminal at height h_m (m) in clutter."""
    f = f_mhz / 1000.0
    if not f >= 0.03:
        raise ValueError(f"P.2108 section 3.1 needs f >= 0.03 GHz; got {f} GHz")
    if frange == "recommendation":
        if f > 3:
            raise ValueError(f"P.2108 section 3.1 is for 0.03-3 GHz; got {f} GHz")
    elif frange == "hold3":
        f = min(f, 3.0)
    elif frange != "extend":
        raise ValueError(f"unknown frequency range rule {frange!r}")
    if not h_m > 0:
        raise ValueError("antenna height must be positive")
    if not w_s_m > 0:
        raise ValueError("street width must be positive")
    if clutter not in TABLE3:
        raise ValueError(f"unknown clutter type {clutter!r}")
    R, use_2b = TABLE3[clutter]
    if R_m is not None:
        if not R_m > 0:
            raise ValueError("representative clutter height must be positive")
        R = R_m
    if h_m >= R:
        return 0.0, R
    h_dif = R - h_m                                    # eq. (2d)
    theta = math.atan(h_dif / w_s_m) * 180 / math.pi   # eq. (2e), degrees
    if use_2b:
        K_h2 = 21.8 + 6.2 * math.log10(f)              # eq. (2f)
        return -K_h2 * math.log10(h_m / R), R          # eq. (2b)
    nu = 0.342 * math.sqrt(f) * math.sqrt(h_dif * theta)  # eq. (2g), (2c)
    J = 0.0 if nu <= -0.78 else 6.9 + 20 * math.log10(math.sqrt((nu - 0.1) ** 2 + 1) + nu - 0.1)
    return J - 6.03, R                                 # eq. (2a)
