"""The merge workflow's two-step parity check: predict_rev1.py writes the
variant's predictions; verify_predictions_rev1.py, which imports no model
code, accepts them only if they match the stored MATLAB results."""
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
PY = [sys.executable, "-I"]


@pytest.fixture(scope="module")
def pred(tmp_path_factory):
    out = tmp_path_factory.mktemp("pred")
    subprocess.run(PY + [str(ROOT / "py/itmexp/predict_rev1.py"), "--out", str(out)], check=True, cwd=ROOT)
    return out


def verify(folder):
    return subprocess.run(PY + [str(ROOT / "py/itmexp/verify_predictions_rev1.py"), "--pred", str(folder)],
                          cwd=ROOT, capture_output=True, text=True)


def test_current_model_passes(pred):
    r = verify(pred)
    assert r.returncode == 0, r.stdout + r.stderr


def test_verify_imports_no_model_code():
    src = (ROOT / "py/itmexp/verify_predictions_rev1.py").read_text()
    assert "variant" not in src.replace("variant's", "").split('"""', 2)[2]


@pytest.mark.parametrize("change", ["shift", "shift_longterm_tail", "drop_row", "nan"])
def test_bad_predictions_fail(pred, tmp_path, change):
    P = pd.read_csv(pred / "pred_phase2.csv")
    L = pd.read_csv(pred / "pred_longterm.csv")
    if change == "shift":
        P["v707_lb_50"] += 0.001
    elif change == "shift_longterm_tail":
        L["v707_lb_99_99"] += 0.001  # a tail the composite doesn't use
    elif change == "drop_row":
        P = P.iloc[1:]
    else:
        L.loc[0, "stock_lb_50"] = float("nan")
    P.to_csv(tmp_path / "pred_phase2.csv", index=False)
    L.to_csv(tmp_path / "pred_longterm.csv", index=False)
    assert verify(tmp_path).returncode == 1
