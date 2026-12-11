# Next steps

The work queue for contributors. When someone says "do the next step,"
Claude takes the first step below whose status is **Open**, claims it,
does it, and marks it done. The procedure is in
[CONTRIBUTING.md](../CONTRIBUTING.md), section "For Claude."

Each step fits in one session and has a test that says when it's done.
Nick adds, removes, and reorders steps. Contributors change only the
**Status** line of the step they claimed.

The scored experiment search is stopped (README, status). Until Nick adds
experiment steps, the queue finishes the Python evaluator, so that Python
results can count as keeps and not only as screens.

## Step 1: Port the physics battery to Python

**Status:** Open

Port `eval/physics_battery_rev1.m` to a new file,
`py/itmexp/physics_battery_rev1.py`, using `py/variant/variant_rev1.py` for
the variant and `DEFAULT_CFG` for the baseline. Add
`py/tests/test_battery_parity_rev1.py`.

**Done when:** the test reproduces every number under `physics.checks` in
`experiments/000-baseline/metrics.json` and
`experiments/2800-707-parity/metrics.json` to 1e-6 dB (1e-4 dB where a
check runs 707's delta term; see `py/tests/test_model_parity_rev1.py`), and
the pass and fail verdicts match. Existing harness files are add-only, so
also add `py/itmexp/run_eval_rev2.py`: a copy of `run_eval_rev1.py` that
runs the battery and writes `physics` into `metrics.json`.

## Step 2: Port the other delta-Bullington forms

**Status:** Open

Add the multi-edge methods `deygout_isolated` and `bullington` to
`py/variant/multi_edge_rev1.py`, and the cfg values that use them
(`delta_deygout_isolated`, `delta_bullington`) to
`py/variant/variant_rev1.py`, from `itm_variant/multi_edge_diffraction_rev1.m`
and `itm_variant/itm_p2p_core_exp.m`.

**Done when:** a new test reproduces the stored predictions of
`experiments/708-deygout-isolated-clutter-at-r` and
`experiments/R03-delta-bullington-clutter-at-r` to 1e-4 dB per row. Take
each run's switch values from the `cfg` in its `metrics.json`: map the keys
that `DEFAULT_CFG` has, and check that every other key holds its default
(see `itm_variant/params_exp.m`); the variant rejects unknown keys on
purpose.

## Step 3: Port the constrained recalibration

**Status:** Open

Port `eval/cv_calibrate_rev1.m` to `py/itmexp/cv_calibrate_rev1.py`.

**Done when:** it reproduces `experiments/R02-constrained-recalibration/`
(`params_by_fold.csv` and the composite in `metrics.json`) and
`experiments/2903-cal707-time/` to 1e-6 dB, with a test.

## Step 4: Port the Pareto archive

**Status:** Open

Port `eval/pareto_rev1.m` to `py/itmexp/pareto_rev1.py`.

**Done when:** run on the stored experiments, it writes the same front and
cell elites as `results/archive_rev1.txt`, with a test.
