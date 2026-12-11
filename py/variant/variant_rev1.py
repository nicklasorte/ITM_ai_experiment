"""The ITM variant in Python: one link at a time. CONTRIBUTORS MAY EDIT THIS FILE.

Python port of the parts of itm_variant/itm_p2p_core_exp.m that the stock
model and the kept model 707 use. With DEFAULT_CFG the output is stock ITM;
with CFG_707 it is 707. Each is checked against the stored MATLAB predictions
by py/tests/test_model_parity_rev1.py.

To try a new idea, add a switch to the cfg dict whose default leaves the
stock model unchanged, name it by its physics and public source, and branch
on it here. Switch values this port doesn't implement raise an error rather
than fall back silently.
"""
import copy
import math

import numpy as np

from . import itm_core_rev1 as core
from .multi_edge_rev1 import multi_edge_diffraction
from .p2108_rev1 import p2108_height_gain

DEFAULT_CFG = {
    "diffraction": "itm",
    "diffraction_region": "transhorizon",
    "diffraction_bound": "none",
    "terminal_clutter": "none",
    "terminal_clutter_type": "trees_forest",
    "terminal_clutter_frange": "hold3",
    "terminal_clutter_db": 0.0,
    "terminal_clutter_base": "actual",
    "terminal_clutter_open": "none",
}

# 707-cascaded-isolated-clutter-at-r, the only kept change (its metrics.json cfg)
CFG_707 = dict(
    DEFAULT_CFG,
    diffraction="delta_cascaded_isolated",
    diffraction_bound="itm_troposcatter_line",
    terminal_clutter="p2108_height_gain",
    terminal_clutter_base="clutter_height",
)

DELTA_METHODS = {"delta_cascaded_isolated": "p526_cascaded_isolated"}


def _check_cfg(cfg):
    for key in cfg:
        if key not in DEFAULT_CFG:
            raise KeyError(f"unknown cfg switch {key!r}")
    d = cfg["diffraction"]
    if d != "itm" and d not in DELTA_METHODS:
        raise NotImplementedError(f"cfg diffraction {d!r} isn't ported to Python yet")
    if cfg["diffraction_region"] != "transhorizon":
        raise NotImplementedError("only diffraction_region 'transhorizon' is ported")
    if cfg["diffraction_bound"] not in ("none", "itm_troposcatter_line"):
        raise NotImplementedError(f"cfg diffraction_bound {cfg['diffraction_bound']!r} isn't ported")
    if cfg["terminal_clutter"] not in ("none", "p2108_height_gain", "constant"):
        raise ValueError(f"unknown cfg terminal_clutter {cfg['terminal_clutter']!r}")
    if cfg["terminal_clutter_base"] not in ("actual", "clutter_height"):
        raise ValueError(f"unknown cfg terminal_clutter_base {cfg['terminal_clutter_base']!r}")
    if cfg["terminal_clutter_open"] != "none":
        raise NotImplementedError("terminal_clutter_open needs NLCD land cover; not ported")


def clutter_terminal(cfg, row, h_m):
    """Which end (0 or 1) is a Phase 2 mobile terminal in clutter, or None.
    The mobile terminal is the transmitter in sets R1, R2, R3 and the
    receiver in VA; only siting "C" (concealed) gets clutter."""
    if cfg["terminal_clutter"] == "none" or row.get("set", "") == "":
        return None, math.nan, ""
    orig_end = 1 if row["set"] == "VA" else 0
    if row.get("siting", "") != "C":
        return None, math.nan, ""
    end = 1 - orig_end if row.get("reversed", False) else orig_end
    return end, h_m[end], cfg["terminal_clutter_type"]


def delta_bullington_reference(h, xi, h_m, gamma_e, f_mhz, Z_g, N_s, cfg):
    """Reference attenuation by the delta-Bullington construction (batch B04):
    L_ba + max(A_s - L_bs, 0), P.452-18 eq. (38)-(40), with ITM on the
    smooth-earth equivalent path as A_s. Smooth surface: P.452-18
    Attachment 2 eq. (147)-(153d)."""
    np_pts = len(h) - 1
    x = np.arange(np_pts + 1) * xi
    g = np.asarray(h, dtype=float)
    d = x[-1]
    hts = g[0] + h_m[0]
    hrs = g[-1] + h_m[1]
    dd = x[1:] - x[:-1]
    v1 = np.sum(dd * (g[1:] + g[:-1]))                                                    # eq. (147)
    v2 = np.sum(dd * (g[1:] * (2 * x[1:] + x[:-1]) + g[:-1] * (x[1:] + 2 * x[:-1])))       # eq. (148)
    hst = (2 * v1 * d - v2) / d ** 2                                                      # eq. (149)
    hsr = (v2 - v1 * d) / d ** 2                                                          # eq. (150)
    if np_pts >= 2:
        ii = np.arange(1, np_pts)
        HH = g - (hts * (d - x) + hrs * x) / d                                            # eq. (151d)
        hobs = np.max(HH[ii])                                                             # eq. (151a)
        if hobs > 0:
            a_t = np.max(HH[ii] / x[ii])                                                  # eq. (151b)
            a_r = np.max(HH[ii] / (d - x[ii]))                                            # eq. (151c)
            hst = hst - hobs * a_t / (a_t + a_r)                                          # eq. (152c), (152e)
            hsr = hsr - hobs * a_r / (a_t + a_r)                                          # eq. (152d), (152f)
    hst = min(hst, g[0])                                                                  # eq. (153a)-(154a)
    hsr = min(hsr, g[-1])                                                                 # eq. (153c)-(154b)
    hp = [hts - hst, hrs - hsr]                                                           # eq. (156)
    if not (hp[0] > 0 and hp[1] > 0 and all(map(math.isfinite, hp))):
        raise ValueError(f"antenna height above the smooth surface must be positive ({hp[0]}, {hp[1]} m)")
    a_e = 1 / gamma_e
    method = DELTA_METHODS[cfg["diffraction"]]
    z = g.copy()
    z[0], z[-1] = hts, hrs
    L_ba = multi_edge_diffraction(method, x, z, f_mhz, a_e)
    z0 = np.zeros_like(g)
    z0[0], z0[-1] = hp
    L_bs = multi_edge_diffraction(method, x, z0, f_mhz, a_e)
    # Stock ITM on the smooth-earth equivalent path
    h_s = hst + (hsr - hst) * x / d
    th_s, dh_s, he_s, delta_h_s, d_s, _ = core.quick_pfl(h_s, np_pts, xi, gamma_e, hp)
    A_s = core.longley_rice(th_s, f_mhz, Z_g, dh_s, he_s, gamma_e, N_s, delta_h_s, hp, d_s)["A_ref"]
    A_ref = L_ba + max(A_s - L_bs, 0.0)
    if not math.isfinite(A_ref):
        raise ValueError("non-finite delta-Bullington reference attenuation")
    return A_ref


def run_row(h, spacing_m, htx, hrx, f_mhz, climate, N_0, pol, reliability, cfg=None, row=None,
            epsilon=25.0, sigma=0.02, confidence=50.0, mdvar=13):
    """One link. h: elevations (m, transmitter first). reliability: time
    percentages. row: dict with 'set' and 'siting' for Phase 2 rows ('' for
    long-term rows). Returns basic transmission loss (dB) per percentage."""
    cfg = copy.deepcopy(DEFAULT_CFG if cfg is None else cfg)
    _check_cfg(cfg)
    row = row or {"set": "", "siting": ""}
    np_pts = len(h) - 1
    xi = spacing_m
    p10 = core.fix(0.1 * np_pts)
    h_sys = np.cumsum(h[p10:np_pts - p10 + 1])[-1] / (np_pts - 2 * p10 + 1)
    gamma_a = 157e-9
    N_s = N_0 if h_sys == 0.0 else N_0 * math.exp(-h_sys / 9460.0)
    gamma_e = gamma_a * (1.0 - 0.04665 * math.exp(N_s / 179.3))
    ep_r = complex(epsilon, 18000 * sigma / f_mhz)
    Z_g = np.sqrt(ep_r - 1.0)
    if pol == 1:
        Z_g = Z_g / ep_r

    h_m = [float(htx), float(hrx)]
    # P.2108-2 section 3.1: the path is computed with the mobile antenna at
    # max(h, R) when terminal_clutter_base is "clutter_height"
    mobile_end, h_mobile, ctype = clutter_terminal(cfg, row, h_m)
    if mobile_end is not None and cfg["terminal_clutter_base"] == "clutter_height":
        _, R = p2108_height_gain(f_mhz, h_mobile, ctype, cfg["terminal_clutter_frange"])
        h_m[mobile_end] = max(h_mobile, R)

    theta_hzn, d_hzn, h_e, delta_h, d_m, _ = core.quick_pfl(h, np_pts, xi, gamma_e, h_m)
    L = core.longley_rice(theta_hzn, f_mhz, Z_g, d_hzn, h_e, gamma_e, N_s, delta_h, h_m, d_m)
    A_ref = L["A_ref"]
    if cfg["diffraction"] in DELTA_METHODS:
        A_ref = delta_bullington_reference(h, xi, h_m, gamma_e, f_mhz, Z_g, N_s, cfg)
        if cfg["diffraction_bound"] == "itm_troposcatter_line":
            # Batch B06: beyond the horizon, the loss can't exceed ITM's
            # troposcatter line through (d_5, A_5) and (d_6, A_6) at d
            if L["propmode"] != 1 and L["A_5"] < 1000.0:
                A_ref = min(A_ref, max(L["A_5"] + L["M_s"] * (d_m - L["d_5"]), 0.0))

    if mobile_end is not None:
        if cfg["terminal_clutter"] == "p2108_height_gain":
            A_ref += p2108_height_gain(f_mhz, h_mobile, ctype, cfg["terminal_clutter_frange"])[0]
        elif cfg["terminal_clutter"] == "constant":
            A_ref += cfg["terminal_clutter_db"]

    z_T = np.array([core.inverse_ccdf(r / 100.0) for r in np.atleast_1d(reliability)])
    z_S = core.inverse_ccdf(confidence / 100.0)
    V = core.variability(z_T, z_S, h_e, delta_h, f_mhz, d_m, A_ref, climate, mdvar)
    A_fs = 32.45 + 20.0 * math.log10(f_mhz) + 20.0 * math.log10(d_m / 1000.0)
    lb = np.asarray(V + A_fs, dtype=float)
    if not np.all(np.isfinite(lb)):
        raise ValueError("variant returned a non-finite loss")
    return lb
