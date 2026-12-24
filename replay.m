% Regenerate the Source Data cells of Fu et al. (2023), Nat. Commun. 14, 7441, "SEPTIN2 suppresses an
% IFN-gamma-independent, proinflammatory macrophage activation pathway", that equal MATLAB's randn after
% rng(0), and compare each with the published value. Runs in MATLAB and in GNU Octave.
%
% recipe_cells.csv has one row per claimed cell: block number, 1-based draw, a, b, whether the file
% holds |a + b*z|, the published value and its tolerance (half a unit of the last printed digit).
% generate.m is the same recipe written out block by block.
%
% MATLAB: rng(0) (the Mersenne Twister seeded with 5489) and MATLAB's own randn.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 1075;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng(0);
  z = randn(nz, 1);
end
fprintf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

R = dlmread('recipe_cells.csv', ',', 1, 0);   % block_no, draw, a, b, use_abs, published, tolerance
g = R(:, 3) + R(:, 4) .* z(R(:, 2));
g(R(:, 5) == 1) = abs(g(R(:, 5) == 1));
ok = abs(R(:, 6) - g) <= R(:, 7);
fprintf('%d blocks; largest |published - generated|: %.2e\n', numel(unique(R(:, 1))), max(abs(R(:, 6) - g)));
fprintf('%d of %d claimed cells reproduced at the printed precision.\n', sum(ok), numel(ok));
