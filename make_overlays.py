"""Draw the Source Data values on the published figure panels they belong to, and read the published
marks off the images to count the agreement.

Inputs: sources/10.1038--s41467-023-43283-2.pdf (article; Figs. 1, 5, 7) and
sources/41467_2023_43283_MOESM1_ESM.pdf (Supplementary Information; Supplementary Fig. 4), both from
the PMC Open Access copy (not committed); source_data_cells.csv; compare.csv (run replay.py first).
Outputs: overlays/figure_<panel>_overlay.png and figure_comparison.csv.

All figures are raster images embedded in the PDFs. Axis calibration uses two labelled ticks per axis,
whose pixel positions were measured on the embedded image (the constants below; the image pixel grid is
the PDF's own). The file's values are never shifted or scaled to fit the marks.

Read-off from the images:
  * means (line plots, Fig. 5k, Supplementary Fig. 4f, h): the centre of the marker of the group's colour
    nearest the file mean, within +-30 px, at the time point's x;
  * bars (Fig. 1e): the top edge of the bar (a row where a dark run across the bar's width starts)
    nearest the file mean, within +-14 px;
  * dots (Fig. 7j, k): dark blobs thicker than the regression line; a file point agrees when its
    calibrated position falls on a dot;
  * violins (Fig. 7i): the horizontal line of the group's colour with the most pixels (the median line).
"""
import csv
from collections import defaultdict
from pathlib import Path

import fitz
import matplotlib
import numpy as np
from scipy import ndimage

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"
OUT = HERE / "overlays"
RED, BLUE = "#e8000b", "#1f5bff"

cells = {(r["sheet"], r["cell"]): float(r["value"])
         for r in csv.DictReader(open(HERE / "source_data_cells.csv", encoding="utf-8")) if r["kind"] == "number"}
repro = {(r["sheet"], r["cell"]) for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}


def page_image(pdf, page):
    """The single embedded image of a PDF page, as an RGB array (its native pixels)."""
    d = fitz.open(SRC / pdf)
    xref = d[page - 1].get_images()[0][0]
    pix = fitz.Pixmap(d, xref)
    if pix.n > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3).copy()


class Axis:
    """Linear map from data value to image pixel, from two labelled ticks (pixel, value)."""
    def __init__(self, p0, v0, p1, v1):
        self.p0, self.v0, self.k = p0, v0, (p1 - p0) / (v1 - v0)

    def px(self, v):
        return self.p0 + (np.asarray(v, float) - self.v0) * self.k

    def val(self, p):
        return self.v0 + (p - self.p0) / self.k


def column(sheet, letter, rows):
    out = []
    for r in rows:
        key = (sheet, f"{letter}{r}")
        if key in cells:
            out.append((cells[key], key in repro))
    return out


def colour_mask(img, rgb, tol=70):
    if rgb == "black":
        return img.max(2) < 80
    return np.abs(img.astype(int) - np.array(rgb)).sum(2) < tol


def marker_centre(mask, x, y, win=30, half=6):
    """Row centre of the widest run of mask pixels near (x, y): markers are wider than error bars."""
    y0, y1 = int(max(y - win, 0)), int(min(y + win, mask.shape[0] - 1))
    sub = mask[y0:y1 + 1, int(x - half):int(x + half) + 1].sum(1)
    if sub.max() < 4:
        return None
    rows = np.nonzero(sub >= max(4, 0.7 * sub.max()))[0]
    # the run of rows closest to the expected position
    runs, cur = [], [rows[0]]
    for r in rows[1:]:
        if r == cur[-1] + 1:
            cur.append(r)
        else:
            runs.append(cur)
            cur = [r]
    runs.append(cur)
    best = min(runs, key=lambda rr: abs(np.mean(rr) + y0 - y))
    return float(np.mean(best) + y0)


def two_panel(img, box, draw, title, path, stack=False, credit=None):
    x0, y0, x1, y1 = box
    crop = img[y0:y1, x0:x1]
    h, w = crop.shape[:2]
    scale = 1.5 / 100            # inches per image pixel at 100 dpi -> 1.5x the native pixels
    if stack:
        fig, axs = plt.subplots(2, 1, figsize=(w * scale, 2 * h * scale + 0.9))
    else:
        fig, axs = plt.subplots(1, 2, figsize=(2 * w * scale, h * scale + 0.9))
    for ax in axs:
        ax.imshow(crop, extent=(x0, x1, y1, y0), interpolation="lanczos")
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.axis("off")
    axs[0].set_title("as published", fontsize=10)
    axs[1].set_title("with the Source Data values drawn on top", fontsize=10)
    draw(axs[1])
    fig.suptitle(title, fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def mean_sem(vals):
    v = np.array([x for x, _ in vals])
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v))


def draw_mean(ax, x, m, s, yax, colour, marker="o", size=7):
    ax.errorbar([x], [yax.px(m)], yerr=[[abs(yax.k) * s], [abs(yax.k) * s]], fmt=marker, mfc="none",
                mec=colour, ecolor=colour, ms=size, mew=1.4, capsize=3, elinewidth=1.2, zorder=5)


def legend_means(ax, loc="upper left"):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", mfc="none", mec=RED, mew=1.4, label="file mean +- s.e.m., all cells reproduced"),
         Line2D([], [], marker="o", ls="", mfc="none", mec=BLUE, mew=1.4, label="file mean +- s.e.m., other cells")]
    ax.legend(handles=h, loc=loc, fontsize=7, framealpha=0.9)


results = []


# ---------------------------------------------------------------- line plots: Fig. 5k, Supp. Fig. 4f, 4h
def line_panel(img, sheet, row0, groups, xax, yax, tol_px):
    """groups: (label, three column letters, colour of the published line). Returns drawing items and
    agreement numbers for the means."""
    items, n_agree, n_all, worst = [], 0, 0, 0.0
    for label, letters, rgb in groups:
        mask = colour_mask(img, rgb)
        for t in range(13):
            vals = [v for L in letters for v in column(sheet, L, [row0 + t])]
            m, s = mean_sem(vals)
            allrep = all(rep for _, rep in vals)
            x, y = xax.px(t), yax.px(m)
            yc = marker_centre(mask, x, y)
            n_all += 1
            if yc is not None:
                d = abs(yc - y)
                worst = max(worst, abs(yax.val(yc) - m))
                n_agree += d <= tol_px
            items.append((x, m, s, RED if allrep else BLUE))
    return items, n_agree, n_all, worst


def fig5k():
    img = page_image("10.1038--s41467-023-43283-2.pdf", 11)
    # ticks: y = 4 at row 1698, y = 0 at row 1898 (labelled ticks 4, 3, 2, 1, 0 every 50 px);
    # x = 0 h at column 1123.5, x = 12 h at column 1375.5 (13 ticks, 0-12 h)
    yax, xax = Axis(1898, 0, 1698, 4), Axis(1123.5, 0, 1375.5, 12)
    groups = [("0.5 ug SCNN1B", "BCD", "black"), ("1.0 ug SCNN1B", "EFG", (245, 60, 60)),
              ("2.5 ug SCNN1B", "HIJ", (10, 145, 175))]
    items, na, n, worst = line_panel(img, "fig 5k", 2, groups, xax, yax, 3)
    nrep = sum(c == RED for *_, c in items)
    tol = 3 / abs(yax.k)
    title = (f"Fig. 5k: {na} of {n} markers read off the image lie within 3 px ({tol:.2f} FRET ratio) of "
             f"the Source Data means; {nrep} of {n} means are of reproduced cells only")

    def draw(ax):
        for x, m, s, c in items:
            draw_mean(ax, x, m, s, yax, c)
        legend_means(ax, "lower left")
    two_panel(img, (1040, 1665, 1435, 1965), draw, title, OUT / "figure_5k_overlay.png")
    results.append({"panel": "Fig. 5k", "kind": "mean of 3 per time point", "plotted": n,
                    "file_values": 117, "agree": na, "tolerance": f"3 px = {tol:.2f}",
                    "result": title.split(": ", 1)[1] + f"; largest difference {worst:.2f}"})


SEPT2_GROUPS = [("SEPT2 shRNA UI", "BCD", "black"), ("SEPT2 shRNA PBS + VSV", "EFG", (245, 60, 60)),
                ("SEPT2 shRNA DOX + VSV", "HIJ", (10, 145, 175)), ("NC shRNA UI", "KLM", (135, 115, 45)),
                ("NC shRNA PBS + VSV", "NOP", (245, 155, 55)), ("NC shRNA DOX + VSV", "QRS", (10, 150, 95))]


def figS4f():
    img = page_image("41467_2023_43283_MOESM1_ESM.pdf", 8)
    # ticks: y = 15 at row 715.5, y = 0 at row 940.5 (ticks 15, 10, 5, 0); x = 0 h at 763.5, 12 h at 1046.5
    yax, xax = Axis(940.5, 0, 715.5, 15), Axis(763.5, 0, 1046.5, 12)
    items, na, n, worst = line_panel(img, "fig s4f", 2, SEPT2_GROUPS, xax, yax, 3)
    nrep = sum(c == RED for *_, c in items)
    tol = 3 / abs(yax.k)
    title = (f"Supplementary Fig. 4f: {na} of {n} markers read off the image lie within 3 px ({tol:.2f}) of "
             f"the Source Data means; {nrep} of {n} means are of reproduced cells only")

    def draw(ax):
        for x, m, s, c in items:
            draw_mean(ax, x, m, s, yax, c, size=5)
        legend_means(ax, "upper left")
    two_panel(img, (680, 680, 1180, 985), draw, title, OUT / "figure_S4f_overlay.png")
    results.append({"panel": "Supplementary Fig. 4f", "kind": "mean of 3 per time point", "plotted": n,
                    "file_values": 234, "agree": na, "tolerance": f"3 px = {tol:.2f}",
                    "result": title.split(": ", 1)[1] + f"; largest difference {worst:.2f}"})


def figS4h():
    img = page_image("41467_2023_43283_MOESM1_ESM.pdf", 8)
    # four graphs; per graph: (sheet table first row, y ticks (row, value) x2, x ticks (column, hour) x2)
    graphs = [("Tnfa", 2, (1207, 0, 1015, 100), (87.5, 0, 329.5, 12)),
              ("Il1b", 18, (1207, 0, 1015, 30), (480.5, 0, 722.5, 12)),
              ("Il6", 34, (1206.5, 0, 1014.5, 150), (888.5, 0, 1130.5, 12)),
              ("Il12b", 50, (1208, 0, 1016, 120), (1294.5, 0, 1536.5, 12))]
    allitems, NA, N, parts = [], 0, 0, []
    for name, row0, yt, xt in graphs:
        yax, xax = Axis(*yt), Axis(*xt)
        items, na, n, worst = line_panel(img, "fig s4h", row0, SEPT2_GROUPS, xax, yax, 3)
        allitems.append((items, yax))
        NA += na
        N += n
        parts.append(f"{name} {na}/{n} (3 px = {3 / abs(yax.k):.2f})")
    nrep = sum(c == RED for items, _ in allitems for *_, c in items)
    title = (f"Supplementary Fig. 4h: {NA} of {N} markers read off the image lie within 3 px of the "
             f"Source Data means; {nrep} of {N} means are of reproduced cells only")

    def draw(ax):
        for items, yax in allitems:
            for x, m, s, c in items:
                draw_mean(ax, x, m, s, yax, c, size=4)
        legend_means(ax, "upper right")
    two_panel(img, (0, 990, 1629, 1245), draw, title, OUT / "figure_S4h_overlay.png", stack=True)
    results.append({"panel": "Supplementary Fig. 4h", "kind": "mean of 3 per time point", "plotted": N,
                    "file_values": 936, "agree": NA, "tolerance": "3 px",
                    "result": title.split(": ", 1)[1] + "; " + ", ".join(parts)})


# ---------------------------------------------------------------- bars: Fig. 1e
def fig1e():
    img = page_image("10.1038--s41467-023-43283-2.pdf", 3)
    # ticks: y = 0 at row 1041.5, y = 10 at row 807.5 (ticks 0-10 every 2); category ticks (bar-pair
    # centres) at columns 112 ... 557.5, one per sheet row 2-15; white bar centred 6.5 px left, grey 7 px right
    yax = Axis(1041.5, 0, 807.5, 10)
    centres = [112, 146, 180.5, 215, 249, 283, 318, 352, 386, 420, 455, 489, 523, 557.5]
    dark = img.max(2) < 100
    items, na, n, worst = [], 0, 0, 0.0
    for i, xc in enumerate(centres):
        for letters, dx in (("BCDEFG", -6.5), ("HIJKLM", 7)):
            vals = [v for L in letters for v in column("fig 1e", L, [i + 2])]
            m, s = mean_sem(vals)
            x, y = xc + dx, yax.px(m)
            # rows where a dark run starts across the bar's width; the one nearest the file mean
            rows = [r for r in range(int(y - 14), int(y + 15))
                    if dark[r, int(x - 3):int(x + 4)].sum() >= 6 and dark[r - 1, int(x - 3):int(x + 4)].sum() < 6]
            top = min(rows, key=lambda r: abs(r - y)) if rows else None
            n += 1
            if top is not None:
                d = abs(top - y)
                worst = max(worst, abs(yax.val(top) - m))
                na += d <= 3
            items.append((x, vals, m, s))
    nrep = sum(rep for _, vals, _, _ in items for _, rep in vals)
    tol = 3 / abs(yax.k)
    title = (f"Fig. 1e: {na} of {n} bar tops read off the image lie within 3 px ({tol:.2f} log10 cells) of "
             f"the Source Data means; {nrep} of {sum(len(v) for _, v, _, _ in items)} file values reproduced")

    def draw(ax):
        for x, vals, m, s in items:
            for v, rep in vals:
                ax.plot([x - 4, x + 4], [yax.px(v)] * 2, color=RED if rep else BLUE, lw=1.3, zorder=4)
            ax.plot([x - 6, x + 6], [yax.px(m)] * 2, color="black", lw=0.8, ls=":", zorder=4)
        from matplotlib.lines import Line2D
        ax.legend(handles=[Line2D([], [], color=RED, lw=1.5, label="file value, reproduced"),
                           Line2D([], [], color=BLUE, lw=1.5, label="file value, other"),
                           Line2D([], [], color="black", lw=0.8, ls=":", label="file mean")],
                  loc="upper right", fontsize=7, framealpha=0.9)
    two_panel(img, (0, 760, 600, 1185), draw, title, OUT / "figure_1e_overlay.png")
    results.append({"panel": "Fig. 1e", "kind": "bar = mean of 6", "plotted": n, "file_values": 168,
                    "agree": na, "tolerance": f"3 px = {tol:.2f}",
                    "result": title.split(": ", 1)[1] + f"; largest difference {worst:.2f}"})


# ---------------------------------------------------------------- scatter: Fig. 7j, 7k
def scatter(sheet, panel, box, xax, yax, xlabel, exclude):
    img = page_image("10.1038--s41467-023-43283-2.pdf", 15)
    x0, y0, x1, y1 = box
    dark = img.max(2) < 100
    dots = ndimage.binary_erosion(dark, structure=np.ones((5, 5)))   # removes the 2-3 px regression line
    dots = ndimage.binary_dilation(dots, structure=np.ones((5, 5)))
    inside = np.zeros_like(dots)
    inside[int(yax.px(3.05)):int(yax.px(0)) - 3, int(xax.px(0)) + 4:x1] = True
    for ex in exclude:
        inside[ex[1]:ex[3], ex[0]:ex[2]] = False
    dots &= inside
    lab, nlab = ndimage.label(dots)
    pts = list(zip(column(sheet, "A", range(2, 56)), column(sheet, "B", range(2, 56))))
    hit_labels, agree = set(), 0
    items = []
    for (xv, xr), (yv, yr) in pts:
        px, py = float(xax.px(xv)), float(yax.px(yv))
        r0, c0 = int(round(py)), int(round(px))
        win = lab[r0 - 2:r0 + 3, c0 - 2:c0 + 3]
        ok = (win > 0).any()
        agree += ok
        hit_labels |= set(win[win > 0].tolist())
        items.append((px, py, xr, yr))
    unmatched = nlab - len(hit_labels)
    nboth = sum(xr and yr for *_, xr, yr in items)
    none = sum(not xr and not yr for *_, xr, yr in items)
    title = (f"{panel}: {agree} of {len(pts)} Source Data points fall on a plotted dot (+-2 px); "
             f"{unmatched} dot blobs with no file point")
    res = (f"{agree} of {len(pts)} file points fall on a plotted dot (+-2 px = "
           f"{2 / abs(xax.k):.2f} x, {2 / abs(yax.k):.2f} y); {unmatched} of {nlab} dot blobs have no file point; "
           f"points with both coordinates reproduced {nboth}, one {len(pts) - nboth - none}, none {none}")

    def draw(ax):
        for px, py, xr, yr in items:
            c = RED if (xr or yr) else BLUE
            ax.plot(px, py, marker="+", color=c, ms=9, mew=1.6, zorder=5)
            if xr and yr:
                ax.plot(px, py, marker="o", mfc="none", mec=RED, ms=11, mew=1.0, zorder=5)
        from matplotlib.lines import Line2D
        ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="none", mec=RED, ms=9, label="file point, both coordinates reproduced"),
                           Line2D([], [], marker="+", ls="", color=RED, ms=9, mew=1.6, label="file point, at least one coordinate reproduced"),
                           Line2D([], [], marker="+", ls="", color=BLUE, ms=9, mew=1.6, label="file point, neither reproduced")],
                  loc="lower left", fontsize=7, framealpha=0.9)
    two_panel(img, box, draw, title, OUT / f"figure_{panel.split()[1].rstrip(':').replace('.', '')}_overlay.png")
    results.append({"panel": panel, "kind": f"scatter ({xlabel} vs Sept2)", "plotted": nlab,
                    "file_values": 108, "agree": agree, "tolerance": "2 px", "result": res})


def fig7j():
    # ticks: x = 0 at column 707.5, x = 9 at 1215 (0, 3, 6, 9); y = 0 at row 1634, y = 3 at 1296
    scatter("fig 7j", "Fig. 7j", (590, 1245, 1225, 1735), Axis(707.5, 0, 1215, 9), Axis(1634, 0, 1296, 3),
            "Il6", [(1030, 1290, 1225, 1390)])


def fig7k():
    # ticks: x = 0 at column 1367, x = 5 at 1874 (0-5); y = 0 at row 1637, y = 3 at 1298.5
    scatter("fig 7k", "Fig. 7k", (1250, 1245, 1937, 1735), Axis(1367, 0, 1874, 5), Axis(1637, 0, 1298.5, 3),
            "Il12b", [(1690, 1290, 1937, 1390)])


# ---------------------------------------------------------------- violin: Fig. 7i
def fig7i():
    img = page_image("10.1038--s41467-023-43283-2.pdf", 15)
    # ticks: y = 0 at row 1665, y = 10 at row 1345 (0-10 every 2); group centres at columns 183.5, 320, 455.5
    yax = Axis(1665, 0, 1345, 10)
    groups = [("Healthy", "A", 183.5, (10, 150, 90)), ("without storm", "B", 320, (110, 110, 240)),
              ("with storm", "C", 455.5, (240, 40, 40))]
    items, parts = [], []
    for name, L, x, rgb in groups:
        vals = column("fig 7i", L, range(2, 31))
        v = np.array([a for a, _ in vals])
        q = np.percentile(v, [25, 50, 75])
        mask = colour_mask(img, rgb, 90)
        lo, hi = int(yax.px(10)), int(yax.px(0))
        counts = mask[lo:hi, int(x - 45):int(x + 46)].sum(1)
        med_row = lo + int(np.argmax(counts))
        pub_med = yax.val(med_row)
        parts.append(f"{name}: plotted median line {pub_med:.2f}, file median {q[1]:.2f}")
        items.append((x, vals, q, pub_med))
    tol = 2 / abs(yax.k)
    agree = sum(abs(pm - q[1]) <= tol for _, _, q, pm in items)
    title = (f"Fig. 7i: {agree} of 3 plotted medians equal the Source Data medians (+-{tol:.2f}); "
             + "; ".join(f"{p.split(':')[0]} {it[3]:.2f} vs {it[2][1]:.2f}" for p, it in zip(parts, items)))

    def draw(ax):
        for x, vals, q, _ in items:
            for v, rep in vals:
                ax.plot([x - 14, x + 14], [yax.px(v)] * 2, color=RED if rep else BLUE, lw=1.0, zorder=4)
            ax.plot([x - 45, x + 45], [yax.px(q[1])] * 2, color="black", lw=1.6, zorder=5)
            for qq in (q[0], q[2]):
                ax.plot([x - 35, x + 35], [yax.px(qq)] * 2, color="black", lw=1.0, ls=":", zorder=5)
        from matplotlib.lines import Line2D
        ax.legend(handles=[Line2D([], [], color=RED, lw=1.5, label="file value, reproduced"),
                           Line2D([], [], color=BLUE, lw=1.5, label="file value, other"),
                           Line2D([], [], color="black", lw=1.6, label="file median"),
                           Line2D([], [], color="black", lw=1.0, ls=":", label="file quartiles")],
                  loc="upper right", fontsize=7, framealpha=0.9)
    two_panel(img, (0, 1245, 490, 1720), draw, title.split(";")[0], OUT / "figure_7i_overlay.png")
    results.append({"panel": "Fig. 7i", "kind": "violin, median and quartiles", "plotted": 3,
                    "file_values": 75, "agree": agree, "tolerance": f"2 px = {tol:.2f}",
                    "result": f"{agree} of 3 plotted medians equal the file medians (+-{tol:.2f}); " + "; ".join(parts)})


def main():
    OUT.mkdir(exist_ok=True)
    for f in (fig1e, fig5k, fig7i, fig7j, fig7k, figS4f, figS4h):
        f()
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["panel", "kind", "plotted", "file_values", "agree", "tolerance", "result"])
        w.writeheader()
        w.writerows(results)
    for r in results:
        print(f"{r['panel']}: {r['result']}")


if __name__ == "__main__":
    main()
