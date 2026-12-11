# Python evaluator

A Python copy of the MATLAB evaluator and model, so contributors can work
without MATLAB. It runs anywhere Python 3.12 or later runs, including
Claude's cloud sessions. Install with `pip install -r py/requirements.txt`.

## Layout

| Folder | What it holds | Who edits it |
| --- | --- | --- |
| `py/itmexp/` | The harness: settings, scorer, evaluator driver, paired bootstrap (ports of `eval/`), and the merge workflow's `predict_rev1.py` and `verify_predictions_rev1.py`. | Add-only: new files are fine; existing files change only with Nick's approval. |
| `py/variant/` | The model: stock ITM core, multi-edge diffraction, P.2108 clutter, and the switches that assemble them. Port of `itm_variant/`. | Contributors. |
| `py/tests/` | Parity tests against the stored MATLAB results, and `reference_runs_rev1.sha256`, which freezes those results. | Add-only. |

## Commands

From the repository root:

```sh
# Score a model on every row; writes experiments/<tag>/
python3 py/itmexp/run_eval_rev1.py --tag 3001-short-name --cfg 707
python3 py/itmexp/run_eval_rev1.py --tag 3002-my-idea --cfg my_switches.json
# Check stock ITM is unchanged (max difference 1e-9 dB)
python3 py/itmexp/run_eval_rev1.py --tag 3000-parity --parity
# The evaluator never overwrites a folder: each run needs a new ID from your block.
# Paired bootstrap of one run against another (about 1 minute)
python3 py/itmexp/paired_gain_rev1.py 3002-my-idea 707r-rescore-screen36
# All parity tests (about 30 seconds)
python -m pytest -q -c /dev/null --noconftest py/tests
```

A full evaluation takes about 12 seconds for 707 and 4 seconds for stock
ITM.

## Parity with MATLAB

Checked on 2026-12-10 against stored MATLAB results (R2025b, matlab_itm
`9bd6a4e`):

| Part | Reference | Largest difference |
| --- | --- | --- |
| Scorer, every number in `metrics.json` | `000-baseline`, `707`, `707r-rescore-screen36`, `2800-707-parity` | 1.3e-13 dB |
| Stock ITM, every row | `000-baseline` (16,805 Phase 2 rows, 548 long-term rows at 9 time percentages) | 6.8e-13 dB |
| 707, every row | `2800-707-parity` | 2.0e-5 dB |
| 707 composite | `2800-707-parity` | 1.3e-7 dB |
| Paired bootstrap, 2000 draws | `2903-cal707-time` vs `707r-rescore-screen36` | Every number MATLAB prints (2 decimals) identical |

Why 707 differs at 1e-5 dB: its delta-Bullington term runs stock ITM on a
straight smooth-earth profile, where the terrain irregularity `delta_h`
should be zero but comes out as rounding noise (about 1e-11 m). ITM raises
`delta_h` to the 1/4 power, so a 1e-13 relative change in that profile
moves the loss by about 1.6e-5 dB. MATLAB's last digits there are as
arbitrary as Python's. Setting `delta_h` to exactly zero on the smooth path
would remove the sensitivity; that's a model change for Nick to decide.

## Not ported yet

These are the open steps in `experiments/NEXT_STEPS.md`:

- The physics battery (`eval/physics_battery_rev1.m`). Until it's ported,
  a Python run is a **screen**, not a keep.
- Delta forms other than 707's (`p526_cascaded_isolated`), and switches
  other than 707's. Unported values raise an error; they never fall back
  silently.
- The constrained recalibration (`eval/cv_calibrate_rev1.m`) and the Pareto
  archive (`eval/pareto_rev1.m`).
- The P.452 and P.2001 comparison scores. Their stored columns are in the
  links tables, so they can be scored without porting those models.
