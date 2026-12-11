"""Parity: the Python paired bootstrap against stored MATLAB results.

Point gains are exact and always checked. The full check (2000 draws, about
7 minutes) reproduces every number the MATLAB file prints (2 decimals);
run it with ITMEXP_SLOW=1. A 20-draw result is pinned to 1e-12 in CI.
"""
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp import paired_gain_rev1 as PG  # noqa: E402

NEW, BEST = "2903-cal707-time", "707r-rescore-screen36"


def stored():
    text = (ROOT / "experiments" / NEW / f"paired_vs_{BEST}.txt").read_text()
    rows = []
    for line in text.splitlines()[1:4]:
        line = line.split("):", 1)[-1] if "Bonferroni" in line else line.split("gain", 1)[1]
        rows.append([float(x) for x in re.findall(r"[+-]?\d+\.\d+", line)])
    return rows


def test_point_gain_exact():
    A2, AL = PG.load_run(NEW, "a")
    B2, BL = PG.load_run(BEST, "b")
    P2 = A2.merge(B2[["link_id", "b_lb_50"]], on="link_id")
    LT = AL.merge(BL[["link_id"] + [c for c in BL.columns if c.startswith("b_lb_")]], on="link_id")
    full, scr = PG.gains(P2, LT)
    want = stored()
    assert round(full, 2) == want[0][0] and round(scr, 2) == want[1][0]


@pytest.mark.skipif(os.environ.get("ITMEXP_SLOW") != "1", reason="slow; set ITMEXP_SLOW=1")
def test_draws_match_matlab():
    G = PG.paired_gain(NEW, BEST, n=2000, write=False)
    want = stored()
    f, s = G["full"], G["screened"]
    got = [[f["gain"], f["sd"], f["lo"], f["hi"]], [s["gain"], s["sd"], s["lo"], s["hi"]],
           [f["lo99"], f["lo995"], s["lo99"], s["lo995"]]]
    for g_row, w_row in zip(got, want):
        assert [round(x, 2) + 0.0 for x in g_row] == [x + 0.0 for x in w_row]


def test_twenty_draws_pinned():
    """Pins a 20-draw result to 1e-12, recorded when the 2000-draw run matched
    MATLAB. Catches changes to the resampler, the draws, or the percentiles."""
    import json
    ref = json.loads((ROOT / "py/tests/paired_reference_rev1.json").read_text())
    G = PG.paired_gain(ref["new"], ref["best"], n=ref["n"], seed=ref["seed"], write=False)
    for part in ("full", "screened"):
        for k, v in ref[part].items():
            if isinstance(v, bool):
                assert G[part][k] == v, (part, k)
            else:
                assert abs(G[part][k] - v) <= 1e-12, (part, k, G[part][k], v)


def test_percentiles_match_matlab():
    """The interval percentiles must be the ones eval/paired_gain_rev1.m uses,
    and prctile must follow MATLAB's definition: sorted value i sits at
    percentile 100 (i - 0.5) / n, linear in between, clamped at the ends."""
    import numpy as np
    m = (ROOT / "eval/paired_gain_rev1.m").read_text()
    calls = re.findall(r"prctile\(gb\(:, k\), \[([0-9.\s]+)\]\)", m)
    assert [list(map(float, c.split())) for c in calls] == [PG.KEEP_PCT, PG.BONFERRONI_PCT]
    x = np.arange(1, 2001, dtype=float)[::-1]  # unsorted on purpose
    # n p / 100 + 0.5 for n = 2000: p = 0.25 -> 5.5, 0.5 -> 10.5, 2.5 -> 50.5, 97.5 -> 1950.5
    assert list(PG.prctile(x, [0.25, 0.5, 2.5, 97.5])) == [5.5, 10.5, 50.5, 1950.5]
    assert list(PG.prctile(np.array([3.0, 1.0, 2.0]), [0.0, 50.0, 100.0])) == [1.0, 2.0, 3.0]
