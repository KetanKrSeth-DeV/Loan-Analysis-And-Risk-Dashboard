"""Shared paths and field definitions for the Loan Default Risk Dashboard."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
CLEAN_DIR = DATA_DIR / "clean"
CHARTS_DIR = ROOT / "charts"
REPORTS_DIR = ROOT / "reports"
DB_PATH = DATA_DIR / "processed" / "loan_risk.db"

BORROWER_COLUMNS = [
    "borrower_id",
    "age",
    "annual_income",
    "employment_length_years",
    "credit_score",
    "debt_to_income_ratio",
    "home_ownership",
    "region",
]

LOAN_COLUMNS = [
    "loan_id",
    "borrower_id",
    "application_date",
    "loan_amount",
    "term_months",
    "interest_rate",
    "purpose",
    "loan_status",
    "default_flag",
]

ANALYSIS_COLUMNS = [
    "loan_id",
    "borrower_id",
    "application_date",
    "loan_amount",
    "term_months",
    "interest_rate",
    "purpose",
    "loan_status",
    "default_flag",
    "age",
    "annual_income",
    "employment_length_years",
    "credit_score",
    "debt_to_income_ratio",
    "home_ownership",
    "region",
]


def ensure_project_dirs() -> None:
    """Create folders used by the data pipeline and its outputs."""
    for directory in (RAW_DIR, CLEAN_DIR, DB_PATH.parent, CHARTS_DIR, REPORTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
