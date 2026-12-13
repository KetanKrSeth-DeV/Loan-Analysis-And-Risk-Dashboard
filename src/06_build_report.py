"""Build the final coursework report from the latest pipeline outputs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import REPORTS_DIR  # noqa: E402


def _top_segment(filename: str, group_column: str) -> str:
    table = pd.read_csv(REPORTS_DIR / filename)
    if table.empty:
        return "No resolved observations were available."
    row = table.sort_values("default_rate_pct", ascending=False).iloc[0]
    return (f"{row[group_column]} ({row['default_rate_pct']:.2f}% across "
            f"{int(row['resolved_loans']):,} resolved loans)")


def build_report() -> Path:
    kpis_path = REPORTS_DIR / "kpis.json"
    cleaning_path = REPORTS_DIR / "cleaning_log.json"
    if not kpis_path.exists() or not cleaning_path.exists():
        raise FileNotFoundError("Run the generation, cleaning, and analysis steps before building the report.")
    kpis = json.loads(kpis_path.read_text(encoding="utf-8"))
    cleaning = json.loads(cleaning_path.read_text(encoding="utf-8"))
    purpose = _top_segment("default_by_purpose.csv", "purpose")
    region = _top_segment("default_by_region.csv", "region")
    risk = _top_segment("default_by_risk_band.csv", "risk_band")
    borrower_log = cleaning["source_files"]["borrowers.csv"]
    loan_log = cleaning["source_files"]["loans.csv"]
    report = f"""# Loan Default Analysis and Risk Dashboard

## Abstract

This project builds a reproducible data workflow and interactive dashboard for exploring loan repayment outcomes. It uses a fixed-seed synthetic dataset, Python for generation and analysis, SQLite for relational storage and SQL summaries, and Streamlit for dashboard interaction. The results below describe only the generated practice data.

## Problem

Loan outcome data can contain duplicate records, missing values, invalid ranges, and inconsistent category labels. Without a repeatable cleaning and analysis workflow, portfolio summaries may be difficult to reproduce or compare.

## Objectives

1. Generate a fictional borrower and loan dataset that can be recreated with a fixed seed.
2. Detect and repair the documented data-quality issues, retaining an audit log.
3. Create a relational SQLite model and calculate portfolio measures in both Python and SQL.
4. Explore differences in observed default rates by purpose, region, term, month, and descriptive risk band.
5. Present the results with filters and charts in a Streamlit dashboard.

## Business questions

- What share of resolved loans is marked Charged Off?
- How do observed default rates vary by loan purpose, region, term, and application month?
- How do simple credit-score and debt-to-income segments compare in this generated sample?
- How many raw rows and values required cleaning?

## Data and cleaning

The generator creates 1,200 fictional borrower records and 1,200 corresponding loan records. It then adds 12 duplicate rows to each raw file and injects missing numeric values, out-of-range values, and inconsistent text. Raw files are in `data/raw/`; cleaned dimensions and the joined analysis table are in `data/clean/`. See `reports/cleaning_log.json` for recorded row counts and repairs.

Borrower raw rows: **{borrower_log['rows_before']:,}**; duplicate rows removed: **{borrower_log['duplicate_rows_removed']:,}**; cleaned rows: **{borrower_log['rows_after']:,}**.

Loan raw rows: **{loan_log['rows_before']:,}**; duplicate rows removed: **{loan_log['duplicate_rows_removed']:,}**; unmatched rows removed: **{loan_log['unmatched_rows_removed']:,}**; cleaned rows: **{loan_log['rows_after']:,}**. Detailed repairs are in both `reports/cleaning_log.json` and `reports/cleaning_log.csv`.

## Method

The raw tables are `borrowers` and `loans`. The borrower and loan entities are modeled through `dim_borrower` and `fact_loan` in SQLite. Data is cleaned with pandas, loaded into SQLite, and summarized with both SQL and Python. The descriptive risk band is Low when credit score is at least 720 and debt-to-income ratio is below 25%; Medium when credit score is at least 650 and debt-to-income ratio is below 40%; all other records are High.

The default rate is **Charged Off / (Fully Paid + Charged Off)**. Current loans are excluded because their outcomes are unresolved. This denominator is used consistently in the scripts, queries, report, and dashboard.

## Results

| Measure | Result |
|---|---:|
| Total cleaned loans | {kpis['total_loans']:,} |
| Resolved loans | {kpis['resolved_loans']:,} |
| Current loans | {kpis['current_loans']:,} |
| Charged Off loans | {kpis['defaults']:,} |
| Default rate among resolved loans | {kpis['default_rate_pct']:.2f}% |
| Average loan amount | {kpis['average_loan_amount']:,.2f} |
| Average credit score | {kpis['average_credit_score']:.1f} |

The highest observed default-rate segment by purpose is **{purpose}**. By region, it is **{region}**. Among the descriptive bands, it is **{risk}**. These are associations in one generated sample; they do not establish causes.

Generated charts are saved under `charts/`. Detailed group summaries and KPI values are in `reports/`.

## Acceptance criteria review

- Re-running the generator with the same seed produces the same raw CSV contents.
- The cleaning step removes duplicate keys, repairs configured invalid values, and writes its log.
- The SQL model enforces primary-key, foreign-key, and range constraints.
- Python and SQL calculate the same resolved-loan count, default count, and default rate.
- The dashboard supports filtering by date, region, purpose, status, and descriptive risk band.

## Limitations

The dataset is synthetic and the outcomes are generated from simple assumptions. Segment differences are illustrative, are not representative of any lender or population, and should not guide real credit decisions. The project performs descriptive analysis and does not train or validate a predictive model.

## References

- Python Standard Library documentation: https://docs.python.org/3/
- pandas documentation: https://pandas.pydata.org/docs/
- SQLite documentation: https://www.sqlite.org/docs.html
- Streamlit documentation: https://docs.streamlit.io/
"""
    output = ROOT / "docs" / "03_Report.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    return output


if __name__ == "__main__":
    print(f"Created {build_report()}")
