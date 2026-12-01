"""B40 independent check of vogler_three_screen_rev1: Vogler's N = 3 attenuation
function by a different reduction, written without reading the MATLAB function's
evaluation code.

Only the t_3 integral is closed (Faddeeva w, scipy.special.wofz); t_1 and t_2 are
integrated numerically by nested adaptive quadrature (scipy quad on [0, inf)):
  A_3 = C_3 / (2 pi) int_0^T int_0^T exp(-t1^2 - 2 b1 t1 + 2 a1 t1 t2 - t2^2 - 2 b2 t2)
        w(i (b3 - a2 t2)) dt1 dt2,
with w(i z) = 2 exp(z^2) - w(-i z) where Re z < 0 (exp(z^2) folded into the
exponent). Each value is computed at relative tolerances 1e-7 and 1e-9; the two must
agree within 1e-4 dB or the script stops. (A first version used a fixed
Gauss-Legendre grid, vogler3(); it is kept for reference but too large for rows
with closely spaced edges.)
Definitions of alpha, beta, C_3: Vogler, NTIA TR-83-124 (as in
itm_variant/vogler_two_screen_rev1.m header).

Writes vogler_py_rev1.csv (link_id, L_py_db) for the three-edge rows of
geometry_rev1.csv, and checks TR-26-580 cases 16-20 (Table 17 values).
"""
import csv, math, os, sys
import numpy as np
from scipy.special import wofz

HERE = os.path.dirname(os.path.abspath(__file__))


def w_terms(z):
    """w(i z) as exp(e) * c summed over two terms, stable for every z."""
    e1 = np.zeros_like(z); c1 = np.zeros_like(z); e2 = np.zeros_like(z); c2 = np.zeros_like(z)
    pos = z.real >= 0
    c1[pos] = wofz(1j * z[pos])
    q = ~pos
    e1[q] = z[q] ** 2; c1[q] = 2.0
    c2[q] = -wofz(-1j * z[q])
    return (e1, c1), (e2, c2)


def gl_grid(T, width, nodes):
    xg, wg = np.polynomial.legendre.leggauss(nodes)
    npan = max(1, int(math.ceil(T / width)))
    edges = np.linspace(0.0, T, npan + 1)
    t = []; w = []
    for a, b in zip(edges[:-1], edges[1:]):
        t.append(0.5 * (b - a) * xg + 0.5 * (a + b)); w.append(0.5 * (b - a) * wg)
    return np.concatenate(t), np.concatenate(w)


def vogler3(x, z, f_mhz, nodes):
    x = np.asarray(x, float); z = np.asarray(z, float)
    lam = 299.792458 / f_mhz; k = 2 * math.pi / lam
    r = np.diff(x); s = np.diff(z) / r
    th = s[:3] - s[1:]
    b = np.array([th[m] * np.sqrt(1j * k * r[m] * r[m + 1] / (2 * (r[m] + r[m + 1]))) for m in range(3)])
    a1 = math.sqrt(r[0] * r[2] / ((r[0] + r[1]) * (r[1] + r[2])))
    a2 = math.sqrt(r[1] * r[3] / ((r[1] + r[2]) * (r[2] + r[3])))
    C = math.sqrt(r[1] * r[2] * r.sum() / ((r[0] + r[1]) * (r[1] + r[2]) * (r[2] + r[3])))
    lam_min = 1 - math.sqrt(a1 ** 2 + a2 ** 2)          # lower bound on the quadratic form's eigenvalue
    if lam_min <= 0:
        raise ValueError('quadratic form not positive definite')
    T = (12.0 + 2 * sum(abs(bb.real) for bb in b)) / lam_min
    t, wt = gl_grid(T, 0.5, nodes)
    terms = w_terms((b[2] - a2 * t).astype(complex))
    total = 0j
    for i0 in range(0, len(t), 128):                  # t1 in blocks of 128 nodes (memory)
        t1 = t[i0:i0 + 128][:, None]; w1 = wt[i0:i0 + 128][:, None]
        e0 = -t1 ** 2 - 2 * b[0] * t1 + 2 * a1 * t1 * t[None, :] - t[None, :] ** 2 - 2 * b[1] * t[None, :]
        for e3, c3 in terms:
            total += np.sum(w1 * wt[None, :] * np.exp(e0 + e3[None, :]) * c3[None, :])
    A = C / (2 * math.pi) * total
    if not np.isfinite(A) or A == 0:
        raise ValueError('non-finite result')
    return -20 * math.log10(abs(A))


def vogler3_quad(x, z, f_mhz, eps):
    """Same integral, nested adaptive quadrature (scipy quad) on [0, inf)^2."""
    from scipy.integrate import quad
    x = np.asarray(x, float); z = np.asarray(z, float)
    lam = 299.792458 / f_mhz; k = 2 * math.pi / lam
    r = np.diff(x); s = np.diff(z) / r
    th = s[:3] - s[1:]
    b = [complex(th[m] * np.sqrt(1j * k * r[m] * r[m + 1] / (2 * (r[m] + r[m + 1])))) for m in range(3)]
    a1 = math.sqrt(r[0] * r[2] / ((r[0] + r[1]) * (r[1] + r[2])))
    a2 = math.sqrt(r[1] * r[3] / ((r[1] + r[2]) * (r[2] + r[3])))
    C = math.sqrt(r[1] * r[2] * r.sum() / ((r[0] + r[1]) * (r[1] + r[2]) * (r[2] + r[3])))

    def w3(t2):
        zz = b[2] - a2 * t2
        if zz.real >= 0:
            return 0.0, complex(wofz(1j * zz)), 0.0
        return zz * zz, 2.0, complex(-wofz(-1j * zz))     # 2 exp(z^2) - w(-i z)

    def inner(t2):
        e3, c3a, c3b = w3(t2)
        base = -t2 * t2 - 2 * b[1] * t2
        def g(t1, part):
            e = -t1 * t1 - 2 * b[0] * t1 + 2 * a1 * t1 * t2 + base
            v = np.exp(e + e3) * c3a + (np.exp(e) * c3b if c3b else 0.0)
            return v.real if part == 0 else v.imag
        re = quad(g, 0, np.inf, args=(0,), epsabs=0, epsrel=eps, limit=400)[0]
        im = quad(g, 0, np.inf, args=(1,), epsabs=0, epsrel=eps, limit=400)[0]
        return complex(re, im)

    re = quad(lambda t: inner(t).real, 0, np.inf, epsabs=0, epsrel=eps, limit=400)[0]
    im = quad(lambda t: inner(t).imag, 0, np.inf, epsabs=0, epsrel=eps, limit=400)[0]
    A = C / (2 * math.pi) * complex(re, im)
    if not np.isfinite(A) or A == 0:
        raise ValueError('non-finite result')
    return -20 * math.log10(abs(A))


def L_checked(x, z, f):
    L1 = vogler3_quad(x, z, f, 1e-7); L2 = vogler3_quad(x, z, f, 1e-9)
    if abs(L1 - L2) > 1e-4:
        raise RuntimeError(f'quadrature not converged: {L1} vs {L2}')
    return L2


def row_L(r):
    x = [float(r[f'x{i}']) for i in range(1, 6)]; z = [float(r[f'z{i}']) for i in range(1, 6)]
    return L_checked(x, z, float(r['f_mhz']))


def main():
    cases = [([600, 1400, 2300, 2900], [1.8, 2.4, 2.2], 17.543), ([120, 280, 460, 580], [1.8, 2.4, 2.2], 23.227),
             ([1200, 2800, 4600, 5800], [180, 240, 220], 96.896), ([12, 28, 46, 58], [1.8, 2.4, 2.2], 40.549),
             ([24, 56, 92, 116], [0.9, 1.2, 1.1], 24.380)]
    for c, (xs, zs, ref) in enumerate(cases):
        L = L_checked([0] + xs, [0] + zs + [0], 1500)
        print(f'TR-26-580 case {16 + c}: python {L:.4f} dB, Table 17 {ref:.3f} dB, diff {L - ref:+.4f}')
        if abs(L - ref) > 0.01:
            sys.exit('published case not reproduced within 0.01 dB')
    G = [r for r in csv.DictReader(open(os.path.join(HERE, 'geometry_rev1.csv'))) if r['n_active'] == '3']
    from multiprocessing import Pool
    with Pool(int(os.environ.get('D40_PROCS', '4'))) as pool:
        Ls = pool.map(row_L, G, chunksize=4)
    out = [(r['link_id'], L) for r, L in zip(G, Ls)]
    with open(os.path.join(HERE, 'vogler_py_rev1.csv'), 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['link_id', 'L_py_db'])
        for k, L in out:
            wr.writerow([k, repr(L)])
    print(f'three-edge rows computed: {len(out)}')


if __name__ == '__main__':
    main()
