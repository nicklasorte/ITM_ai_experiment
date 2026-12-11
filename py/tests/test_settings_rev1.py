"""py/itmexp/settings_rev1.py must match eval/settings_rev1.m, and the
evaluator must pass those settings to the model."""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp import settings_rev1 as S  # noqa: E402

M = (ROOT / "eval/settings_rev1.m").read_text()


def mval(name):
    m = re.search(rf"^S\.{name}\s*=\s*(.+?);", M, re.M)
    assert m, name
    v = m.group(1).strip()
    if v.startswith("["):
        items = v.strip("[]").split()
        if items[0].startswith('"'):
            return [x.strip('"') for x in items]
        return [math.inf if x == "Inf" else float(x) for x in items]
    return float(v)


def test_scalars():
    assert S.EPSILON == mval("epsilon")
    assert S.SIGMA == mval("sigma")
    assert S.MDVAR == mval("mdvar")
    assert S.CONFIDENCE == mval("confidence")
    assert S.LOCATION == mval("location")
    assert S.PROFILE_SPACING_M == mval("profile_spacing_m")


def test_lists():
    assert S.P_SCORED == mval("p_scored")
    assert S.P_ALL == mval("p_all")
    assert S.P_TAGS == mval("p_tags")
    assert S.BAND_EDGES_MHZ == mval("band_edges_mhz")
    assert S.BAND_NAMES == mval("band_names")
    assert S.LT_BAND_EDGES_MHZ == mval("lt_band_edges_mhz")
    assert S.LT_BAND_NAMES == mval("lt_band_names")
    assert S.LT_DIST_EDGES_KM == mval("lt_dist_edges_km")
    assert S.LT_DIST_NAMES == mval("lt_dist_names")


def test_evaluator_passes_settings(monkeypatch):
    import itmexp.run_eval_rev1 as R
    seen = {}

    def fake(*args, **kw):
        seen.update(kw)
        return [0.0]

    monkeypatch.setattr(R.V, "run_row", fake)
    import pandas as pd
    T = pd.DataFrame([{"path_id": "x", "set": "", "siting": "", "htx_m": 1, "hrx_m": 1, "f_mhz": 100,
                       "climate": 5, "N_0": 301, "pol": 1}])

    class P:
        def get(self, pid):
            return ([0.0, 0.0, 0.0], 30.0)

    R.run_rows(T, P(), [50], {}, False)
    assert seen == {"epsilon": S.EPSILON, "sigma": S.SIGMA, "confidence": S.CONFIDENCE, "mdvar": S.MDVAR}
