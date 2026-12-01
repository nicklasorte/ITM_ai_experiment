## 4. Results

Written by `experiments/D41-margins/d41_margins_rev1.py`. Full table: `margins_rev1.csv`.

### Labels, view P (every path equal)

At 80 %, coverage range at the held-out site (label):

| Model | Side | R1 | R2 | R3 | VA |
| --- | --- | --- | --- | --- | --- |
| 707 | L | 60 to 74 % (not determined) | 55 to 82 % (not determined) | 83 to 91 % (not determined) | 80 to 92 % (not determined) |
| 707 | H | 92 to 100 % (over-covers) | 51 to 87 % (not determined) | 95 to 100 % (over-covers) | 49 to 73 % (not determined) |
| stock | L | 51 to 64 % (under-covers) | 30 to 59 % (under-covers) | 75 to 82 % (within) | 94 to 98 % (over-covers) |
| stock | H | 90 to 99 % (not determined) | 59 to 93 % (not determined) | 95 to 100 % (over-covers) | 36 to 66 % (under-covers) |

At 90 %, coverage range at the held-out site (label):

| Model | Side | R1 | R2 | R3 | VA |
| --- | --- | --- | --- | --- | --- |
| 707 | L | 75 to 88 % (not determined) | 63 to 86 % (not determined) | 94 to 98 % (within) | 91 to 98 % (within) |
| 707 | H | 94 to 100 % (not determined) | 58 to 100 % (not determined) | 99 to 100 % (not determined) | 63 to 100 % (not determined) |
| stock | L | 72 to 84 % (not determined) | 36 to 64 % (under-covers) | 91 to 94 % (within) | 98 to 99 % (within) |
| stock | H | 93 to 100 % (not determined) | 63 to 100 % (not determined) | 100 to 100 % (not determined) | 56 to 100 % (not determined) |

View S (every site equal) gives a different label in 5 of 32 cells.

- 707, held-out R1, 80 %, side H: P over-covers, S not determined
- stock, held-out R1, 80 %, side L: P under-covers, S not determined
- stock, held-out R1, 90 %, side L: P not determined, S within
- stock, held-out R3, 80 %, side L: P within, S over-covers
- stock, held-out VA, 80 %, side H: P under-covers, S not determined

Label counts, view P, out of 16 cells per model (4 sites × 2 sides × 2 levels):

- 707: within 2, under-covers 0, over-covers 2, not determined 12
- stock: within 3, under-covers 4, over-covers 2, not determined 7

### Needed margin at the held-out site (dB, censored rows at bound to +∞)

| Level | Side | Site | 707 | stock | 707 smaller at both ends? |
| --- | --- | --- | --- | --- | --- |
| 80 % | L | R1 | 10.5 to 12.6 | 9.8 to 12.3 | overlap |
| 80 % | L | R2 | 6.3 to 24.6 | 26.5 to 42.2 | yes |
| 80 % | L | R3 | 4.8 | 4.3 | no, larger |
| 80 % | L | VA | 5.3 to 7.3 | 0.3 to 1.4 | no, larger |
| 80 % | H | R1 | 3.3 to 5.0 | 6.1 to 8.2 | yes |
| 80 % | H | R2 | 11.5 to inf | 5.2 to inf | overlap |
| 80 % | H | R3 | 3.4 | 4.4 | yes |
| 80 % | H | VA | 13.4 to 25.9 | 18.1 to 30.0 | overlap |
| 90 % | L | R1 | 15.9 to 18.2 | 16.2 to 20.6 | overlap |
| 90 % | L | R2 | 18.9 to 32.7 | 36.5 to 55.0 | yes |
| 90 % | L | R3 | 8.6 | 8.7 | yes |
| 90 % | L | VA | 10.4 to 12.9 | 4.9 to 6.1 | no, larger |
| 90 % | H | R1 | 6.8 to 10.2 | 10.8 to 16.4 | yes |
| 90 % | H | R2 | 23.1 to inf | 17.7 to inf | overlap |
| 90 % | H | R3 | 7.2 | 9.4 | yes |
| 90 % | H | VA | 21.0 to inf | 26.1 to inf | overlap |

707 needs a smaller margin than stock (ranges separated) in 7 of 16 cells, a larger one in 3, and the ranges overlap in 6.

### Long-term, 50 % of time, fold held out (path weights, no label)

Rows dropped for a NaN value: 0 (707), 0 (stock).

| Model | Level | Fold | Rows | Coverage L | Coverage H |
| --- | --- | --- | --- | --- | --- |
| 707 | 80 % | 1 | 110 | 80 % | 77 % |
| 707 | 90 % | 1 | 110 | 89 % | 87 % |
| 707 | 80 % | 2 | 110 | 76 % | 73 % |
| 707 | 90 % | 2 | 110 | 83 % | 88 % |
| 707 | 80 % | 3 | 110 | 76 % | 79 % |
| 707 | 90 % | 3 | 110 | 95 % | 95 % |
| 707 | 80 % | 4 | 109 | 76 % | 87 % |
| 707 | 90 % | 4 | 109 | 86 % | 94 % |
| 707 | 80 % | 5 | 109 | 88 % | 81 % |
| 707 | 90 % | 5 | 109 | 96 % | 86 % |
| stock | 80 % | 1 | 110 | 81 % | 78 % |
| stock | 90 % | 1 | 110 | 88 % | 89 % |
| stock | 80 % | 2 | 110 | 78 % | 72 % |
| stock | 90 % | 2 | 110 | 86 % | 90 % |
| stock | 80 % | 3 | 110 | 74 % | 82 % |
| stock | 90 % | 3 | 110 | 94 % | 96 % |
| stock | 80 % | 4 | 109 | 82 % | 84 % |
| stock | 90 % | 4 | 109 | 89 % | 87 % |
| stock | 80 % | 5 | 109 | 83 % | 81 % |
| stock | 90 % | 5 | 109 | 94 % | 87 % |
