"""B40: per-row knife-edge geometry of the cascade's active edges (B36 rows, R1 and VA).

Writes geometry_rev1.csv: one row per link with two or three active edges, the
points the cascade sees (transmitter, active edges in order, receiver) as
horizontal distance x (m) and height z (m) including the Earth-curvature bulge
x (d - x) / (2 a_e), plus the archived Lba_U, Lba_C2 and T*C.

Checks (fail loud): link_id unique in each input; every B36 row has an edges
row; the cascade rebuilt from this geometry's profile with cascade_port_rev1
reproduces Lba_C2 within 1e-9 dB and the archived edge indices on every row.
"""
import csv, math, os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from cascade_port_rev1 import run


def rd(p):
    return list(csv.DictReader(open(os.path.join(REPO, p))))


def uniq(rows, key, name):
    c = collections.Counter(r[key] for r in rows)
    dup = [k for k, v in c.items() if v > 1]
    if dup:
        sys.exit(f'{name}: {len(dup)} duplicate {key}, e.g. {dup[0]}')
    return {r[key]: r for r in rows}


def floats(s):
    return [float('-inf') if v == '-Inf' else float(v) for v in s.split()]


def main():
    E = uniq(rd('experiments/D39-secondary-edges-canopy/edges_rev2.csv'), 'link_id', 'edges')
    P = uniq(rd('experiments/D38-cascade-parts-landcover/parts_rev1.csv'), 'link_id', 'parts')
    L = uniq(rd('data/links/phase2_links_rev1.csv'), 'link_id', 'links')
    idx = uniq(rd('data/profiles/profiles_index_rev1.csv'), 'path_id', 'profiles index')
    prof = {}
    out = []; maxd = 0.0; checked = 0
    for k, pr in P.items():
        if pr['in_b36'] != '1':
            continue
        if k not in E:
            sys.exit(f'no edges row for {k}')
        w = floats(E[k]['weights'])
        if len(w) != 3:
            continue
        act = [i for i in range(3) if w[i] > 0]
        if len(act) < 2:
            continue
        l = L[k]; pid = l['path_id']
        if pid not in prof:
            with open(os.path.join(REPO, 'data/profiles/phase2', pid + '.csv')) as f:
                next(f); prof[pid] = [float(v) for v in f]
        g = prof[pid]; xi = float(idx[pid]['spacing_m']); n = len(g) - 1
        p10 = int(0.1 * n); hsys = sum(g[p10:n - p10 + 1]) / (n - 2 * p10 + 1)
        Ns = float(l['N_0']) * math.exp(-hsys / 9460.0)
        ae = 1 / (157e-9 * (1 - 0.04665 * math.exp(Ns / 179.3)))
        d = n * xi
        xs = [j * xi for j in range(n + 1)]
        zs = list(g); zs[0] = g[0] + float(l['htx_m']); zs[-1] = g[-1] + float(l['hrx_m'])
        Lc, D = run('p526_cascaded_isolated', xs, zs, float(l['f_mhz']), ae)
        e = [int(v) for v in E[k]['edges'].split()]
        if D['edges'] != e:
            sys.exit(f'edge mismatch on {k}: port {D["edges"]} vs archived {e}')
        dd = abs(Lc - float(pr['Lba_C2'])); maxd = max(maxd, dd); checked += 1
        if dd > 1e-9:
            sys.exit(f'Lba_C2 mismatch on {k}: {dd} dB')
        pts = [e[i] - 1 for i in act]
        x = [0.0] + [j * xi for j in pts] + [d]
        z = [zs[0]] + [g[j] + (j * xi) * (d - j * xi) / (2 * ae) for j in pts] + [zs[-1]]
        row = dict(link_id=k, path_id=pid, set=pr['set'], f_mhz=l['f_mhz'], n_active=len(act),
                   w_t=w[0], w_r=w[2], Lba_U=pr['Lba_U'], Lba_C2=pr['Lba_C2'],
                   TC=float(pr['Lba_C2']) - float(pr['Lba_U']), a_e_m=ae)
        for i in range(5):
            row[f'x{i + 1}'] = repr(x[i]) if i < len(x) else ''
            row[f'z{i + 1}'] = repr(z[i]) if i < len(z) else ''
        out.append(row)
    with open(os.path.join(HERE, 'geometry_rev1.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, fieldnames=list(out[0].keys())); wr.writeheader(); wr.writerows(out)
    c = collections.Counter((r['set'], r['n_active']) for r in out)
    pc = collections.defaultdict(set)
    for r in out:
        pc[(r['set'], r['n_active'])].add(r['path_id'])
    print(f'rows checked against Lba_C2: {checked}, max |diff| {maxd:.2e} dB')
    for key in sorted(c):
        print(key, c[key], 'rows on', len(pc[key]), 'paths')


if __name__ == '__main__':
    main()
