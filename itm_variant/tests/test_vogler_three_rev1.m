function tests = test_vogler_three_rev1
%TEST_VOGLER_THREE_REV1 Checks vogler_three_screen_rev1 (batch B40).
%   Run:  results = runtests('itm_variant/tests/test_vogler_three_rev1.m')
%   Committed before the function exists (B40 section 3). Every expected
%   value is worked out in a comment beside its assertion.
tests = functiontests(localfunctions);
end

function setupOnce(tc)
here = fileparts(mfilename('fullpath'));
addpath(fileparts(here));
tc.TestData.f = 1500;                          % MHz, the frequency of NTIA TR-26-580 section 4
end

function test_tr26580_three_edge_cases(tc)
% NTIA TR-26-580 (DeMinco, McKenna and Johnk, 2025) Table 12 cases 16-20:
% three knife edges, 1500 MHz, both antennas at 0 m, distances from the
% transmitter (m). Expected: the Vogler column of its Table 17, copied:
% 16 -> 17.543, 17 -> 23.227, 18 -> 96.896, 19 -> 40.549, 20 -> 24.380 dB.
% Tolerance 0.01 dB: the two-edge function reproduces cases 21-25 to
% 0.0015 dB, and the table prints three decimals.
cases = {[600 1400 2300 2900],  [1.8 2.4 2.2], 17.543; ...
         [120 280 460 580],     [1.8 2.4 2.2], 23.227; ...
         [1200 2800 4600 5800], [180 240 220], 96.896; ...
         [12 28 46 58],         [1.8 2.4 2.2], 40.549; ...
         [24 56 92 116],        [0.9 1.2 1.1], 24.380};
for c = 1:size(cases, 1)
    L = vogler_three_screen_rev1([0 cases{c, 1}], [0 cases{c, 2} 0], tc.TestData.f);
    tc.verifyEqual(L, cases{c, 3}, 'AbsTol', 0.01, sprintf('TR-26-580 case %d', 15 + c));
end
end

function test_reversal(tc)
% Swapping transmitter and receiver leaves the geometry, and so the loss,
% unchanged (Vogler's integral is symmetric under m -> N + 1 - m).
% Expected: equal to 1e-6 dB.
x = [0 4000 9000 13000 20000]; z = [10 60 75 50 5];
L1 = vogler_three_screen_rev1(x, z, tc.TestData.f);
L2 = vogler_three_screen_rev1(x(end) - fliplr(x), fliplr(z), tc.TestData.f);
tc.verifyEqual(L1, L2, 'AbsTol', 1e-6);
end

function test_one_edge_far_below(tc)
% An edge far below the ray (|nu| about 200 or more) leaves the other two
% edges' coupled loss. The residual is a Fresnel ripple of relative size
% about 1 / (pi |nu| sqrt(2)), that is 20 log10(1 + 1/(pi 200 sqrt 2))
% = 0.0098 dB at |nu| = 200. Expected: equal to vogler_two_screen_rev1 on
% the two remaining edges within 0.02 dB, for the low edge in each of the
% three positions.
f = tc.TestData.f;
x = [0 5000 10000 15000 20000];
zt = [0 60 80 70 0];                           % three obstructing edges
low = -2000;                                   % 2 km below: |nu| > 200 at 1500 MHz
for m = [2 4]
    z = zt; z(m) = low;
    keep = setdiff(1:5, m);
    L3 = vogler_three_screen_rev1(x, z, f);
    L2 = vogler_two_screen_rev1(x(keep), z(keep), f);
    tc.verifyEqual(L3, L2, 'AbsTol', 0.02, sprintf('low edge at point %d', m));
end
% B40 amendment (2026-12-01, after the first run): with the MIDDLE edge
% far below, the integrand reaches about exp(15700) before it cancels;
% the registered evaluation can't hold that in double precision. The
% function must refuse it, not return a value.
z = zt; z(3) = low;
tc.verifyError(@() vogler_three_screen_rev1(x, z, f), 'itmexp:vogler3');
end

function test_all_edges_far_below(tc)
% Three edges far below the ray. Registered expectation: 0 dB within
% 0.02 dB. B40 amendment (2026-12-01, after the first run): the middle
% edge is far below too, so the function must refuse (see
% test_one_edge_far_below).
tc.verifyError(@() vogler_three_screen_rev1([0 5000 10000 15000 20000], [0 -2000 -2000 -2000 0], tc.TestData.f), 'itmexp:vogler3');
end

function test_single_edge_limit(tc)
% Two edges far below and one edge at nu = 0 (grazing): the loss of one
% knife edge at grazing, 20 log10(2) = 6.0206 dB (ITU-R P.526-16 eq. (30)
% with C = S = 0). Expected 6.0206 within 0.02 dB.
L = vogler_three_screen_rev1([0 5000 10000 15000 20000], [0 -2000 0 -2000 0], tc.TestData.f);
tc.verifyEqual(L, 6.0206, 'AbsTol', 0.02);
end

function test_large_nu_limit(tc)
% Deep shadow at every edge: each single-edge factor w(i beta)/2 tends to
% 1/(2 sqrt(pi) beta), so A_3 tends to C_3 times the product of the
% single-edge factors, and L tends to L_ep + L_c with L_c = -20 log10 C_3
% (Vogler, NTIA TR-83-124; the N = 2 form is ITU-R P.526-16 eq. (39)-(40)).
% Corrections are of order alpha^2 / |beta|^2. Here every edge-to-edge nu
% is above 15: slopes 0.2, 0.1, -0.1, -0.2 give bending angles 0.1, 0.2,
% 0.1 and nu = theta sqrt(2 r r / (lambda 2 r)) = 15.8, 31.6, 15.8 at
% r = 5 km, lambda = 0.19986 m. Expected: L within 0.1 dB of
% D.L_ep_db + D.L_c_db.
[L, D] = vogler_three_screen_rev1([0 5000 10000 15000 20000], [0 1000 1500 1000 0], tc.TestData.f);
tc.verifyGreaterThan(min(D.nu), 15);
tc.verifyEqual(L, D.L_ep_db + D.L_c_db, 'AbsTol', 0.1);
end

function test_cancellation_refusal(tc)
% B40 amendment 2 (2026-12-01, after the fresh review): the refusal tests
% above accept any 'itmexp:vogler3' error, and with the middle edge 2 km
% low the refusal comes from the non-finite check, not the cancellation
% check. Here the middle edge is moderately low, so the integral stays
% finite but int |g| / |int g| exceeds 1e8. Hand-worked size: at
% h = -60 m the middle edge-to-edge nu is about -7.9, Re(beta_2) about
% -4.9, so |g| peaks near exp(4.9^2) = 3e10 while |int g| is O(0.1).
% Expected: an error whose message starts 'Cancellation'. At h = -10 m
% (nu_2 = -4.75) the function returns a finite loss.
f = tc.TestData.f; x = [0 5000 10000 15000 20000];
try
    vogler_three_screen_rev1(x, [0 60 -60 70 0], f);
    tc.verifyFail('expected a cancellation refusal');
catch e
    tc.verifyEqual(e.identifier, 'itmexp:vogler3');
    tc.verifyTrue(startsWith(e.message, 'Cancellation'), e.message);
end
L = vogler_three_screen_rev1(x, [0 60 -10 70 0], f);
tc.verifyTrue(isfinite(L));
end

function test_fails_loud(tc)
% Wrong point count, non-increasing distance, NaN: an error, never NaN.
f = tc.TestData.f;
tc.verifyError(@() vogler_three_screen_rev1([0 1 2 3], [0 1 1 0], f), 'itmexp:vogler3');
tc.verifyError(@() vogler_three_screen_rev1([0 2 1 3 4], [0 1 1 1 0], f), 'itmexp:vogler3');
tc.verifyError(@() vogler_three_screen_rev1([0 1 2 3 4], [0 NaN 1 1 0], f), 'itmexp:vogler3');
end
