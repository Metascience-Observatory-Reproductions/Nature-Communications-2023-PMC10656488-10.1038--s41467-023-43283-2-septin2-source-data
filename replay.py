"""Regenerate the Source Data cells of Fu et al. (2023), Nat. Commun. 14, 7441, "SEPTIN2 suppresses an
IFN-gamma-independent, proinflammatory macrophage activation pathway"
(https://doi.org/10.1038/s41467-023-43283-2), that equal MATLAB's randn after rng(0), and compare every cell.

The recipe is in blocks.csv: each block is a run of cells down a column or across a row, cell i taking
    value = a + b * z(first_draw + i)          (0-based draw numbers; z = randn after rng(0))
and, in the cells block_cells.csv marks "abs", the absolute value |a + b * z|. Cells marked "miss" lie
inside a block but do not equal the recipe; they are not counted here (checks.py lists them).

Only tier A and B blocks are claimed (see find_blocks.py). A cell is reproduced when the published
value equals the generated one at the printed precision: |published - generated| <= half a unit of the
last digit stored in the file (never looser than the block's own precision).

Writes compare.csv (sheet, cell, block, draw, rule, published, generated, diff = published - generated)
and exits non-zero unless every claimed cell is reproduced.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

from matlab_randn import matlab_randn

HERE = Path(__file__).resolve().parent


def unit(text):
    if text.endswith(".0"):
        return 1.0
    return 10.0 ** -len(text.split(".")[1]) if "." in text else 1.0


def main():
    cells = {(r["sheet"], r["cell"]): r["value"]
             for r in csv.DictReader(open(HERE / "source_data_cells.csv", encoding="utf-8")) if r["kind"] == "number"}
    blocks = {r["block"]: r for r in csv.DictReader(open(HERE / "blocks.csv", encoding="utf-8")) if r["tier"] in ("A", "B")}
    bcells = [r for r in csv.DictReader(open(HERE / "block_cells.csv", encoding="utf-8")) if r["block"] in blocks]
    z = matlab_randn(1100)
    # block precision: the coarsest last digit among its cells printed with 3 or more decimals
    # (a cell stored as 1.2 in a 4-decimal block is held to 4 decimals)
    u_block = {}
    for r in bcells:
        u = unit(cells[(r["sheet"], r["cell"])])
        if u <= 1e-3:
            u_block[r["block"]] = max(u_block.get(r["block"], 0), u)
    rows, n_ok, n_all, worst = [], 0, 0, 0.0
    per_sheet, per_sheet_ok = Counter(), Counter()
    for r in bcells:
        if r["rule"] == "miss":
            continue
        b = blocks[r["block"]]
        g = float(float(b["a"]) + float(b["b"]) * z[int(r["draw"])])
        if r["rule"] == "abs":
            g = abs(g)
        text = cells[(r["sheet"], r["cell"])]
        p = float(text)
        d = p - g
        ok = abs(d) <= 0.5 * min(unit(text), u_block[r["block"]]) + 1e-9
        n_all += 1
        n_ok += ok
        per_sheet[r["sheet"]] += 1
        per_sheet_ok[r["sheet"]] += ok
        worst = max(worst, abs(d))
        rows.append({"sheet": r["sheet"], "cell": r["cell"], "block": r["block"], "draw": r["draw"],
                     "rule": "abs(a + b*z)" if r["rule"] == "abs" else "a + b*z",
                     "a": b["a"], "b": b["b"], "published": text, "generated": repr(g),
                     "diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(blocks)} blocks in {len(per_sheet)} sheets of 'Source data for graphs.xlsx' "
          f"(MATLAB rng(0); randn, draws {min(int(b['first_draw']) for b in blocks.values()) + 1}-"
          f"{max(int(b['last_draw']) for b in blocks.values()) + 1}, 1-based)")
    for s in sorted(per_sheet, key=lambda s: (-per_sheet[s], s)):
        print(f"  {s:9s} {per_sheet_ok[s]:4d} of {per_sheet[s]:4d}")
    print(f"largest |published - generated|: {worst:.2e}")
    print(f"{n_ok} of {n_all} claimed cells reproduced at the printed precision.")
    sys.exit(0 if n_ok == n_all else 1)


if __name__ == "__main__":
    main()
