"""Regenerate the gold corpus exports from the canonical Python source.

Usage:
    PYTHONPATH=. .venv/bin/python evaluation/gold_corpus/regenerate.py
"""

from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))

from evaluation.eval_dataset_v2 import EXTRACTION_GOLD_V2

OUT = Path(__file__).parent
records = [
    {
        "doc_id": f"DOC-{i:03d}",
        "text": c["text"],
        "expected_title_substring": c["expected"]["title"],
        "expected_type": c["expected"]["type"],
        "expected_domain": c["expected"]["domain"],
    }
    for i, c in enumerate(EXTRACTION_GOLD_V2, 1)
]
N = len(records)

# JSON
(OUT / "gold_corpus_v2.json").write_text(
    json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8"
)

# JSONL
with (OUT / "gold_corpus_v2.jsonl").open("w", encoding="utf-8") as f:
    for r in records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

# CSV
with (OUT / "gold_corpus_v2.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(
        f,
        fieldnames=[
            "doc_id",
            "text",
            "expected_title_substring",
            "expected_type",
            "expected_domain",
        ],
    )
    w.writeheader()
    for r in records:
        w.writerow(r)

# TSV
with (OUT / "gold_corpus_v2.tsv").open("w", encoding="utf-8") as f:
    f.write("doc_id\ttext\texpected_title_substring\texpected_type\texpected_domain\n")
    for r in records:
        text = r["text"].replace("\t", " ").replace("\n", " \\n ")
        f.write(
            f'{r["doc_id"]}\t{text}\t{r["expected_title_substring"]}'
            f'\t{r["expected_type"]}\t{r["expected_domain"]}\n'
        )

# XLSX (requires openpyxl)
try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
except ImportError:
    print("(openpyxl not installed; skipping XLSX export)")
else:
    wb = Workbook()
    ws = wb.active
    ws.title = "Gold Corpus"
    ws.append(
        [
            "doc_id",
            "text",
            "expected_title_substring",
            "expected_type",
            "expected_domain",
        ]
    )
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for r in records:
        ws.append(
            [
                r["doc_id"],
                r["text"],
                r["expected_title_substring"],
                r["expected_type"],
                r["expected_domain"],
            ]
        )
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 80
    ws.column_dimensions["C"].width = 28
    ws.column_dimensions["D"].width = 18
    ws.column_dimensions["E"].width = 14
    for row in range(2, N + 2):
        ws.cell(row=row, column=2).alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:E{N + 1}"

    ws2 = wb.create_sheet("Distribution")
    ws2["A1"] = "Type distribution"
    ws2["A1"].font = Font(bold=True, size=14)
    headers = ("DCMI Type", "Count", "Percentage")
    for col, h in zip("ABC", headers):
        cell = ws2[f"{col}2"]
        cell.value = h
        cell.font = Font(bold=True)
        cell.fill = PatternFill("solid", fgColor="DCE6F1")
    types = Counter(r["expected_type"] for r in records)
    row = 3
    for t, n in types.most_common():
        ws2.cell(row=row, column=1, value=t)
        ws2.cell(row=row, column=2, value=n)
        ws2.cell(row=row, column=3, value=f"{n / N * 100:.1f}%")
        row += 1
    row += 1
    ws2.cell(row=row, column=1, value="Domain distribution").font = Font(bold=True, size=14)
    row += 1
    for col, h in zip("ABC", ("Domain", "Count", "Percentage")):
        c = ws2.cell(row=row, column={"A": 1, "B": 2, "C": 3}[col], value=h)
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DCE6F1")
    row += 1
    domains = Counter(r["expected_domain"] for r in records)
    for d, n in domains.most_common():
        ws2.cell(row=row, column=1, value=d)
        ws2.cell(row=row, column=2, value=n)
        ws2.cell(row=row, column=3, value=f"{n / N * 100:.1f}%")
        row += 1
    ws2.column_dimensions["A"].width = 22
    ws2.column_dimensions["B"].width = 10
    ws2.column_dimensions["C"].width = 14

    wb.save(OUT / "gold_corpus_v2.xlsx")

print(f"✓ Regenerated {N} records into {OUT.resolve()}")
for ext in ("json", "jsonl", "csv", "tsv", "xlsx"):
    p = OUT / f"gold_corpus_v2.{ext}"
    if p.exists():
        print(f"  • {p.name}  ({p.stat().st_size:,} bytes)")
