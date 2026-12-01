## 4. Results

Written by `experiments/D40-vogler-three/d40_analysis_rev1.py`. Per-row values: `d_rows_rev1.csv`.

### Checks

- Tests: `test_vogler_three_rev1` 7 of 7 and `test_diffraction_rev1` 49 of 49 pass (MATLAB R2025b), after the amendment in section 5.
- Geometry: the cascade rebuilt from each row's profile reproduces the archived `Lba_C2` and edge indices on all 1124 rows (`d40_geometry_rev1.py`).
- Coverage: 1124 of 1124 rows have a finite Vogler loss.
- Independent implementation: MATLAB and Python agree within 3.43e-11 dB on all 500 three-edge rows (limit 0.05 dB).

### Stage B

| Population | Rows | Paths | Mean D_U (dB) | 95 % interval | Label | Mean T·C (dB) | Mean D with C (dB) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Deciding: R1, three active edges** | 411 | 20 | +1.23 | -0.10 to +2.87 | Unresolved | 7.88 | +9.11 |
| R1, three edges, both weights 1 | 159 | 6 | +2.99 | +1.06 to +5.96 | Sum over | 10.79 | +13.78 |
| R1, three edges, a weight below 1 | 252 | 18 | +0.12 | -0.63 to +1.00 | Unresolved | 6.04 | +6.16 |
| Confirmation (not blind): R1, two active edges | 569 | 25 | -0.14 | -0.60 to +0.34 | Agree | 7.06 | +6.92 |
| VA, two active edges | 55 | 30 | +0.21 | -0.10 to +0.62 | Agree | 5.54 | +5.75 |
| VA, three active edges | 89 | 43 | +1.03 | +0.50 to +1.55 | Unresolved | 5.95 | +6.99 |

**Outcome (deciding population, 411 rows on 20 paths): Unresolved.** Mean D_U +1.23 dB, 95 % interval -0.10 to +2.87 dB against the ±1 dB margin.

Labels on the other lines use the same rule but decide nothing. `D with C` = `Lba_C2` − L_V; `Lba_C2` − `Lba_U` = T·C by construction, so that column is D_U plus T·C and is not separate evidence.

### Stage A: NTIA TR-26-580 cases 16 to 25 (1500 MHz; no label)

| Case | Edges | Vogler, Table 17 | Vogler, repo | Cascade with C | Cascade without C | Deygout repo / Table 17 | Epstein-Peterson repo / Table 17 | Bullington |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | 3 | 17.543 | 17.543 | 19.90 | 12.12 | 20.06 / 23.00 | 15.91 / 21.58 | 19.20 |
| 17 | 3 | 23.227 | 23.227 | 28.19 | 19.54 | 22.49 / 28.77 | 20.50 / 25.82 | 24.78 |
| 18 | 3 | 96.896 | 96.896 | 85.29 | 75.07 | 75.11 / 100.97 | 73.33 / 94.26 | 55.04 |
| 19 | 3 | 40.549 | 40.549 | 44.85 | 35.21 | 35.76 / 45.62 | 34.10 / 39.93 | 34.71 |
| 20 | 3 | 24.380 | 24.380 | 29.70 | 20.93 | 22.98 / 29.92 | 21.43 / 26.70 | 25.68 |
| 21 | 2 | 13.991 | 13.991 | 18.97 | 11.20 | 19.88 / 16.11 | 15.37 / 15.37 | 18.09 |
| 22 | 2 | 18.626 | 18.626 | 27.98 | 19.33 | 22.08 / 20.85 | 19.35 / 19.35 | 23.14 |
| 23 | 2 | 71.448 | 71.448 | 83.46 | 73.25 | 73.29 / 73.29 | 70.52 / 70.52 | 53.22 |
| 24 | 2 | 32.244 | 32.244 | 43.44 | 33.80 | 34.31 / 34.31 | 31.76 / 31.76 | 32.86 |
| 25 | 2 | 19.558 | 19.558 | 29.41 | 20.64 | 22.52 / 21.79 | 20.17 / 20.17 | 23.99 |

- The repo's Vogler functions reproduce Table 17 within 0.0004 dB on all 10 cases.
- The repo's Epstein-Peterson matches Table 17 within 0.0005 dB on the two-edge cases 21 to 25, which checks the entry convention.
- The repo's Deygout matches Table 17 within 0.01 dB only on cases 23, 24: it always takes the principal edge plus the highest point on each side (on two-edge cases that can be a valley sample) and doesn't recurse, while the report's Deygout uses every edge.
- Cascade without C minus Table 17 Vogler: -21.8 to -3.4 dB on the three-edge cases 16 to 20, -2.8 to +1.8 dB on the two-edge cases 21 to 25. On these idealized cases the isolation weights depend on the valley samples the entry convention adds, so Stage A doesn't transfer to terrain rows.

