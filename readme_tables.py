"""Print the README's tables (markdown/HTML) from compare.csv, blocks.csv and figure_comparison.csv."""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
comp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
blocks = [b for b in csv.DictReader(open(HERE / "blocks.csv", encoding="utf-8")) if b["tier"] in ("A", "B")]
heads = {(r["sheet"], r["cell"]): r["value"] for r in csv.DictReader(open(HERE / "source_data_cells.csv", encoding="utf-8"))}


def gen_text(r):
    p = r["published"]
    d = len(p.split(".")[1]) if "." in p and not p.endswith(".0") else 0
    return f"{float(r['generated']):.{d}f}"


# 1. published vs generated: fig 7i columns A and B, first 4 and last 2 rows
print("### Table 1\n")
print("<table>")
print('<tr><th rowspan="2">sheet row</th><th colspan="3">fig 7i, A: Healthy Individuals</th>'
      '<th colspan="3">fig 7i, B: Patients without cytokine storm</th></tr>')
print("<tr><th>published</th><th>generated</th><th>draw</th><th>published</th><th>generated</th><th>draw</th></tr>")
by = {(r["sheet"], r["cell"]): r for r in comp}
rows = [2, 3, 4, 5, 6, 21, 22, 29, 30]
for k, row in enumerate(rows):
    if k and row - rows[k - 1] > 1:
        print('<tr><td colspan="7">(rows in between: see compare.csv)</td></tr>')
    tds = [f"<td>{row}</td>"]
    for L in "AB":
        r = by.get(("fig 7i", f"{L}{row}"))
        if r:
            g = gen_text(r)
            if r["rule"].startswith("abs"):
                g = f"{g} (abs)"
            tds += [f"<td>{r['published']}</td>", f"<td>{g}</td>", f"<td>{int(r['draw']) + 1}</td>"]
        else:
            v = heads.get(("fig 7i", f"{L}{row}"), "")
            v = v[:-2] if v.endswith(".0") else v
            tds += [f"<td>{v}</td>", f"<td>{'(not generated)' if v else ''}</td>", "<td></td>"]
    print("<tr>" + "".join(tds) + "</tr>")
print("</table>\n")

# 2. blocks by sheet
print("### Table 2\n")
print("| sheet | blocks | cells | draws used (1-based) |")
print("|---|---|---|---|")
per = defaultdict(list)
for b in blocks:
    per[b["sheet"]].append(b)
ncell = defaultdict(int)
for r in comp:
    ncell[r["sheet"]] += 1


def merge(rs):
    rs = sorted(rs)
    out = [list(rs[0])]
    for a, b in rs[1:]:
        if a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return ", ".join(f"{a}-{b}" for a, b in out)


def key(s):
    p = s.split()[1]
    return (p.startswith("s"), int("".join(c for c in p.lstrip("s") if c.isdigit())), p)


tot_b = tot_c = 0
for s in sorted(per, key=key):
    bs = per[s]
    dr = merge([(int(b["first_draw"]) + 1, int(b["last_draw"]) + 1) for b in bs])
    print(f"| `{s}` | {len(bs)} | {ncell[s]} | {dr} |")
    tot_b += len(bs)
    tot_c += ncell[s]
print(f"| **total** | **{tot_b}** | **{tot_c}** | |\n")

# 3. figure comparison
print("### Table 3\n")
print("| panel | plotted as | file values | agreement | tolerance |")
print("|---|---|---|---|---|")
for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
    k = r["kind"]
    if k.startswith("scatter"):
        a = "; ".join(x.split(" (")[0].strip() for x in r["result"].split(";")[:2])
    elif k.startswith("violin"):
        a = f"{r['agree']} of {r['plotted']} plotted medians at the file's medians"
    elif k.startswith("bar"):
        a = f"{r['agree']} of {r['plotted']} bar tops at the file's means"
    else:
        a = f"{r['agree']} of {r['plotted']} plotted means at the file's means"
    print(f"| {r['panel']} | {k} | {r['file_values']} | {a} | {r['tolerance']} |")
