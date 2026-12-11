"""Write the variant's predictions for the parity check. Read-only for contributors.

The contrib-merge workflow runs this in a job that has the contributor's
model code and no write access, then hands the output files to a separate
job that never loads contributor code (verify_predictions_rev1.py).

The switch settings for the two reference models are fixed here, not taken
from py/variant/, so a change to the variant's DEFAULT_CFG or CFG_707 can't
change what is being checked:

  stock: the variant's own defaults, which must reproduce stock ITM.
  707:   707's switches, from experiments/2800-707-parity/metrics.json.

Usage, from the repository root:
    python3 py/itmexp/predict_rev1.py --out <folder>
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "py"))
from itmexp import settings_rev1 as S  # noqa: E402
from itmexp.run_eval_rev1 import TRUSTED_707, Profiles, run_rows  # noqa: E402
from variant import variant_rev1 as V  # noqa: E402



def models():
    """(name, cfg) pairs. Switches the variant adds later keep its defaults,
    which must leave both reference models unchanged."""
    return [("stock", dict(V.DEFAULT_CFG)), ("v707", dict(V.DEFAULT_CFG, **TRUSTED_707))]


def predict(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    prof = Profiles()
    p2 = pd.read_csv(ROOT / "data/links/phase2_links_rev1.csv", dtype={"set": str, "siting": str})
    lt = pd.read_csv(ROOT / "data/links/longterm_links_rev1.csv")
    P = pd.DataFrame({"link_id": p2["link_id"]})
    L = pd.DataFrame({"link_id": lt["link_id"]})
    for name, cfg in models():
        P[f"{name}_lb_50"] = run_rows(p2, prof, [50], cfg, True)[:, 0]
        v = run_rows(lt, prof, S.P_ALL, cfg, False)
        for j, t in enumerate(S.P_TAGS):
            L[f"{name}_lb_{t}"] = v[:, j]
    P.to_csv(out / "pred_phase2.csv", index=False, float_format="%.17g")
    L.to_csv(out / "pred_longterm.csv", index=False, float_format="%.17g")
    print(f"wrote {len(P)} Phase 2 and {len(L)} long-term rows to {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Write the variant's predictions for the parity check")
    ap.add_argument("--out", required=True)
    predict(ap.parse_args().out)
