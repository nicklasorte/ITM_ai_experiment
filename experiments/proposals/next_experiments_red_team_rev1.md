# Red team review: next experiments, rev 1

- **Date:** 2026-12-01
- **Target:** `experiments/proposals/next_experiments_rev1.md` at d844aac
- **Reviewer:** two independent agents that saw only the plan, the repo and
  the public sources. One checked repo facts, counts and code citations.
  The other checked every source at the source and attacked the designs.
  Both are from the same model family as the planner, so they share its
  blind spots. A human or a different model should also review the plan.
- **Verdict:** ship with fixes. E1 can't run as written, E3 should be
  withdrawn, and E4 isn't worth its cost.
- **Prior review:** none
- **Where this file lives:** the repo keeps agent files under
  `experiments/` (CLAUDE.md), so the review is here and not in a
  `reviews/` folder.

The planner reopened every cited file and reran the reviewers' scripts
before writing a finding down. "Reran" below means the planner reproduced
the number. Findings the planner didn't reproduce are marked PLAUSIBLE.

## Summary

E1's deciding statistic compared the full cascade with Vogler's knife-edge
loss. The cascade contains the empirical correction C of ITU-R P.526-11
eq. (51), which no knife-edge solution has, so the outcome "cascade over"
was fixed in advance by C and would have been reported as a finding about
the secondary edges. Both reviewers found this independently. On the rows
a reviewer could compute, the secondary-edge sum without C agrees with
Vogler. The archived run 708 (707's edges and weights without C and T)
already shows where R1's over-prediction against measurement comes from.
E3's form is 1806 with a different height map, and a recorded decision
holds that data. One "not found" statement was false: ITU-R P.2108-2 has
been in force since November 2026.

## Findings

### RT-01: E1 Stage B decides on a quantity that contains C (critical) — CONFIRMED

- **Location:** plan section 4, E1 Stage B and its draft rule; A2.
- **Evidence:** 707's L_ba is `Jp + T * (L_t + L_r + C)`
  (`itm_variant/multi_edge_diffraction_rev1.m` lines 238 to 240). On the
  deciding population (B36's R1 rows with two or three active edges: 980
  rows on 29 paths) T·C averages 7.40 dB and is 1 dB or more on 97 % of
  rows; the secondary edges average 3.5 dB. On the 569 two-edge rows (25
  paths), with a SciPy two-screen Vogler that matches the five TR-26-580
  values in `test_diffraction_rev1.m` to 0.001 dB: cascade minus Vogler
  is +6.92 dB (+5.57 to +8.21) with C and −0.14 dB (−0.63 to +0.31)
  without. Reran.
- **Failure scenario:** E1 returns "cascade over", the write-up says R1's
  secondary-edge excess is arithmetic, and work moves to a no-C form that
  705 and 708 already showed fails the censored gate.
- **Suggested fix:** decide on the arm without C (`Lba_U`, archived per
  row) and report T·C as its own line. State how fractional isolation
  weights map to Vogler's edges: 29 % of deciding rows have an active
  secondary edge with a weight under 0.5.

### RT-02: E3 Stage 2 is 1806 with a different height map, and a recorded decision holds it (major) — CONFIRMED; the screen verdict is PLAUSIBLE

- **Location:** E3 Stage 2, "Nearest closed attempts", gate G1; decision 2.
- **Evidence:**
  - 1806 already added canopy to interior samples for L_ba only, with the
    terminal samples excluded (`experiments/batches/B18.md`, B18c). "Along
    the whole path" isn't a difference.
  - Mean added height at R2 is 7.78 m with EVH against 7.95 m for 1806;
    87 % of interior samples agree within 5 m. All 41 R2 siting-O paths
    have EVH trees of 10 m or more on the sample next to the receiver.
    Reran.
  - The reviewer's port of the cascade gives a larger L_ba change for the
    EVH form than for 1806 at R1 (+4.88 against +3.76 dB), R2 (+21.16
    against +18.04) and VA (+19.77 against +10.12). Not rerun by the
    planner. 1806 was CERTAIN_HARM with "R2 at least +1.1 dB" (B18).
  - Nick's decision 6 of 2026-11-24 (`experiments/LOG.md`): hold the
    canopy-height data PR unless 1806 survives the screen. It didn't.
  - G1 compares woodland presence, but Stage 2 uses canopy height. The
    map collection's woodland field is a sheet-level flag, the woodland
    product is dated 1970 to 2012, and R2's paths cross about 70
    quadrangles. PLAUSIBLE: the Black Hawk quadrangle has no 1960s
    edition.
  - P.1812-8 covers 30 MHz to 6 GHz; R2 has 572 of 3,744 rows at
    9190 MHz. Section 3.2.1 warns that a profile raised to the physical
    clutter height overstates loss. Stock ITM shows the same R2 slope
    (−134.8, B39), so the association isn't specific to 707's cascade.
- **Failure scenario:** a 70-sheet data job is approved, and Stage 2 then
  returns the CERTAIN_HARM the data on hand already indicates.
- **Suggested fix:** withdraw E3 and disclose decision 6.

### RT-03: Run 708 already answers part of E1, and E1's outcome sentences overreach (major) — CONFIRMED

- **Location:** plan section 1; E1 "What each outcome changes".
- **Evidence:** `"deygout_isolated"` is the cascade's edges and weights
  without C and T (`multi_edge_diffraction_rev1.m` lines 104 to 109). R1
  mean error is +4.1 dB for 707 and −1.4 dB for 708; R2 is −0.2 and −9.9
  (the two `summary.txt` files). 708's censored violations were 32.5 %.
  Reran.
- **Failure scenario:** "the over-prediction lies outside the multi-edge
  step" and "the family closes" contradict 708 and widen a one-site,
  29-path result to the family.
- **Suggested fix:** add 705, 706 and 708 to the nearest attempts and
  scope every outcome sentence to R1's B36 rows and the secondary-edge
  term.

### RT-04: "Not found: a new revision of ... P.2108" is false (major) — CONFIRMED

- **Location:** plan section 2, "Not found"; section 7 watch list.
- **Evidence:** <https://www.itu.int/rec/R-REC-P.2108/en> lists P.2108-2
  (11/2026) in force and P.2108-1 superseded. Reran. The reviewer
  compared section 3.1, the source of 707's clutter term, in both PDFs
  and found the constants, Table 3 and the frequency range identical; the
  planner didn't repeat that comparison. The plan's S7 covered only the
  2025 approvals.
- **Failure scenario:** a write-up leaves the repo citing a superseded
  Recommendation and saying no revision exists.
- **Suggested fix:** correct the sentence and add a page-level check of
  section 3.1 before any citation changes.

### RT-05: E2's rule can't run as written, and its headline is predictable (major) — CONFIRMED

- **Location:** E2 method, censored rows, draft rule.
- **Evidence:** the censored rule covers only the held-out site, but
  censored rows hold 10.6 to 15.8 % of calibration weight, at or above
  the tail being estimated. With equal path weights VA is 75 to 78 % of
  the calibration weight when another site is held out. Two levels and
  two kinds of failure share one label. The long-term folds have no
  rule. In dry runs under the reviewers' own choices both models
  under-cover at R2 and over-cover at R3 at 80 %. Reran the weights and
  one dry run.
- **Failure scenario:** the batch author makes these choices after
  seeing residuals, and the label depends on them.
- **Suggested fix:** a calibration-side censoring rule, one label per
  level and side, under- and over-coverage kept apart, site-balanced
  weights as a second view, and long-term as descriptive.

### RT-06: E1 Stage A can't run as described (major) — CONFIRMED; the table's self-consistency is PLAUSIBLE

- **Location:** E1 Stage A; Stage B tests.
- **Evidence:** the repo's `"epstein_peterson"` uses two horizon edges
  (lines 182 to 199) and `"deygout"` three (lines 311 to 328), so the
  report's all-edge values can be reproduced only on cases 16 to 25. The
  cascade's result depends on whether a ground sample is entered between
  knife edges, because the isolation weights need one. The repo's J is
  P.526-16 eq. (31), an approximation, so a 0.1 dB test can fail on that
  alone. The reviewer reports that Table 18 has no three-edge cases and
  that Vogler values for cases the report calls reciprocal differ by
  about 1 dB; the planner didn't reopen those tables.
- **Suggested fix:** fix the entry convention, limit the check to cases
  16 to 25, and set the tolerance from a mirror-pair check.

### RT-07: E1 Stage C has no tabulated measured loss and isn't blind (major) — CONFIRMED

- **Location:** E1 Stage C.
- **Evidence:** Tables 19 to 24 of TR-26-580 hold geometry, antennas and
  terrain. None has a measured-loss column; measured values appear only
  in figures. The report says comparing Vogler with measurements was
  outside its scope. Reran (structure only).
- **Suggested fix:** drop Stage C.

### RT-08: E4's supply is 50 rows on 38 paths, and it is under-powered (major) — CONFIRMED

- **Location:** A10; E4.
- **Evidence:** the 5 % distance test (`data/private/lt_read.m` line 112) is metadata only and removes 12 of the 62 rows. With 48 paths
  drawn from the development rows, the 707 minus stock level interval
  excludes zero in 46 % of subsamples; with 30 paths, 22 %. Reran both.
  The frozen screen has two rules (D01 and the terminal-geometry rule),
  not one. The profile builder is human-owned and writes to
  `data/profiles`. Table 2 puts the heights and the observed loss on the
  same row. "No median" has no outcome.
- **Suggested fix:** state 50 rows on 38 paths and recommend against
  running it.

### RT-09: Four statements are stronger than their sources (minor) — CONFIRMED

- "B34 closed the period contrasts": D34a wasn't run (`B34.md`).
- "The code has no defect": B39 says "partly by construction".
- "+9.68 dB": a plain mean on 206 rows with no interval (B38).
- "B16a used ... one path": two path IDs, R2-020-T1_O and R2-020-T2_O.

### RT-10: A2's line range and formula (minor) — CONFIRMED

Lines 235 and 236 are the report-only arm without C. 707's cascade is
lines 238 to 240, and the secondary terms carry the isolation weights.

### RT-11: Rules and sections disagree in small ways (minor) — CONFIRMED

- E1's rule is looser than the post-B32 protocol it cites, which asks
  for the interval to lie entirely beyond the margin.
- Section 9's list of planner-chosen limits is incomplete.
- G1 says 39 paths; R2 has 41 siting-O paths, 39 with an uncensored row.
- Decision 1 says E1 needs no approval, but Stage C typed in published
  measurements.

### RT-12: Source slips (minor) — CONFIRMED unless noted

- S6: the repo already cites P.1812-8 (B18, B20, B21, the write-up), so
  it isn't new to the repo. The reviewer found one added sentence in
  section 3.2.1 against P.1812-7 and no change to section 3.2.2 or
  Table 2.
- S10: the ITS page lists six sets, not five. The other two aren't
  path-loss sets.
- S13 (PLAUSIBLE): the tutorial page gives no count of five and lists
  releases in three bands.
- S5: the PDF can be fetched. It has no data-availability statement.
- S3: the paper exists (Nguyen, Phan, Mansour, Coatanhay and Marsault,
  IEEE Trans. Antennas Propag.); the volume wasn't verified.

## Pre-mortem and hardest questions

Most likely ways this plan wastes effort or misleads, from the second
reviewer: (1) E1 returns "cascade over" because of C; (2) E3 spends weeks
on map sheets while rounded-crest loss, censoring selection and the
single common receiver go unexamined; (3) E2 and E4 return what can be
predicted now, and Tier B is still not run.

| # | Question | Answered in rev 1? |
| --- | --- | --- |
| 1 | C exists because knife-edge sums under-predict terrain, and the run without it has R1 at −1.4 dB. What does "cascade over Vogler" add? | No |
| 2 | P.526-12 replaced the cascaded method with Bullington. Why keep a withdrawn method with weights of your own design? | No |
| 3 | How is a three-edge Vogler validated when the published table isn't reciprocal within 1 dB? | Partly |
| 4 | One mountain receiver, 32 % censored, the same slope in stock ITM, a 2016 canopy map: is q a proxy for path geometry? | Partly |
| 5 | Who uses the margin, and on which side? Why spend the last unscored rows at under 50 % power before Tier B? | Partly |

## Checks run

| Check | Result |
| --- | --- |
| Every path and line cited exists and shows what the plan says | No: A2 (RT-10) |
| Section 3 counts reproduced independently | Yes: A5, A7, A8, A9 and A10's 4, 58 and 62; A10's ceiling changes after the distance test (RT-08) |
| Numbers quoted from batches match their files | Yes for numbers; four attributions don't (RT-09) |
| No undisclosed duplicate of closed work | No (RT-02, RT-03) |
| Every draft rule covers every case | No (RT-05, RT-08, RT-11) |
| Every source claim supported at the source | No (RT-04, RT-07, RT-12); the rest of S1, S2, S4 to S8, S11 and S12 checked out |
| "Not found" statements survive a search | No for P.2108; yes for Green Bank data and for new in-range sets |
| Plan stays inside the editable folders | Yes; guard reports 0 failures |

## Not run

- A seeded-error calibration of the reviewers. A clean result on any
  lens is therefore weaker evidence.
- MATLAB. The cascade was checked through a Python port that reproduces
  the archived `Lba_C2` to 3.6e-13 dB on 300 rows.
- A three-edge Vogler on the 411 three-edge rows. No function exists.
- The history-matching screen on the EVH form.
- Whether OT/TRER 16 Table 2 lists heights for the specific rows.
- The mid-band clutter repositories and the Ofcom data pages.

## Looks the review itself took

To test the draft rules, the reviewers ran three previews on development
data or model output: E1 Stage B on the two-edge rows, an E2 dry run, and
the EVH form's L_ba change. None read a lockbox value, a dropped
long-term quantile or a measured value from TR-26-580. Any batch that
registers these rules must record that the looks exist.

## Refuted

15 candidate findings were dropped in the reviewers' refutation passes
(6 and 9).
