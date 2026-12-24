"""Search every sheet of the Source Data workbook for runs of cells equal to a + b * randn.

Reads source_data_cells.csv (the transcription) and the first 2,000 draws of MATLAB's randn after
rng(0) (matlab_randn.py). Writes blocks.csv (one row per block) and block_cells.csv (one row per
cell of each block). With --null it runs the identical search on two other normal streams (NumPy
RandomState(1001) and (1002) standard_normal), which no program in the paper can have used, and
writes how many blocks each finds to screen/null_control.txt.

Search, for every column and every row of every sheet:
  1. take each run of 3 adjacent numeric cells printed with at least 3 decimals;
  2. for each stream position k (0-1996), fit value = a + b * z[k..k+2] by least squares;
  3. keep the fit if a and b rounded to 0-3 decimals reproduce all 3 cells at their printed
     precision (|published - (a + b z)| <= half a unit of the last printed digit);
  4. extend the run in both directions along the line, one draw per cell, while cells keep
     reproducing; a cell may also equal |a + b z| ("abs"); one non-reproducing cell inside a run is
     allowed and recorded as a miss, two in a row end the run.
A cell is claimed by at most one block (longest first).
Tiers:  A = at least 4 cells equal to a + b z (cells equal to |a + b z| are claimed with them but
            do not count towards the 4);
        B = 3 such cells, a and b with at most 2 decimals, and another block in the same sheet
            with the same a and b within 100 draws.
Other 3-cell fits are written to blocks.csv with tier "-" and are not claimed.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from matlab_randn import matlab_randn

HERE = Path(__file__).resolve().parent
NDRAWS = 2000
W = 3


def unit(text):
    """One unit of the last digit of a value as stored (repr of the float)."""
    if "e" in text or text.endswith(".0"):
        return 1.0 if text.endswith(".0") else 1e-6
    return 10.0 ** -len(text.split(".")[1]) if "." in text else 1.0


def col_letter(c):
    s = ""
    while c:
        c, r = divmod(c - 1, 26)
        s = chr(65 + r) + s
    return s


def load_cells():
    grid = defaultdict(dict)
    for r in csv.DictReader(open(HERE / "source_data_cells.csv", encoding="utf-8")):
        if r["kind"] == "number":
            grid[r["sheet"]][(int(r["row"]), int(r["col"]))] = r["value"]
    return grid


def lines_of(cells):
    """Runs of adjacent numeric cells along every column (down) and every row (across)."""
    out = []
    for orient, key, pos in (("col", 1, 0), ("row", 0, 1)):
        by_line = defaultdict(list)
        for rc in cells:
            by_line[rc[key]].append(rc)
        for line, rcs in by_line.items():
            rcs.sort(key=lambda t: t[pos])
            run = [rcs[0]]
            for rc in rcs[1:]:
                if rc[pos] == run[-1][pos] + 1:
                    run.append(rc)
                else:
                    out.append((orient, run))
                    run = [rc]
            out.append((orient, run))
    return out


def match(text, g, u_block):
    """Reproduced at the printed precision: within half a unit of the cell's last digit, and never
    looser than the block's own precision (a cell stored as 1.2 in a 4-decimal block must be within
    0.00005)."""
    v, t = float(text), 0.5 * min(unit(text), u_block) + 1e-9
    if abs(v - g) <= t:
        return "round"
    if abs(v - abs(g)) <= t:
        return "abs"
    return None


def search(z, grid):
    Zw = sliding_window_view(z, W)
    Zc = Zw - Zw.mean(1, keepdims=True)
    Zss = (Zc ** 2).sum(1)
    found = {}
    for sheet, cells in grid.items():
        for orient, run in lines_of(cells):
            step = (1, 0) if orient == "col" else (0, 1)
            for s in range(len(run) - W + 1):
                win = run[s:s + W]
                txt = [cells[rc] for rc in win]
                u = np.array([unit(t) for t in txt])
                if u.max() > 1e-3:
                    continue
                v = np.array([float(t) for t in txt])
                if np.ptp(v) == 0:
                    continue
                vc = v - v.mean()
                b = (Zc * vc).sum(1) / Zss
                ok = np.nonzero((np.abs(vc[None, :] - b[:, None] * Zc) <= u[None, :]).all(1))[0]
                for k in ok:
                    a_fit = v.mean() - b[k] * Zw[k].mean()
                    for nd in range(4):
                        a, bb = round(a_fit, nd), round(b[k], nd)
                        if bb != 0 and (np.abs(v - (a + bb * Zw[k])) <= 0.5 * u + 1e-9).all():
                            break
                    else:
                        continue
                    blk = extend(sheet, cells, win[0], step, int(k), a, bb, z, u.max())
                    key = (sheet, orient, blk["cells"][0][0], int(blk["first_draw"]), a, bb)
                    if key not in found or len(blk["cells"]) > len(found[key]["cells"]):
                        found[key] = blk
    return list(found.values())


def extend(sheet, cells, start, step, k, a, b, z, u_block):
    """Walk the line from `start` (draw k) both ways; returns the block with its cells."""
    def cell_at(i):
        return (start[0] + i * step[0], start[1] + i * step[1])

    def rule(i):
        rc = cell_at(i)
        if rc not in cells or not 0 <= k + i < len(z):
            return "stop"
        return match(cells[rc], a + b * z[k + i], u_block) or "miss"

    lo = 0
    while True:
        r1, r2 = rule(lo - 1), rule(lo - 2)
        if r1 in ("round", "abs"):
            lo -= 1
        elif r1 == "miss" and r2 in ("round", "abs"):
            lo -= 2
        else:
            break
    hi = W - 1
    while True:
        r1, r2 = rule(hi + 1), rule(hi + 2)
        if r1 in ("round", "abs"):
            hi += 1
        elif r1 == "miss" and r2 in ("round", "abs"):
            hi += 2
        else:
            break
    out = []
    for i in range(lo, hi + 1):
        rc = cell_at(i)
        out.append((rc, k + i, rule(i)))
    return {"sheet": sheet, "orient": "col" if step == (1, 0) else "row", "first_draw": k + lo,
            "a": a, "b": b, "cells": out}


def assign(blocks):
    """Longest first; a cell belongs to one block. Blocks that lose cells are re-trimmed."""
    blocks.sort(key=lambda d: (-sum(c[2] != "miss" for c in d["cells"]), d["sheet"], d["first_draw"]))
    taken, kept = set(), []
    for d in blocks:
        cs = [c for c in d["cells"] if (d["sheet"], c[0]) not in taken]
        if len(cs) != len(d["cells"]):
            continue
        n_ok = sum(c[2] != "miss" for c in cs)
        if n_ok < W:
            continue
        for c in cs:
            taken.add((d["sheet"], c[0]))
        kept.append(d)
    for d in kept:
        d["n_exact"] = sum(c[2] != "miss" for c in d["cells"])
        n_plain = sum(c[2] == "round" for c in d["cells"])
        d["tier"] = "A" if n_plain >= 4 else ""
    for d in kept:
        if d["tier"]:
            continue
        round2 = all(abs(x * 100 - round(x * 100)) < 1e-9 for x in (d["a"], d["b"]))
        family = any(e is not d and e["sheet"] == d["sheet"] and e["a"] == d["a"] and e["b"] == d["b"]
                     and abs(e["first_draw"] - d["first_draw"]) <= 100 for e in kept)
        n_plain = sum(c[2] == "round" for c in d["cells"])
        d["tier"] = "B" if round2 and family and n_plain >= 3 else "-"
    kept.sort(key=lambda d: (d["sheet"], d["first_draw"], d["cells"][0][0]))
    return kept


def fmt(x):
    return repr(float(x)).rstrip("0").rstrip(".") if float(x) != int(x) else str(int(x))


def name(rc):
    return f"{col_letter(rc[1])}{rc[0]}"


def run(z, grid):
    return assign(search(z, grid))


def main():
    grid = load_cells()
    if "--null" in sys.argv:
        lines = []
        for seed in (1001, 1002):
            zn = np.random.RandomState(seed).standard_normal(NDRAWS)
            kept = run(zn, grid)
            na = sum(d["tier"] == "A" for d in kept)
            nb = sum(d["tier"] == "B" for d in kept)
            lines.append(f"null stream RandomState({seed}).standard_normal: tier A blocks {na}, "
                         f"tier B blocks {nb}, other 3-cell fits {len(kept) - na - nb}")
            print(lines[-1], flush=True)
        (HERE / "screen").mkdir(exist_ok=True)
        (HERE / "screen" / "null_control.txt").write_text("\n".join(lines) + "\n")
        return
    z = matlab_randn(NDRAWS)
    kept = run(z, grid)
    with open(HERE / "blocks.csv", "w", newline="", encoding="utf-8") as f, \
            open(HERE / "block_cells.csv", "w", newline="", encoding="utf-8") as g:
        wb = csv.writer(f)
        wc = csv.writer(g)
        wb.writerow(["block", "tier", "sheet", "direction", "first_cell", "last_cell", "first_draw",
                     "last_draw", "a", "b", "n_cells", "n_reproduced", "n_abs", "n_miss"])
        wc.writerow(["block", "tier", "sheet", "cell", "draw", "rule"])
        for i, d in enumerate(kept, 1):
            bid = f"B{i:03d}"
            cs = d["cells"]
            wb.writerow([bid, d["tier"], d["sheet"], "down" if d["orient"] == "col" else "across",
                         name(cs[0][0]), name(cs[-1][0]), cs[0][1], cs[-1][1], fmt(d["a"]), fmt(d["b"]),
                         len(cs), d["n_exact"], sum(c[2] == "abs" for c in cs),
                         sum(c[2] == "miss" for c in cs)])
            for rc, k, r in cs:
                wc.writerow([bid, d["tier"], d["sheet"], name(rc), k, r])
    for t in ("A", "B", "-"):
        sel = [d for d in kept if d["tier"] == t]
        print(f"tier {t}: {len(sel)} blocks, {sum(d['n_exact'] for d in sel)} reproduced cells")
    print("wrote blocks.csv and block_cells.csv")


if __name__ == "__main__":
    main()
