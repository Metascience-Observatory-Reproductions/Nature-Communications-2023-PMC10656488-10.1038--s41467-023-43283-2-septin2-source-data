"""Write generate.m (the recipe as one plain MATLAB program) and recipe_cells.csv (the numeric table
replay.m reads) from blocks.csv, block_cells.csv and source_data_cells.csv.

generate.m: rng(0); z = randn(1075, 1); then one line per claimed block, in sheet order, with its
constants and its 1-based draw range. MATLAB indexes from 1, so draw k (0-based) is z(k + 1).
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
blocks = [r for r in csv.DictReader(open(HERE / "blocks.csv", encoding="utf-8")) if r["tier"] in ("A", "B")]
bcells = defaultdict(list)
for r in csv.DictReader(open(HERE / "block_cells.csv", encoding="utf-8")):
    bcells[r["block"]].append(r)
cells = {(r["sheet"], r["cell"]): r["value"]
         for r in csv.DictReader(open(HERE / "source_data_cells.csv", encoding="utf-8")) if r["kind"] == "number"}


def sheet_key(s):
    parts = s.split()[1]
    supp = parts.startswith("s")
    num = "".join(ch for ch in parts.lstrip("s") if ch.isdigit())
    return (supp, int(num), parts)


ndraw = max(int(b["last_draw"]) for b in blocks) + 1
nmiss = sum(c["rule"] == "miss" for b in blocks for c in bcells[b["block"]])
lines = [
    "% Source Data cells of Fu et al. (2023), Nat. Commun. 14, 7441, that equal MATLAB's randn after rng(0).",
    "% One line per block: the block's cells, down a column or across a row, are a + b * z(draws).",
    "% abs() marks the blocks whose file holds |a + b*z| in some cells (only those cells; the others are",
    "% positive anyway). Variable names give the sheet and its first and last cell.",
    f"% {nmiss} cells inside these blocks do not equal the code and are not counted as reproduced",
    "% (rule 'miss' in block_cells.csv).",
    "rng(0);",
    f"z = randn({ndraw}, 1);",
]
cur = None
for b in sorted(blocks, key=lambda b: (sheet_key(b["sheet"]), int(b["first_draw"]), b["first_cell"])):
    if b["sheet"] != cur:
        cur = b["sheet"]
        lines.append(f"% sheet '{cur}'")
    var = f"{cur.replace(' ', '_')}_{b['first_cell']}_{b['last_cell']}"
    lo, hi = int(b["first_draw"]) + 1, int(b["last_draw"]) + 1
    expr = f"{b['a']} + {b['b']} * z({lo}:{hi})"
    if any(c["rule"] == "abs" for c in bcells[b["block"]]):
        expr = f"abs({expr})"
    lines.append(f"{var} = {expr};")
(HERE / "generate.m").write_text("\n".join(lines) + "\n")

with open(HERE / "recipe_cells.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["block_no", "draw_1based", "a", "b", "use_abs", "published", "tolerance"])
    for i, b in enumerate(blocks, 1):
        cs = [c for c in bcells[b["block"]] if c["rule"] != "miss"]
        units = [10.0 ** -len(cells[(c["sheet"], c["cell"])].split(".")[1]) if not cells[(c["sheet"], c["cell"])].endswith(".0") else 1.0 for c in bcells[b["block"]]]
        ub = max(u for u in units if u <= 1e-3)
        for c in cs:
            t = cells[(c["sheet"], c["cell"])]
            u = 1.0 if t.endswith(".0") else 10.0 ** -len(t.split(".")[1])
            w.writerow([i, int(c["draw"]) + 1, b["a"], b["b"], int(c["rule"] == "abs"), t, repr(0.5 * min(u, ub) + 1e-9)])
print(f"generate.m: {len(lines)} lines, {len(blocks)} blocks; recipe_cells.csv written")
