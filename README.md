# ITM_ai_experiment

A sandbox for testing changes to the Irregular Terrain Model (ITM,
Longley-Rice) against measured propagation loss. An AI agent proposes
physically justified changes to a copy of the MATLAB ITM and keeps only the
ones that reduce error on held-out measurement sites.

## Status (2026-12-01)

The scored search is stopped. Nick accepted the stop on 2026-11-28 (phase
plan rev 6, decision 2).

- 38 candidates were scored. One was kept: **707**, which cuts the
  composite error from 16.0 to 12.5 dB.
- B30 to B39 were diagnostics. They found where 707's remaining error
  sits, but no change worth scoring.
- B35 then used ITS Phase 2's grove site (R4) as a last outside check. At
  the tower top, 707 was no better than stock ITM (outcome C).

Read these first:

- [experiments/writeup/writeup_draft_rev2.md](experiments/writeup/writeup_draft_rev2.md):
  the draft write-up of the whole experiment. It's a draft for Nick's read
  and hasn't been released.
- [experiments/proposals/what_paid_off_rev1.md](experiments/proposals/what_paid_off_rev1.md):
  what worked, what didn't, and the two leads left.
- [experiments/proposals/phase_plan_rev6.md](experiments/proposals/phase_plan_rev6.md):
  the current plan, and the decisions it put to Nick.

## Measured data

All public, from the
[ITS legacy radio propagation data](https://its.ntia.gov/data/legacy-radio-propagation-data/)
unless noted. FRAMEWORK.md (Data) has the full description.

| Set | What it is | Use here |
| --- | --- | --- |
| ITS Phase 2 spot measurements (1965–1967) | 426 paths at four sites (R1, R2, R3 in Colorado; VA in Virginia), 76 to 9190 MHz, receivers 1 to 15 m, horizontal polarization, surveyed profiles. 14,760 uncensored results; 2,045 censored results kept as lower bounds. | Development set: the Phase 2 score at 50 % of time, and most diagnostics |
| ITS long-term time distributions (1944–1969; OT/TRER 16, 1971) | 548 hourly-median distributions on 325 paths in the US and abroad, 40 MHz to 10 GHz, 10 to 1000 km. Profiles sampled at 30 m from USGS 3DEP (US) and Copernicus (elsewhere). | Development set: long-term level and shape scores |
| ITS Phase 2 site R4 (OT/TRER 19) | A receiver in an 18 m grove, 36 paths, 230 to 9190 MHz, receiver heights 1 to 24 m, leaves on and off. No profiles in the archive; sampled at 30 m. | Outside check, used once (B35, 2026-11-28); now development data |
| OT 75-74 sensor paths | Hunter Liggett, Graham and Eglin; 172.5 and 410.5 MHz; terminals near the ground (0.35 m transmitter; 10, 3 and 0.35 m receivers). | Outside test of height contrasts (B32, B33) |
| Tier B lockbox: ITS Phase 1 VHF, ITS low antenna height (ERL 134), DBSG3 | Other bands, terrains and methods. | Never read by the agent. Nick's working paper has compared models on them, so they're validation sets, not a blind test. |

Every terrain profile is a fixed CSV in `data/profiles/`, listed with its
SHA-256. Inputs are frozen: no change may alter the data to improve a
score. Canopy height along the Phase 2 paths (LANDFIRE 2016 EVH, B30) and
NLCD 2001 land cover are used only in diagnostics. Both postdate the
measurements by decades.

## Documents

- [docs/FLOW.md](docs/FLOW.md): flow diagrams of the system and of one
  experiment.
- [FRAMEWORK.md](FRAMEWORK.md): prior work, data, evaluation protocol,
  change catalog, experiment loop, guardrails, and roadmap.
- [program.md](program.md): the agent's standing instructions.
- [CLAUDE.md](CLAUDE.md): rules and commands for agents working here.
- [docs/LITERATURE_REVIEW.md](docs/LITERATURE_REVIEW.md): harness design,
  and replacement parts for ITM from P.452, P.2001, P.526, and the literature.
- [docs/AGENT_OPTIMIZATION_LITERATURE.md](docs/AGENT_OPTIMIZATION_LITERATURE.md):
  how agents are set up to optimize against a score, and how those loops fail.
- [docs/PUBLICATION_LITERATURE.md](docs/PUBLICATION_LITERATURE.md): could
  this be published; related work outside propagation and on AI with
  propagation models; venues and reporting rules.
- [docs/WORKING_PAPER_FINDINGS.md](docs/WORKING_PAPER_FINDINGS.md): what the
  ITM vs P.2001 vs P.452 working paper says to fix, as ranked hypotheses.
- [docs/PLAN_rev1.md](docs/PLAN_rev1.md): the working plan, stages and gates.
- [results/archive_rev1.txt](results/archive_rev1.txt): Pareto front and
  MAP-Elites cells of every eligible run.
- [docs/INDUSTRY_AGENT_PRACTICES.md](docs/INDUSTRY_AGENT_PRACTICES.md): how
  industry runs agents on self-checking systems (CI/CD, migrations,
  AlphaEvolve, EDA, telecom) and what this repo adopts.
- [experiments/LOG.md](experiments/LOG.md): one entry per experiment.
- [results/results.tsv](results/results.tsv): one row per scored experiment.
- [results/batch_stability.tsv](results/batch_stability.tsv): one row per
  batch, scored or diagnostic.
- [experiments/batches/](experiments/batches/): the registered plan and
  results of each batch (B01 to B39). Every rule was committed before its
  result existed.

Baseline: [nicklasorte/matlab_itm](https://github.com/nicklasorte/matlab_itm),
a port of [NTIA/itm](https://github.com/NTIA/itm) that matches the C++
reference to within 4 × 10⁻¹³ dB.

Scored on ITS Phase 2 spot measurements (50 % time) and ITS long-term time
distributions (1 % to 99 % of time). Runs in MATLAB R2025b.

## How it works

```mermaid
flowchart TB
    subgraph HUMAN["Human-owned (read-only to the agent)"]
        RAW["Raw public data<br/>ITS Phase 2 spot · ITS long-term"]
        BUILD["data/build_links_rev1<br/>links, profiles, splits"]
        BASE["Baseline predictions<br/>ITM 1.4 (matlab_itm @ 9bd6a4e)<br/>P.452 · P.2001 references"]
        EVAL["eval/<br/>run_eval · score · physics battery"]
        PROG["program.md · FRAMEWORK.md<br/>literature reviews"]
        RAW --> BUILD --> BASE
    end

    subgraph AGENT["Agent loop (runs in MATLAB R2025b on Nick's Mac)"]
        PLAN["Planner (Opus or Fable)<br/>writes batch plan BNN.md"]
        PICK["Worker (Haiku) takes next<br/>planned experiment"]
        PLAN --> PICK
        EDIT["Edit itm_variant/<br/>itm_p2p_core_exp · params_exp"]
        RUN["run_eval_rev1(Tag=...)"]
        DEC{"Keep?"}
        KEEP["Merge to best"]
        REV["Revert branch"]
        LOG["experiments/LOG.md<br/>results/results.tsv"]
        PICK --> EDIT --> RUN --> DEC
        DEC -- "yes" --> KEEP --> LOG
        DEC -- "no" --> REV --> LOG
        LOG --> PICK
        LOG -. "batch done" .-> PLAN
    end

    PROG --> PLAN
    BASE --> RUN
    EVAL --> RUN

    subgraph GATE["Checks outside the loop"]
        REVIEW["Every 10 keeps:<br/>independent reviewer agent"]
        LOCK["Lockbox, once per candidate:<br/>ITS Phase 1 · low antenna · DBSG3"]
    end
    KEEP -. "10 kept" .-> REVIEW
    REVIEW -. "survivor" .-> LOCK
```

More detail, including one experiment step by step: [docs/FLOW.md](docs/FLOW.md).

## Baseline

Experiment 000-baseline (RMS error in dB, lower is better; composite is the
mean of the other three):

| Model | Composite | Phase 2 cell-balanced | Long-term level | Long-term shape | Screened composite |
| --- | --- | --- | --- | --- | --- |
| ITM (baseline) | 16.0 | 18.3 | 24.6 | 5.2 | 13.4 |
| P.452 | 14.2 | 14.1 | 18.5 | 9.9 | 12.9 |
| P.2001 | 14.0 | 14.1 | 21.2 | 6.6 | 12.7 |
| ITM, constants refit within the physics and censored gates (R02, the comparator) | 15.9 | 18.3 | 24.4 | 5.1 | 13.3 |
| ITM, constants refit with no gates (R01; fails both gates) | 12.4 | 14.5 | 17.6 | 5.0 | 10.9 |

Phase 2 is 76–9190 MHz on 426 paths (ITM row RMS 16.7 dB). Long-term is
548 distributions on 325 paths worldwide, scored at the same 30 m terrain.
P.452 covers 0.001–50 % of time only, so its long-term scores use fewer
percentages. Censored-bound violations: ITM and R02 28.0 %, R01 55.9 %,
P.452 and P.2001 about 66 %. The screened composite leaves out 14 long-term
rows that the 1971 record calls line of sight but the 30 m profile blocks
(experiment D01); a kept change must improve both composites.

## Result

The one kept change, 707, against stock ITM (RMS error in dB; censored is
the share of censored-bound violations):

| Model | Composite | Phase 2 cell-balanced | Long-term level | Long-term shape | Screened composite | Censored |
| --- | --- | --- | --- | --- | --- | --- |
| ITM (baseline) | 16.0 | 18.3 | 24.6 | 5.2 | 13.4 | 28.0 % |
| 707 (kept) | 12.5 | 13.2 | 19.1 | 5.2 | 11.2 | 22.8 % |

Phase 2 RMS by site, ITM to 707: R1 13.3 to 10.5, R2 28.6 to 18.2, R3 9.0
to 6.8, VA 15.4 to 12.9.

707 is stock ITM with three published parts:

- **Profile-based diffraction:** ITU-R P.452-18's delta construction, eq.
  (38) to (40), with ITU-R P.526-11's cascaded multi-edge loss (section
  4.4.2). It's weighted by edge isolation (ITU-R P.526-16 section 2.5),
  on ITM's own smooth-earth reference. Most of the gain comes from this.
- **A troposcatter-line bound** on that diffraction loss.
- **ITU-R P.2108-2 section 3.1 terminal clutter** (unchanged from P.2108-1) at sites the data codes
  as concealed, with the path computed at the clutter height. This put
  censored violations under the gate, which made the diffraction gain
  keepable.

## What the diagnostics found (B30 to B41, B35)

None of these changed a score.

- **R1:** 707 predicts too much loss on gentle open paths. The
  cascade's secondary edges are mostly separate obstacles that the method
  counts by design (B36 to B39), and their summed loss is close to
  Vogler's exact coupled knife-edge loss on two-edge rows (unresolved on
  three-edge rows, B40). The part with no knife-edge counterpart is
  ITU-R P.526-11's empirical correction C, which run 708 shows R2 needs
  and R1 doesn't. So there's no defect to repair.
- **R2,** where 707's error is largest: paths with tree canopy reaching
  into the first Fresnel zone have more loss than 707 predicts (B38, B39).
  That's one site, and stock ITM shows the same slope. The lead is
  closed: the one sourced form (a canopy surface profile) was already
  rejected as 1806 (Nick, 2026-12-01).
- **R4 grove** (B35, an outside check): at the tower top, 707 was no better
  than stock ITM, and worse at 230 MHz. Inside the grove, ITM's own height
  gain fell about 12 dB short of the measured loss. That comparison is
  descriptive, because 29.5 % of cells were dropped.
- **A 2D parabolic-equation reference** (B36, B37) is valid only on gentle
  paths below 1 GHz. It couldn't be made wide-angle.
- **ITM integer truncation** (B34): stock ITM's effective-height fit
  truncates a distance-over-spacing quotient. That makes its loss depend
  on how the profile spacing is stored, by up to 0.36 dB for ±20 ULP.
- **Margins** (B41): with the margin set on three Phase 2 sites and
  tested on the fourth, 707 needs a smaller margin than stock ITM in 7 of
  16 site, side and level cells and a larger one in 3. Censored rows leave
  many coverage checks undetermined.
- **Process:** a fresh reviewer agent checked every results section and
  changed every one from B36 on.

The remaining option that can add information is Nick's: a Tier B
validation run (the Ofcom data check is still open too).
