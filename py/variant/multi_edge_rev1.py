"""Multi-edge diffraction loss over a terrain profile. CONTRIBUTORS MAY EDIT THIS FILE.

Python port of itm_variant/multi_edge_diffraction_rev1.m, method
"p526_cascaded_isolated" (707's form). Other methods aren't ported yet; add
them here, each with its source, and a parity check if MATLAB has it.

"p526_cascaded_isolated": ITU-R P.526-11 section 4.4.2 eq. (50a), (51), (52)
with each secondary edge weighted by its isolation from the principal edge,
w_k = min(1, c_k / (0.6 r1)), ITU-R P.526-16 section 2.5 and eq. (2). See the
MATLAB header for the full rationale (batch B06).

Indices are 0-based here; the MATLAB file is 1-based.
"""
import numpy as np

C_MS = 299.792458  # speed of light / 1e6 (m * MHz), exact SI value


def knife_j(nu):
    """ITU-R P.526-16 eq. (31); zero for nu <= -0.78."""
    if nu > -0.78:
        return 6.9 + 20 * np.log10(np.sqrt((nu - 0.1) ** 2 + 1) + nu - 0.1)
    return 0.0


def _j_vec(nu):
    J = np.zeros_like(nu)
    on = nu > -0.78
    J[on] = 6.9 + 20 * np.log10(np.sqrt((nu[on] - 0.1) ** 2 + 1) + nu[on] - 0.1)
    return J


def _first_argmax(v):
    """MATLAB max: first index of the largest value, NaN ignored."""
    v = np.where(np.isnan(v), -np.inf, v)
    return int(np.argmax(v))


def principal(a, b, x, z, lam, a_e):
    """Highest-nu interior point between ends a and b (first on a tie)."""
    if b - a < 2:
        return -np.inf, a
    i = np.arange(a + 1, b)
    d_an = x[i] - x[a]
    d_nb = x[b] - x[i]
    d_ab = x[b] - x[a]
    h = z[i] + d_an * d_nb / (2 * a_e) - (z[a] * d_nb + z[b] * d_an) / d_ab
    nu = h * np.sqrt(2 * d_ab / (lam * d_an * d_nb))
    j = _first_argmax(nu)
    return float(nu[j]), int(i[j])


def isolated_secondary(a, b, p, x, z, lam, a_e):
    """Secondary edge between ends a and b (one of them the principal edge p),
    weighted by its isolation from p. Returns (L, k_best, nu_best, w_best)."""
    L, k_best, nu_best, w_best = 0.0, p, -np.inf, 0.0
    if b - a < 3:
        return L, k_best, nu_best, w_best
    n = len(x)
    k = np.arange(a + 1, b)
    # Deygout parameter on the sub-path a..b, P.526-11 eq. (49), (49a)
    d_an = x[k] - x[a]
    d_nb = x[b] - x[k]
    d_ab = x[b] - x[a]
    h = z[k] + d_an * d_nb / (2 * a_e) - (z[a] * d_nb + z[b] * d_an) / d_ab
    nu = h * np.sqrt(2 * d_ab / (lam * d_an * d_nb))
    # Height above the line joining the antennas, Earth bulge included
    H = z[k] + x[k] * (x[n - 1] - x[k]) / (2 * a_e) - (z[0] * (x[n - 1] - x[k]) + z[n - 1] * x[k]) / x[n - 1]
    xk = x[k]
    if p == b:  # order the candidates outward from p
        H, nu, xk = H[::-1], nu[::-1], xk[::-1]
    m = len(H)
    run_min = np.minimum.accumulate(H)
    # Index of the running minimum (last position where H equals it), 0-based
    at_min = np.maximum.accumulate(np.where(H == run_min, np.arange(m), -1))
    c = np.concatenate([[0.0], H[1:] - run_min[:-1]])
    iv = np.concatenate([[0], at_min[:-1]])
    d1 = np.abs(xk - xk[iv])
    d2 = np.abs(xk[iv] - x[p])
    r1 = np.sqrt(lam * d1 * d2 / np.maximum(d1 + d2, np.finfo(float).eps))  # P.526-16 eq. (2)
    w = np.zeros(m)
    ok = (c > 0) & (r1 > 0)
    w[ok] = np.minimum(1.0, c[ok] / (0.6 * r1[ok]))  # 0.6 F1: P.526-16 section 2.5
    wj = w * _j_vec(nu)
    j = _first_argmax(wj)
    L = float(wj[j])
    if L > 0:
        nu_best, w_best = float(nu[j]), float(w[j])
        k_best = int(k[m - 1 - j]) if p == b else int(k[j])
    return L, k_best, nu_best, w_best


def multi_edge_diffraction(method, x, z, f_mhz, a_e):
    """Return the diffraction loss (dB) over profile x (m, x[0] = 0) and
    heights z (m, antenna tops at the ends)."""
    x = np.asarray(x, dtype=float)
    z = np.asarray(z, dtype=float)
    n = len(x)
    if len(z) != n or n < 2:
        raise ValueError("x and z must have the same length, at least 2")
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(z))) or np.any(np.diff(x) <= 0) or x[0] != 0:
        raise ValueError("profile must be finite with x[0] = 0 and increasing distances")
    if not (f_mhz > 0 and a_e > 0):
        raise ValueError("frequency and effective Earth radius must be positive")
    lam = C_MS / f_mhz
    if method != "p526_cascaded_isolated":
        raise NotImplementedError(f"multi-edge method {method!r} isn't ported to Python yet")
    nu_p, p = principal(0, n - 1, x, z, lam, a_e)
    if nu_p > -0.78:
        Jp = knife_j(nu_p)
        L_t = isolated_secondary(0, p, p, x, z, lam, a_e)[0]
        L_r = isolated_secondary(p, n - 1, p, x, z, lam, a_e)[0]
        C = 10.0 + 0.04 * (x[n - 1] / 1000)  # P.526-11 eq. (51), D in km
        T = 1.0 - np.exp(-Jp / 6.0)  # P.526-11 eq. (52)
        return float(Jp + T * (L_t + L_r + C))  # eq. (50a), weighted secondary edges
    return 0.0  # P.526-11 eq. (50b)
