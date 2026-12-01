# Next experiments, rev 1: after B39 and B35

Planner: Claude Fable 5.2, 2026-12-01, for Nick. Status: proposal only. No
model edit, no model run, no scored run and no lockbox data went into this
file. `best` stays 707 and k stays 9. Nothing here is registered: each
experiment needs its own batch file in `experiments/batches/` before it
runs, and the decisions in section 8 are Nick's.

Read for this plan: CLAUDE.md, FRAMEWORK.md, program.md, phase plans rev 5
and rev 6, `what_paid_off_rev1.md`, the data proposal, the post-B32 and
post-B34 proposals, the headroom map, `results/results.tsv`,
`results/batch_stability.tsv`, B35, B38 and B39, and write-up draft rev 2.

## 1. Where this starts

- The scored search on the frozen inputs is stopped (Nick, 2026-11-28).
  This plan doesn't reopen it. None of its four experiments is a scored
  run. E3 ends at a screen, and a scored run after it would need Nick to
  lift the stop for that one candidate.
- Two findings are left without a physics explanation:
  - **R1, too much loss.** On B36's R1 rows (1,427 rows on 29 paths, one
    receiver site) the cascade's secondary edges add +2.25 dB (+1.08 to
    +3.66), and +9.68 dB on that stratum's diffraction-mode rows (B38 D38a,
    model only). B39 found the edges are separate obstacles, so the code
    has no defect. B39 lists a comparison with a multiple-obstacle
    reference under "Not done".
  - **R2, missing loss.** On R2's siting-O uncensored rows (2,328 rows on
    39 paths) 707's error falls as canopy reaches into the first Fresnel
    zone: slope −102.1 dB per unit of overlap q (−159.1 to −58.1), B39
    D39b. The other three sites aren't resolved, so this is a one-site
    lead.
- No independent score exists. R4 is used (B35, outcome C at the tower
  top). The Tier B run is still Nick's to make.

## 2. What the search found

"Read" says how far the source was opened in this session. Every item was
read through a fetch tool's summary, not page by page, so each needs a
page-level read before a batch cites an equation, a table value or a page.

| ID | Source | What it adds | Read |
| --- | --- | --- | --- |
| S1 | DeMinco, McKenna and Johnk, *A Comparative Analysis of Multiple Knife-Edge Diffraction Methods*, NTIA TR-26-580, October 2025, <https://doi.org/10.70220/hlmdk1sf> | Vogler's multiple knife-edge loss as the reference for Bullington, Epstein-Peterson, Deygout and Giovaneli, up to six edges; 50 test cases with Vogler values (Tables 12, 13, 17 and 18); comparisons with measured paths (section 6, Tables 19 to 24); a selection measure, the Fresnel transition function product (FTFP). The report recommends no single method and judges Bullington unsuitable for general use. The repo has used Table 17 cases 21 to 25 (B16). | First 200,000 of 234,725 characters |
| S2 | Vogler, NTIA TR-81-86 (1981), TR-83-124 (1983) and TR-82-108 (1982) | The attenuation function, its Fresnel-Kirchhoff derivation, and a comparison with observed loss. TR-82-108's abstract says the knife-edge predictions tend to overestimate received signal. | Abstracts; TR-83-124 sections 2 and 3 are already coded for N = 2 (`itm_variant/vogler_two_screen_rev1.m`) |
| S3 | Nguyen and others, "On the proof of recursive Vogler algorithm for multiple knife-edge diffraction", IEEE Trans. Antennas Propag. | A derivation of Vogler's recursive series, for an N-edge solver | Abstract only; year and volume TODO |
| S4 | Longley, Reasoner and Fuller, OT/TRER 16 (1971), <https://its.ntia.gov/publications/download/OT-TRER-16.pdf> | Table 2 lists antenna heights above ground (HTG, HRG, in m) for each path (column key, pages 3 and 4). Table 1 lists coordinates. Neither the text nor the column keys give polarization. | First 100,000 of 440,609 characters; the tables themselves weren't reached |
| S5 | McCullough and others, *Propagation Analysis of Signal of Opportunity Measurements in Green Bank*, NTIA TM-26-583, August 2026, <https://doi.org/10.70220/k170rc50> | 169.5375 MHz, fixed transmitters, a calibrated vehicle receiver, forested mountains. ITM predicted too little loss, by a median of about 13 dB. The authors attribute this mainly to foliage and to terrain diffraction beyond ITM's double knife edge. | Publication page only; the PDF couldn't be fetched. No data link on the page. |
| S6 | Recommendation ITU-R P.1812-8 (09/2025) | A revision newer than the P.1812-7 the repo cites. Section 3.2.1 with Table 2 (representative clutter heights, 15 m for trees and forest; first and last points stay at terrain height), section 3.2.2 (surface-height profiles; spacing under about 10 m may overestimate loss, over about 50 m gives no benefit over 3.2.1), delta-Bullington in section 4.3, smooth surface in section 5.6. The summary found no statement of what changed from P.1812-7. | Fetch summary |
| S7 | ITU-R Administrative Circular CACE/1157 (5 September 2025) | The 2025 approvals in Study Group 3: P.1812-8, P.2001-6, P.617-6 and P.530-19 among 13 revisions. P.452, P.526, P.833 and P.2108 aren't in the list. | Read (Spanish text) |
| S8 | "Estimating Rural Path Loss with ITU-R P.1812-7: Impact of Geospatial Inputs", arXiv:2501.11708 | Canopy-height data as a P.1812 section 3.2.2 surface profile, tested on Canadian and UK sets. The result is mixed: it helped for receivers at 10 to 16 m at 100 m spacing and didn't reliably beat the class default of 15 m for low receivers. Phase plan rev 3 already cites this result. | arXiv page summary |
| S9 | Recommendation ITU-R P.833-10 (09/2021), section 2.1, eq. (1) | Excess loss for one terminal in woodland. Already coded and closed (B17, `path_vegetation_rev1.m`). | Search extract; repo code |
| S10 | ITS legacy radio propagation data page | The five data sets on the page are all in the repo already (Phase 2 and long-term) or in Tier B (Phase 1, low antenna). No new in-range set. | Read |
| S11 | USGS Historical Topographic Map Collection, and "USGS Land Cover - Woodland Downloadable Data Collection" | Scanned 1:24,000 quadrangles carry a woodland tint flag in their metadata. The woodland collection is a public product "depicting woodland on topographic maps", dated 1970 to 2012; its source map dates aren't stated on the metadata page. | Metadata pages only |
| S12 | Lee, Barber and Willett, "Distribution-free inference with hierarchical data", arXiv:2306.06342; Dunn, Wasserman and Ramdas (2022), cited there | Prediction intervals when data come in groups (here: rows in paths in sites). The guarantees need many exchangeable groups. | Abstract only |
| S13 | ITS mid-band clutter measurements (ISART 2024 tutorial; Kozma and Cotton, EuCAP 2023) | Five public 3.5 GHz clutter data sets. They're Tier C: a 707 without a calibrated clutter model can't be tested on them. | Search results only; the repositories couldn't be opened from this session |
| S14 | Ofcom, "UK radiowave propagation measurement data for frequencies below 6 GHz" (2019) | Unchanged from data proposal item D2: public, six frequencies, needs a human check on Ofcom's site. | Search results only |

Not found: a public release of the Green Bank data, a new revision of
P.452, P.526, P.833 or P.2108 since the ones the repo cites, or any public
in-range measurement set that the repo or Tier B doesn't already hold.

## 3. Assumptions checked against the code and the data

Checked on main at 1735ffa, 2026-12-01.

| # | Assumption | Check |
| --- | --- | --- |
| A1 | 707's diffraction term is A_ref = L_ba + max(A_s − L_bs, 0), with L_ba the multi-edge loss on the actual profile | `itm_variant/itm_p2p_core_exp.m` lines 978, 990 and 1016 |
| A2 | The cascade is L = J(ν_p) + T [J(ν_t) + J(ν_r) + C], C = 10 + 0.04 D (D in km), T = 1 − exp(−J(ν_p)/6), so it uses at most three edges | `itm_variant/multi_edge_diffraction_rev1.m` header lines 80 and 81; code lines 235 to 239 |
| A3 | The three edges, their ν and their isolation weights are exported per row, report-only | `itm_p2p_core_exp.m` line 1033; `experiments/D39-secondary-edges-canopy/edges_rev2.csv` (12,570 rows, `%.17g`) |
| A4 | A two-screen Vogler function exists and is tested | `itm_variant/vogler_two_screen_rev1.m`; `itm_variant/tests/test_diffraction_rev1.m` |
| A5 | Rows with two or three active edges (weight above zero) among siting-O uncensored rows | Counted from `edges_rev2.csv`: R1 2,092 of 3,481; R2 1,279 of 2,328; R3 1,462 of 5,149; VA 1,013 of 1,612 |
| A6 | Archived per-row predictions exist for 707, stock and the Bullington arm | `experiments/707r-rescore-screen36/`, `R03-delta-bullington-clutter-at-r/`: `predictions_phase2.csv` (link, set, censored, measured, ITM, variant) and `predictions_longterm.csv` |
| A7 | Phase 2 folds are the four sites; long-term folds are five groups of receiver sites | `data/build_links_rev1.m` line 184; 548 long-term rows in folds of 109 or 110 |
| A8 | Rows and paths by site | From `data/links/phase2_links_rev1.csv`: R1 4,489 uncensored and 280 censored on 59 paths; R2 2,560 and 1,184 on 45; R3 5,149 and 0 on 57; VA 2,562 and 581 on 354 |
| A9 | 376 long-term rows are dropped for a missing antenna height | `data/links/longterm_dropped_rev1.csv`; filter order in `data/private/lt_read.m` lines 74 to 81 |
| A10 | **Recovering the heights alone recovers almost nothing.** The height test runs before the polarization, coordinate and over-sea tests. Of the 376 rows, only 4 pass every later test. Another 58 fail only because the archive gives no polarization. The rest have no coordinates or are over sea. | Counted from `data/raw/longterm.zip` with the builder's own parse, metadata only: 62 rows on 48 paths, none of which has a profile yet; 17 rows at 1 GHz and above; 22 rows in the US, 13 in France, 12 in Germany |

A10 corrects FRAMEWORK.md's TODO ("376 rows ... would recover data") and
phase plan rev 3's "up to 69 % more long-term rows". The ceiling is 62 rows
(11 %), and 4 rows without a rule for unknown polarization. The quantile
values of those rows weren't read; "no median" and the distance test
(`lt_read.m`) may remove more.

## 4. Experiments, ranked

Rank is by what a result would change, then by cost. Batch numbers are
placeholders.

### E1 (B40). A Vogler reference for the cascade's secondary edges

- **Question.** On the same edges 707 picks, is the cascade's loss the
  loss of the coupled knife-edge field, or does its arithmetic add loss
  the field doesn't have?
- **Physics and source.** Vogler's multiple knife-edge attenuation
  function (S2), which NTIA uses as the reference for the graphical
  methods (S1). The cascade is ITU-R P.526-11 section 4.4.2 with the
  isolation weights of P.526-16 section 2.5 (A2).
- **Nearest closed attempts, and the difference.** B16a used the N = 2
  function on one path (R2-020) to locate the principal-edge jump. B37 to
  B39 split the cascade into parts but had no reference: the PE failed its
  wide-angle test (B37). Knife edges in free space need no terrain
  transformation, which is what failed there. Phase plan rev 5 closed the
  multi-edge family for scored candidates. E1 scores nothing; it asks
  whether R1's excess is arithmetic or physics.
- **Stage A, published cases, no new solver.** Run the cascade arithmetic,
  Bullington, Deygout and Epstein-Peterson (all already in
  `multi_edge_diffraction_rev1.m`) on TR-26-580's 50 cases and compare
  with its tabulated Vogler values. Population: 50 published cases, up to
  six edges, examples at 1500 MHz. Check first: reproduce the report's own
  Epstein-Peterson and Deygout values on at least five cases to 0.1 dB, to
  show the geometry is entered the way the report means it.
- **Stage B, development edges, model only.** Write a three-edge Vogler
  function. Tests are committed first and fail before the code exists:
  N = 1 equals J(ν); N = 2 equals `vogler_two_screen_rev1` to 1e-6 dB;
  three-edge cases from TR-26-580 Tables 17 and 18 to 0.1 dB; reversal;
  an edge far below the ray leaves the loss unchanged. Then compute
  D = L_ba(cascade) − L(Vogler on the same active edges) per row.
  - Deciding population: B36's R1 rows with two or three active edges
    (a subset of the 1,427 rows on 29 paths; the count is fixed in the
    batch before any D is computed).
  - Reported beside it, each on its own: R2, R3 and VA siting-O
    uncensored rows with two or three active edges (A5).
- **Stage C, published measured paths, one shot.** TR-26-580 section 6
  tabulates geometry and measured loss for multi-edge paths (Deygout's 10
  paths at 160 to 2450 MHz; 63rd Street in Boulder, six edges, 183 to
  2260 MHz; Table Mountain, four edges). Predictions from the cascade,
  Bullington and the three-edge Vogler are committed with a hash before a
  measured value is read. Population: about 13 paths; n is small and the
  result is descriptive. The fetch summary in this session reported error
  ranges of the report's methods, not measured values.
- **Draft rule for Stage B** (95 % interval over paths, seed fixed in the
  batch; 1 dB margin as in the post-B32 protocol):

  | Outcome | Condition on the deciding population |
  | --- | --- |
  | Cascade over | Mean D ≥ +1 dB and the interval excludes 0 |
  | Cascade under | Mean D ≤ −1 dB and the interval excludes 0 |
  | Agree | The whole interval lies inside ±1 dB |
  | Unresolved | Anything else |

- **What each outcome changes.**
  - Cascade over: the R1 excess is at least partly arithmetic. A sourced
    alternative then exists (the coupled loss itself, or the TR-26-580
    method that tracks it). The next step is a model-only delta for every
    row and the history-matching screen, not a scored run.
  - Agree or cascade under: the secondary-edge loss is what knife-edge
    theory gives. The R1 over-prediction then lies outside the multi-edge
    step, and the family closes with a physics reference instead of a
    list of failed candidates.
  - Unresolved: reported as such; no follow-up.
- **Falsifier of the planner's reading.** The planner expects "cascade
  over", because R1's secondary edges sit near grazing (ν around −0.4 in
  `edges_rev2.csv`) and S1 reports that independent sums overstate the
  loss of grazing edges. "Agree" falsifies that.
- **Limits.** Knife edges aren't terrain: Vogler's function is a reference
  for the arithmetic, not for the ground. Agreement with Vogler isn't
  agreement with measurement (S2: knife-edge predictions tend to give too
  little loss). The deciding population is one receiver site.
- **Cost and approvals.** New code in `itm_variant/` (a function, not
  wired into the model) and `experiments/`. MATLAB batch job on the Mac.
  No approval needed beyond a registered batch.
- **Prior.** Cascade over 55 %, agree 30 %, unresolved 10 %, cascade
  under 5 %.

### E2 (B41). The margin a user needs, tested at a site the margin never saw

- **Question.** If someone uses 707 or stock ITM at a new site, what
  margin covers 80 % and 90 % of measured losses, and does that margin
  hold?
- **Why.** The composite is an RMS on four sites. A spectrum analysis
  uses a prediction plus a margin, and nobody has checked what margin
  either model needs or whether it transfers between sites.
- **Method.** Archived residuals only (A6); no model run. For each
  Phase 2 site in turn, take the residual quantiles from the other three
  sites, with every path weighted equally, and apply them to the held-out
  site. Report achieved coverage on each side and the interval width, for
  707 and for stock. Repeat on the long-term rows at 50 % of time by fold
  (A7). Grouped-data inference is S12.
- **Censored rows.** A censored row is a lower bound on loss. On each
  side it counts as covered, violated or unknown, and coverage is reported
  as a pair of bounds. Nothing is imputed.
- **Draft rule, per model.** "Transfers" if achieved coverage is within
  10 points of nominal at all four held-out sites, counting unknowns both
  ways. "Doesn't transfer" otherwise, naming the sites. If the two bounds
  straddle the limit at a site, that site is "not determined" and the
  model's label is "not determined" unless another site already fails.
  707 against stock: the paired difference in width at equal nominal
  coverage, by held-out site, with no pooled number.
- **Limits.** Four sites give four tests per model, so this is
  descriptive. S12's guarantees don't apply with three calibration
  groups, and none is claimed. Phase 2 is development data that many
  batches have read, and 707 was selected on it, so 707's margin here is
  optimistic. The margin is for these antenna heights, frequencies and
  terrain types.
- **Decision it changes.** How the write-up states usable accuracy, and
  whether "707 is 3.5 dB better on the composite" also means a narrower
  margin at an unseen site. Results leave the repo only after Nick's
  read.
- **Cost and approvals.** One Python script on archived files. None.
- **Prior.** Neither model transfers at R2 (70 %). 707's 90 % width is
  narrower than stock's at three or more held-out sites (60 %).

### E3 (B42). The R2 canopy lead: a date gate, one published form, a screen

- **Question.** Can the one-site association in B39 be turned into a
  sourced term that survives the screen, or should the lead close?
- **Gate G1, canopy date (data only).** LANDFIRE EVH is from 2016; Phase 2
  was measured in 1965 to 1967 (S10). Compare woodland presence in each R2 path's
  first-Fresnel footprint between a 1960s map source (S11) and EVH.
  Population: R2's 39 siting-O paths. Draft rule: if the woodland state
  differs on more than 20 % of footprint samples for more than a quarter
  of the paths, the canopy input is "not dated" and E3 stops there, with
  the lead closed as untestable on these inputs. If no 1960s source
  covers at least 30 of the 39 paths, the gate result is "no source" and
  E3 also stops. Otherwise it proceeds.
- **Stage 2, model only.** One form: a surface-height profile, ITU-R
  P.1812-8 section 3.2.2 (S6), with EVH canopy height added to the
  terrain at interior points in the cascade's actual-profile term only
  (A1). Terminals stay at terrain height, as section 3.2.1 says for the
  first and last points.
- **Nearest closed attempts, and the difference.** 1806 put 15 m on every
  NLCD woodland sample (the section 3.2.1 form) and was CERTAIN_HARM at
  the screen. B17 applied P.833-10 eq. (1) along the terminal rays and
  was CERTAIN_HARM. B30 used EVH near the terminals only. This form uses
  the mapped height, zero where EVH has no trees, along the whole path.
  S8 tested the same form elsewhere with mixed results, so it's a real
  test with a low prior.
- **Draft rule.** Run the history-matching screen on the model-only
  deltas. CANNOT_PASS or CERTAIN_HARM closes the lead. NOT_RULED_OUT goes
  to Nick as a request to lift the stop for one scored run, with k raised
  by one. A second check is reported beside the verdict: on R2 rows, the
  slope of 707's error against the form's added loss, with the interval
  over paths (supportive if the interval lies between −1.5 and −0.5; the
  screen decides either way).
- **Falsifier.** CERTAIN_HARM at R1, where forest covers 18 % of profile
  samples and 707 already predicts too much loss.
- **Outside context, not evidence for this data.** S5 reports ITM short
  by a median of about 13 dB in forested mountains at 169.5 MHz.
- **Cost and approvals.** G1 needs a small data addition under
  `experiments/` (as D30's EVH was), so it needs Nick's approval. Any
  scored run needs the stop lifted.
- **Prior.** G1 passes 50 %. Given a pass, NOT_RULED_OUT 30 %. A keep,
  given both, under 30 %. Overall under 5 %.

### E4 (B43). The dropped long-term rows as a small one-shot validation set

- **Question.** Does 707's long-term level and shape hold on rows no
  batch has scored?
- **Supply (A10).** At most 62 rows on 48 new paths, and only if OT/TRER
  16 Table 2 lists heights for them (S4). 58 of the 62 have no
  polarization in the archive or the report.
- **Stage 0, metadata only.** Read HTG and HRG from Table 2 for the 62
  rows. Match a table row to an archive row only when path number,
  frequency and distance agree uniquely; an ambiguous match is dropped
  and counted. A second reader checks every value.
- **Stage 1, model only.** Build the 48 profiles the way the long-term
  profiles were built (`data/SOURCES.md`), stored under `experiments/`.
  Run stock ITM with H and with V. A row is eligible if the two differ by
  less than 0.5 dB at every scored percentage; the rule uses no measured
  value. Apply D01's screen rule (record says line of sight, profile
  blocks the ray) as the frozen set does.
- **Stop rule.** Fewer than 30 eligible rows or fewer than 20 paths:
  close as "not recoverable" and correct FRAMEWORK.md's TODO by PR.
- **Stage 2, one shot.** Predictions for stock, 707 and R03 are committed
  with a hash before a quantile is read. Level and shape as `score_rev1`
  defines them, paired over paths. Draft rule on the level difference
  707 − stock: A (707 better, interval excludes 0), B (stock better,
  interval excludes 0), C (interval includes 0). The 707 − R03 contrast
  is reported beside it, because the two differ by 4.1 dB on the
  development rows (19.1 against 15.0).
- **Limits.** Same era and archive as the development rows, and ITM's
  time variability was drawn from this data family, so it's an in-family
  check. Unknown polarization is handled by a model rule, which a reader
  may not accept. 48 paths can resolve only a large difference; the batch
  must first estimate, from 48-path subsamples of the 325 development
  paths, what difference it could resolve.
- **Cost and approvals.** Hand digitizing with a second check, 48 terrain
  builds on the Mac, and it spends the set. Nick's approval.
- **Prior.** Fewer than 30 eligible rows 45 %. If it runs: C 50 %, A
  40 %, B 10 %.

## 5. Source reads that come first

Each is one reading task with a yes or no result, and none needs approval.

| Read | Feeds | Result that matters |
| --- | --- | --- |
| R-a: TR-26-580 at page level: sections 3.1, 3.3, 5 and 6, Tables 12, 13 and 17 to 24 | E1 | Whether the case geometry can be entered exactly, and whether the measured-path tables give loss per frequency |
| R-b: P.1812-8 against P.1812-7, sections 3.2, 4.3 and 5.6 | E3 | Changed or unchanged. Phase plan rev 5 lists a new P.1812 surface as evidence that would reopen R1 (B21). |
| R-c: TM-26-583 in full, in the built-in browser | E3, section 7 | Whether the data is released, and how the authors separate foliage from diffraction |
| R-d: OT/TRER 16 Table 2, a sample of 10 of the 62 rows, heights only | E4 | Whether the heights are listed at all. If not, E4 closes at no cost. |

## 6. Considered and excluded

| Idea | Why not |
| --- | --- |
| P.833-10 eq. (1) applied to path segments whose Fresnel zone meets canopy | Section 2.1 is for a terminal inside woodland. Using it mid-path would name a source for something the source doesn't say (CLAUDE.md, naming rule). B17's form of it was CERTAIN_HARM. |
| Giovaneli, or the FTFP selector, as a scored candidate now | The multi-edge family is closed for scored candidates (rev 5) and the stop stands. E1 decides first whether the arithmetic is the problem at all. |
| An N-edge Vogler solver for up to six edges | The cascade uses three edges (A2). Stage A covers more edges with published values. Only worth building if E1 returns "cascade over". |
| Recovering the 376 long-term rows as development data | A10: the ceiling is 62 rows, and adding them would change the composite's definition. E4 uses them once instead. |
| ITS mid-band clutter sets (S13), Ofcom (S14), Green Bank (S5) as outside tests now | Tier C sets need a clutter model 707 doesn't have; Ofcom waits on a human check; no Green Bank data link was found. Kept on the watch list in section 7. |
| A seasonal or leaf-state term | R4's visits (B35 E3) and OT 75-74's periods (B33) show shifts, but Phase 2's link table has no date, and B34 closed the period contrasts as not identifiable. |
| Another PE reference | Stopped at the wide-angle terrain test (B37). E1's reference needs no terrain transformation. |
| More calibration of 707's constants, troposcatter or time-variability swaps | Closed: B28, B29, 1301, 1901, B13 to B15. |

## 7. Order, gates and watch list

```text
R-a ──> E1 Stage A ──> E1 Stage B ──> (over?) ──> deltas + screen ──> Nick
                   └─> E1 Stage C (after predictions are hashed)
E2 (independent; archived files only)
R-b, R-c ──> E3 G1 (Nick approves the data) ──> Stage 2 ──> screen ──> Nick
R-d ──> E4 Stage 0 (Nick approves) ──> Stage 1 ──> stop rule ──> Stage 2
```

E1 and E2 share no data and can run in parallel. Stop condition for the
set: every experiment has reached an outcome its rule names, or a gate
has closed it.

Watch list (no action until something changes): a public release of the
Green Bank measurements (S5); the Ofcom human check (S14); a revision of
P.452, P.526, P.833 or P.2108.

## 8. Decisions for Nick

1. **Run E1 and E2?** Neither needs data, a scored run or the lockbox.
   Recommended: yes, E1 first.
2. **E3's gate G1:** approve a 1960s woodland source under
   `experiments/`? Recommended: only after R-b and R-c, and only if you
   would consider lifting the stop for one candidate. If not, close the
   canopy lead now.
3. **E4:** approve spending the dropped long-term rows as a one-shot
   set? Recommended: decide after R-d. The planner's view is that 62 rows
   at most is a small return for the digitizing, and that FRAMEWORK.md's
   TODO should be corrected either way.
4. **Tier B.** Still the strongest test of transfer, and still yours to
   run.

## 9. Not done

- No experiment was run and no measured value was read. A10 read row
  metadata of dropped long-term rows (heights, polarization, coordinates,
  frequency, distance), not their quantiles.
- Every source in section 2 was read through a fetch summary. TR-26-580's
  last 34,725 characters, OT/TRER 16's tables, TM-26-583's PDF and the
  mid-band clutter repositories weren't opened.
- The priors are judgments, not computed numbers.
- E2's 10-point limit, E3's 20 % and one-quarter limits, E4's 0.5 dB and
  30-row limits and the 1 dB margin are planner-chosen. Each batch must
  list them as such.
- TR-26-580's Stage C tables may not give what Stage C needs; R-a
  settles that.
- Whether the woodland sources cover R2's quadrangles in a 1960s edition
  wasn't checked.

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
- ITU-R CACE/1157:
  <https://www.itu.int/dms_pub/itu-r/md/00/cace/cir/R00-CACE-CIR-1157!!PDF-S.pdf>
- arXiv:2501.11708: <https://arxiv.org/abs/2501.11708>
- ITU-R P.833-10:
  <https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.833-10-202109-I!!PDF-E.pdf>
- ITS legacy data: <https://its.ntia.gov/data/legacy-radio-propagation-data/>
- USGS woodland collection:
  <https://data.usgs.gov/datacatalog/data/USGS:ea931b2b-ad6c-4ad3-bec7-e991b0081106>
- arXiv:2306.06342: <https://arxiv.org/abs/2306.06342>
- Repo records: `results/results.tsv`, `results/batch_stability.tsv`,
  `experiments/batches/B35.md`, `B38.md`, `B39.md`,
  `experiments/proposals/phase_plan_rev5.md`, `phase_plan_rev6.md`,
  `what_paid_off_rev1.md`, `headroom_map_rev1.md`.
