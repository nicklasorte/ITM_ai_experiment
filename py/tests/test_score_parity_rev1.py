"""Parity: the Python scorer must reproduce every number the MATLAB scorer
stored in metrics.json, from the same stored predictions.

Runs scored with the current screen list (36 rows) are compared in full:
707r-rescore-screen36 and 2800-707-parity (707 under the newest scorer, with
the E2 and E3 fields). 000-baseline and 707 were scored before the screen
list grew from 14 to 36 rows, so their `screened` fields are skipped.
"""
import json
import math
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp.score_rev1 import score  # noqa: E402

RUNS = ["000-baseline", "707-cascaded-isolated-clutter-at-r", "707r-rescore-screen36", "2800-707-parity"]
OLD_SCREEN = {"000-baseline", "707-cascaded-isolated-clutter-at-r"}
TOL_DB = 1e-9


def leaves(d, prefix=""):
    for k, v in d.items():
        key = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict):
            yield from leaves(v, key)
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            yield key, float(v)


def get(d, key):
    for part in key.split("."):
        d = d[part]
    return d


@pytest.mark.parametrize("run", RUNS)
@pytest.mark.parametrize("block,predcol", [("variant", "var"), ("baseline", "itm")])
def test_metrics_match(run, block, predcol):
    exp = ROOT / "experiments" / run
    stored = json.loads((exp / "metrics.json").read_text())[block]
    p2 = pd.read_csv(exp / "predictions_phase2.csv")
    lt = pd.read_csv(exp / "predictions_longterm.csv")
    got = score(p2, lt, predcol)
    worst, n = 0.0, 0
    for key, want in leaves(stored):
        if run in OLD_SCREEN and key.startswith("screened."):
            continue
        have = get(got, key)
        if math.isnan(want):
            assert math.isnan(have), key
            continue
        diff = abs(have - want)
        assert diff <= TOL_DB * max(1.0, abs(want)), f"{run} {block} {key}: {have} vs {want}"
        worst, n = max(worst, diff), n + 1
    assert n > 40, f"only {n} numbers compared"
    print(f"{run} {block}: {n} numbers, max diff {worst:.2e}")


@pytest.mark.parametrize("run", RUNS)
def test_cells_match(run):
    exp = ROOT / "experiments" / run
    stored = pd.read_csv(exp / "cells_phase2.csv")
    got = score(pd.read_csv(exp / "predictions_phase2.csv"), pd.read_csv(exp / "predictions_longterm.csv"), "var")
    cells = got["p2"]["cells"]
    m = stored.merge(cells, on="cell", suffixes=("_m", "_py"), validate="one_to_one")
    assert len(m) == len(stored) == len(cells)
    assert (m["n_m"] == m["n_py"]).all()
    assert (m["rms_db_m"] - m["rms_db_py"]).abs().max() <= TOL_DB
