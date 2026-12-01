# Next experiments, rev 1: after B39 and B35

Planner: Claude Fable 5.2, 2026-12-01, for Nick. Status: proposal only. No
model edit, no scored run and no lockbox data went into this file. `best`
stays 707 and k stays 9. Nothing here is registered: each experiment needs
its own batch file in `experiments/batches/` before it runs, and the
decisions in section 9 are Nick's.

**Status update (2026-12-01, later):** Nick accepted decisions 1 to 4. E1
ran as B40 (outcome Unresolved on the three-edge rows; two-edge rows
agree; T·C about 7.9 dB). Correction: TR-26-580 Table 17 does give
three-edge Vogler values (cases 16 to 20). E2 ran as B41. The canopy lead
is closed. P.2108-2 section 3.1 is unchanged from P.2108-1. See
`experiments/batches/B40.md`, `B41.md` and the LOG.

**Revised the same day after a red team review**
([next_experiments_red_team_rev1.md](next_experiments_red_team_rev1.md);
the first version is commit d844aac). The review changed the plan:

- E1's deciding statistic was wrong and is redefined. Its main answer is
  now largely known, so E1 is a close-out, not a discovery.
- E2's rule is rewritten so that it can run without choices made later.
- E3 (the canopy form) is withdrawn.
- E4 (the dropped long-term rows) is not recommended.
- One source statement was false: ITU-R P.2108-2 is in force.

The disposition of every finding is in section 11.

Read for this plan: CLAUDE.md, FRAMEWORK.md, program.md, phase plans rev 3
to rev 6, `what_paid_off_rev1.md`, the data proposal, the post-B32 and
post-B34 proposals, the headroom map, `results/results.tsv`,
`results/batch_stability.tsv`, B18, B35, B38 and B39, and write-up draft
rev 2.

## 1. Where this starts

- The scored search on the frozen inputs is stopped (Nick, 2026-11-28).
  This plan doesn't reopen it. Neither remaining experiment is a scored
  run.
- **R1, too much loss.** On B36's R1 rows (1,427 rows on 29 paths, one
  receiver site) the cascade's secondary edges add +2.25 dB (+1.08 to
  +3.66) over the principal edge alone (B38 D38a, model only). On that
  stratum's 206 diffraction-mode rows the plain mean is +9.68 dB, with no
  interval. B39 found the edges mostly separate, "partly by
  construction", and no defect.
- **What the scored record already says about R1.** Run 708 is 707 with
  the same edges and weights but without the correction C and the factor
  T of ITU-R P.526-11 eq. (50a) to (52). R1's mean error is +4.1 dB for
  707 and −1.4 dB for 708. R2's is −0.2 dB and −9.9 dB. 708 was rejected
  at the censored gate (32.5 % against 29.0 %). So R1's over-prediction
  against measurement is accounted for by C and T, and the same terms
  hold R2's mean level.
- **R2, missing loss.** On R2's siting-O uncensored rows (2,328 rows on
  39 paths) 707's error falls as canopy reaches into the first Fresnel
  zone: slope −102.1 dB per unit of overlap q (−159.1 to −58.1), B39
  D39b. Stock ITM shows the same slope (−134.8), so the association isn't
  specific to 707's cascade. The other three sites aren't resolved.
- No independent score exists. R4 is used (B35, outcome C at the tower
  top). The Tier B run is still Nick's to make.

## 2. What the search found

"Read" says how far the source was opened. The planner read through a
fetch tool's summaries. Where the red team reopened a source, that is
noted. A batch that cites an equation, a table value or a page still
needs a page-level read.

| ID | Source | What it adds | Read |
| --- | --- | --- | --- |
| S1 | DeMinco, McKenna and Johnk, *A Comparative Analysis of Multiple Knife-Edge Diffraction Methods*, NTIA TR-26-580, October 2025, <https://doi.org/10.70220/hlmdk1sf> | Vogler's multiple knife-edge loss as the reference for Bullington, Epstein-Peterson, Deygout and Giovaneli, up to six edges; 50 cases at 1500 MHz with full geometry (Tables 12 and 13) and Vogler values (Tables 17 and 18); a selection measure (FTFP). It recommends no single method, judges Bullington unsuitable for general use, and says sums over grazing edges overstate the loss. Its section 6 tables give geometry only; measured values are in figures. The repo has used Table 17 cases 21 to 25 (B16). | Planner: first 200,000 of 234,725 characters. Red team: tables and section 6, structure only |
| S2 | Vogler, NTIA TR-81-86 (1981), TR-83-124 (1983), TR-82-108 (1982) | The attenuation function, its Fresnel-Kirchhoff derivation, and a comparison with observed loss. TR-82-108's abstract says the knife-edge predictions tend to overestimate received signal. | Abstracts; TR-83-124 sections 2 and 3 are coded for N = 2 |
| S3 | Nguyen, Phan, Mansour, Coatanhay and Marsault, "On the proof of recursive Vogler algorithm for multiple knife-edge diffraction", IEEE Trans. Antennas Propag. | A derivation of Vogler's recursive series | Abstract only; volume TODO |
| S4 | Longley, Reasoner and Fuller, OT/TRER 16 (1971) | Table 2 lists antenna heights above ground (HTG, HRG, in m) on the same rows as the observed loss. Table 1 lists coordinates. Polarization appears nowhere. | Column keys; the red team saw heights on the first table page |
| S5 | McCullough and others, NTIA TM-26-583, August 2026, <https://doi.org/10.70220/k170rc50> | 169.5375 MHz in forested mountains near Green Bank. ITM predicted too little loss, by a median of about 13 dB. The authors attribute this mainly to foliage and to diffraction beyond ITM's double knife edge, without separating the two. No data release is stated. | Planner: publication page. Red team: PDF |
| S6 | Recommendation ITU-R P.1812-8 (09/2025), 30 MHz to 6 GHz | The repo already cites it (B18, B20, B21). Section 3.2.1 with Table 2 (15 m for trees and forest; first and last points at terrain height), section 3.2.2 (surface-height profiles). Against P.1812-7 the red team found one added sentence in section 3.2.1 and no change to section 3.2.2 or Table 2. Section 3.2.1 warns that a profile raised to the physical clutter height overstates loss where energy passes between objects. | Fetch summary; red team read sections 3.2, 4.3 and 5.6 |
| S7 | ITU-R Administrative Circular CACE/1157 (September 2025) | The 2025 Study Group 3 approvals: P.1812-8, P.2001-6, P.617-6 and P.530-19 among 13 revisions. It says nothing about 2026. | Read |
| S8 | **Recommendation ITU-R P.2108-2 (11/2026)**, <https://www.itu.int/rec/R-REC-P.2108/en> | In force; P.2108-1, which 707's clutter term cites, is superseded. The red team compared section 3.1 in both and found the constants, the table and the 0.03 to 3 GHz range identical. | Status page (planner); section 3.1 (red team) |
| S9 | "Estimating Rural Path Loss with ITU-R P.1812-7: Impact of Geospatial Inputs", arXiv:2501.11708 | Canopy-height data as a P.1812 surface profile, on Canadian and UK sets, with P.1812's own diffraction model. Mixed: it didn't reliably beat the class default of 15 m for low receivers. | arXiv page summary |
| S10 | ITS legacy radio propagation data page | Six sets. The four path-loss sets are in the repo (Phase 2, long-term) or in Tier B (Phase 1, low antenna). No new in-range set. | Read |
| S11 | USGS Historical Topographic Map Collection; "USGS Land Cover - Woodland Downloadable Data Collection" | The collection's woodland field is a flag for the whole sheet. The woodland product is dated 1970 to 2012. Neither gives 1960s woodland extents without classifying scans. | Metadata pages; red team read the collection's specification |
| S12 | Lee, Barber and Willett, arXiv:2306.06342; Dunn, Wasserman and Ramdas (2022), cited there | Prediction intervals for grouped data. The guarantees need many exchangeable groups. | Abstract |
| S13 | ITS mid-band clutter measurements (ISART 2024 tutorial; Kozma and Cotton, EuCAP 2023) | Public clutter data sets in several bands. Tier C: they need a clutter model that 707 doesn't have. | Search results; the repositories couldn't be opened |
| S14 | Ofcom, UK propagation measurement data below 6 GHz (2019) | Unchanged from data proposal item D2: needs a human check on Ofcom's site. | Search results |

Not found, and confirmed by the red team's own search: a public release
of the Green Bank data, and any public in-range path-loss set that the
repo or Tier B doesn't already hold. P.452-18, P.833-10 and P.526-16 are
still the versions in force.

## 3. Assumptions checked against the code and the data

Checked on main at 1735ffa. The red team recomputed every count.

| # | Assumption | Check |
| --- | --- | --- |
| A1 | 707's diffraction term is A_ref = L_ba + max(A_s − L_bs, 0), with L_ba the multi-edge loss on the actual profile | `itm_variant/itm_p2p_core_exp.m` lines 978, 990 and 1016 |
| A2 | The cascade is L = J(ν_p) + T [w_t J(ν_t) + w_r J(ν_r) + C], C = 10 + 0.04 D (D in km), T = 1 − exp(−J(ν_p)/6), with isolation weights w. It uses at most three edges. | `itm_variant/multi_edge_diffraction_rev1.m` lines 238 to 240. Lines 234 to 236 are the report-only arm without C |
| A3 | The three edges, their ν and their weights are exported per row, report-only, for all 12,570 siting-O uncensored rows, including all 1,427 B36 R1 rows. No censored row is in the file. | `itm_p2p_core_exp.m` line 1033; `experiments/D39-secondary-edges-canopy/edges_rev2.csv` |
| A4 | The cascade without C is archived per row | `experiments/D38-cascade-parts-landcover/parts_rev1.csv`, column `Lba_U`; `Lba_C2 − Lba_U` equals T·C to 1e-13 dB |
| A5 | A two-screen Vogler function exists and is tested | `itm_variant/vogler_two_screen_rev1.m`; `itm_variant/tests/test_diffraction_rev1.m` |
| A6 | Rows with two or three active edges among siting-O uncensored rows | R1 2,092 of 3,481; R2 1,279 of 2,328; R3 1,462 of 5,149; VA 1,013 of 1,612. A weight above zero always carries loss, so the count is well defined. |
| A7 | E1's population: B36's R1 rows with two or three active edges | 980 rows on 29 paths: 569 with two edges (25 paths) and 411 with three. T·C averages 7.40 dB there; the secondary edges average 3.5 dB. 29 % of the rows have an active secondary edge with a weight under 0.5. |
| A8 | `"deygout_isolated"` (702, 705, 708) is the cascade's edges and weights without C and T | `multi_edge_diffraction_rev1.m` lines 104 to 109 |
| A9 | Archived per-row predictions exist for stock, 707 and the Bullington arm, with path, site and the censored flag | `experiments/707r-rescore-screen36/` and `R03-delta-bullington-clutter-at-r/`: `predictions_phase2.csv` (16,805 rows), `predictions_longterm.csv` |
| A10 | Rows and paths by site | R1 4,489 uncensored and 280 censored on 59 paths; R2 2,560 and 1,184 on 45; R3 5,149 and 0 on 57; VA 2,562 and 581 on 354 |
| A11 | 376 long-term rows are dropped for a missing antenna height, and the height test runs before the later tests | `data/links/longterm_dropped_rev1.csv`; `data/private/lt_read.m` lines 74 to 81 |
| A12 | **Recovering the heights recovers almost nothing.** Of the 376 rows, 4 pass every later test. With a rule for unknown polarization, 62 rows pass the first-stage tests and 50 rows on 38 paths also pass the 5 % distance test (`lt_read.m` line 112). None has a profile. | Counted from `data/raw/longterm.zip` with the builder's parse, metadata only |

A12 corrects FRAMEWORK.md's TODO ("376 rows ... would recover data") and
phase plan rev 3's "up to 69 % more long-term rows". The ceiling is 50
rows (9 %). The quantile values weren't read, so "no median" may remove
more.

## 4. Experiments

### E1 (B40). What the cascade adds beyond the coupled knife-edge field

- **Question.** On R1's gentle rows, is the cascade's secondary-edge sum
  the loss of the coupled knife-edge field over the same edges?
- **Physics and source.** Vogler's multiple knife-edge attenuation
  function (S2), NTIA's reference for the graphical methods (S1).
- **Statistic.** D_U = `Lba_U` − L(Vogler on the same active edges), the
  cascade **without C** (A4). Vogler takes each active edge in full, so on
  rows with a weight under 1, D_U also tests the isolation weight. T·C is
  reported as its own line. `Lba_C2` − `Lba_U` = T·C holds by
  construction and isn't evidence.
- **What is already known, and how.** To test the first version's rule, a
  reviewer computed the 569 two-edge rows with a SciPy two-screen Vogler.
  D_U is −0.14 dB (−0.63 to +0.31; 25 paths). With C in the statistic, as
  the first version had it, the result was +6.92 dB (+5.57 to +8.21),
  which is C and not the edges. By weight: +0.52 dB on the 258 rows whose
  secondary weight is 1, and −0.68 dB on the 311 rows where it's below 1.
  This look wasn't registered. Nobody has computed the 411 three-edge
  rows.
- **Nearest closed attempts, and the difference.** 702, 705 and 708 are
  scored forms without C and T; each failed the censored gate. 706 is
  Bullington without its own correction; it failed too. B16a used the
  N = 2 function on two R2 path IDs to locate the principal-edge jump.
  Phase plan rev 4 closed the Vogler oracle as a model. B37 to B39 split
  the cascade into parts with no reference. E1 scores nothing and
  proposes no model. It supplies the reference B39 lists under "Not
  done".
- **Stage A, published cases.** TR-26-580 cases 16 to 25 only, the cases
  that the repo's two-edge and three-edge methods can represent. Knife
  edges are entered as tops with one ground sample at 0 m between
  neighbors, because the isolation weights need a valley sample. First
  compute the spread between the Vogler values of the cases the report
  calls reciprocal. That spread, not 0.1 dB, is the tolerance for every
  comparison with the tables. Stage A reports numbers and has no label.
- **Stage B, three-edge function.** Tests are committed first and fail
  before the code exists:
  - N = 1 equals the exact Fresnel knife-edge loss to 1e-6 dB. The repo's
    J is the P.526-16 eq. (31) approximation and differs from it by up to
    0.1 dB above ν = −0.78.
  - N = 2 equals `vogler_two_screen_rev1` to 1e-6 dB.
  - A third edge far below the ray leaves the N = 2 loss unchanged.
  - Reversal of the path leaves the loss unchanged.
  - Agreement to 0.05 dB with a separately written Fresnel-Kirchhoff
    quadrature on 20 geometries drawn from the three-edge rows. No
    published three-edge values were found, so this is the only outside
    check, and it isn't independent of the planner's reading of S2.
- **Populations.**
  - Deciding: the 411 three-edge rows of A7 (the path count is fixed in
    the batch before any D_U is computed).
  - Confirmation in MATLAB of the unregistered look: the 569 two-edge
    rows. Reported with the same labels; it can't count as a blind
    result.
  - Reported beside them, each on its own: R2, R3 and VA rows of A6.
- **Draft rule** (95 % interval over paths, seed fixed in the batch,
  1 dB margin and wording as in the post-B32 protocol):

  | Outcome | Condition on the deciding population |
  | --- | --- |
  | Sum over | The whole interval of mean D_U lies above +1 dB |
  | Sum under | The whole interval lies below −1 dB |
  | Agree | The whole interval lies inside ±1 dB |
  | Unresolved | Anything else |

- **What each outcome changes.** Every sentence is for R1's B36 rows and
  the secondary-edge term only.
  - Agree: on these rows the secondary-edge sum is the coupled
    knife-edge loss. What the cascade adds beyond the knife-edge field is
    T·C. The write-up's line "the secondary edges carry the R1 excess"
    is reworded to say so. No model change follows.
  - Sum over or sum under: reported for the three-edge rows. A follow-up
    would need its own plan item.
  - Unresolved: reported as such.
- **Limits.** Knife edges aren't terrain. P.526-11 calls C an empirical
  correction, and knife-edge predictions tend to give too little loss on
  real paths (S2), so agreement with Vogler says nothing about which arm
  is closer to measurement. Run 708 already answers that for R1 and R2
  (section 1). One receiver site.
- **Cost and approvals.** A function in `itm_variant/` that isn't wired
  into the model, a script in `experiments/`, and a MATLAB batch job. No
  outside data is read.
- **Prior.** Agree 65 %, unresolved 20 %, sum under 10 %, sum over 5 %.
  The first version's prior (55 % for "cascade over") was the planner's
  error: it counted C as edge loss.

### E2 (B41). The margin each model needs at a site it wasn't fitted to

- **Question.** With a margin taken from three Phase 2 sites, how often
  does the fourth site's measured loss fall outside it, and how large a
  margin would each model have needed there?
- **Why.** The composite is an RMS on four sites. A spectrum analysis
  uses a prediction plus a margin. Nobody has tabulated the margin
  either model needs. No earlier margin or coverage study is in the LOG,
  the batches or the proposals.
- **Method.** Archived residuals only (A9), e = measured − predicted at
  50 %. No model run.
  - Two one-sided statements, each at 80 % and 90 %: side L, "measured
    loss isn't more than m below the prediction" (the interference side),
    and side H, "measured loss isn't more than m above it".
  - Calibration on the other three sites, in two views: equal weight per
    path, and equal weight per site. With path weights VA is 75 to 78 %
    of the calibration weight whenever another site is held out, so both
    views are reported and neither decides alone.
  - A censored row is a lower bound on loss. Every margin and every
    coverage is computed twice, with each censored residual at its bound
    and at +∞. If the two differ, the pair is reported as a range.
  - Needed margin: for each held-out site, model, side and level, the
    margin that would have given nominal coverage on that site. 707 is
    compared with stock on this figure, by site.
  - Long-term rows by fold at 50 % of time: reported, with no label.
- **Draft labels,** one per model, side, level, view and held-out site:
  "under-covers" if the upper bound of coverage is more than 10 points
  below nominal; "over-covers" if the lower bound is more than 10 points
  above; "within" if both bounds are inside ±10 points; "not determined"
  otherwise. There is no pooled label.
- **What is already known.** Dry runs by both reviewers, under their own
  choices, show both models under-covering at R2 and over-covering at R3
  at 80 %. The headline is therefore predictable. The deliverable is the
  table of margins, not a verdict.
- **Limits.** Four sites give four tests. S12's guarantees don't apply
  with three calibration groups, and none is claimed. 707 was selected
  on these sites, so its margins here are optimistic. The margins are for
  these antenna heights, frequencies and terrain types.
- **Decision it changes.** How the write-up states usable accuracy.
  Results leave the repo only after Nick's read.
- **Cost and approvals.** One Python script on archived files. None.

### E3. Canopy as a surface-height profile: withdrawn

The first version proposed LANDFIRE EVH canopy height added to the
profile for the cascade's actual-path term, behind a gate on the canopy's
date. The review showed it shouldn't run:

- It is 1806 with a different height map. 1806 added 15 m on NLCD
  woodland to interior samples for L_ba only and was CERTAIN_HARM (B18).
  At R2 the two maps add nearly the same height (7.78 m against 7.95 m on
  average), and every R2 siting-O path has trees of 10 m or more on the
  sample next to the receiver.
- A reviewer's port gives a larger L_ba change than 1806 at R1, R2 and VA
  (not rerun by the planner).
- Nick's decision 6 (2026-11-24) holds the canopy-height data unless 1806
  survives the screen. It didn't.
- The date gate couldn't work: it compared woodland presence, the form
  uses height, and no source found gives 1960s extents (S11).
- P.1812-8 stops at 6 GHz (S6); 572 of R2's 3,744 rows are at 9190 MHz.

The R2 canopy association stays on record as a one-site observation that
stock ITM shares. No sourced form for it is known.

### E4. The dropped long-term rows as a one-shot set: not recommended

- Supply is at most 50 rows on 38 new paths (A12), 46 of them with no
  polarization in the archive or in OT/TRER 16.
- Power: with 48 paths drawn from the development rows, the 707 minus
  stock level interval excludes zero in 46 % of subsamples, and in 22 %
  with 30 paths. That is for the in-sample difference 707 was selected
  on.
- Cost: hand digitizing from a table that shows the observed loss on the
  same rows, 38 terrain builds with a human-owned builder that writes to
  `data/`, both frozen screen rules (D01 and the terminal-geometry rule),
  and it spends the rows.

If Nick wants it anyway, the batch must mask the loss columns during
digitizing, apply the distance test and both screen rules, commit
predictions for H and for V, and name an outcome for rows without a
median.

## 5. Source reads

| Read | State |
| --- | --- |
| TR-26-580 at page level | Done by the red team for structure: the 50 cases can be entered; section 6 has no measured-loss table. Open: the reciprocal-pair spread that E1 Stage A needs. |
| P.1812-8 against P.1812-7 | Done by the red team: one added sentence in section 3.2.1. Nothing reopens B21. |
| TM-26-583 in full | Done by the red team: no data release; foliage and diffraction aren't separated. |
| **P.2108-2 against P.2108-1, section 3.1, page by page** | **Open, and new.** If section 3.1 is unchanged, update the citation in `itm_variant/` comments and the write-up draft. README.md and FRAMEWORK.md need a PR that Nick merges. |
| P.526-11 eq. (49) to (52) against the code | Done by the red team (matches). It was owed since B01. |

## 6. Considered and excluded

| Idea | Why not |
| --- | --- |
| E1 Stage C, published measured multi-edge paths | TR-26-580 tabulates no measured loss, and the report's stated error ranges already bracket the values, so it couldn't be blind. |
| An N-edge Vogler solver for up to six edges | The cascade uses three edges (A2). |
| Giovaneli, or the FTFP selector, as a scored candidate | The multi-edge family is closed for scored candidates (rev 5), and 708 shows what removing C does. |
| P.833-10 eq. (1) on path segments whose Fresnel zone meets canopy | Section 2.1 is for a terminal inside woodland. B17's form was CERTAIN_HARM. |
| Recovering the dropped long-term rows as development data | A12, and it would change the composite's definition. |
| Mid-band clutter sets, Ofcom, Green Bank as outside tests | Tier C needs a clutter model; Ofcom waits on a human check; Green Bank has no data release. |
| A seasonal or leaf-state term | The Phase 2 link table has no date. B34's season closure (D34a) hasn't been run; phase plan rev 6 recommends closing the period contrasts as not identifiable. |
| Another PE reference | Stopped at the wide-angle terrain test (B37). |
| More calibration, troposcatter or time-variability swaps | Closed: B28, B29, 1301, 1901, B13 to B15. |

## 7. What the review leaves open

These are questions, not planned work.

- **What should C depend on?** C and T put R2's mean right and R1's
  4 dB too high (section 1). A correction that depended on the terrain
  would have to be sourced. The candidates on record are rounded-crest
  loss (ITU-R P.526-16 section 4.2; H06 is blocked on the radius
  formula), canopy (no sourced form, E3) and censoring selection at R2,
  where 32 % of rows are censored.
- **Why keep the P.526-11 cascade?** The red team notes that later
  revisions of P.526 replaced it (not verified by the planner), and
  TR-26-580 finds Bullington unsuitable against Vogler. The scored
  record is the only answer the repo has: the Bullington arms fail the
  censored gate.
- **707 against the arm without C.** Only the censored gate or an
  independent score can choose between them. Phase plan rev 5 already
  put that choice after the lockbox.

## 8. Order

```text
E1 Stage A ──> E1 Stage B (tests, then code) ──> three-edge rows ──> label
E2 (independent; archived files only)
P.2108-2 section 3.1 read ──> citation updates
```

E1 and E2 share no data and can run in parallel. The set is done when
E1 has a label its rule names and E2's table is written.

Watch list: a public release of the Green Bank measurements; the Ofcom
human check; a revision of P.452, P.526 or P.833.

## 9. Decisions for Nick

1. **Run E1 and E2?** Both are small, score nothing and read no outside
   data. Recommended: yes. Expect E1 to confirm what section 1 already
   says and E2 to give a table.
2. **Close the canopy lead?** E3 is withdrawn and decision 6 stands.
   Recommended: yes.
3. **E4:** leave the dropped long-term rows unused and correct
   FRAMEWORK.md's TODO by PR? Recommended: yes.
4. **P.2108-2:** approve the section 3.1 read and the citation updates?
   Recommended: yes, before the write-up leaves the repo.
5. **Tier B.** After this review it is the one step that can add
   information about 707 against the arm without C. Still yours to run.

## 10. Not done

- No experiment was run by the planner. A12 read row metadata of dropped
  long-term rows, not their quantiles.
- **Unregistered looks exist.** The reviewers previewed E1 Stage B on the
  two-edge rows, ran E2 dry runs and computed the EVH form's L_ba
  change. All are model output or development data. The batches must
  record them.
- The planner reran the reviewers' scripts for A7, the two-edge preview,
  the height statistics, the calibration weights, the 50-row count and
  the power estimate. It didn't rerun the EVH L_ba port, and it didn't
  compare P.2108-1 with P.2108-2 itself.
- The reviewers are from the planner's model family. No seeded-error
  check of the reviewers was run.
- TR-26-580's last 34,725 characters and the mid-band clutter
  repositories weren't opened by the planner.
- Planner-chosen limits, to be listed as such in each batch: E1's 1 dB
  margin, 1e-6 dB and 0.05 dB tolerances, 20 geometries and the choice
  of cases 16 to 25; E2's 80 % and 90 % levels and the 10-point band.
- The priors are judgments, not computed numbers.

## 11. Red-team disposition

| # | Finding | Disposition | What changed |
| --- | --- | --- | --- |
| RT-01 | E1 decided on a quantity that contains C | Accepted | D_U is defined on the arm without C; T·C is a separate line; weights are handled by strata; the preview is disclosed |
| RT-02 | E3 is 1806 with another height map; decision 6; the gate can't work | Accepted | E3 withdrawn; decision 6 cited |
| RT-03 | 708 already answers part of E1; outcome sentences overreach | Accepted | Section 1 states 708's result; 702, 705, 706 and 708 are nearest attempts; outcomes scoped to R1's B36 rows |
| RT-04 | P.2108-2 is in force | Accepted | S8, section 5, decision 4 |
| RT-05 | E2's rule can't run as written; headline predictable | Accepted | Sides, levels, two weight views, censoring on both sides, needed margin, no pooled label; dry runs disclosed |
| RT-06 | Stage A can't run as described | Accepted | Cases 16 to 25, entry convention, tolerance from the reciprocal pairs, exact-Fresnel test |
| RT-07 | Stage C has no tabulated measured loss | Accepted | Dropped |
| RT-08 | E4 supply and power | Accepted | 50 rows on 38 paths; not recommended; conditions listed |
| RT-09 | Statements stronger than their sources | Accepted | Sections 1, 4 and 6 reworded |
| RT-10 | A2's lines and formula | Accepted | A2 |
| RT-11 | Rule and section mismatches | Accepted | E1 uses the protocol's wording; section 10 lists every limit; the 39-path gate is gone with E3 |
| RT-12 | Source slips | Accepted | S3, S5, S6, S10, S13 |

No finding was rejected. Two of the review's hardest questions (what C
should depend on, and why keep the cascade) aren't answered by any
experiment here; section 7 records them.

## Sources

- NTIA TR-26-580: <https://its.ntia.gov/publications/details?pub=4564>
- NTIA TR-81-86, TR-83-124, TR-82-108:
  <https://www.its.ntia.gov/publications/details?pub=2075>,
  <https://its.ntia.gov/publications/details?pub=2125>,
  <https://its.ntia.gov/publications/details?pub=2099>
- OT/TRER 16: <https://its.ntia.gov/publications/details?pub=1936>
- NTIA TM-26-583: <https://www.its.ntia.gov/publications/details?pub=4634>
- ITU-R P.1812-8:
  <https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.1812-8-202509-I!!PDF-E.pdf>
- ITU-R P.2108: <https://www.itu.int/rec/R-REC-P.2108/en>
- ITU-R P.526-11:
  <https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.526-11-200910-S!!PDF-E.pdf>
- ITU-R CACE/1157:
  <https://www.itu.int/dms_pub/itu-r/md/00/cace/cir/R00-CACE-CIR-1157!!PDF-S.pdf>
- arXiv:2501.11708: <https://arxiv.org/abs/2501.11708>
- ITS legacy data: <https://its.ntia.gov/data/legacy-radio-propagation-data/>
- USGS woodland collection:
  <https://data.usgs.gov/datacatalog/data/USGS:ea931b2b-ad6c-4ad3-bec7-e991b0081106>
- arXiv:2306.06342: <https://arxiv.org/abs/2306.06342>
- Repo records: `results/results.tsv`, `results/batch_stability.tsv`,
  `experiments/batches/B18.md`, `B35.md`, `B38.md`, `B39.md`,
  `experiments/LOG.md`, `experiments/proposals/phase_plan_rev3.md` to
  `phase_plan_rev6.md`, `what_paid_off_rev1.md`,
  `experiments/707-cascaded-isolated-clutter-at-r/summary.txt`,
  `experiments/708-deygout-isolated-clutter-at-r/summary.txt`.
