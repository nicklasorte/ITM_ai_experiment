function [L_db, D] = vogler_three_screen_rev1(x_m, z_m, f_mhz, rel_tol)
%VOGLER_THREE_SCREEN_REV1 Coupled diffraction loss over three knife edges (dB).
%   [L_db, D] = VOGLER_THREE_SCREEN_REV1(x_m, z_m, f_mhz) returns the loss
%   relative to free space of the field diffracted over N = 3 ideal knife
%   edges, by Vogler's multiple knife-edge attenuation function (L. E.
%   Vogler, NTIA TR-81-86 and TR-83-124 sections 2 and 3; Radio Science
%   17(6), 1982). Notation and definitions of alpha_m, beta_m, sigma_N and
%   C_N as in vogler_two_screen_rev1 (batch B16a), which covers N = 1, 2.
%
%   x_m, z_m: the five points, transmitter first: horizontal distance from
%   the transmitter (m, increasing) and height (m) on a flat Earth. The
%   caller applies any Earth-curvature bulge first. Paraxial geometry.
%   rel_tol (optional, default 1e-10): relative tolerance of the integral.
%
%   Evaluation. With x_m = beta_m + t_m, exp(sigma_3) cancels and
%     A_3 = C_3 pi^(-3/2) int int int exp(2 alpha_1 t_1 t_2
%           + 2 alpha_2 t_2 t_3 - sum (t_m^2 + 2 beta_m t_m)) dt,  t >= 0.
%   Edges 1 and 3 couple only through edge 2, so both inner integrals close
%   in the Faddeeva function w (faddeeva_w_rev1),
%     int_0^inf exp(-s^2 - 2 (beta - alpha t) s) ds = (sqrt(pi)/2) w(i (beta - alpha t)),
%   which leaves one integral:
%     A_3 = C_3 / (4 sqrt(pi)) int_0^inf exp(-t^2 - 2 beta_2 t)
%           w(i (beta_1 - alpha_1 t)) w(i (beta_3 - alpha_2 t)) dt.
%   Where Re of an argument z is negative, w(i z) = 2 exp(z^2) - w(-i z)
%   (Abramowitz and Stegun 7.1.11), with exp(z^2) folded into the exponent
%   so nothing overflows. MATLAB's integral on [0, Inf).
%   L_db = -20 log10 |A_3|.
%
%   Domain. The middle edge's variable is the outer one, so a middle edge
%   far below the ray makes the integrand grow like exp((Re beta_2)^2)
%   before it cancels. The function refuses (error 'itmexp:vogler3') when
%   int |g| / |int g| exceeds 1e8, rather than return a wrong value. Where
%   the middle edge is the principal (most obstructing) edge, as in 707's
%   cascade, this doesn't arise. Batch B40 amendment, 2026-12-01.
%
%   D: alpha (1x2), beta (3x1), C (C_3), nu (edge-to-edge diffraction
%   parameters), L_ep_db (sum of exact single-edge losses at those nu) and
%   L_c_db = -20 log10 C_3 (spacing term; L_db tends to L_ep_db + L_c_db in
%   deep shadow).
%
%   Checks: itm_variant/tests/test_vogler_three_rev1.m (NTIA TR-26-580
%   Table 12 cases 16-20 against its Table 17 Vogler values; reversal;
%   edges far below the ray; deep-shadow limit). Batch B40. No fitted
%   constants.

if nargin < 4 || isempty(rel_tol)
    rel_tol = 1e-10;
end
x_m = x_m(:); z_m = z_m(:);
if numel(x_m) ~= 5 || numel(z_m) ~= 5
    error('itmexp:vogler3', 'Give exactly 5 points (three edges); got %d and %d.', numel(x_m), numel(z_m));
end
if ~all(isfinite([x_m; z_m])) || any(diff(x_m) <= 0)
    error('itmexp:vogler3', 'Points must be finite with increasing distances.');
end
if ~(f_mhz > 0) || ~isfinite(f_mhz) || ~(rel_tol > 0)
    error('itmexp:vogler3', 'Frequency and tolerance must be positive and finite.');
end
lambda = 299.792458 / f_mhz;            % m; speed of light, exact SI value
k = 2 * pi / lambda;
r = diff(x_m);                          % r_1 ... r_4
s = diff(z_m) ./ r;                     % slope of each leg
theta = s(1:3) - s(2:4);                % bending angle at each edge (positive: obstructing)
beta = zeros(3, 1); nu = zeros(3, 1);
for m = 1:3
    beta(m) = theta(m) * sqrt(1i * k * r(m) * r(m + 1) / (2 * (r(m) + r(m + 1))));
    nu(m) = theta(m) * sqrt(2 * r(m) * r(m + 1) / (lambda * (r(m) + r(m + 1))));
end
alpha = [sqrt(r(1) * r(3) / ((r(1) + r(2)) * (r(2) + r(3)))), ...
         sqrt(r(2) * r(4) / ((r(2) + r(3)) * (r(3) + r(4))))];
C = sqrt(r(2) * r(3) * sum(r) / ((r(1) + r(2)) * (r(2) + r(3)) * (r(3) + r(4))));

I = integral(@integrand, 0, Inf, 'RelTol', rel_tol, 'AbsTol', 1e-15);
A = C / (4 * sqrt(pi)) * I;
if ~isfinite(A) || A == 0
    error('itmexp:vogler3', 'Attenuation function is not finite or is zero.');
end
% Cancellation check. When the middle edge lies far below the ray, the
% integrand grows like exp((Re beta_2)^2) before it cancels, and double
% precision can't hold the result (|nu_2| = 200 gives about exp(15700)).
% The ratio of int |g| to |int g| counts the digits lost; above 1e8 the
% result is refused rather than returned.
I_abs = integral(@(t) abs(integrand(t)), 0, Inf, 'RelTol', 1e-6, 'AbsTol', 1e-15);
if ~isfinite(I_abs) || I_abs / abs(I) > 1e8
    error('itmexp:vogler3', ['Cancellation: int |g| / |int g| = %.3g exceeds 1e8 ', ...
        '(middle edge far below the ray, nu = [%.3g %.3g %.3g]).'], I_abs / abs(I), nu(1), nu(2), nu(3));
end
L_db = -20 * log10(abs(A));
L1 = zeros(3, 1);
for m = 1:3
    L1(m) = -20 * log10(abs(faddeeva_w_rev1(1i * beta(m)) / 2));
end
D = struct('alpha', alpha, 'beta', beta, 'C', C, 'nu', nu, 'theta', theta, ...
    'L_ep_db', sum(L1), 'L_c_db', -20 * log10(C));

    function g = integrand(t)
        e0 = -t.^2 - 2 * beta(2) * t;
        [e1, c1] = factor_terms(beta(1) - alpha(1) * t);
        [e3, c3] = factor_terms(beta(3) - alpha(2) * t);
        g = zeros(size(t));
        for a = 1:2
            for b = 1:2
                term = c1(a, :) .* c3(b, :);
                nz = term ~= 0;
                g(nz) = g(nz) + exp(e0(nz) + e1(a, nz) + e3(b, nz)) .* term(nz);
            end
        end
    end
end

function [e, c] = factor_terms(z)
% w(i z) as at most two terms exp(e) c, stable for every z:
% Re z >= 0: w(i z) itself (e = 0); Re z < 0: 2 exp(z^2) - w(-i z).
n = numel(z);
e = zeros(2, n); c = zeros(2, n);
pos = real(z) >= 0;
c(1, pos) = faddeeva_w_rev1(1i * z(pos));
q = ~pos;
e(1, q) = z(q).^2; c(1, q) = 2;
c(2, q) = -faddeeva_w_rev1(-1i * z(q));
end
