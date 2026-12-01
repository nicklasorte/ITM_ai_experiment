"""B41: margins by held-out Phase 2 site (E2). Rules: experiments/batches/B41.md.

Reads archived residuals only. Writes margins_rev1.csv, longterm_rev1.csv
and results_rev1.md next to this script. Fails loud on any count mismatch.
"""
import csv, collections, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
SITES = ['R1', 'R2', 'R3', 'VA']
LEVELS = [0.80, 0.90]
MODELS = [('707', 'var_lb_50'), ('stock', 'itm_lb_50')]
EXPECT = {'R1': (4489, 280), 'R2': (2560, 1184), 'R3': (5149, 0), 'VA': (2562, 581)}
INF = float('inf')


def wq(x, w, q):
    """Smallest x whose cumulative normalized weight is at least q."""
    x = np.asarray(x, float); w = np.asarray(w, float)
    i = np.argsort(x, kind='stable'); x = x[i]; w = w[i]
    cw = np.cumsum(w) / np.sum(w)
    k = int(np.searchsorted(cw, q - 1e-12, side='left'))
    return float(x[min(k, len(x) - 1)])


def selftest():
    # Hand-worked: sorted x = [1, 2, 3], weights [1, 2, 1]/4 -> cum [0.25, 0.75, 1.0]
    x, w = [3, 1, 2], [1, 1, 2]
    assert wq(x, w, 0.25) == 1   # cum 0.25 reaches 0.25 at x = 1
    assert wq(x, w, 0.5) == 2    # first cum >= 0.5 is 0.75 at x = 2
    assert wq(x, w, 0.75) == 2   # cum 0.75 at x = 2
    assert wq(x, w, 1.0) == 3
    # +inf sorts last and is returned only at the top
    assert wq([1, INF], [1, 1], 0.5) == 1 and wq([1, INF], [1, 1], 1.0) == INF


def load():
    P = list(csv.DictReader(open(os.path.join(REPO, 'experiments/707r-rescore-screen36/predictions_phase2.csv'))))
    for s in SITES:
        u = sum(1 for p in P if p['set'] == s and p['censored'] == '0')
        c = sum(1 for p in P if p['set'] == s and p['censored'] == '1')
        if (u, c) != EXPECT[s]:
            sys.exit(f'count mismatch at {s}: {(u, c)} != {EXPECT[s]}')
    if len(P) != 16805:
        sys.exit(f'row count {len(P)} != 16805')
    for p in P:
        for k in ('meas_lb_db', 'itm_lb_50', 'var_lb_50'):
            if not math.isfinite(float(p[k])):
                sys.exit(f'non-finite {k} on {p["link_id"]}')
    return P


def path_w(rows):
    c = collections.Counter(r['path_id'] for r in rows)
    return [1.0 / c[r['path_id']] for r in rows]


def site_w(rows):
    w = path_w(rows)
    tot = collections.defaultdict(float)
    for r, wi in zip(rows, w):
        tot[r['set']] += wi
    return [wi / tot[r['set']] for r, wi in zip(rows, w)]


def resid(r, col):
    return float(r['meas_lb_db']) - float(r[col])


def margins(cal, col, wfun, p, cens):
    e = [resid(r, col) if (r['censored'] == '0' or cens == 'b') else INF for r in cal]
    w = wfun(cal)
    return wq(e, w, p), -wq(e, w, 1 - p)   # m_H, m_L


def coverage(ho, col, side, m):
    w = path_w(ho); W = sum(w); cov = unk = 0.0
    for r, wi in zip(ho, w):
        e = resid(r, col); cen = r['censored'] == '1'
        if side == 'H':
            if not cen:
                cov += wi * (e <= m)
            elif e <= m:
                unk += wi
        else:
            if e >= -m:
                cov += wi
            elif cen:
                unk += wi
    return cov / W, (cov + unk) / W


def needed(ho, col, side, p):
    w = path_w(ho); out = []
    for cens in ('b', 'inf'):
        e = [resid(r, col) if (r['censored'] == '0' or cens == 'b') else INF for r in ho]
        out.append(wq(e, w, p) if side == 'H' else -wq(e, w, 1 - p))
    return min(out), max(out)


def label(lo, hi, p):
    # Rounded to 9 decimals: path-weight sums can exceed 100 % by about 1e-11
    # (B41 fresh review, finding F1), which would break the "within" test.
    lo, hi, p = round(100 * lo, 9), round(100 * hi, 9), round(100 * p, 9)
    if hi < p - 10: return 'under-covers'
    if lo > p + 10: return 'over-covers'
    if p - 10 <= lo and hi <= p + 10: return 'within'
    return 'not determined'


def fmt(v):
    return 'inf' if v == INF else ('-inf' if v == -INF else f'{v:.1f}')


def main():
    selftest()
    P = load()
    rows_out = []
    for name, col in MODELS:
        for s in SITES:
            cal = [r for r in P if r['set'] != s]; ho = [r for r in P if r['set'] == s]
            for p in LEVELS:
                for side in ('L', 'H'):
                    nd = needed(ho, col, side, p)
                    for view, wf in (('P', path_w), ('S', site_w)):
                        ms, los, his = [], [], []
                        for cens in ('b', 'inf'):
                            mH, mL = margins(cal, col, wf, p, cens)
                            m = mH if side == 'H' else mL
                            lo, hi = coverage(ho, col, side, m)
                            ms.append(m); los.append(lo); his.append(hi)
                        lo, hi = min(los), max(his)
                        rows_out.append(dict(model=name, heldout=s, level=int(100 * p), side=side, view=view,
                                             margin_b=ms[0], margin_inf=ms[1], cov_lo=100 * lo, cov_hi=100 * hi,
                                             label=label(lo, hi, p), need_lo=nd[0], need_hi=nd[1]))
    with open(os.path.join(HERE, 'margins_rev1.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows_out[0].keys())); wr.writeheader()
        for r in rows_out:
            wr.writerow({k: (fmt(v) if isinstance(v, float) else v) for k, v in r.items()})

    # Long-term, fold held out, path weights, 50 % of time, no label
    L = list(csv.DictReader(open(os.path.join(REPO, 'experiments/707r-rescore-screen36/predictions_longterm.csv'))))
    if len(L) != 548:
        sys.exit(f'long-term rows {len(L)} != 548')
    lt = []
    for name, col in MODELS:
        ok = [r for r in L if math.isfinite(float(r['meas_lb_50'])) and math.isfinite(float(r[col]))]
        dropped = len(L) - len(ok)
        for fold in sorted({r['fold'] for r in ok}):
            cal = [r for r in ok if r['fold'] != fold]; ho = [r for r in ok if r['fold'] == fold]
            ec = [float(r['meas_lb_50']) - float(r[col]) for r in cal]; wc = path_w(cal)
            eh = [float(r['meas_lb_50']) - float(r[col]) for r in ho]; wh = path_w(ho); W = sum(wh)
            for p in LEVELS:
                mH = wq(ec, wc, p); mL = -wq(ec, wc, 1 - p)
                cH = sum(w for e, w in zip(eh, wh) if e <= mH) / W
                cL = sum(w for e, w in zip(eh, wh) if e >= -mL) / W
                lt.append(dict(model=name, fold=fold, level=int(100 * p), rows=len(ho), dropped_total=dropped,
                               m_L=mL, cov_L=100 * cL, m_H=mH, cov_H=100 * cH))
    with open(os.path.join(HERE, 'longterm_rev1.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(lt[0].keys())); wr.writeheader()
        for r in lt:
            wr.writerow({k: (fmt(v) if isinstance(v, float) else v) for k, v in r.items()})

    # Results text, every number from the rows above
    out = ['## 4. Results', '',
           'Written by `experiments/D41-margins/d41_margins_rev1.py`. Full table: `margins_rev1.csv`.', '',
           '### Labels, view P (every path equal)', '']
    for p in (80, 90):
        out += [f'At {p} %, coverage range at the held-out site (label):', '',
                '| Model | Side | R1 | R2 | R3 | VA |', '| --- | --- | --- | --- | --- | --- |']
        for name, _ in MODELS:
            for side in ('L', 'H'):
                cells = []
                for s in SITES:
                    r = next(x for x in rows_out if x['model'] == name and x['heldout'] == s and x['level'] == p and x['side'] == side and x['view'] == 'P')
                    cells.append(f"{r['cov_lo']:.0f} to {r['cov_hi']:.0f} % ({r['label']})")
                out.append(f'| {name} | {side} | ' + ' | '.join(cells) + ' |')
        out.append('')
    # view agreement
    diff = [(a, b) for a in rows_out for b in rows_out if a['view'] == 'P' and b['view'] == 'S' and
            all(a[k] == b[k] for k in ('model', 'heldout', 'level', 'side')) and a['label'] != b['label']]
    out += [f'View S (every site equal) gives a different label in {len(diff)} of '
            f'{sum(1 for a in rows_out if a["view"] == "P")} cells.', '']
    for a, b in diff:
        out.append(f"- {a['model']}, held-out {a['heldout']}, {a['level']} %, side {a['side']}: P {a['label']}, S {b['label']}")
    if diff: out.append('')
    tally = collections.Counter((r['model'], r['label']) for r in rows_out if r['view'] == 'P')
    out += ['Label counts, view P, out of 16 cells per model (4 sites × 2 sides × 2 levels):', '']
    for name, _ in MODELS:
        out.append(f'- {name}: ' + ', '.join(f'{k} {tally[(name, k)]}' for k in ('within', 'under-covers', 'over-covers', 'not determined')))
    out += ['', '### Needed margin at the held-out site (dB, censored rows at bound to +∞)', '',
            '| Level | Side | Site | 707 | stock | 707 smaller at both ends? |', '| --- | --- | --- | --- | --- | --- |']
    smaller = 0; larger = 0; cells = 0
    for p in (80, 90):
        for side in ('L', 'H'):
            for s in SITES:
                a = next(x for x in rows_out if x['model'] == '707' and x['heldout'] == s and x['level'] == p and x['side'] == side and x['view'] == 'P')
                b = next(x for x in rows_out if x['model'] == 'stock' and x['heldout'] == s and x['level'] == p and x['side'] == side and x['view'] == 'P')
                sm = a['need_hi'] < b['need_lo']; lg = a['need_lo'] > b['need_hi']
                smaller += sm; larger += lg; cells += 1
                rng = lambda r: (fmt(r['need_lo']) if r['need_lo'] == r['need_hi'] else f"{fmt(r['need_lo'])} to {fmt(r['need_hi'])}")
                out.append(f"| {p} % | {side} | {s} | {rng(a)} | {rng(b)} | {'yes' if sm else ('no, larger' if lg else 'overlap')} |")
    out += ['', f'707 needs a smaller margin than stock (ranges separated) in {smaller} of {cells} cells, '
            f'a larger one in {larger}, and the ranges overlap in {cells - smaller - larger}.', '']
    out += ['### Long-term, 50 % of time, fold held out (path weights, no label)', '',
            f"Rows dropped for a NaN value: {lt[0]['dropped_total']} (707), "
            f"{next(r['dropped_total'] for r in lt if r['model'] == 'stock')} (stock).", '',
            '| Model | Level | Fold | Rows | Coverage L | Coverage H |', '| --- | --- | --- | --- | --- | --- |']
    for r in lt:
        out.append(f"| {r['model']} | {r['level']} % | {r['fold']} | {r['rows']} | {r['cov_L']:.0f} % | {r['cov_H']:.0f} % |")
    open(os.path.join(HERE, 'results_rev1.md'), 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
