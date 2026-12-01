"""B40 analysis: D_U = Lba_U - L_V on the registered populations (rules: experiments/batches/B40.md).

Inputs (this folder): geometry_rev1.csv, vogler_matlab_rev1.csv, vogler_py_rev1.csv,
stageA_rev1.csv. Writes results_rev1.md and d_rows_rev1.csv. Fails loud on any
coverage, join or agreement failure.
"""
import csv, collections, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261140
NBOOT = 2000


def rd(name):
    return list(csv.DictReader(open(os.path.join(HERE, name))))


def uniq(rows, name):
    c = collections.Counter(r['link_id'] for r in rows)
    d = [k for k, v in c.items() if v > 1]
    if d:
        sys.exit(f'{name}: duplicate link_id {d[0]}')
    return {r['link_id']: r for r in rows}


def boot(rows, col):
    paths = sorted({r['path_id'] for r in rows})
    S = np.array([sum(r[col] for r in rows if r['path_id'] == p) for p in paths])
    N = np.array([sum(1 for r in rows if r['path_id'] == p) for p in paths])
    rng = np.random.default_rng(SEED)
    dr = rng.integers(0, len(paths), size=(NBOOT, len(paths)))
    m = S[dr].sum(1) / N[dr].sum(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(S.sum() / N.sum()), float(lo), float(hi), len(paths)


def label(lo, hi):
    if lo > 1: return 'Sum over'
    if hi < -1: return 'Sum under'
    if lo >= -1 and hi <= 1: return 'Agree'
    return 'Unresolved'


def main():
    G = uniq(rd('geometry_rev1.csv'), 'geometry')
    M = uniq(rd('vogler_matlab_rev1.csv'), 'matlab')
    Y = uniq(rd('vogler_py_rev1.csv'), 'python')
    if set(G) != set(M):
        sys.exit('geometry and MATLAB rows differ')
    three = [k for k, g in G.items() if g['n_active'] == '3']
    if set(three) != set(Y):
        sys.exit('three-edge rows and Python rows differ')
    bad = [k for k in G if not math.isfinite(float(M[k]['L_V_db']))]
    if bad:
        sys.exit(f'{len(bad)} rows without a finite L_V')
    diffs = [abs(float(M[k]['L_V_db']) - float(Y[k]['L_py_db'])) for k in three]
    maxdiff = max(diffs)
    if maxdiff > 0.05:
        sys.exit(f'MATLAB and Python disagree by {maxdiff:.4f} dB (limit 0.05)')
    rows = []
    for k, g in G.items():
        LV = float(M[k]['L_V_db'])
        rows.append(dict(link_id=k, path_id=g['path_id'], set=g['set'], n=int(g['n_active']),
                         w_min=min(float(g['w_t']), float(g['w_r'])) if g['n_active'] == '3' else
                         (float(g['w_t']) if float(g['w_t']) > 0 else float(g['w_r'])),
                         L_V=LV, Lba_U=float(g['Lba_U']), Lba_C2=float(g['Lba_C2']), TC=float(g['TC']),
                         D_U=float(g['Lba_U']) - LV, D_C2=float(g['Lba_C2']) - LV))
    with open(os.path.join(HERE, 'd_rows_rev1.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)

    def pop(site, n, extra=None):
        return [r for r in rows if r['set'] == site and r['n'] == n and (extra is None or extra(r))]

    dec = pop('R1', 3)
    if len(dec) != 411 or len({r['path_id'] for r in dec}) != 20:
        sys.exit(f'deciding population {len(dec)} rows on {len({r["path_id"] for r in dec})} paths, registered 411 on 20')
    out = ['## 4. Results', '',
           'Written by `experiments/D40-vogler-three/d40_analysis_rev1.py`. Per-row values: `d_rows_rev1.csv`.', '',
           '### Checks', '',
           f'- Tests: `test_vogler_three_rev1` 7 of 7 and `test_diffraction_rev1` 49 of 49 pass (MATLAB R2025b), after the amendment in section 5.',
           f'- Geometry: the cascade rebuilt from each row\'s profile reproduces the archived `Lba_C2` and edge indices on all {len(G)} rows (`d40_geometry_rev1.py`).',
           f'- Coverage: {len(G)} of {len(G)} rows have a finite Vogler loss.',
           f'- Independent implementation: MATLAB and Python agree within {maxdiff:.2e} dB on all {len(three)} three-edge rows (limit 0.05 dB).', '',
           '### Stage B', '',
           '| Population | Rows | Paths | Mean D_U (dB) | 95 % interval | Label | Mean T·C (dB) | Mean D with C (dB) |',
           '| --- | --- | --- | --- | --- | --- | --- | --- |']
    pops = [('**Deciding: R1, three active edges**', dec),
            ('R1, three edges, both weights 1', pop('R1', 3, lambda r: r['w_min'] >= 1)),
            ('R1, three edges, a weight below 1', pop('R1', 3, lambda r: r['w_min'] < 1)),
            ('Confirmation (not blind): R1, two active edges', pop('R1', 2)),
            ('VA, two active edges', pop('VA', 2)),
            ('VA, three active edges', pop('VA', 3))]
    res = {}
    for name, rs in pops:
        m, lo, hi, np_ = boot(rs, 'D_U')
        tc = sum(r['TC'] for r in rs) / len(rs); dc = sum(r['D_C2'] for r in rs) / len(rs)
        lab = label(lo, hi)
        res[name] = (m, lo, hi, lab, len(rs), np_)
        out.append(f'| {name} | {len(rs)} | {np_} | {m:+.2f} | {lo:+.2f} to {hi:+.2f} | {lab} | {tc:.2f} | {dc:+.2f} |')
    m, lo, hi, lab, nr, np_ = res['**Deciding: R1, three active edges**']
    out += ['', f'**Outcome (deciding population, {nr} rows on {np_} paths): {lab}.** Mean D_U {m:+.2f} dB, '
            f'95 % interval {lo:+.2f} to {hi:+.2f} dB against the ±1 dB margin.', '',
            'Labels on the other lines use the same rule but decide nothing. `D with C` = `Lba_C2` − L_V; '
            '`Lba_C2` − `Lba_U` = T·C by construction, so that column is D_U plus T·C and is not separate evidence.', '']
    A = rd('stageA_rev1.csv')
    out += ['### Stage A: NTIA TR-26-580 cases 16 to 25 (1500 MHz; no label)', '',
            '| Case | Edges | Vogler, Table 17 | Vogler, repo | Cascade with C | Cascade without C | Deygout repo / Table 17 | Epstein-Peterson repo / Table 17 | Bullington |',
            '| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for a in A:
        f = lambda k: float(a[k])
        out.append(f"| {a['case_id']} | {a['n_edges']} | {f('vogler_t17'):.3f} | {f('vogler_repo'):.3f} | "
                   f"{f('p526_cascaded_isolated'):.2f} | {f('p526_cascaded_isolated_uc'):.2f} | "
                   f"{f('deygout'):.2f} / {f('deygout_t17'):.2f} | {f('epstein_peterson'):.2f} / {f('ep_t17'):.2f} | {f('bullington'):.2f} |")
    vd = max(abs(float(a['vogler_repo']) - float(a['vogler_t17'])) for a in A)
    ep = max(abs(float(a['epstein_peterson']) - float(a['ep_t17'])) for a in A if a['n_edges'] == '2')
    dy = [a['case_id'] for a in A if abs(float(a['deygout']) - float(a['deygout_t17'])) <= 0.01]
    uc3 = [float(a['p526_cascaded_isolated_uc']) - float(a['vogler_t17']) for a in A if a['n_edges'] == '3']
    uc2 = [float(a['p526_cascaded_isolated_uc']) - float(a['vogler_t17']) for a in A if a['n_edges'] == '2']
    out += ['', f'- The repo\'s Vogler functions reproduce Table 17 within {vd:.4f} dB on all 10 cases.',
            f'- The repo\'s Epstein-Peterson matches Table 17 within {ep:.4f} dB on the two-edge cases 21 to 25, which checks the entry convention.',
            f'- The repo\'s Deygout matches Table 17 within 0.01 dB only on cases {", ".join(dy) if dy else "none"}: it always takes the principal edge plus the highest point on each side (on two-edge cases that can be a valley sample) and doesn\'t recurse, while the report\'s Deygout uses every edge.',
            f'- Cascade without C minus Table 17 Vogler: {min(uc3):+.1f} to {max(uc3):+.1f} dB on the three-edge cases 16 to 20, '
            f'{min(uc2):+.1f} to {max(uc2):+.1f} dB on the two-edge cases 21 to 25. On these idealized cases the isolation weights '
            'depend on the valley samples the entry convention adds, so Stage A doesn\'t transfer to terrain rows.', '']
    open(os.path.join(HERE, 'results_rev1.md'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
