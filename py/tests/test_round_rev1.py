"""The agent-facing rounding must follow MATLAB round(): halves away from zero."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp.score_rev1 import matlab_round, score  # noqa: E402


def test_halves_go_away_from_zero():
    # Binary-exact halves, where MATLAB and Python's round() disagree:
    assert matlab_round(1.25, 0.5) == 1.5    # MATLAB round(2.5) = 3; Python round(2.5) = 2
    assert matlab_round(-1.25, 0.5) == -1.5
    assert matlab_round(0.25, 0.5) == 0.5    # Python round(0.5) = 0
    assert matlab_round(0.2, 0.5) == 0.0


def test_score_uses_the_rule():
    exp = ROOT / "experiments/2800-707-parity"
    p2, lt = pd.read_csv(exp / "predictions_phase2.csv"), pd.read_csv(exp / "predictions_longterm.csv")
    raw = score(p2, lt, "var")
    rounded = score(p2, lt, "var", round_step=0.1)
    for key in ("composite",):
        assert rounded[key] == matlab_round(raw[key], 0.1)
    assert rounded["screened"]["composite"] == matlab_round(raw["screened"]["composite"], 0.1)
