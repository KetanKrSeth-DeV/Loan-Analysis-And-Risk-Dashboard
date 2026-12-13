"""Export a formatted Excel data dictionary after the raw CSVs exist."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT = ROOT / "docs" / "Data_Dictionary.xlsx"

DESCRIPTIONS = {
    "borrower_id": "Synthetic unique borrower key.",
    "loan_id": "Synthetic unique loan key.",
    "application_date": "Date the fictional loan application was recorded.",
    "age": "Borrower age in years; generated for practice only.",
    "annual_income": "Fictional borrower annual income in currency units.",
    "employment_length_years": "Borrower employment duration in years.",
    "credit_score": "Synthetic score on a 300–850 scale.",
    "debt_to_income_ratio": "Debt-to-income ratio, expressed as a percentage.",
    "home_ownership": "Standardized housing status category.",
    "region": "Synthetic broad geographic region.",
    "loan_amount": "Fictional principal amount requested.",
    "term_months": "Loan term in months (12, 24, 36, 48, or 60).",
    "interest_rate": "Annual interest rate, in percent.",
    "purpose": "Standardized stated loan purpose.",
    "loan_status": "Outcome category: Fully Paid, Charged Off, or Current.",
    "default_flag": "1 when status is Charged Off; otherwise 0.",
}


def build_dictionary() -> Path:
    book = Workbook()
    book.remove(book.active)
    for filename in ("borrowers.csv", "loans.csv"):
        path = RAW_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Run src/01_generate_data.py first; missing {path}")
        frame = pd.read_csv(path, nrows=5)
        sheet = book.create_sheet(filename.removesuffix(".csv").title())
        sheet.append(["Table", filename])
        sheet.append(["Column", "Type", "Description", "Example / rule"])
        for column in frame.columns:
            values = frame[column].dropna()
            sample = str(values.iloc[0]) if len(values) else "Blank values are deliberately injected"
            sheet.append([column, str(frame[column].dtype), DESCRIPTIONS.get(column, column.replace("_", " ").title()), sample])
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="176B87")
        for cell in sheet[2]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="24445C")
        sheet.freeze_panes = "A3"
        sheet.auto_filter.ref = sheet.dimensions
        for column_cells in sheet.columns:
            width = min(56, max(14, max(len(str(cell.value or "")) for cell in column_cells) + 2))
            sheet.column_dimensions[get_column_letter(column_cells[0].column)].width = width
        for row in sheet.iter_rows(min_row=3):
            row[2].alignment = Alignment(wrap_text=True, vertical="top")

    summary = book.create_sheet("Notes", 0)
    summary.append(["Data dictionary notes"])
    summary.append(["Dataset", "Synthetic; generated with fixed seed 42 by default."])
    summary.append(["Raw table row counts", "1,212 each (1,200 base records plus 12 deliberate duplicates)."])
    summary.append(["Quality issues", "Duplicates, missing numeric values, invalid ranges, and inconsistent category text."])
    summary.append(["Default-rate denominator", "Resolved loans only: Fully Paid + Charged Off. Current loans are excluded."])
    summary.append(["Use limitation", "Fictional data is for coursework and software demonstration; results are not real-world lending evidence."])
    summary.column_dimensions["A"].width = 28
    summary.column_dimensions["B"].width = 100
    summary.freeze_panes = "A2"
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    book.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(f"Created {build_dictionary()}")
