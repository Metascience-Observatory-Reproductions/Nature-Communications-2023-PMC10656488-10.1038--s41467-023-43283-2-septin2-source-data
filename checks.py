"""Consistency checks on the Source Data workbook that need no generator, plus summaries of the block
table. Reads source_data_cells.csv, blocks.csv, block_cells.csv, compare.csv (run replay.py first),
screen/null_control.txt and figure_comparison.csv (run make_overlays.py first, if present).
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
cells = {(r["sheet"], r["cell"]): r["value"]
         for r in csv.DictReader(open(HERE / "source_data_cells.csv", encoding="utf-8")) if r["kind"] == "number"}
blocks = list(csv.DictReader(open(HERE / "blocks.csv", encoding="utf-8")))
claimed = [b for b in blocks if b["tier"] in ("A", "B")]
bcells = [r for r in csv.DictReader(open(HERE / "block_cells.csv", encoding="utf-8")) if r["tier"] in ("A", "B")]
comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
repro = {(r["sheet"], r["cell"]) for r in comp}


def col(sheet, letter, r0, r1):
    out = []
    for r in range(r0, r1 + 1):
        v = cells.get((sheet, f"{letter}{r}"))
        if v is not None:
            out.append(float(v))
    return np.array(out)


def unit(t):
    return 1.0 if t.endswith(".0") else 10.0 ** -len(t.split(".")[1])


n = 0


def obs(title):
    global n
    n += 1
    print(f"\n{n}. {title}")


obs("Null control (find_blocks.py --null): the same search on streams no program in the paper used")
print("   MATLAB rng(0); randn: tier A blocks %d, tier B blocks %d" %
      (sum(b["tier"] == "A" for b in blocks), sum(b["tier"] == "B" for b in blocks)))
for line in (HERE / "screen" / "null_control.txt").read_text().splitlines():
    print("   " + line)

obs("Coverage of the workbook")
nsheets = len({s for s, _ in cells})
sheets_hit = Counter(s for s, _ in repro)
print(f"   {len(repro)} reproduced cells in {len(sheets_hit)} of {nsheets} sheets "
      f"({sum(1 for k in cells if k[0] in sheets_hit)} numeric cells in those sheets; "
      f"{len(cells)} in the workbook)")
kit = list(csv.DictReader(open(HERE / "rngdetect_replay_kit" / "published_values.csv", encoding="utf-8"))) \
    if (HERE / "rngdetect_replay_kit" / "published_values.csv").exists() else []
if kit:
    import re
    keys = {(m.group(1), m.group(2)) for k in kit for m in [re.match(r".*\[(.*)\] (\w+)", k["location"])]}
    print(f"   the screen's replay kit lists {len(keys)} cells; {len(keys & repro)} of them are among the "
          f"{len(repro)} reproduced here")

obs("Draws shared between sheets (one stream, restarted)")
use = defaultdict(set)
for r in bcells:
    if r["rule"] != "miss":
        use[int(r["draw"])].add(r["sheet"])
shared = [k for k, v in use.items() if len(v) > 1]
print(f"   {len(use)} distinct draws (1-based {min(use) + 1}-{max(use) + 1}) supply {len(repro)} cells; "
      f"{len(shared)} draws are used in two or more sheets")
print("   sheets that use draws in each range (in brackets: how many of the range's draws the sheet uses)")
for d0, d1 in ((0, 47), (48, 95), (96, 199), (200, 1074)):
    s = Counter(x for k in range(d0, d1 + 1) for x in use.get(k, ()))
    print(f"   draws {d0 + 1}-{d1 + 1}: " + ", ".join(f"{k} ({v})" for k, v in sorted(s.items())))

obs("Patient groups (Fig. 7i-k, Supplementary Fig. 12m, o)")
h, wo, w = col("fig 7i", "A", 2, 30), col("fig 7i", "B", 2, 30), col("fig 7i", "C", 2, 30)
print(f"   fig 7i column lengths {len(h)}, {len(wo)}, {len(w)} (caption: n = 21, 29, 25); "
      f"first cell of each = {h[0]:g}, {wo[0]:g}, {w[0]:g}")
for name, letter, arr in (("healthy", "A", h), ("without storm", "B", wo), ("with storm", "C", w)):
    k = sum(("fig 7i", f"{letter}{r}") in repro for r in range(2, 31))
    print(f"   {name}: {k} of {len(arr)} cells reproduced")
s12 = [col("fig s12m", L, 2, 20) for L in "ABCDEF"]
print(f"   fig s12m column lengths {[len(x) for x in s12]} (SI caption: 10 and 11, 19 and 10, 17 and 8)")
same = [sorted(np.r_[s12[0], s12[1]]) == sorted(h), sorted(np.r_[s12[2], s12[3]]) == sorted(wo),
        sorted(np.r_[s12[4], s12[5]]) == sorted(w)]
print(f"   males + females in fig s12m hold the same values as fig 7i's three columns: {same}")
print(f"   fig s12m A2:A11 = fig 7i A2:A11 and B2:B12 = fig 7i A12:A22, in order: "
      f"{list(s12[0]) == list(h[:10])}, {list(s12[1]) == list(h[10:])}")
j_b, k_b = col("fig 7j", "B", 2, 55), col("fig 7k", "B", 2, 55)
print(f"   fig 7j and 7k column B (Sept2 mRNA, 54 values) = fig 7i column B then column C, in order: "
      f"{list(j_b) == list(np.r_[wo, w])}, {list(k_b) == list(np.r_[wo, w])}")
o_a, o_b = col("fig s12o", "A", 2, 13), col("fig s12o", "B", 2, 13)
print(f"   fig s12o column A (12 values, label 'Patients without cytokine storm') = fig 7i B2:B13: "
      f"{list(o_a) == list(wo[:12])}; column B ('DMSO', label 'Patients with cytokine storm') = fig 7i C2:C13: "
      f"{list(o_b) == list(w[:12])}")

obs("Fig. 7j and 7k statistics recomputed from the file (caption: Spearman rank correlation)")
for sh, lab in (("fig 7j", "r = -0.3165, p = 0.0197"), ("fig 7k", "r = -0.2834, p = 0.0378")):
    x, y = col(sh, "A", 2, 55), col(sh, "B", 2, 55)
    r = stats.spearmanr(x, y)
    print(f"   {sh}: n = {len(x)}, Spearman r = {r.statistic:.4f}, p = {r.pvalue:.4f}  (printed: {lab})")

def exact_mw_ties(x, y):
    """Exact two-sided Mann-Whitney p that allows for ties: the permutation distribution of the
    midrank sum of x, counted over all ways to choose len(x) of the pooled values."""
    r2 = (2 * stats.rankdata(np.concatenate([x, y]))).astype(int)  # doubled midranks are integers
    n1 = len(x)
    dp = [defaultdict(int) for _ in range(n1 + 1)]
    dp[0][0] = 1
    for r in r2:
        for k in range(n1 - 1, -1, -1):
            for s, c in list(dp[k].items()):
                dp[k + 1][s + r] += c
    mean = n1 * (len(r2) + 1)
    dev = abs(int(r2[:n1].sum()) - mean)
    return sum(c for s, c in dp[n1].items() if abs(s - mean) >= dev) / sum(dp[n1].values())


obs("Fig. 7i statistics recomputed from the file (caption: Mann-Whitney U test, two-sided)")
printed = {"healthy vs without": "0.9263", "healthy vs with": "0.0079", "without vs with": "0.0007"}
for (lab, (x, y)) in zip(printed, ((h, wo), (h, w), (wo, w))):
    pe = stats.mannwhitneyu(x, y, method="exact").pvalue
    pa = stats.mannwhitneyu(x, y, method="asymptotic").pvalue
    pt = exact_mw_ties(x, y)
    print(f"   {lab}: exact p with ties = {pt:.4f}, exact p ignoring ties = {pe:.4f}, "
          f"normal approximation p = {pa:.4f}  (printed p = {printed[lab]})")
for lab, x in (("healthy", h), ("without", wo), ("with", w)):
    q = np.percentile(x, [25, 50, 75])
    print(f"   {lab}: file quartiles {q[0]:.3f} / median {q[1]:.3f} / {q[2]:.3f}; range {x.min():.3f}-{x.max():.3f}")

obs("Cells inside blocks that do not equal the recipe")
miss = [r for r in csv.DictReader(open(HERE / "block_cells.csv", encoding="utf-8"))
        if r["tier"] in ("A", "B") and r["rule"] == "miss"]
bmap = {b["block"]: b for b in blocks}
from matlab_randn import matlab_randn  # noqa: E402
z = matlab_randn(1100)
kinds = Counter()
for r in miss:
    b = bmap[r["block"]]
    t = cells[(r["sheet"], r["cell"])]
    g = float(b["a"]) + float(b["b"]) * z[int(r["draw"])]
    d = float(t) - g
    u = unit(t)
    if abs(d) <= 1.5 * u:
        k = "within 1 unit of the last printed digit"
    elif abs(d - round(d)) <= 0.5 * u and round(d) != 0:
        k = "differs by a whole number"
    else:
        k = "other"
    kinds[k] += 1
    print(f"   {r['sheet']:9s} {r['cell']:5s} draw {int(r['draw']) + 1:4d}: published {t:>9s}, "
          f"recipe {g:.6f}, diff {d:+.5f}  ({k})")
print("   " + "; ".join(f"{v} {k}" for k, v in kinds.items()) + f"; {len(miss)} cells in all")

if (HERE / "figure_comparison.csv").exists():
    obs("Figure comparison (make_overlays.py, figure_comparison.csv)")
    for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
        print(f"   {r['panel']}: {r['result']}")

js = sorted((HERE / "screen" / "fig7_patient_columns").glob("*.json"))
if js:
    import json
    obs("rngdetect screen of the two longest unexplained patient columns (screen/fig7_patient_columns.csv)")
    d = json.loads(js[0].read_text(encoding="utf-8"))
    print(f"   columns screened: fig 7i C3:C26 (with storm, 24 values), fig 7j A3:A55 (Il6 mRNA, 53 values); "
          f"index of {d['provenance']['index']['n_streams']} streams, rngdetect {d['provenance']['rngdetect_version']}")
    for h in d["hits"]:
        r0 = 3 + h["obs_start"]
        d0 = h["extra"]["stream_offset_of_obs0"] + h["obs_start"] + 1
        print(f"   hit: {h['family']}, rows {r0}-{r0 + h['n'] - 1}: {h['generator']} seed {h['seed']}, "
              f"1-based draws {d0}-{d0 + h['n'] - 1}, a = {h['a']:.4f}, b = {h['b']:.4f}, "
              f"log10 chance {h['log10_chance']:.1f}")
    print("   these cells are inside the fig 7i C3:C11 block found by find_blocks.py; no other part of "
          "the two columns matched a stream in the index")
