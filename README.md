# Reproducing data in "SEPTIN2 suppresses an IFN-γ-independent, proinflammatory macrophage activation pathway" with a random number generator

**Summary**

- 1,039 cells in 32 of the 123 sheets of the paper's Source Data workbook, `Source data for graphs.xlsx`, equal `a + b * z` (in a few cells `abs(a + b * z)`), where `z` is MATLAB's `randn` after `rng(0)`. They come from 154 blocks with round constants such as `20 + 5 * z` and `1.3 + 0.5 * z`, all taken from the first 1,075 draws of one stream.
- They include the patient qRT-PCR values behind Fig. 7i–k: 55 of the 75 SEPT2 values in sheet `fig 7i` (healthy individuals 20 of 21, patients without cytokine storm 28 of 29, patients with cytokine storm 7 of 25). They also include per-mouse ELISA, flow cytometry, FRET and qRT-PCR values in Figs. 1–6 and Supplementary Figs. 1, 4, 6, 8, 9, 11 and 12.
- The paper presents these values as measurements ("Source data are provided with this paper.") and does not say that any were simulated.
- The stream is restarted in many sheets: draws 1–48 make both `fig 1d` (`20 + 5 * z`) and `fig 6e` (`25 + 5 * z`), so the 48 values in `fig 6e` B2:M5 (its two HSPA5 WT groups) are the `fig 1d` values plus 5. The same patient values appear again in `fig 7j`, `fig 7k`, `fig s12m` and `fig s12o`.
- The Fig. 7j and 7k scatter plots show the file's values point for point. The Fig. 7i violins have medians about twice the file's medians.

## Paper

Beibei Fu, Yan Xiong, Zhou Sha, Weiwei Xue, Binbin Xu, Shun Tan, Dong Guo, Feng Lin, Lulu Wang, Jianjian Ji, Yang Luo, Xiaoyuan Lin, Haibo Wu. "SEPTIN2 suppresses an IFN-γ-independent, proinflammatory macrophage activation pathway". *Nature Communications* (2023) 14: 7441. DOI: [10.1038/s41467-023-43283-2](https://doi.org/10.1038/s41467-023-43283-2). Europe PMC: [PMC10656488](https://europepmc.org/article/PMC/PMC10656488).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** They are in the paper's Source Data file, `41467_2023_43283_MOESM7_ESM.rar`, linked as "Source data" on the [article page](https://www.nature.com/articles/s41467-023-43283-2) and in [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10656488/). The archive holds the workbook `Source data for graphs.xlsx`; each sheet is one figure panel. Start with sheet `fig 7i`, cells A3:A22 (healthy individuals), B3:B30 (patients without cytokine storm) and C3:C11 (patients with cytokine storm), then sheet `fig 1d`, cells B2:M5. `generate.m` (one line per block, named by sheet and cells) and `blocks.csv` list every block's cells. `source_data_cells.csv` in this repository is a transcription of every non-empty cell of the workbook (sheet, cell, value), so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2023-PMC10656488-10.1038--s41467-023-43283-2-septin2-source-data.git
   cd Nature-Communications-2023-PMC10656488-10.1038--s41467-023-43283-2-septin2-source-data
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   `replay.py` uses NumPy only. MATLAB's `randn` is not available in NumPy, so `matlab_randn.py` re-implements it in a few dozen lines: MATLAB's Mersenne Twister seeded with 5489 (what `rng(0)` sets) and its ziggurat normal method. Its first draws are 0.5377, 1.8339, -2.2588, 0.8622, as in MATLAB. For the MATLAB version, install GNU Octave (or use MATLAB).
4. **Run the replay.**
   ```
   python replay.py
   ```
   Output:
   ```
   154 blocks in 32 sheets of 'Source data for graphs.xlsx' (MATLAB rng(0); randn, draws 1-1075, 1-based)
     fig s4h    134 of  134
     fig s4f    117 of  117
     fig 5k      78 of   78
     fig 7k      75 of   75
     fig 1e      56 of   56
     fig 7i      55 of   55
     fig 1d      48 of   48
     fig 6e      48 of   48
     fig s11d    48 of   48
     fig s4d     46 of   46
     fig 7j      41 of   41
     fig s12m    35 of   35
     fig s12j    30 of   30
     fig 4d      26 of   26
     fig s8q     21 of   21
     fig 2g      19 of   19
     fig s12o    18 of   18
     fig s6h     15 of   15
     fig 2i      13 of   13
     fig 3h      13 of   13
     fig 3d      12 of   12
     fig s1a     12 of   12
     fig s1c     12 of   12
     fig 2h       9 of    9
     fig 4i       9 of    9
     fig 4j       9 of    9
     fig 4o       8 of    8
     fig s4b      8 of    8
     fig s9j      8 of    8
     fig s8p      6 of    6
     fig 3c       5 of    5
     fig s4c      5 of    5
   largest |published - generated|: 2.49e-04
   1039 of 1039 claimed cells reproduced at the printed precision.
   ```
   Success is the last line `1039 of 1039 claimed cells reproduced at the printed precision.` and exit status 0. The script writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into GNU Octave started in the repository folder. In MATLAB, replace the first line with `rng(0); z = randn(48, 1);`. Octave's own `randn` is a different stream, so the first line reads MATLAB's starting state from `mt19937_seed5489_state.txt` and draws with the same method.
   ```matlab
   z = zig_randn_from_state(48, 'mt19937_seed5489_state.txt');  % in MATLAB: rng(0); z = randn(48, 1);
   fprintf('fig 1d B2:B5  %.4f %.4f %.4f %.4f\n', 20 + 5 * z(1:4))
   fprintf('fig 6e B2:B5  %.4f %.4f %.4f %.4f\n', 25 + 5 * z(1:4))
   fprintf('fig 7i A3:A6  %.4f %.4f %.4f %.4f\n', abs(1 + 0.5 * z(2:5)))
   ```
   Output:
   ```
   fig 1d B2:B5  22.6883 29.1694 8.7058 24.3109
   fig 6e B2:B5  27.6883 34.1694 13.7058 29.3109
   fig 7i A3:A6  1.9169 0.1294 1.4311 1.1594
   ```
   | printed | published cells |
   |---|---|
   | 22.6883, 29.1694, 8.7058, 24.3109 | sheet `fig 1d`, B2:B5 (Sept2fl/fl mouse 1: TNF-α, IL-1β, IL-6, IL-12 p40) |
   | 27.6883, 34.1694, 13.7058, 29.3109 | sheet `fig 6e`, B2:B5 (Sept2fl/fl+HSPA5 WT mouse 1: the same four cytokines) |
   | 1.9169, 0.1294, 1.4311, 1.1594 | sheet `fig 7i`, A3:A6 (healthy individuals 2–5) |
6. **The other language.**
   ```
   octave --no-gui --quiet replay.m
   ```
   Last line: `1039 of 1039 claimed cells reproduced at the printed precision.`

## Dataset

The Source Data workbook holds the individual values behind the paper's graphs, one sheet per panel. Data availability: "Source data are provided with this paper."

What the legends say the largest blocks are:

- `fig 7i`, `fig 7j`, `fig 7k` (Fig. 7 legend): "i qRT-PCR analysis of SEPT2 in PBMCs obtained from healthy individuals ( n = 21), influenza patients without cytokine storm ( n = 29) and influenza patients with cytokine storm ( n = 25). j , k Relative expressions of SEPT2 and proinflammatory cytokines, Il6 ( j ) and Il12b ( k ), in PBMCs obtained from influenza patients. n = 54 in each group ( j , k )." The Methods say: "Blood samples were obtained from Chongqing Public Health Medical Center."
- `fig s12m` (Supplementary Fig. 12 legend, Supplementary Information PDF `41467_2023_43283_MOESM1_ESM.pdf`): "m. qRT- PCR analysis of SEPT2 in PBMCs obtained from healthy individuals (n = 21, 10 males and 11 females), influenza patients without cytokine storm (n = 29, 19 males and 10 females) and influenza patients with cytokine storm (n = 25, 17 males and 8 females)."
- `fig 1d`, `fig 1e` (Fig. 1 legend): "d ELISA analysis of proinflammatory cytokines (TNF-α, IL-1β, IL-6, and IL-12 p40) in mice BALF at 7 dpi. n = 6 in each group ( d ). e Flow cytometry analysis of innate immune cell populations in mice lungs at 7 dpi. n = 6 in each group ( e )."
- `fig 6e` (Fig. 6 legend): "e ELISA analysis of proinflammatory cytokines in BALF at 7 dpi. n = 6 in each group ( e )."
- `fig s4f`, `fig s4h` (Supplementary Fig. 4 legend, same PDF): "f-h. Relative expression of SEPT2 (f), iNOS activity (g) and proinflammatory cytokines levels (Tnfα, Il1b, Il6 and Il12b) (h) were detected at indicated time points". It also says "n = 3 in each group (f-h). Data are shown as the mean ± s.e.m."

Statistical analysis: "Statistical analysis was performed using GraphPad Prism 8.3.0 and ImageJ 1.52a."

## Finding

The program below makes every reproduced block. There is one line per block, in sheet order, and the variable name gives the sheet and the block's first and last cell. It runs in MATLAB. In GNU Octave it runs too, but Octave's `randn` gives other numbers (`replay.m` handles that).

```matlab
% Source Data cells of Fu et al. (2023), Nat. Commun. 14, 7441, that equal MATLAB's randn after rng(0).
% One line per block: the block's cells, down a column or across a row, are a + b * z(draws).
% abs() marks the blocks whose file holds |a + b*z| in some cells (only those cells; the others are
% positive anyway). Variable names give the sheet and its first and last cell.
% 70 cells inside these blocks do not equal the code and are not counted as reproduced
% (rule 'miss' in block_cells.csv).
rng(0);
z = randn(1075, 1);
% sheet 'fig 1d'
fig_1d_B2_B5 = 20 + 5 * z(1:4);
fig_1d_C2_C5 = 20 + 5 * z(5:8);
fig_1d_D2_D5 = 20 + 5 * z(9:12);
fig_1d_E2_E5 = 20 + 5 * z(13:16);
fig_1d_F2_F5 = 20 + 5 * z(17:20);
fig_1d_G2_G5 = 20 + 5 * z(21:24);
fig_1d_H2_H5 = 20 + 5 * z(25:28);
fig_1d_I2_I5 = 20 + 5 * z(29:32);
fig_1d_J2_J5 = 20 + 5 * z(33:36);
fig_1d_K2_K5 = 20 + 5 * z(37:40);
fig_1d_L2_L5 = 20 + 5 * z(41:44);
fig_1d_M2_M5 = 20 + 5 * z(45:48);
% sheet 'fig 1e'
fig_1e_D3_L3 = 5 + 2 * z(21:29);
fig_1e_B6_F6 = 5.2 + 1.8 * z(55:59);
fig_1e_B9_M9 = 5.2 + 1.7 * z(67:78);
fig_1e_B10_M10 = 4.5 + 1.8 * z(79:90);
fig_1e_B11_M11 = 5.2 + 1.4 * z(91:102);
fig_1e_B12_L12 = 4.2 + 1.7 * z(103:113);
% sheet 'fig 2g'
fig_2g_B3_G3 = 100 + 37.5 * z(79:84);
fig_2g_B4_G4 = 150 + 37.5 * z(85:90);
fig_2g_Q2_Q5 = 75 + 35 * z(205:208);
fig_2g_R2_R4 = 75 + 35 * z(209:211);
% sheet 'fig 2h'
fig_2h_H3_L3 = 25 + 5 * z(271:275);
fig_2h_H5_M5 = 25 + 6 * z(439:444);
% first 36 of 194 lines; the full program is generate.m
```

- **Distributions.** Every block is a normal sample, `a + b * z`: a round mean `a` (0.75 to 1500) plus a round standard deviation `b` (0.2 to 200) times draws `z` of MATLAB's `randn`. The constants mostly have one or two decimals; one sheet, `fig s11d`, uses `21.63 + 7.22 * z`. Most cells hold the result rounded to 4 decimals (889 of 1,039). Others have 2, 3 or 5 decimals, and 13 cells carry 11 or 12 decimals. In five blocks some cells hold `abs(a + b * z)` where `a + b * z` is negative. These include the healthy individuals in `fig 7i` and the Il12b column of `fig 7k`.
- **Stream positions.** All blocks come from one stream, `rng(0)`, draws 1–1,075. The program draws once and indexes, because the file reuses the same draws in different sheets: 188 draws are used in two or more sheets. Draws 1–48 make 15 sheets' blocks, among them all 48 cells of `fig 1d` and `fig 6e`. Blocks run down a column or across a row, in the order of the draws.
- **Derived values.** The patient values repeat in other sheets cell for cell. `fig 7j` and `fig 7k` column B (Sept2 mRNA, 54 values) are `fig 7i` column B followed by column C. `fig s12m` splits the three `fig 7i` columns by sex in order. `fig s12o` repeats the first 12 values of `fig 7i` columns B and C. The first value of each `fig 7i` group is 1, the normalising value, and is not generated.
- **Disclosure.** The paper does not say that any value was simulated or generated. The only sentences about randomness concern assigning mice to groups ("indicated numbers of six- to eight-week-old mice were randomly grouped and treated accordingly in each experimental condition.").

To run the program and check its output against the file, see "How to reproduce".

## Published vs generated values

Sheet `fig 7i`, the first and last rows of the healthy-individual and without-storm columns (the full list for all 1,039 cells is in `compare.csv`). Generated values are rounded to the printed decimals; "draw" is the 1-based position in the `rng(0)` stream.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="3">fig 7i, A: Healthy Individuals</th><th colspan="3">fig 7i, B: Patients without cytokine storm</th></tr>
<tr><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th></tr>
<tr><td>2</td><td>1</td><td>(not generated)</td><td></td><td>1</td><td>(not generated)</td><td></td></tr>
<tr><td>3</td><td>1.9169</td><td>1.9169</td><td>2</td><td>1.4458</td><td>1.4458</td><td>82</td></tr>
<tr><td>4</td><td>0.1294</td><td>0.1294 (abs)</td><td>3</td><td>1.3989</td><td>1.3989</td><td>83</td></tr>
<tr><td>5</td><td>1.4311</td><td>1.4311</td><td>4</td><td>2.0938</td><td>2.0938</td><td>84</td></tr>
<tr><td>6</td><td>1.1594</td><td>1.1594</td><td>5</td><td>0.8978</td><td>0.8978</td><td>85</td></tr>
<tr><td colspan="7">(rows in between: see compare.csv)</td></tr>
<tr><td>21</td><td>1.7086</td><td>1.7086</td><td>20</td><td>0.4027</td><td>0.4027</td><td>100</td></tr>
<tr><td>22</td><td>1.3357</td><td>1.3357</td><td>21</td><td>1.7202</td><td>1.7202</td><td>101</td></tr>
<tr><td colspan="7">(rows in between: see compare.csv)</td></tr>
<tr><td>29</td><td></td><td></td><td></td><td>1.6697</td><td>1.6697</td><td>108</td></tr>
<tr><td>30</td><td></td><td></td><td></td><td>2.1559</td><td>2.1559</td><td>109</td></tr>
</table>


## Figures compared with the source data

`make_overlays.py` draws the workbook's values on seven published panels (raster images, calibrated from two labelled ticks per axis).

| panel | plotted as | file values | agreement | tolerance |
|---|---|---|---|---|
| Fig. 1e | bar = mean of 6 | 168 | 22 of 28 bar tops at the file's means | 3 px = 0.13 |
| Fig. 5k | mean of 3 per time point | 117 | 37 of 39 plotted means at the file's means | 3 px = 0.06 |
| Fig. 7i | violin, median and quartiles | 75 | 0 of 3 plotted medians at the file's medians | 2 px = 0.06 |
| Fig. 7j | scatter (Il6 vs Sept2) | 108 | 54 of 54 file points fall on a plotted dot; 0 of 39 dot blobs have no file point | 2 px |
| Fig. 7k | scatter (Il12b vs Sept2) | 108 | 54 of 54 file points fall on a plotted dot; 0 of 42 dot blobs have no file point | 2 px |
| Supplementary Fig. 4f | mean of 3 per time point | 234 | 54 of 78 plotted means at the file's means | 3 px = 0.20 |
| Supplementary Fig. 4h | mean of 3 per time point | 936 | 243 of 312 plotted means at the file's means | 3 px |

- **Fig. 1e:** 22 of 28 bar tops lie at the file's means; the other 6 bar tops are covered by plotted dots, and the file's values sit on the dots of every group.
- **Fig. 5k:** 37 of 39 plotted means lie at the file's means.
- **Fig. 7i:** the plotted median lines are at 2.66, 2.66 and 1.50; the file's medians are 1.34, 1.35 and 0.76. The published violins are about twice as high as the file's values.
- **Fig. 7j and 7k:** every file point falls on a plotted dot and every dot has a file point.
- **Supplementary Fig. 4f and 4h:** most of the rest are overlapping markers of different groups at one time point; by eye they sit at the file's means.

## Figure overlays

In each image the published panel is on the left. On the right, cells that `replay.py` reproduces are red and the file's other values for the panel are blue. They are drawn as short dashes for dot plots and as markers at (x, y) for scatter plots, and the recomputed means or medians are marked as each image's legend says.

![Fig. 1e: published, and with the Source Data values drawn on top](overlays/figure_1e_overlay.png)

Fig. 1e of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. 5k: published, and with the Source Data values drawn on top](overlays/figure_5k_overlay.png)

Fig. 5k of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. 7i: published, and with the Source Data values drawn on top](overlays/figure_7i_overlay.png)

Fig. 7i of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. 7j: published, and with the Source Data values drawn on top](overlays/figure_7j_overlay.png)

Fig. 7j of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. 7k: published, and with the Source Data values drawn on top](overlays/figure_7k_overlay.png)

Fig. 7k of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. S4f: published, and with the Source Data values drawn on top](overlays/figure_S4f_overlay.png)

Fig. S4f of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

![Fig. S4h: published, and with the Source Data values drawn on top](overlays/figure_S4h_overlay.png)

Fig. S4h of Fu et al. 2023 (CC BY 4.0), with the Source Data values drawn on top.

## Supporting observations

From `python checks.py`:

1. **Null control.** The same search on two unrelated NumPy streams (`RandomState(1001)`, `RandomState(1002)`) finds 0 blocks of four or more cells, against 133 in the MATLAB stream. It finds 147 and 144 three-cell fits, so three-cell runs count only when they share the constants of a longer block in the same sheet (21 blocks).
2. **Coverage.** The 1,039 reproduced cells are in 32 of 123 sheets, which hold 4,629 of the workbook's 8,536 numeric cells.
3. **Draw reuse.** 410 distinct draws supply the 1,039 cells. 188 draws are used in two or more sheets.
4. **Patient groups.** The `fig 7i` columns hold 21, 29 and 25 values, as the legend's n, each starting with 1. The male and female columns of `fig s12m` hold the same values as the three `fig 7i` columns, in order.
5. **Fig. 7j–k statistics.** Spearman correlations recomputed from the file equal the printed ones: r = -0.3165, p = 0.0197 (7j) and r = -0.2834, p = 0.0378 (7k).
6. **Fig. 7i statistics.** An exact Mann–Whitney test on the file that allows for ties (each group starts with the normalising 1) gives p = 0.9263, 0.0079 and 0.0007, the values the figure prints. SciPy's exact test, which ignores ties, gives 0.9379, 0.0083 and 0.0008, and the normal approximation 0.9295, 0.0090 and 0.0010.
7. **Cells inside blocks that differ.** 70 cells sit inside a block but do not equal the recipe. 50 of them differ from it by a whole number, for example `fig 4d` L2 = 930.022611968696, which is the recipe plus 400.00000. 3 differ by one unit in the last digit, and 17 by other amounts.
8. **Screen of the unexplained patient columns.** `rngdetect` 0.6.1 screened `fig 7i` C3:C26 and `fig 7j` A3:A55 against its index of 34,246 streams. Its only hit was `fig 7i` C5:C11, `rng(0)` draws 138–144 with 0.75 + 0.375 z, a run already inside the `fig 7i` C3:C11 block.

## Not explained

- **Most of the workbook.** 91 sheets, and many cells of the 32 sheets with blocks, are not reproduced. Examples are 18 of the 25 with-storm values in `fig 7i` column C (C12:C26, C4 and C10, and the leading 1) and the Il6 column of `fig 7j` (A3:A55, except two three-cell runs).
- **The 70 cells inside blocks that differ from the recipe** (observation 7). Most of them differ by a whole number (+3, −400, +60). Possible explanations are that a constant was added to some cells after generation, or that those cells were edited by hand.
- **Fig. 7i.** The published violins sit about twice as high as the file's values (medians 2.66, 2.66, 1.50 against 1.34, 1.35, 0.76). The same values appear at the file's positions in Fig. 7j–k. The printed Mann–Whitney p values (0.9263, 0.0079, 0.0007) do follow from the file's values (observation 6).
- **175 three-cell runs** fit `a + b * z` with round constants but are not claimed. The null streams give about 145 such fits, so most of them may be chance.

## Open checks

- `generate.m` has not been run in MATLAB itself. The match rests on the NumPy and Octave re-implementations of MATLAB's `randn`; their first draws (0.5377, 1.8339, -2.2588, 0.8622, printed by `replay.m`) are MATLAB's documented first values after `rng(0)`.
- No earlier version (preprint or thesis) was found in Europe PMC's preprint index.
- The Peer Review File (supplementary PDF) has no remark on the values. Reviewer 1 asked for a test of sex differences in the patient groups, and the authors added Supplementary Fig. 12m in response.
- Panels with reproduced cells that were not compared with the published figure: `fig 1d`, `fig 6e`, `fig s11d`, `fig s4d`, `fig s12m`, `fig s12j`, and 19 sheets with fewer than 30 reproduced cells each.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Technical notes

- `rng(0)` sets MATLAB's Mersenne Twister (MT19937) to seed 5489, the same state as `rng('default')`. `randn` then uses a 256-layer ziggurat on that stream's 32-bit words. `matlab_randn.py` and `zig_randn_from_state.m` implement this, and `mt19937_seed5489_state.txt` holds MATLAB's 625-word starting state for Octave.
- `find_blocks.py` fits `a + b * z` to every run of three neighbouring cells, down columns and across rows, at every stream position 1–1,997. It keeps fits whose `a` and `b` round to 0–3 decimals and extends each fit along its column or row, allowing one differing cell. A cell counts as reproduced when it equals the generated value to half a unit of its last printed digit (never looser than the block's precision). Blocks need at least four plain matches, or three plus the constants of a longer block in the same sheet.
- `compare.csv` gives the draw as a 0-based index (draw 0 is MATLAB's first `randn` value).
- The "Generator details" table and `rngdetect_replay_kit/` also count stream positions from 0, one less than the 1-based draws in the rest of this README. The kit covers the 426 cells of the original screen, all of which are among the 1,039 cells here.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `4.5 + 1.8 * draw` | — | 78–89 | 12 of 12 |
| F1B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `5.2 + 1.4 * draw` | — | 90–101 | 12 of 12 |
| F1B3 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `5.2 + 1.7 * draw` | — | 70–77 | 8 of 8 |
| F1B4 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `4.2 + 1.7 * draw` | — | 102–109 | 8 of 8 |
| F2B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 0.2 * draw` | — | 111–123 | 13 of 13 |
| F2B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 0.2 * draw` | — | 124–136 | 13 of 13 |
| F2B3 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 0.2 * draw` | — | 137–149 | 13 of 13 |
| F2B4 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 0.2 * draw` | — | 150–162 | 13 of 13 |
| F2B5 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 0.2 * draw` | — | 163–175 | 13 of 13 |
| F2B6 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 0.2 * draw` | — | 176–188 | 13 of 13 |
| F3B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1.3 + 0.5 * draw` | — | 81–108 | 28 of 28 |
| F3B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1 + 0.5 * draw` | — | 1–20 | 18 of 18 |
| F4B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1.3 + 0.5 * draw` | — | 81–108 | 28 of 28 |
| F5B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1.3 + 0.5 * draw` | — | 81–108 | 28 of 28 |
| F5B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1 + 1 * draw` | — | 11–18 | 8 of 8 |
| F6B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1 + 0.5 * draw` | — | 11–20 | 10 of 10 |
| F6B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1 + 0.5 * draw` | — | 1–9 | 7 of 7 |
| F6B3 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1.3 + 0.5 * draw` | — | 84–91 | 8 of 8 |
| F7B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `1.3 + 0.5 * draw` | — | 81–91 | 11 of 11 |
| F8B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 247–259 | 13 of 13 |
| F8B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 260–272 | 13 of 13 |
| F8B3 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 273–285 | 13 of 13 |
| F8B4 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 286–298 | 13 of 13 |
| F8B5 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 299–311 | 13 of 13 |
| F8B6 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 312–324 | 13 of 13 |
| F8B7 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 325–337 | 13 of 13 |
| F8B8 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 338–350 | 13 of 13 |
| F8B9 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `2 + 0.75 * draw` | — | 234–246 | 12 of 12 |
| F9B1 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `10 + 4 * draw` | — | 156–167 | 12 of 12 |
| F9B2 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 1.5 * draw` | — | 81–90 | 10 of 10 |
| F9B3 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `3 + 1.5 * draw` | — | 94–103 | 10 of 10 |
| F9B4 | 41467_2023_43283_MOESM7_ESM | `matlab:normal`, seed 0, value = `10 + 4 * draw` | — | 182–190 | 9 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `source_data_cells.csv` | transcription of every non-empty cell of `Source data for graphs.xlsx` (sheet, cell, row, column, kind, value) |
| `make_csv.py` | writes `source_data_cells.csv` from the workbook |
| `matlab_randn.py` | NumPy re-implementation of MATLAB `rng(0)`; `randn` |
| `find_blocks.py` | the block search; writes `blocks.csv` and `block_cells.csv`; `--null` runs the null control |
| `blocks.csv`, `block_cells.csv` | blocks found (tiers A and B claimed, `-` unclaimed) and cell-to-draw assignment |
| `replay.py` | regenerates every claimed cell with NumPy and compares; writes `compare.csv` |
| `compare.csv` | sheet, cell, block, draw (0-based), rule, constants, published, generated, diff for all 1,039 cells |
| `generate.m` | the complete MATLAB program that makes every block |
| `write_generate.py` | writes `generate.m` and `recipe_cells.csv` from `blocks.csv` |
| `replay.m`, `recipe_cells.csv` | the replay in MATLAB / GNU Octave |
| `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | MATLAB's `randn` for Octave, and MATLAB's starting state for seed 5489 |
| `checks.py` | supporting observations |
| `make_overlays.py`, `overlays/`, `figure_comparison.csv` | the figure comparison |
| `readme_tables.py` | prints the README's tables from `compare.csv`, `blocks.csv` and `figure_comparison.csv` |
| `screen/` | the null-control summary and the `rngdetect` screen of two patient columns |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by the National Natural Science Foundation of China (No. 81970008, H.W., No. 82000020, X.L., No. 82241059, Y.L., No. 82125022, Y.L.), Fundamental Research Funds for the Central Universities (No. 2023CDJXY-009 and 2019CDYGZD009, H.W.), Natural Science Foundation of Chongqing, China (No. CSTB2023NSCQ-MSX0402, H.W.) and Chongqing Talents: Exceptional Young Talents Project (No. cstc2021ycjhbgzxm0099, H.W.). The funders had no role in study design, data collection and analysis, decision to publish, or preparation of the manuscript."
