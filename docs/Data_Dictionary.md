# Data Dictionary

The full formatted workbook is generated at `docs/Data_Dictionary.xlsx` by running `python src/05_create_dictionary.py` after data generation. The source fields are summarized here as a readable fallback.

The synthetic generator creates `borrowers.csv` and `loans.csv`, each with 1,200 base rows and 12 duplicate rows (1,212 raw rows). It deliberately injects missing income and loan amounts, out-of-range age, credit score, debt-to-income ratio, employment duration, loan term, and interest rate values, plus inconsistent casing and whitespace in text categories.

| Table | Raw row count | Quality issues injected |
|---|---:|---|
| borrowers | 1,212 | 12 duplicate keys; missing annual income; invalid age, credit score, DTI and employment duration; inconsistent home-ownership and region text |
| loans | 1,212 | 12 duplicate keys; missing loan amount; invalid term and interest rate; inconsistent purpose and status text |

## borrowers.csv

| Column | Type | Description / rule |
|---|---|---|
| borrower_id | text | Synthetic unique borrower key. |
| age | integer | Synthetic age; valid range 18–100 after cleaning. |
| annual_income | number | Fictional annual income; positive. |
| employment_length_years | integer | Employment duration; valid range 0–50 years. |
| credit_score | integer | Synthetic score; valid range 300–850. |
| debt_to_income_ratio | number | Percentage; valid range 0–100. |
| home_ownership | category | Rent, Mortgage, Own, or Other after normalization. |
| region | category | North, South, East, West, Central, or Other. |

## loans.csv

| Column | Type | Description / rule |
|---|---|---|
| loan_id | text | Synthetic unique loan key. |
| borrower_id | text | Foreign key to borrowers. |
| application_date | date | Fictional application date from 2019 through 2025. |
| loan_amount | number | Fictional principal; positive. |
| term_months | integer | One of 12, 24, 36, 48, or 60. |
| interest_rate | number | Annual interest rate in percent. |
| purpose | category | Debt Consolidation, Home Improvement, Medical, Education, Auto, or Small Business. |
| loan_status | category | Fully Paid, Charged Off, or Current. |
| default_flag | integer | 1 for Charged Off, otherwise 0; recomputed from status during cleaning. |

`loan_analysis.csv` is the join of the clean borrower and loan tables. Raw CSVs intentionally include data-quality issues; use cleaned files for analysis.
