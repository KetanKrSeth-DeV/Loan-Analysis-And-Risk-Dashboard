# Software Requirements Specification

## 1. Introduction

### 1.1 Purpose

This document specifies a coursework application that prepares a fictional loan dataset, summarizes repayment outcomes, and presents them in an interactive dashboard.

### 1.2 Scope

The system generates or reads synthetic borrower and loan CSVs, cleans them, loads a relational SQLite model, calculates descriptive summaries, and serves a Streamlit dashboard. It does not make lending decisions or predict individual defaults.

## 2. Overall description

### 2.1 Users

- **Student/developer:** runs the scripts, reviews cleaning and analysis outputs, and explains the work.
- **Evaluator/viewer:** uses the dashboard filters and reviews the documentation, queries, and charts.

### 2.2 Assumptions

- Python and package installation are available on the machine running the project.
- The user runs the stages in the order documented in `README.md`.
- Synthetic rows are illustrative; no personal or lender data is included.
- Current loans do not have a settled outcome and are excluded from default-rate denominators.

### 2.3 Constraints

- The required dashboard implementation is the Streamlit route.
- Data generation must be deterministic for a fixed seed.
- The application uses local CSV and SQLite files and does not require a hosted service.
- The primary analysis is descriptive; no machine-learning model is in scope.

## 3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR1 | Generate borrower and loan CSV files with a configurable fixed seed and 1,200 base records. | Must |
| FR2 | Include documented duplicate, missing, invalid-range, and inconsistent-text cases in raw data. | Must |
| FR3 | Clean raw data, standardize categories, repair invalid values, and write a cleaning log. | Must |
| FR4 | Produce clean borrower, loan, and joined analysis CSVs with unique keys and no missing required fields. | Must |
| FR5 | Define a SQLite borrower dimension and loan fact table with primary keys, a foreign key, and range checks. | Must |
| FR6 | Export SQL summaries by purpose, region, and term, and calculate matching portfolio KPIs in Python. | Must |
| FR7 | Generate labeled charts for purpose, region, descriptive risk band, and monthly default rate. | Must |
| FR8 | Provide a Streamlit dashboard with date, region, purpose, status, and risk-band filters; four KPI tiles; charts; and filtered records. | Must |
| FR9 | Create a data dictionary workbook with source fields, types, descriptions, and examples or rules. | Should |
| FR10 | Create a report containing the problem, data and cleaning summary, method, KPIs, insights, limitations, and references. | Must |
| FR11 | Include automated checks for reproducibility, cleaning quality, and Python/SQL KPI agreement. | Must |

## 4. Non-functional requirements

| ID | Requirement | Measurement |
|---|---|---|
| NFR1 | Reproducibility | Two generation runs with the same seed produce byte-identical raw CSV files. |
| NFR2 | Data integrity | Clean loan IDs are unique; required fields are present; numeric and category fields meet documented ranges. |
| NFR3 | Calculation consistency | Python and SQL agree on resolved count, default count, and default rate to two decimal places. |
| NFR4 | Responsiveness | On the included 1,200-loan sample, dashboard filters and summaries render within five seconds on a typical student laptop. |
| NFR5 | Usability | KPI labels state units and the default-rate denominator is explained in the UI. |
| NFR6 | Maintainability | Each pipeline stage is in a named script and all generated paths are relative to the project root. |
| NFR7 | Portability | The workflow runs locally on a supported Python installation using `requirements.txt`; SQLite needs no separate server. |

## 5. Data requirements

The raw files are `data/raw/borrowers.csv` and `data/raw/loans.csv`. The borrower key is `borrower_id`; the loan primary key is `loan_id`; each loan references one borrower. Details and validation rules are in `Data_Dictionary.xlsx` after running the generator and dictionary script.

Clean outputs are `borrowers_clean.csv`, `loans_clean.csv`, and `loan_analysis.csv` under `data/clean/`. Missing numeric data is imputed with the cleaned column median. Invalid terms use the most frequent valid term. Invalid or missing dates use the median valid date. Category labels are trimmed and standardized. Unmatched loans are removed and recorded.

## 6. Acceptance criteria

1. The documented setup sequence completes without manual data editing.
2. Fixed-seed generation is repeatable.
3. The cleaning log records raw counts, duplicate removals, unmatched records, and repair totals.
4. Clean files satisfy the database constraints and test assertions.
5. SQL and Python produce matching default metrics.
6. Dashboard filters affect all KPI cards and charts, and Current loans are excluded from the default-rate denominator.
7. Report and workbook outputs can be regenerated from the supplied scripts.
