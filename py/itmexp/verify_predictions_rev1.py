"""Check predictions files against the stored MATLAB results. Read-only for contributors.

Imports no model code: it reads the files predict_rev1.py wrote and compares
them with the frozen reference runs, so code that produced the predictions
can't influence the verdict. The contrib-merge workflow runs it in a job
that never checks out the contributor's branch.

  stock vs experiments/000-baseline itm_lb_*     every row within 1e-9 dB
  v707  vs experiments/2800-707-parity var_lb_*  every row within 1e-4 dB,
                                                 composite within 1e-6 dB

Why 707's tolerance is looser: see py/tests/test_model_parity_rev1.py.

Usage, from the repository root:
    python3 py/itmexp/verify_predictions_rev1.py --pred <folder>
Exits 1 on any failure.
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

CHECKS = [  # name, reference run, reference column prefix, row tolerance, composite tolerance
    ("stock", "000-baseline", "itm", 1e-9, 1e-9),
    ("v707", "2800-707-parity", "var", 1e-4, 1e-6),
]


def verify(pred):
    pred = Path(pred)
    P = pd.read_csv(pred / "pred_phase2.csv")
    L = pd.read_csv(pred / "pred_longterm.csv")
    problems = []
    for name, run, col, row_tol, comp_tol in CHECKS:
        exp = ROOT / "experiments" / run
        r2 = pd.read_csv(exp / "predictions_phase2.csv")
        rl = pd.read_csv(exp / "predictions_longterm.csv")
        if sorted(P["link_id"]) != sorted(r2["link_id"]) or sorted(L["link_id"]) != sorted(rl["link_id"]):
            problems.append(f"{name}: predictions don't cover exactly the reference links")
            continue
        m2 = r2.merge(P[["link_id", f"{name}_lb_50"]], on="link_id", validate="one_to_one")
        ml = rl.merge(L[["link_id"] + [f"{name}_lb_{t}" for t in S.P_TAGS]], on="link_id", validate="one_to_one")
        got = np.concatenate([m2[f"{name}_lb_50"].to_numpy(float)] +
                             [ml[f"{name}_lb_{t}"].to_numpy(float) for t in S.P_TAGS])
        want = np.concatenate([m2[f"{col}_lb_50"].to_numpy(float)] +
                              [ml[f"{col}_lb_{t}"].to_numpy(float) for t in S.P_TAGS])
        if not np.all(np.isfinite(got)):
            problems.append(f"{name}: non-finite predictions")
            continue
        both = np.isfinite(want)
        d = float(np.max(np.abs(got[both] - want[both])))
        line = f"{name}: max row difference {d:.3g} dB (tolerance {row_tol:g})"
        if d > row_tol:
            problems.append(line)
        # Composite from the predictions, scored by main's scorer
        m2["var_lb_50"] = m2[f"{name}_lb_50"]
        for t in S.P_TAGS:
            ml[f"var_lb_{t}"] = ml[f"{name}_lb_{t}"]
        mine, ref = score(m2, ml, "var"), score(r2, rl, col)
        dc = abs(mine["composite"] - ref["composite"])
        line += f"; composite {mine['composite']:.6f} vs {ref['composite']:.6f}"
        if dc > comp_tol:
            problems.append(f"{name}: composite differs by {dc:.3g} dB (tolerance {comp_tol:g})")
        print(line)
    for p in problems:
        print(f"::error::{p}")
    return not problems


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Check predictions against the stored MATLAB results")
    ap.add_argument("--pred", required=True)
    sys.exit(0 if verify(ap.parse_args().pred) else 1)
