"""Load cleaned CSVs into SQLite and export the trainer-requested SQL results."""

from __future__ import annotations

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import CLEAN_DIR, DB_PATH, REPORTS_DIR  # noqa: E402


def load_database(
    clean_dir: Path = CLEAN_DIR,
    db_path: Path = DB_PATH,
    reports_dir: Path = REPORTS_DIR,
) -> dict[str, int]:
    borrowers = pd.read_csv(clean_dir / "borrowers_clean.csv")
    loans = pd.read_csv(clean_dir / "loans_clean.csv")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")

    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript("DROP TABLE IF EXISTS fact_loan; DROP TABLE IF EXISTS dim_borrower;")
        connection.executescript(schema)
        borrower_rows = list(borrowers.itertuples(index=False, name=None))
        loan_rows = list(loans.itertuples(index=False, name=None))
        connection.executemany(
            "INSERT INTO dim_borrower VALUES (?, ?, ?, ?, ?, ?, ?, ?)", borrower_rows
        )
        connection.executemany(
            "INSERT INTO fact_loan VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", loan_rows
        )
        connection.commit()

    reports_dir.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        for name, query in {
            "sql_overall_kpis.csv": """
                SELECT COUNT(*) total_loans,
                       SUM(CASE WHEN loan_status <> 'Current' THEN 1 ELSE 0 END) resolved_loans,
                       SUM(CASE WHEN loan_status = 'Current' THEN 1 ELSE 0 END) current_loans,
                       SUM(default_flag) defaults,
                       ROUND(100.0 * SUM(default_flag) /
                             SUM(CASE WHEN loan_status <> 'Current' THEN 1 ELSE 0 END), 2) default_rate_pct,
                       ROUND(AVG(loan_amount), 2) average_loan_amount
                FROM fact_loan
            """,
            "sql_default_by_purpose.csv": """
                SELECT purpose, COUNT(*) resolved_loans, SUM(default_flag) defaults,
                       ROUND(100.0 * SUM(default_flag) / COUNT(*), 2) default_rate_pct
                FROM fact_loan WHERE loan_status <> 'Current'
                GROUP BY purpose ORDER BY default_rate_pct DESC
            """,
            "sql_default_by_region.csv": """
                SELECT b.region, COUNT(*) resolved_loans, SUM(l.default_flag) defaults,
                       ROUND(100.0 * SUM(l.default_flag) / COUNT(*), 2) default_rate_pct
                FROM fact_loan l JOIN dim_borrower b USING (borrower_id)
                WHERE l.loan_status <> 'Current'
                GROUP BY b.region ORDER BY default_rate_pct DESC
            """,
            "sql_default_by_term.csv": """
                SELECT term_months, COUNT(*) resolved_loans, SUM(default_flag) defaults,
                       ROUND(100.0 * SUM(default_flag) / COUNT(*), 2) default_rate_pct
                FROM fact_loan WHERE loan_status <> 'Current'
                GROUP BY term_months ORDER BY term_months
            """,
            "sql_default_by_credit_score.csv": """
                SELECT CASE WHEN b.credit_score >= 720 THEN '720+'
                            WHEN b.credit_score >= 650 THEN '650-719' ELSE 'Below 650' END credit_score_band,
                       COUNT(*) resolved_loans, SUM(l.default_flag) defaults,
                       ROUND(100.0 * SUM(l.default_flag) / COUNT(*), 2) default_rate_pct
                FROM fact_loan l JOIN dim_borrower b USING (borrower_id)
                WHERE l.loan_status <> 'Current' GROUP BY credit_score_band ORDER BY credit_score_band
            """,
            "sql_default_by_dti.csv": """
                SELECT CASE WHEN b.debt_to_income_ratio < 20 THEN 'Below 20%'
                            WHEN b.debt_to_income_ratio < 40 THEN '20-39.99%' ELSE '40%+' END dti_band,
                       COUNT(*) resolved_loans, SUM(l.default_flag) defaults,
                       ROUND(100.0 * SUM(l.default_flag) / COUNT(*), 2) default_rate_pct
                FROM fact_loan l JOIN dim_borrower b USING (borrower_id)
                WHERE l.loan_status <> 'Current' GROUP BY dti_band ORDER BY dti_band
            """,
            "sql_default_by_month.csv": """
                SELECT SUBSTR(application_date, 1, 7) application_month,
                       COUNT(*) resolved_loans, SUM(default_flag) defaults,
                       ROUND(100.0 * SUM(default_flag) / COUNT(*), 2) default_rate_pct
                FROM fact_loan WHERE loan_status <> 'Current'
                GROUP BY application_month ORDER BY application_month
            """,
        }.items():
            pd.read_sql_query(query, connection).to_csv(reports_dir / name, index=False)

        counts = {
            "borrowers": connection.execute("SELECT COUNT(*) FROM dim_borrower").fetchone()[0],
            "loans": connection.execute("SELECT COUNT(*) FROM fact_loan").fetchone()[0],
        }
    return counts


if __name__ == "__main__":
    result = load_database()
    print(f"Loaded {result['borrowers']:,} borrowers and {result['loans']:,} loans into {DB_PATH}")
