# Loan Default Analysis and Risk Dashboard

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

Borrower raw rows: **1,212**; duplicate rows removed: **12**; cleaned rows: **1,200**.

Loan raw rows: **1,212**; duplicate rows removed: **12**; unmatched rows removed: **0**; cleaned rows: **1,200**. Detailed repairs are in both `reports/cleaning_log.json` and `reports/cleaning_log.csv`.

## Method

The raw tables are `borrowers` and `loans`. The borrower and loan entities are modeled through `dim_borrower` and `fact_loan` in SQLite. Data is cleaned with pandas, loaded into SQLite, and summarized with both SQL and Python. The descriptive risk band is Low when credit score is at least 720 and debt-to-income ratio is below 25%; Medium when credit score is at least 650 and debt-to-income ratio is below 40%; all other records are High.

The default rate is **Charged Off / (Fully Paid + Charged Off)**. Current loans are excluded because their outcomes are unresolved. This denominator is used consistently in the scripts, queries, report, and dashboard.

## Results

| Measure | Result |
|---|---:|
| Total cleaned loans | 1,200 |
| Resolved loans | 964 |
| Current loans | 236 |
| Charged Off loans | 98 |
| Default rate among resolved loans | 10.17% |
| Average loan amount | 17,325.97 |
| Average credit score | 680.7 |

The highest observed default-rate segment by purpose is **Medical (12.75% across 149 resolved loans)**. By region, it is **West (12.18% across 197 resolved loans)**. Among the descriptive bands, it is **High (18.46% across 390 resolved loans)**. These are associations in one generated sample; they do not establish causes.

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
