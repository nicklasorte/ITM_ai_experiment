"""Score the Python variant on every row. Python counterpart of eval/run_eval_rev1.m.

Read-only for contributors. Usage, from the repository root:

    python3 py/itmexp/run_eval_rev1.py --tag 3001-short-name [--cfg 707] [--parity]

Writes experiments/<tag>/ with predictions_phase2.csv, predictions_longterm.csv,
metrics.json and summary.txt, in the same layout as the MATLAB evaluator, plus
"evaluator": "python" in metrics.json so the two can't be confused.

--cfg takes "default" (stock ITM), "707" (the kept model), or a path to a JSON
file of switches (keys from py/variant/variant_rev1.py DEFAULT_CFG).

Not ported yet (see py/README.md): the physics battery, the paired bootstrap
against the current best, the Pareto archive, and the P.452 and P.2001
comparison scores. Until they are, a Python run is a screen, not a keep.
"""
import argparse
import datetime as dt
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))

from itmexp import settings_rev1 as S  # noqa: E402
from itmexp.score_rev1 import score  # noqa: E402
from variant import variant_rev1 as V  # noqa: E402


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_splits():
    f = ROOT / "data/splits/folds_rev1.csv"
    want = (ROOT / "data/splits/folds_rev1.sha256").read_text().split()[0]
    if sha256(f) != want:
        raise RuntimeError("data/splits/folds_rev1.csv does not match its hash. The splits are frozen.")
    return want


class Profiles:
    """Terrain profiles from data/profiles, each checked against its index hash."""

    def __init__(self):
        self.index = pd.read_csv(ROOT / "data/profiles/profiles_index_rev1.csv").set_index("path_id")
        self.cache = {}

    def get(self, path_id):
        if path_id not in self.cache:
            if path_id not in self.index.index:
                raise KeyError(f"profile missing for {path_id}")
            r = self.index.loc[path_id]
            f = ROOT / "data/profiles" / r.dataset / f"{path_id}.csv"
            if sha256(f) != r.sha256:
                raise RuntimeError(f"profile {path_id} does not match its hash in the index")
            h = np.loadtxt(f, skiprows=1)
            if h.size != r.n_points:
                raise RuntimeError(f"profile {path_id} has {h.size} points; the index says {r.n_points}")
            self.cache[path_id] = (h.astype(float), float(r.spacing_m))
        return self.cache[path_id]


# 707's switches (experiments/2800-707-parity/metrics.json), fixed here in
# the harness so an edit to py/variant/ can't change what "707" means.
TRUSTED_707 = {
    "diffraction": "delta_cascaded_isolated",
    "diffraction_region": "transhorizon",
    "diffraction_bound": "itm_troposcatter_line",
    "terminal_clutter": "p2108_height_gain",
    "terminal_clutter_type": "trees_forest",
    "terminal_clutter_frange": "hold3",
    "terminal_clutter_db": 0.0,
    "terminal_clutter_base": "clutter_height",
    "terminal_clutter_open": "none",
}


def load_cfg(name):
    if name == "default":
        return dict(V.DEFAULT_CFG)
    if name == "707":
        return dict(V.DEFAULT_CFG, **TRUSTED_707)
    user = json.loads(Path(name).read_text())
    return dict(V.DEFAULT_CFG, **user)


def run_rows(T, profiles, percentages, cfg, phase2):
    out = np.full((len(T), len(percentages)), np.nan)
    for i, r in enumerate(T.itertuples(index=False)):
        h, sp = profiles.get(r.path_id)
        row = {"set": r.set, "siting": r.siting} if phase2 else {"set": "", "siting": ""}
        out[i] = V.run_row(h, sp, r.htx_m, r.hrx_m, r.f_mhz, int(r.climate), r.N_0, int(r.pol),
                           percentages, cfg, row, epsilon=S.EPSILON, sigma=S.SIGMA,
                           confidence=S.CONFIDENCE, mdvar=S.MDVAR)
    return out


def jsonable(x):
    if isinstance(x, dict):
        return {k: jsonable(v) for k, v in x.items() if not isinstance(v, pd.DataFrame)}
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


def summary_lines(tag, A, B):
    L = [
        f"experiment {tag}   (python evaluator, {dt.datetime.now():%d-%b-%Y %H:%M:%S})",
        f"composite  {A['composite']:.1f} dB   (baseline {B['composite']:.1f})",
        f"  phase2 cell-balanced RMS @50%   {A['p2']['cell']:.1f}   (baseline {B['p2']['cell']:.1f})",
        f"  long-term level RMS             {A['lt']['level']:.1f}   (baseline {B['lt']['level']:.1f})",
        f"  long-term shape RMS             {A['lt']['shape']:.1f}   (baseline {B['lt']['shape']:.1f})",
        f"composite, screened set  {A['screened']['composite']:.1f} dB   "
        f"(baseline {B['screened']['composite']:.1f}; {A['screened']['n_dropped']} rows left out)",
    ]
    for s in ["R1", "R2", "R3", "VA"]:
        a, b = A["p2"]["site"][s], B["p2"]["site"][s]
        L.append(f"  site {s} RMS {a['rms']:.1f}  mean {a['mean']:+.1f}   (baseline {b['rms']:.1f})")
    L.append(f"  worst cell {A['p2']['worst_cell']:.1f}   censored violations "
             f"{A['p2']['censored_violation_pct']:.1f}% (baseline {B['p2']['censored_violation_pct']:.1f}%)")
    L.append("physics battery: not run (not ported to Python yet); this run is a screen, not a keep")
    return L


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tag", required=True, help="experiment folder name, for example 3001-short-name")
    ap.add_argument("--cfg", default="default", help='"default", "707", or a JSON file of switches')
    ap.add_argument("--parity", action="store_true", help="require stock parity (max diff <= 1e-9 dB)")
    a = ap.parse_args(argv)

    out = ROOT / "experiments" / a.tag
    if out.exists():
        raise SystemExit(f"experiments/{a.tag} already exists. Stored runs are never overwritten; "
                         "use a new ID from your block.")
    t0 = time.time()
    split = check_splits()
    cfg = load_cfg(a.cfg)
    prof = Profiles()
    P2 = pd.read_csv(ROOT / "data/links/phase2_links_rev1.csv", dtype={"set": str, "siting": str})
    P2 = P2[P2["itm_error"].isna() | (P2["itm_error"].astype(str) == "")].reset_index(drop=True)
    P2["var_lb_50"] = run_rows(P2, prof, [50], cfg, True)[:, 0]
    LT = pd.read_csv(ROOT / "data/links/longterm_links_rev1.csv")
    LT = LT[LT["itm_error"].isna()].reset_index(drop=True) if "itm_error" in LT else LT
    Vlt = run_rows(LT, prof, S.P_ALL, cfg, False)
    for j, t in enumerate(S.P_TAGS):
        LT[f"var_lb_{t}"] = Vlt[:, j]

    dmax = float(np.nanmax(np.abs(P2["var_lb_50"] - P2["itm_lb_50"])))
    for t in S.P_TAGS:
        dmax = max(dmax, float(np.nanmax(np.abs(LT[f"var_lb_{t}"] - LT[f"itm_lb_{t}"]))))
    if a.parity and dmax > 1e-9:
        raise SystemExit(f"variant differs from the stored baseline by {dmax:.3g} dB; parity required")

    M = {"tag": a.tag, "evaluator": "python", "cfg": cfg, "python": sys.version.split()[0],
         "data_version": {"split_sha": split, "datasets": ["phase2", "longterm"]},
         "max_abs_diff_from_baseline_db": dmax, "physics": {"pass": None, "note": "not ported"},
         "variant": score(P2, LT, "var"), "baseline": score(P2, LT, "itm")}
    M["runtime_s"] = time.time() - t0
    A = score(P2, LT, "var", round_step=0.1)
    B = score(P2, LT, "itm", round_step=0.1)

    out.mkdir(parents=True)
    P2[["link_id", "path_id", "set", "f_mhz", "censored", "meas_lb_db", "itm_lb_50", "var_lb_50"]].to_csv(
        out / "predictions_phase2.csv", index=False, float_format="%.15g")
    keep = ["link_id", "path_id", "fold", "f_mhz", "d_km"] + [f"{p}_lb_{t}" for p in ("meas", "itm", "var") for t in S.P_TAGS]
    LT[keep].to_csv(out / "predictions_longterm.csv", index=False, float_format="%.15g")
    M["variant"]["p2"]["cells"].to_csv(out / "cells_phase2.csv", index=False, float_format="%.15g")
    (out / "metrics.json").write_text(json.dumps(jsonable(M), indent=2))
    lines = summary_lines(a.tag, A, B) + [f"max |variant - baseline| = {dmax:.3g} dB; runtime {M['runtime_s']:.0f} s"]
    (out / "summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
