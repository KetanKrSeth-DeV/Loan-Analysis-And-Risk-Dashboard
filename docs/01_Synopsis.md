# Project Synopsis

## Title

**Loan Default Analysis and Risk Dashboard**

## Problem statement

Loan portfolio outcomes need consistent preparation before performance can be summarized. Duplicate rows, missing fields, invalid values, and inconsistent category labels can distort comparisons of default rates. This project builds a repeatable workflow to clean a fictional loan dataset, analyze repayment outcomes, and present the results in an interactive dashboard.

## Objectives

1. Generate exactly 1,200 fictional borrowers and 1,200 associated loans for the default seed, and reproduce identical raw files when that seed is reused.
2. Remove duplicate keys, repair configured missing or invalid values, standardize categories, and record row or cell counts in a cleaning log.
3. Load the clean tables into SQLite and make Python and SQL agree on resolved-loan count, default count, and default rate to two decimal places.
4. Deliver a Streamlit dashboard with four KPI tiles, date/region/purpose/status/risk-band filters, and views of purpose, region, risk band, and monthly trends.

## Business questions

- What is the default rate among resolved loans?
- Which loan purposes and regions have the highest observed default rates in this sample?
- How do default rates vary by loan term and application month?
- How do simple credit-score and debt-to-income groups compare?
- What data-quality issues were found, and how many records were affected?

## Scope and assumptions

- The dataset is synthetic and generated locally with seed 42; it does not represent real borrowers or a real lender.
- There is one synthetic borrower per loan in the generated sample.
- `Charged Off` is the default outcome. `Current` loans are unresolved and excluded from the default-rate denominator.
- The dashboard is descriptive. The risk bands are transparent rule-based segments, not a predictive score or credit decision.
- The selected dashboard route is Streamlit. Power BI and Excel are alternate routes in the trainer prompt pack.

### In scope

Synthetic data generation, data dictionary, data cleaning, cleaning log, SQLite model and SQL queries, descriptive analysis, charts, Streamlit dashboard, tests, documentation, and viva preparation.

### Out of scope

Real borrower data, a default-prediction model, individual credit decisions, a hosted production service, and the alternate Power BI or Excel dashboard routes.

## Data source

The project uses locally generated synthetic data with a fixed seed. The generator creates two tables—`borrowers` and `loans`—with 1,200 base rows each and injects 12 exact duplicates per file, missing numeric values, invalid numeric ranges, and inconsistent category text. There is no external dataset or dataset license dependency.

## Tools

Python, pandas, Matplotlib, SQLite/SQL, Jupyter Notebook, Streamlit, Excel (for the data dictionary), Git, and GitHub.

## Deliverables

Synopsis, SRS, raw and clean CSVs, data dictionary workbook, cleaning log, SQLite database, SQL queries and output tables, KPI summaries, labeled chart PNGs, analysis notebook, Streamlit application, automated checks, README, final report, viva guide, and final-review checklist.

## Six-week plan

| Week | Work |
|---|---|
| 1 | Finalize project definition, synopsis, SRS, and business questions. |
| 2 | Generate the fixed-seed dataset; define columns, data types, and quality issues. |
| 3 | Implement cleaning, audit log, data dictionary, and SQLite schema. |
| 4 | Write SQL and Python analysis; compare portfolio KPIs and produce charts/notebook. |
| 5 | Build the Streamlit dashboard and automated pipeline checks. |
| 6 | Complete report, README, viva preparation, final review, and submission packaging. |

## Expected outcome

A documented, reproducible data pipeline; a SQLite database and query outputs; KPI and chart outputs; an interactive Streamlit dashboard; a data dictionary; tests; and a final report with results generated from the current dataset.
