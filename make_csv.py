"""Transcribe every non-empty cell of the Source Data workbook into source_data_cells.csv.

Input: sources/Source data for graphs.xlsx (Supplementary file 41467_2023_43283_MOESM7_ESM.rar of
the article, unpacked; also in the PMC Open Access copy). Not committed; see README.

Columns: sheet, cell (A1 notation), row, col (1-based), kind (number or text), value.
Numbers are written as repr(float) of the value stored in the file, i.e. every digit the file holds.
"""
import csv
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
wb = openpyxl.load_workbook(HERE / "sources" / "Source data for graphs.xlsx", data_only=True)
n = 0
with open(HERE / "source_data_cells.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["sheet", "cell", "row", "col", "kind", "value"])
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if v is None:
                    continue
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    w.writerow([ws.title, c.coordinate, c.row, c.column, "number", repr(float(v))])
                else:
                    w.writerow([ws.title, c.coordinate, c.row, c.column, "text", str(v)])
                n += 1
print(f"{n} cells from {len(wb.worksheets)} sheets written to source_data_cells.csv")
