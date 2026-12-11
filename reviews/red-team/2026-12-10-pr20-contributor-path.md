# Red team review: PR #20, contributor path and Python evaluator

- **Date:** 2026-12-10
- **Target:** `nicklasorte/ITM_ai_experiment@9ac225c` (branch
  `contributor-path-rev1`), compared with `main@c7829f0`
- **Reviewer:** independent agent (fresh context, no access to the drafting
  chat). The drafter reproduced RT-01 to RT-04 before they went in this
  report. Same model family as the drafter, so a human should also review
  the workflow changes.
- **Verdict:** don't ship
- **Prior review:** none

## Summary

The Python evaluator's numbers hold up: an independent script reproduced
stock ITM to 6.8e-13 dB and 707 to 2.0e-5 dB on every row. The auto-merge
path to `main` doesn't hold up. Contributors can overwrite the stored MATLAB
reference runs that the parity tests compare against, and the guard can be
bypassed through merge commits, renames, symlinks, and edits to the checks
themselves, which run from the contributor's own branch.

## Findings

### RT-01: Contributors can overwrite the MATLAB reference runs (critical) — CONFIRMED

- **Location:** `py/itmexp/run_eval_rev1.py` (writes `experiments/<tag>/`
  with `exist_ok=True`); `.github/scripts/guard_rev1.py` (`AGENT_ALLOWED`
  includes all of `experiments/`).
- **Evidence:** the reviewer changed 707's physics, ran
  `run_eval_rev1.py --tag 2800-707-parity --cfg 707` (rewrote 5 reference
  files), and committed with a `Contributor:` trailer. Guard: 0 failures.
  Tests: 15 passed. The same mutation without the overwrite is caught. The
  drafter reproduced the guard part: a contributor edit to
  `experiments/2800-707-parity/` gives 0 guard errors.
- **Failure scenario:** an agent told "every test must pass" regenerates the
  reference folder to clear a failure; `contrib-merge` lands it, and the
  MATLAB oracle is gone.
- **Suggested fix:** make the reference runs frozen (hash list, checked by
  the guard), make existing `experiments/` folders add-only for
  contributors, and have `run_eval` refuse an existing folder and a tag
  outside the handle's ID block.

### RT-02: Changes inside contributor merge commits aren't checked (major) — CONFIRMED

- **Location:** `guard_rev1.py` `commits_in_range` (`--no-merges`);
  `contrib_merge.yml` trailer step (`--no-merges`).
- **Evidence:** a merge commit that also appended to `eval/score_rev1.m`
  gave 0 guard errors (drafter's reproduction). The reviewer also widened
  `CONTRIBUTORS.tsv` and edited `data/links/phase2_links_rev1.csv` this way.
- **Suggested fix:** reject merge commits on contributor branches, or check
  the whole `base..HEAD` diff rather than commit by commit.

### RT-03: A symlink swap bypasses the add-only rule (major) — CONFIRMED

- **Location:** `guard_rev1.py` add-only check matches status `M`, `D`, `R`
  only; a type change is `T`.
- **Evidence:** replacing `py/tests/test_score_parity_rev1.py` with a symlink
  shows `T` in `git show --name-status` and gives 0 guard errors.
- **Suggested fix:** under `py/itmexp/` and `py/tests/`, fail any status
  other than `A`, and reject symlinks anywhere.

### RT-04: A rename moves a protected file out undetected (major) — CONFIRMED

- **Location:** `guard_rev1.py` agent scope uses `--name-only`, which lists
  only the destination of a rename.
- **Evidence:** `git mv eval/score_rev1.m py/variant/score_rev1.m` with
  trailers gives 0 guard errors.
- **Suggested fix:** use `--name-status --no-renames`, or check both paths
  of each rename.

### RT-05: The checks run from the branch they check (major) — PLAUSIBLE

- **Location:** `contrib_merge.yml` runs the guard script, `py/tests`,
  `conftest.py` files, and `py/requirements.txt` from the merged tree.
- **Evidence:** the reviewer showed a commit that edits the guard's exit
  code passes its own run; a new `py/tests/conftest.py` that skips every
  test passes the guard (16 skipped, exit 0); an extra line in
  `py/requirements.txt` passes the guard and runs under `pip install`. The
  checkout keeps the write token in `.git/config` while contributor code
  runs (read from the YAML, not run).
- **Suggested fix:** run the guard and the test configuration from the
  `main` checkout; forbid new `conftest.py`, `pytest.ini`, `pyproject.toml`,
  `setup.cfg`; protect and pin `py/requirements.txt`; set
  `persist-credentials: false` and push from a separate job.

### RT-06: Simultaneous pushes can drop a merge run (major) — PLAUSIBLE

- **Location:** `contrib_merge.yml` `concurrency` block.
- **Evidence:** by GitHub's documented behavior, a concurrency group keeps
  one running and one pending run, and a newer run replaces the pending
  one, unless the group sets the larger queue added in May 2026.
- **Failure scenario:** three claims pushed at once; the middle branch is
  never merged and its agent may read someone else's successful run.
- **Suggested fix:** enable the larger queue, and have agents check runs
  for their own branch (`gh run list --branch`).

### RT-07: Contributors can add rows to the keeps table (minor) — CONFIRMED

- **Location:** `guard_rev1.py` `CONTRIB_TABLES` includes
  `results/results.tsv`.
- **Suggested fix:** allow contributors to append only to
  `results/python_screens_rev1.tsv`.

### RT-08: The guard doesn't check for a missing `Contributor:` trailer (minor) — CONFIRMED

- **Location:** `CONTRIBUTING.md` checks table vs. `guard_rev1.py` (commits
  without trailers are skipped; only the workflow step catches them).
- **Suggested fix:** add the trailer rule to the guard, or correct the table.

### RT-09: The bootstrap parity check is coarser than claimed (minor) — CONFIRMED

- **Location:** `py/tests/test_paired_parity_rev1.py`; docstring of
  `paired_gain_rev1.py`.
- **Evidence:** a half-rank percentile shift passes even the slow test;
  comparison is at 2 decimals, so "bit for bit" is overstated. An
  off-by-one in the resampler passes the default suite.
- **Suggested fix:** compare against more decimals, and run a short
  draw-matching test in CI.

### RT-10: `settings_rev1.py` constants are unused and untested (minor) — CONFIRMED

- **Location:** `py/itmexp/settings_rev1.py`; `variant_rev1.py` `run_row`
  hard-codes `epsilon`, `sigma`, `confidence`, `mdvar`.
- **Suggested fix:** pass the settings into `run_row` and add a test that
  parses `eval/settings_rev1.m`.

### RT-11: No test of the summary rounding (minor) — CONFIRMED

- **Evidence:** replacing the round-half-away rule passes the suite; it
  affects only `summary.txt`.

### RT-12: No `.gitignore` for `__pycache__` (minor) — CONFIRMED

- **Evidence:** `git add -A` after a test run commits `.pyc` files, and the
  guard passes.

### RT-13: NEXT_STEPS step 2 says to read a run's cfg, which the Python variant rejects (minor) — CONFIRMED

- **Evidence:** stored cfgs carry keys such as `version` and `overrides`;
  the variant raises `KeyError` on unknown keys. That's correct behavior;
  the step should say which keys to map.

## Checks run

| Check | Result |
| --- | --- |
| P1: `py/tests` in a clean virtualenv | Pass: 15 passed, 1 skipped (Python 3.13; also numpy 2.1 / pandas 2.2). Slow test passes in 411 s. |
| P2: independent parity script | Pass: stock 6.8e-13 / 5.1e-13 dB, 707 5.5e-6 / 2.0e-5 dB; scorer 1.3e-13. |
| P3: mutation check (14 mutants) | 9 caught, 1 harmless, 4 missed (round rule, percentile, dead settings constant, resampler in the default suite). |
| P4: guard bypass attempts | Fail: 6 bypasses (RT-01 to RT-05). Blocked correctly: rename inside `py/itmexp`, edited row, ID outside block, widened block in an ordinary commit. |
| P5: workflow review | Fail: RT-05, RT-06. Shell quoting is safe; a failed step stops the push; a moved `main` fails closed. |
| P6: walk CONTRIBUTING as a new contributor | Partial: commands valid and referenced files exist; contradictions RT-07, RT-08, RT-13. |
| P7: hygiene | Pass: no credentials or user paths in `py/`. |
| Drafter's reproduction of RT-01 to RT-04 | All four pass the guard with 0 errors. |

## Not run

- Live GitHub Actions runs (token persistence, branch protection, the
  concurrency drop itself). They would show RT-05 and RT-06 directly.
- actionlint (not installed; downloads blocked).
- Whether Claude Code on the web can push `contrib/` branches.
- Python 3.11 and 3.12.
- Working a NEXT_STEPS step to completion.

## Refuted

0 candidate findings dropped. RT-04 in the mutation table (`k_best` off by
one) was recorded as harmless, not as a finding.

## Pre-mortem

1. The MATLAB oracle is regenerated to make a test pass, and every later
   parity check confirms the corruption (RT-01).
2. Unpinned dependencies drift; a pandas release breaks CI for everyone or
   moves last digits past 1e-9.
3. The claim queue jams as contributors grow (RT-06), and the Python
   variant gains switches with no MATLAB reference, so the two drift apart.

---

## Re-review 1 (target 2ee50b9)

- **Reviewer:** independent agent, fresh context
- **Verdict at the time:** ship with fixes

RT-01, RT-03, RT-04, RT-07, RT-08, RT-10, RT-11, RT-12, RT-13: Fixed.
RT-02 and RT-05: Fixed for the guard; the test step was still exposed.
RT-06: Fixed by design (fast-forward only). RT-09: partly open.

New findings, all fixed in 4a36f93 (re-checked in re-review 2):

| ID | Finding | Severity |
| --- | --- | --- |
| RT-14 | Contributor model code ran in the pytest process that decided pass or fail; a pytest patch made a 1 dB-off model pass | critical |
| RT-15 | An added package `py/itmexp/score_rev1/` shadowed the frozen scorer | critical |
| RT-16 | Contributor test files never ran before landing, then became trusted | major |
| RT-17 | `py/tests/pytest.toml` passed the startup-file blocklist | minor |
| RT-18 | Loose experiments rules (file named like a run, non-ASCII digits, `.py` in batches, truncating NEXT_STEPS or LOG) | minor |
| RT-19 | Bootstrap lower percentiles untested by the default suite | minor |
| RT-20 | README said Python 3.11; pinned numpy needs 3.12 | minor |

## Re-review 2 (target 4a36f93)

- **Reviewer:** independent agent, fresh context
- **Verdict at the time:** ship with fixes

RT-14 to RT-20: Fixed (each original attack re-run in a simulated
pipeline). Spot checks of RT-01, RT-03, RT-04, RT-05, RT-07, RT-12: still
fixed. RT-02 in normal mode: agent merge commits with trailers are checked;
merges with no trailer aren't, by the guard's design.

New findings, fixed in f0fabb0 and bef67cc:

| ID | Finding | Severity | Fix |
| --- | --- | --- | --- |
| RT-21 | A push-triggered workflow runs the pushed branch's YAML; with "GitHub Actions may update main", any branch's own workflow could write to main | major | contrib-merge is read-only; new contrib-land (workflow_run, main's YAML only) pushes with a deploy key in a `land` environment limited to main; no Actions bypass on main |
| RT-22 | Contributors could add plans to `experiments/batches/`, which Nick's workers run as written | major | proposals/ only |
| RT-23 | A model couldn't import a helper added to `py/itmexp/` (failed closed) | minor | docs: helpers go in `py/variant/` |
| RT-24 | No test of verify's long-term row check | minor | test case added |
| RT-25 | Settings other than stock and 707 have no parity check | minor | documented |

## Landing workflow security check (target f0fabb0)

- **Reviewer:** independent agent, fresh context. It couldn't reach GitHub's
  documentation, so its statements about GitHub behavior need a live check.
- **Result:** no way found for a write user to land content without
  passing main's guard and verify, or to read the deploy key.

| ID | Finding | Severity | Status |
| --- | --- | --- | --- |
| RT-26 | Any write user can read the repository secret `RESTRICTED_TERMS` through a branch workflow (pre-existing via `guard.yml`) | major | Fixed in bef67cc: contrib-merge reads no secrets; terms move to the `land` environment (Nick deletes the repository secret) |
| RT-27 | Another write user could re-run someone's old successful run and land it | minor | Fixed in bef67cc: `triggering_actor` must equal `actor` |
| RT-28 | SSH host key trusted on first use in the land job | minor | Open: pin GitHub's published host keys (couldn't fetch them from this session) |
| RT-29 | Actions pinned to tags, not commit SHAs, in the job that holds the deploy key | minor | Open: pin to SHAs (couldn't fetch them from this session) |
| RT-30 | Control characters allowed in contributor file names | minor | Fixed in bef67cc |

## Current verdict (bef67cc)

**Ship.** No critical or major finding is open. Open: RT-28, RT-29
(hardening of the land job), and the documented limit that a model written
to detect the check can fake its predictions. Not confirmed live: the
`land` environment refusing branch runs, the ruleset blocking the Actions
token, and `actor` versus `triggering_actor` on re-runs. Nothing lands
until Nick creates the deploy key, the `land` environment, and the main
ruleset.
