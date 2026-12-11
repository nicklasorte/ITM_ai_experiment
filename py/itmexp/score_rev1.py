"""Score predictions against the measurements. Python port of eval/score_rev1.m.

Read-only for contributors. A parity test (py/tests/test_score_parity_rev1.py)
checks every number this module returns against metrics.json files that the
MATLAB scorer wrote, so the two scorers can't drift apart.

Error is predicted minus measured basic transmission loss (dB). Each path gets
a total weight of 1, split evenly over its rows. Rows are grouped into cells;
each cell's weighted RMS counts equally.

  Phase 2 cells:   site (R1, R2, R3, VA) x frequency band.
  Long-term cells: frequency band x distance class.

Scores (dB, lower is better), keys as in the MATLAB struct:
  p2.cell      Phase 2 cell-balanced RMS at 50 % time
  lt.level     long-term level error, mean over settings P_SCORED
  lt.shape     long-term shape error (L_p - L_50), mean over p != 50
  composite    mean of the three; the number the agent climbs
  screened     the same long-term scores and composite with the rows in
               data/links/longterm_screen_rev1.csv left out
"""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from . import settings_rev1 as S

ROOT = Path(__file__).resolve().parents[2]


def matlab_round(x, step):
    """step * round(x / step) with MATLAB's round(): halves go away from zero.
    Python's round() sends halves to the even neighbor instead."""
    return step * float(np.sign(x) * np.floor(abs(x) / step + 0.5))


def discretize(x, edges):
    """MATLAB discretize: bin i holds edges[i] <= x < edges[i+1]; the last bin
    also holds its right edge. Values outside the edges are an error here,
    because MATLAB would return NaN and the cell name would fail."""
    x = np.asarray(x, dtype=float)
    edges = np.asarray(edges, dtype=float)
    idx = np.searchsorted(edges, x, side="right") - 1
    idx[x == edges[-1]] = len(edges) - 2
    if np.any((idx < 0) | (idx > len(edges) - 2)):
        raise ValueError("discretize: value outside the bin edges")
    return idx


def path_weights(ids):
    ids = np.asarray(ids)
    _, inv, counts = np.unique(ids, return_inverse=True, return_counts=True)
    return 1.0 / counts[inv]


def cell_scores(e, w, cellname):
    names, g = np.unique(np.asarray(cellname), return_inverse=True)
    num = np.bincount(g, weights=w * e ** 2)
    den = np.bincount(g, weights=w)
    n = np.bincount(g)
    return names, np.sqrt(num / den), n


def wrms(e, w):
    return float(np.sqrt(np.sum(w * e ** 2) / np.sum(w)))


def wmean(e, w):
    return float(np.sum(w * e) / np.sum(w))


def screen_list():
    """Link IDs left out of the screened scores, hash-checked (D01)."""
    f = ROOT / "data/links/longterm_screen_rev1.csv"
    want = (ROOT / "data/links/longterm_screen_rev1.sha256").read_text().split()[0]
    if hashlib.sha256(f.read_bytes()).hexdigest() != want:
        raise RuntimeError("data/links/longterm_screen_rev1.csv does not match its hash")
    t = pd.read_csv(f, dtype=str)
    if "link_id" not in t.columns or len(t) == 0:
        raise RuntimeError("the screen list has no link_id column or no rows")
    return set(t["link_id"])


def score(p2, lt, predcol, round_step=0.0, screen=True):
    """Score one model. p2 and lt are DataFrames shaped like the stored
    predictions_phase2.csv and predictions_longterm.csv; predcol is the
    column prefix, for example 'itm' or 'var'."""
    R = {"model": predcol}

    # ---------------- Phase 2 ----------------
    pred_all = p2[f"{predcol}_lb_50"].to_numpy(float)
    meas_all = p2["meas_lb_db"].to_numpy(float)
    cens_all = p2["censored"].to_numpy() != 0
    site_all = p2["set"].astype(str).to_numpy()
    pid_all = p2["path_id"].astype(str).to_numpy()
    f_all = p2["f_mhz"].to_numpy(float)
    fin = np.isfinite(pred_all)

    use = ~cens_all & fin
    e = pred_all[use] - meas_all[use]
    w = path_weights(pid_all[use])
    band = discretize(f_all[use], S.BAND_EDGES_MHZ)
    site = site_all[use]
    cname = np.char.add(np.char.add(site, "|"), np.array(S.BAND_NAMES)[band])
    cells, cell_rms, cell_n = cell_scores(e, w, cname)
    R["p2"] = {
        "cell": float(np.mean(cell_rms)),
        "worst_cell": float(np.max(cell_rms)),
        "row_rms": float(np.sqrt(np.mean(e ** 2))),
        "row_mean": float(np.mean(e)),
        "path_rms": wrms(e, w),
        "n_rows": int(e.size),
        "n_paths": int(np.unique(pid_all[use]).size),
        "coverage": float(np.mean(fin[~cens_all])),
        "cells": pd.DataFrame({"cell": cells, "rms_db": cell_rms, "n": cell_n}),
        "site": {},
    }
    for s in np.unique(site):
        k = site == s
        R["p2"]["site"][s] = {"rms": wrms(e[k], w[k]), "mean": wmean(e[k], w[k]), "n": int(k.sum())}

    c = cens_all & fin
    R["p2"]["censored_violation_pct"] = 100.0 * float(np.mean(pred_all[c] < meas_all[c]))

    # Report only (E2): censored rows scored as lower bounds.
    ub = fin & (use | c)
    eb = pred_all[ub] - meas_all[ub]
    cb = cens_all[ub]
    eb[cb] = np.minimum(eb[cb], 0.0)
    wb = path_weights(pid_all[ub])
    bb = discretize(f_all[ub], S.BAND_EDGES_MHZ)
    sb = site_all[ub]
    _, cell_rms_b, _ = cell_scores(eb, wb, np.char.add(np.char.add(sb, "|"), np.array(S.BAND_NAMES)[bb]))
    R["p2"]["cell_with_bounds"] = float(np.mean(cell_rms_b))
    R["p2"]["site_with_bounds"] = {s: wrms(eb[sb == s], wb[sb == s]) for s in np.unique(sb)}

    # Report only (E3): censored share by site.
    R["p2"]["censored_by_site"] = {}
    for s in np.unique(site_all[c]):
        ks = c & (site_all == s)
        viol = pred_all[ks] < meas_all[ks]
        R["p2"]["censored_by_site"][s] = {
            "violation_pct": 100.0 * float(np.mean(viol)),
            "n_violated": int(viol.sum()),
            "n_censored": int(ks.sum()),
        }
    short = meas_all[c] - pred_all[c]
    R["p2"]["censored_violation_depth_db"] = float(np.mean(short[short > 0])) if np.any(short > 0) else 0.0

    # ---------------- Long-term ----------------
    if lt is None or len(lt) == 0:
        R["lt"] = {"level": float("nan"), "shape": float("nan")}
        R["composite"] = R["p2"]["cell"]
    else:
        lband = discretize(lt["f_mhz"].to_numpy(float), S.LT_BAND_EDGES_MHZ)
        ldist = discretize(lt["d_km"].to_numpy(float), S.LT_DIST_EDGES_KM)
        lcell = np.char.add(np.char.add(np.array(S.LT_BAND_NAMES)[lband], "|"), np.array(S.LT_DIST_NAMES)[ldist])
        lpid = lt["path_id"].astype(str).to_numpy()
        t50 = S.p_tag(50)
        R["lt"] = {"level_by_p": {}, "shape_by_p": {}}
        lvl = np.full(len(S.P_SCORED), np.nan)
        shp = np.full(len(S.P_SCORED), np.nan)
        for j, p in enumerate(S.P_SCORED):
            tag = S.p_tag(p)
            pr = lt[f"{predcol}_lb_{tag}"].to_numpy(float)
            me = lt[f"meas_lb_{tag}"].to_numpy(float)
            k = np.isfinite(pr) & np.isfinite(me)
            if not k.any():
                continue
            _, cr, _ = cell_scores(pr[k] - me[k], path_weights(lpid[k]), lcell[k])
            lvl[j] = np.mean(cr)
            R["lt"]["level_by_p"]["p" + tag] = float(lvl[j])
            if p != 50:
                pr0 = lt[f"{predcol}_lb_{t50}"].to_numpy(float)
                me0 = lt[f"meas_lb_{t50}"].to_numpy(float)
                k2 = k & np.isfinite(pr0) & np.isfinite(me0)
                if not k2.any():
                    continue
                es = (pr[k2] - pr0[k2]) - (me[k2] - me0[k2])
                _, cr2, _ = cell_scores(es, path_weights(lpid[k2]), lcell[k2])
                shp[j] = np.mean(cr2)
                R["lt"]["shape_by_p"]["p" + tag] = float(shp[j])
        R["lt"]["level"] = float(np.nanmean(lvl))
        not50 = np.array(S.P_SCORED) != 50
        R["lt"]["shape"] = float(np.nanmean(shp[not50]))
        R["lt"]["n_rows"] = int(len(lt))
        R["lt"]["n_paths"] = int(np.unique(lpid).size)
        pr = lt[f"{predcol}_lb_{t50}"].to_numpy(float)
        me = lt[f"meas_lb_{t50}"].to_numpy(float)
        k = np.isfinite(pr) & np.isfinite(me)
        fold = lt["fold"].to_numpy()
        R["lt"]["fold"] = {}
        for f in np.unique(fold[k]):
            kk = k & (fold == f)
            ww = path_weights(lpid[kk])
            ee = pr[kk] - me[kk]
            R["lt"]["fold"][f"f{int(f)}"] = {"rms50": wrms(ee, ww), "mean50": wmean(ee, ww), "n": int(kk.sum())}
        R["composite"] = float(np.nanmean([R["p2"]["cell"], R["lt"]["level"], R["lt"]["shape"]]))

    if screen and lt is not None and len(lt) > 0:
        drop = lt["link_id"].astype(str).isin(screen_list()).to_numpy()
        Q = score(p2, lt[~drop], predcol, screen=False)
        R["screened"] = {
            "n_dropped": int(drop.sum()),
            "lt_level": Q["lt"]["level"],
            "lt_shape": Q["lt"]["shape"],
            "composite": Q["composite"],
        }

    if round_step > 0:
        rnd = lambda x: matlab_round(x, round_step)
        R["composite"] = rnd(R["composite"])
        R["p2"]["cell"] = rnd(R["p2"]["cell"])
        R["lt"]["level"] = rnd(R["lt"]["level"])
        R["lt"]["shape"] = rnd(R["lt"]["shape"])
        if "screened" in R:
            for key in ("composite", "lt_level", "lt_shape"):
                R["screened"][key] = rnd(R["screened"][key])
    return R
