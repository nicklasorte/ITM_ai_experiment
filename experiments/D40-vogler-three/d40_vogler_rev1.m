function d40_vogler_rev1()
%D40_VOGLER_REV1 B40: Stage A (TR-26-580 cases 16-25) and Vogler losses per row.
%   Run from the repo root as a batch job. Reads geometry_rev1.csv; writes
%   stageA_rev1.csv and vogler_matlab_rev1.csv next to this file. Fails loud
%   on any row without a finite Vogler loss (B40 coverage rule).
here = fileparts(mfilename('fullpath'));
root = fileparts(fileparts(here));
addpath(fullfile(root, 'itm_variant'));
warning('off', 'MATLAB:integral:NonFiniteValue');

% ---- Stage A: NTIA TR-26-580 Table 12 cases 16-25, 1500 MHz, antennas at 0 m.
% Knife edges entered as tops with one ground sample at 0 m midway between
% neighbours (B40 section 1). Flat Earth (a_e = 1e30 m, as the repo's tests).
cases = {16, [600 1400 2300 2900],  [1.8 2.4 2.2], 17.543, 22.999, 21.583; ...
         17, [120 280 460 580],     [1.8 2.4 2.2], 23.227, 28.767, 25.823; ...
         18, [1200 2800 4600 5800], [180 240 220], 96.896, 100.966, 94.262; ...
         19, [12 28 46 58],         [1.8 2.4 2.2], 40.549, 45.625, 39.930; ...
         20, [24 56 92 116],        [0.9 1.2 1.1], 24.380, 29.924, 26.705; ...
         21, [800 2000 2800],       [2.4 2.0],     13.991, 16.111, 15.370; ...
         22, [160 400 560],         [2.4 2.0],     18.626, 20.846, 19.351; ...
         23, [1600 4000 5600],      [240 200],     71.448, 73.292, 70.517; ...
         24, [16 40 56],            [2.4 2.0],     32.244, 34.308, 31.757; ...
         25, [32 80 112],           [1.2 1.0],     19.558, 21.789, 20.167};
% columns: case, distances (edges..., receiver), edge heights, Table 17 Vogler, Deygout, Epstein-Peterson
methods = ["p526_cascaded_isolated", "p526_cascaded_isolated_uc", "deygout", "epstein_peterson", "bullington"];
A = table();
for c = 1:size(cases, 1)
    dist = [0 cases{c, 2}]; hts = [0 cases{c, 3} 0];
    x = dist(1); z = hts(1);
    for m = 2:numel(dist)
        x(end + 1) = (dist(m - 1) + dist(m)) / 2; z(end + 1) = 0;   %#ok<AGROW> valley sample
        x(end + 1) = dist(m); z(end + 1) = hts(m);                 %#ok<AGROW>
    end
    row = table(cases{c, 1}, numel(cases{c, 3}), cases{c, 4}, cases{c, 5}, cases{c, 6}, ...
        'VariableNames', {'case_id', 'n_edges', 'vogler_t17', 'deygout_t17', 'ep_t17'});
    for mth = methods
        row.(mth) = multi_edge_diffraction_rev1(mth, x, z, 1500, 1e30);
    end
    if numel(cases{c, 3}) == 3
        row.vogler_repo = vogler_three_screen_rev1(dist, hts, 1500);
    else
        row.vogler_repo = vogler_two_screen_rev1(dist, hts, 1500);
    end
    A = [A; row]; %#ok<AGROW>
end
writetable(A, fullfile(here, 'stageA_rev1.csv'));
disp(A);

% ---- Stage B: Vogler on each row's active edges.
G = readtable(fullfile(here, 'geometry_rev1.csv'), 'TextType', 'string', 'Delimiter', ',');
G.link_id = string(G.link_id);
n = height(G); L_V = nan(n, 1);
for i = 1:n
    if G.n_active(i) == 3
        x = [G.x1(i) G.x2(i) G.x3(i) G.x4(i) G.x5(i)];
        z = [G.z1(i) G.z2(i) G.z3(i) G.z4(i) G.z5(i)];
        L_V(i) = vogler_three_screen_rev1(x, z, G.f_mhz(i));
    elseif G.n_active(i) == 2
        x = [G.x1(i) G.x2(i) G.x3(i) G.x4(i)];
        z = [G.z1(i) G.z2(i) G.z3(i) G.z4(i)];
        L_V(i) = vogler_two_screen_rev1(x, z, G.f_mhz(i));
    else
        error('itmexp:d40', 'Row %s has %d active edges.', G.link_id(i), G.n_active(i));
    end
end
if any(~isfinite(L_V))
    error('itmexp:d40', '%d rows without a finite Vogler loss.', sum(~isfinite(L_V)));
end
T = table(G.link_id, G.n_active, L_V, 'VariableNames', {'link_id', 'n_active', 'L_V_db'});
writetable(T, fullfile(here, 'vogler_matlab_rev1.csv'));
fprintf('Stage B: %d rows computed (%d three-edge, %d two-edge).\n', n, sum(G.n_active == 3), sum(G.n_active == 2));
end
