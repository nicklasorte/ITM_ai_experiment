"""Paired bootstrap of the score gain of one run over another. Python port of
eval/paired_gain_rev1.m. Read-only for contributors.

Resamples paths with replacement within each Phase 2 site and each long-term
fold, scores both runs on every resample, and reports the gain (best minus
new; positive means the new run is better), its SD and 95 % interval, for the
full and the screened composite. pass = the interval's lower end is above 0.

Random draws: numpy's legacy Mersenne Twister seeded like MATLAB's
rng(seed, 'twister'), with randi(n) taken as ceil(rand * n). The point gain
is exact. With 2000 draws, every number MATLAB printed (2 decimals) is
reproduced (py/tests/test_paired_parity_rev1.py, slow test), which indicates
the same draws but doesn't prove it beyond 2 decimals. A fast test pins a
20-draw result to 1e-12 so that changes to the resampler are caught; a
second test checks the percentiles against eval/paired_gain_rev1.m and
MATLAB's prctile definition.

Usage, from the repository root:
    python3 py/itmexp/paired_gain_rev1.py <new tag> <best tag> [--n 500] [--seed 1]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp import settings_rev1 as S  # noqa: E402
from itmexp.score_rev1 import score  # noqa: E402


# Percentiles, as in eval/paired_gain_rev1.m (a test checks they match)
KEEP_PCT = [2.5, 97.5]       # 95 % interval; pass = lower end above 0
BONFERRONI_PCT = [0.5, 0.25]  # report-only lower bounds at 99 % and 99.5 %


def load_run(tag, as_):
    d = ROOT / "experiments" / tag
    f2, fl = d / "predictions_phase2.csv", d / "predictions_longterm.csv"
    if not (f2.exists() and fl.exists()):
        raise FileNotFoundError(f"{tag} has no stored predictions")
    P2, LT = pd.read_csv(f2), pd.read_csv(fl)
    src = "cal" if "cal_lb_50" in P2.columns else "var"
    P2 = P2.rename(columns={f"{src}_lb_50": f"{as_}_lb_50"})
    LT = LT.rename(columns={f"{src}_lb_{t}": f"{as_}_lb_{t}" for t in S.P_TAGS})
    if "fold" not in LT.columns and "cvfold" in LT.columns:
        LT = LT.rename(columns={"cvfold": "fold"})
    P2["path_id"] = P2["path_id"].astype(str)
    LT["path_id"] = LT["path_id"].astype(str)
    return P2, LT


def gains(P2, LT):
    a, b = score(P2, LT, "a"), score(P2, LT, "b")
    return b["composite"] - a["composite"], b["screened"]["composite"] - a["screened"]["composite"]


class Resampler:
    """Draw paths with replacement within each group; a path drawn twice gets
    two distinct IDs so each copy is weighted as a separate path. Row lists
    are built once; each draw only concatenates indices (same draws, in the
    same order, as eval/paired_gain_rev1.m)."""

    def __init__(self, T, group):
        self.T = T.reset_index(drop=True)
        self.groups = []
        gcol = self.T[group].to_numpy()
        pcol = self.T["path_id"].to_numpy()
        for gv in np.unique(gcol):
            in_g = np.flatnonzero(gcol == gv)
            ids = np.unique(pcol[in_g])
            rows = {pid: in_g[pcol[in_g] == pid] for pid in ids}
            self.groups.append((ids, rows))

    def draw(self, rng):
        idx, new_ids = [], []
        for ids, rows in self.groups:
            pick = ids[np.ceil(rng.random_sample(len(ids)) * len(ids)).astype(int) - 1]
            for j, pid in enumerate(pick, start=1):
                r = rows[pid]
                idx.append(r)
                new_ids.append(np.full(len(r), f"{pid}#{j}", dtype=object))
        out = self.T.iloc[np.concatenate(idx)].copy()
        out["path_id"] = np.concatenate(new_ids)
        return out


def prctile(v, p):
    """MATLAB prctile (midpoint interpolation on sorted data)."""
    v = np.sort(np.asarray(v, dtype=float))
    n = len(v)
    x = np.clip(n * np.asarray(p, dtype=float) / 100.0 + 0.5, 1, n)
    return np.interp(x, np.arange(1, n + 1), v)


def paired_gain(new_tag, best_tag, n=500, seed=1, write=True):
    A2, AL = load_run(new_tag, "a")
    B2, BL = load_run(best_tag, "b")
    P2 = A2.merge(B2[["link_id", "b_lb_50"]], on="link_id")
    LT = AL.merge(BL[["link_id"] + [f"b_lb_{t}" for t in S.P_TAGS]], on="link_id")
    if len(P2) != len(A2) or len(LT) != len(AL):
        raise ValueError(f"{new_tag} and {best_tag} were not scored on the same links")
    g0 = gains(P2, LT)
    rng = np.random.RandomState(seed)
    r2, rl = Resampler(P2, "set"), Resampler(LT, "fold")
    gb = np.array([gains(r2.draw(rng), rl.draw(rng)) for _ in range(n)])
    G = {"new": new_tag, "best": best_tag, "n": n}
    for k, name in enumerate(["full", "screened"]):
        lo, hi = prctile(gb[:, k], KEEP_PCT)
        lo99, lo995 = prctile(gb[:, k], BONFERRONI_PCT)
        G[name] = {"gain": float(g0[k]), "sd": float(np.std(gb[:, k], ddof=1)), "lo": float(lo),
                   "hi": float(hi), "pass": bool(lo > 0), "lo99": float(lo99), "lo995": float(lo995)}
    v = lambda ok: "PASS" if ok else "not distinguishable from zero"
    f, s = G["full"], G["screened"]
    lines = [
        f"paired bootstrap: {new_tag} vs {best_tag} ({n} draws, paths resampled within site and fold; python)",
        f"  composite gain   {f['gain']:+.2f} dB  (SD {f['sd']:.2f}; 95% interval {f['lo']:+.2f} to {f['hi']:+.2f})  {v(f['pass'])}",
        f"  screened gain    {s['gain']:+.2f} dB  (SD {s['sd']:.2f}; 95% interval {s['lo']:+.2f} to {s['hi']:+.2f})  {v(s['pass'])}",
        f"  lower bounds at 99% / 99.5% (report only, for a Bonferroni level): composite {f['lo99']:+.2f} / "
        f"{f['lo995']:+.2f}, screened {s['lo99']:+.2f} / {s['lo995']:+.2f}",
        "  gain = best minus new; positive means the new run is better",
    ]
    print("\n".join(lines))
    if write:
        (ROOT / "experiments" / new_tag / f"paired_vs_{best_tag}.txt").write_text("\n".join(lines) + "\n")
    return G


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Paired bootstrap of the gain of one run over another")
    ap.add_argument("new")
    ap.add_argument("best")
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    paired_gain(a.new, a.best, a.n, a.seed)
