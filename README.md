# Loan Default Analysis and Risk Dashboard

A coursework project that generates a reproducible synthetic loan dataset, cleans it, stores it in SQLite, analyzes default patterns, and presents the results in a Streamlit dashboard. The project uses descriptive analysis only; it does not predict individual defaults.

## Requirements

- Python 3.10 or newer
- Git (for version control)
- Internet access for the initial Python package installation

## Setup and run (PowerShell)

From the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python src/01_generate_data.py
python src/02_clean_data.py
python sql/load_and_sql.py
python src/04_analysis_charts.py
python src/05_create_dictionary.py
python src/06_build_report.py
python -m streamlit run app/streamlit_app.py
```

If `py` is unavailable, create the environment with `python -m venv .venv` after installing Python. The generator accepts an optional seed when called from Python; its default seed is 42.

Run the automated checks with:

```powershell
python tests/test_pipeline.py
```

The test runner saves PASS/FAIL results to `reports/tests.csv`.

The five practical stages are: (1) create and activate the virtual environment, (2) install packages, (3) generate and clean the data, (4) load SQLite and generate the dictionary, KPI analysis, charts, and report, and (5) run the checks and launch Streamlit.

## Project structure

```text
app/                       Streamlit dashboard
charts/                    Generated PNG charts
data/raw/                  Generated source CSV files
data/clean/                Clean dimensions and joined analysis CSV
data/processed/            SQLite database
docs/                      Synopsis, SRS, dictionary, report, viva, review
docs/Data_Model.md         Mermaid diagram of the SQLite tables
notebooks/Analysis.ipynb   Interactive analysis notebook
reports/                   KPIs, cleaning log, and SQL/Python summaries
sql/                       SQLite schema, queries, and loader
src/                       Generation, cleaning, dictionary, analysis, report scripts
tests/                     Automated pipeline checks
```

## Pipeline order

1. `src/01_generate_data.py` writes 1,200 fictional borrowers and 1,200 fictional loans, plus 12 deliberate duplicate rows in each raw CSV. It also injects missing and invalid numeric values and inconsistent category text.
2. `src/02_clean_data.py` standardizes categories, removes duplicates, repairs values, and writes `reports/cleaning_log.json` and a tabular `reports/cleaning_log.csv`.
3. `sql/load_and_sql.py` loads the clean borrower and loan tables into `data/processed/loan_risk.db` and exports grouped SQL result CSVs.
4. `src/04_analysis_charts.py` writes `reports/kpis.json`, summary CSVs, and four labeled charts in `charts/`.
5. `src/05_create_dictionary.py` creates the formatted `docs/Data_Dictionary.xlsx` workbook.
6. `src/06_build_report.py` writes the final report with the current data counts, KPIs, and segment comparisons.
7. `app/streamlit_app.py` launches the interactive dashboard.

## Measures and interpretation

Default rate is **Charged Off / (Fully Paid + Charged Off)**. Current loans are excluded because their outcomes have not resolved. This same definition is used in Python, SQL, the dashboard, and report.

The dashboard's Low/Medium/High bands use simple credit-score and debt-to-income thresholds to compare groups. The dataset and its generated patterns are fictional and are for coursework demonstration only. Results should not be used to draw conclusions about real borrowers.

## Main outputs

- `docs/01_Synopsis.md` and `docs/02_SRS.md`
- `docs/Data_Dictionary.xlsx` and `docs/Data_Dictionary.md`
- `data/processed/loan_risk.db`
- `reports/kpis.json`, `reports/cleaning_log.json`, and `reports/cleaning_log.csv`
- `reports/default_by_*.csv`, seven `reports/sql_*.csv` query results, and `reports/tests.csv`
- `charts/default_rate_by_purpose.png`, `charts/default_rate_by_region.png`, `charts/default_rate_by_risk_band.png`, and `charts/monthly_default_rate.png`
- `docs/03_Report.md`, `docs/04_Viva_Preparation.md`, and `docs/05_Final_Review.md`

## GitHub submission

Initialize and publish the repository using your own GitHub account and the college's submission rules. Do not commit `.venv/`, private credentials, or personal data. The generated dataset is synthetic and safe to include.

## AI assistance

AI assistance was used to scaffold and document the project. Run the scripts yourself, review the generated results, and be prepared to explain each stage and its assumptions. KPI values are calculated from the checked-in scripts and generated data; no results are hard-coded into the report generator.
