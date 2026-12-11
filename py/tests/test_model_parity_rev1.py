"""Parity: the Python variant must reproduce the stored MATLAB predictions on
every row, from the raw links and terrain profiles.

  Stock ITM (DEFAULT_CFG) vs itm_lb_* in experiments/000-baseline: 1e-9 dB.
  707 (CFG_707) vs var_lb_* in experiments/2800-707-parity: 1e-4 dB per row,
  1e-6 dB on the composite.

Why 707's tolerance is looser: its delta-Bullington term runs stock ITM on a
straight smooth-earth profile, where the terrain irregularity delta_h should
be zero but comes out as rounding noise (about 1e-11 m). ITM raises delta_h to
the 1/4 power, so a 1e-13 relative change in that profile moves the loss by
about 1.6e-5 dB. MATLAB's last digits there are as arbitrary as Python's. The
largest difference over all rows is 2.0e-5 dB, far below the 0.3 dB keep rule.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp import settings_rev1 as S  # noqa: E402
from itmexp.run_eval_rev1 import Profiles, run_rows  # noqa: E402
from itmexp.score_rev1 import score  # noqa: E402
from variant import variant_rev1 as V  # noqa: E402

CASES = [
    ("stock", V.DEFAULT_CFG, "000-baseline", "itm", 1e-9, 1e-9),
    ("707", V.CFG_707, "2800-707-parity", "var", 1e-4, 1e-6),
]


@pytest.fixture(scope="module")
def data():
    p2 = pd.read_csv(ROOT / "data/links/phase2_links_rev1.csv", dtype={"set": str, "siting": str})
    lt = pd.read_csv(ROOT / "data/links/longterm_links_rev1.csv")
    return p2, lt, Profiles()


@pytest.mark.parametrize("name,cfg,run,col,row_tol,score_tol", CASES, ids=[c[0] for c in CASES])
def test_predictions_and_composite(data, name, cfg, run, col, row_tol, score_tol):
    p2, lt, prof = data
    exp = ROOT / "experiments" / run
    sp2 = pd.read_csv(exp / "predictions_phase2.csv").set_index("link_id")
    slt = pd.read_csv(exp / "predictions_longterm.csv").set_index("link_id")

    got2 = run_rows(p2, prof, [50], cfg, True)[:, 0]
    want2 = sp2.loc[p2["link_id"], f"{col}_lb_50"].to_numpy()
    d2 = np.max(np.abs(got2 - want2))
    gotl = run_rows(lt, prof, S.P_ALL, cfg, False)
    wantl = slt.loc[lt["link_id"], [f"{col}_lb_{t}" for t in S.P_TAGS]].to_numpy()
    dl = np.nanmax(np.abs(gotl - wantl))
    print(f"{name}: Phase 2 max diff {d2:.2e} dB, long-term max diff {dl:.2e} dB")
    assert d2 <= row_tol and dl <= row_tol

    # Composite from the Python predictions vs the MATLAB one
    P = sp2.loc[p2["link_id"]].reset_index()
    P["var_lb_50"] = got2
    L = slt.loc[lt["link_id"]].reset_index()
    for j, t in enumerate(S.P_TAGS):
        L[f"var_lb_{t}"] = gotl[:, j]
    ref = score(sp2.reset_index(), slt.reset_index(), col)
    mine = score(P, L, "var")
    assert abs(mine["composite"] - ref["composite"]) <= score_tol
    assert abs(mine["screened"]["composite"] - ref["screened"]["composite"]) <= score_tol


def test_trusted_707_matches_stored_cfg():
    """The harness's fixed 707 switches equal the cfg stored with the MATLAB run."""
    import json
    from itmexp.run_eval_rev1 import TRUSTED_707
    stored = json.loads((ROOT / "experiments/2800-707-parity/metrics.json").read_text())["cfg"]
    for k, v in TRUSTED_707.items():
        assert stored[k] == v, k
