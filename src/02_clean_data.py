"""Clean raw borrower and loan CSVs, preserve an audit log, and join the data."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CLEAN_DIR, RAW_DIR, REPORTS_DIR, ensure_project_dirs  # noqa: E402

VALID_TERMS = [12, 24, 36, 48, 60]
VALID_STATUSES = ["Fully Paid", "Charged Off", "Current"]
VALID_PURPOSES = [
    "Debt Consolidation", "Home Improvement", "Medical", "Education",
    "Auto", "Small Business",
]


def _clean_text(series: pd.Series) -> pd.Series:
    return series.astype("string").str.strip().str.title()


def clean_dataset(
    raw_dir: Path = RAW_DIR,
    clean_dir: Path = CLEAN_DIR,
    log_path: Path = REPORTS_DIR / "cleaning_log.json",
) -> pd.DataFrame:
    """Return the joined analytical table and write the three clean CSV files."""
    borrowers = pd.read_csv(raw_dir / "borrowers.csv")
    loans = pd.read_csv(raw_dir / "loans.csv")
    borrower_raw_rows, loan_raw_rows = len(borrowers), len(loans)
    borrower_duplicates = int(borrowers.duplicated("borrower_id").sum())
    loan_duplicates = int(loans.duplicated("loan_id").sum())
    borrowers = borrowers.drop_duplicates("borrower_id", keep="first").copy()
    loans = loans.drop_duplicates("loan_id", keep="first").copy()

    home_ownership_before = borrowers["home_ownership"].astype("string").fillna("")
    borrowers["home_ownership"] = _clean_text(borrowers["home_ownership"]).replace({
        "Mortgage": "Mortgage", "Rent": "Rent", "Own": "Own", "Other": "Other",
    })
    home_ownership_text_changed = int(home_ownership_before.ne(borrowers["home_ownership"].fillna("")).sum())
    region_before = borrowers["region"].astype("string").fillna("")
    borrowers["region"] = _clean_text(borrowers["region"])
    borrowers["region"] = borrowers["region"].where(
        borrowers["region"].isin(["North", "South", "East", "West", "Central"]), "Other"
    )
    region_text_changed = int(region_before.ne(borrowers["region"].fillna("")).sum())

    borrower_numeric_rules = {
        "age": (18, 100),
        "annual_income": (1, 2_000_000),
        "employment_length_years": (0, 50),
        "credit_score": (300, 850),
        "debt_to_income_ratio": (0, 100),
    }
    repaired_borrower_values: dict[str, int] = {}
    for column, (minimum, maximum) in borrower_numeric_rules.items():
        values = pd.to_numeric(borrowers[column], errors="coerce")
        invalid = values.notna() & ~values.between(minimum, maximum)
        repaired_borrower_values[column] = int(values.isna().sum() + invalid.sum())
        values = values.mask(invalid)
        if values.notna().any():
            fill_value = values.median()
        else:
            fill_value = (minimum + maximum) / 2
        borrowers[column] = values.fillna(fill_value)
    borrowers["age"] = borrowers["age"].round().astype(int)
    borrowers["employment_length_years"] = borrowers["employment_length_years"].round().astype(int)
    borrowers["credit_score"] = borrowers["credit_score"].round().astype(int)
    borrowers["annual_income"] = borrowers["annual_income"].round(2)
    borrowers["debt_to_income_ratio"] = borrowers["debt_to_income_ratio"].round(2)

    purpose_before = loans["purpose"].astype("string").fillna("")
    loans["purpose"] = _clean_text(loans["purpose"])
    loans["purpose"] = loans["purpose"].where(loans["purpose"].isin(VALID_PURPOSES), "Other")
    purpose_text_changed = int(purpose_before.ne(loans["purpose"].fillna("")).sum())
    status_before = loans["loan_status"].astype("string").fillna("")
    loans["loan_status"] = _clean_text(loans["loan_status"])
    loans["loan_status"] = loans["loan_status"].where(loans["loan_status"].isin(VALID_STATUSES), "Current")
    status_text_changed = int(status_before.ne(loans["loan_status"].fillna("")).sum())

    loans["application_date"] = pd.to_datetime(loans["application_date"], errors="coerce")
    invalid_date_count = int(loans["application_date"].isna().sum())
    if loans["application_date"].notna().any():
        date_fill = loans["application_date"].dropna().sort_values().iloc[len(loans["application_date"].dropna()) // 2]
    else:
        date_fill = pd.Timestamp("2022-01-01")
    loans["application_date"] = loans["application_date"].fillna(date_fill).dt.strftime("%Y-%m-%d")

    amount = pd.to_numeric(loans["loan_amount"], errors="coerce")
    invalid_amount = amount.notna() & ~amount.between(1, 500_000)
    amount_repaired = int(amount.isna().sum() + invalid_amount.sum())
    amount = amount.mask(invalid_amount)
    loans["loan_amount"] = amount.fillna(amount.median()).round(2)

    rate = pd.to_numeric(loans["interest_rate"], errors="coerce")
    invalid_rate = rate.notna() & ~rate.between(0.1, 40)
    rate_repaired = int(rate.isna().sum() + invalid_rate.sum())
    rate = rate.mask(invalid_rate)
    loans["interest_rate"] = rate.fillna(rate.median()).round(2)

    term = pd.to_numeric(loans["term_months"], errors="coerce")
    invalid_term = ~term.isin(VALID_TERMS)
    term_repaired = int(invalid_term.sum())
    mode = int(term[term.isin(VALID_TERMS)].mode().iloc[0])
    loans["term_months"] = term.where(~invalid_term, mode).astype(int)
    loans["default_flag"] = loans["loan_status"].eq("Charged Off").astype(int)

    borrower_ids = set(borrowers["borrower_id"].astype(str))
    unmatched_loans = int((~loans["borrower_id"].astype(str).isin(borrower_ids)).sum())
    loans = loans[loans["borrower_id"].astype(str).isin(borrower_ids)].copy()

    clean_dir.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    borrowers.to_csv(clean_dir / "borrowers_clean.csv", index=False)
    loans.to_csv(clean_dir / "loans_clean.csv", index=False)
    analysis = loans.merge(borrowers, on="borrower_id", how="inner", validate="many_to_one")
    analysis = analysis[[
        "loan_id", "borrower_id", "application_date", "loan_amount", "term_months",
        "interest_rate", "purpose", "loan_status", "default_flag", "age", "annual_income",
        "employment_length_years", "credit_score", "debt_to_income_ratio", "home_ownership", "region",
    ]]
    analysis.to_csv(clean_dir / "loan_analysis.csv", index=False)

    log = {
        "dataset": "synthetic loan default practice data",
        "source_files": {
            "borrowers.csv": {"rows_before": borrower_raw_rows, "duplicate_rows_removed": borrower_duplicates,
                              "rows_after": len(borrowers)},
            "loans.csv": {"rows_before": loan_raw_rows, "duplicate_rows_removed": loan_duplicates,
                          "unmatched_rows_removed": unmatched_loans, "rows_after": len(loans)},
        },
        "repairs": {
            "borrower_numeric_cells_imputed_or_invalid_replaced": repaired_borrower_values,
            "loan_amount_cells_imputed_or_invalid_replaced": amount_repaired,
            "interest_rate_cells_imputed_or_invalid_replaced": rate_repaired,
            "invalid_terms_replaced_with_mode": term_repaired,
            "invalid_application_dates_replaced_with_median_date": invalid_date_count,
            "loan_default_flag_recomputed_from_status": True,
            "text_categories_trimmed_and_standardized": True,
        },
        "outputs": ["borrowers_clean.csv", "loans_clean.csv", "loan_analysis.csv"],
        "default_rate_denominator": "Fully Paid + Charged Off loans; Current loans are excluded.",
    }
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")
    cleaning_rows = [
        {"source_file": "borrowers.csv", "issue": "duplicate borrower_id", "affected_records_or_cells": borrower_duplicates,
         "action": "Keep the first row for each borrower_id."},
        {"source_file": "loans.csv", "issue": "duplicate loan_id", "affected_records_or_cells": loan_duplicates,
         "action": "Keep the first row for each loan_id."},
        {"source_file": "loans.csv", "issue": "unmatched borrower_id", "affected_records_or_cells": unmatched_loans,
         "action": "Remove loans without a matching borrower."},
        *[
            {"source_file": "borrowers.csv", "issue": f"missing or invalid {column}", "affected_records_or_cells": count,
             "action": "Coerce invalid values to missing and impute the valid-column median."}
            for column, count in repaired_borrower_values.items()
        ],
        {"source_file": "borrowers.csv", "issue": "inconsistent home_ownership text", "affected_records_or_cells": home_ownership_text_changed,
         "action": "Trim whitespace and standardize category capitalization."},
        {"source_file": "borrowers.csv", "issue": "inconsistent region text", "affected_records_or_cells": region_text_changed,
         "action": "Trim whitespace, standardize capitalization, map unknown values to Other."},
        {"source_file": "loans.csv", "issue": "missing or invalid loan_amount", "affected_records_or_cells": amount_repaired,
         "action": "Coerce invalid values to missing and impute the valid-column median."},
        {"source_file": "loans.csv", "issue": "missing or invalid interest_rate", "affected_records_or_cells": rate_repaired,
         "action": "Coerce invalid values to missing and impute the valid-column median."},
        {"source_file": "loans.csv", "issue": "invalid term_months", "affected_records_or_cells": term_repaired,
         "action": "Replace with the most frequent valid loan term."},
        {"source_file": "loans.csv", "issue": "invalid application_date", "affected_records_or_cells": invalid_date_count,
         "action": "Replace with the median valid application date."},
        {"source_file": "loans.csv", "issue": "inconsistent purpose text", "affected_records_or_cells": purpose_text_changed,
         "action": "Trim whitespace and standardize category capitalization."},
        {"source_file": "loans.csv", "issue": "inconsistent loan_status text", "affected_records_or_cells": status_text_changed,
         "action": "Trim whitespace and standardize category capitalization."},
        {"source_file": "loans.csv", "issue": "default_flag consistency", "affected_records_or_cells": len(loans),
         "action": "Recompute the flag from the standardized loan status."},
    ]
    pd.DataFrame(cleaning_rows).to_csv(log_path.with_suffix(".csv"), index=False)
    return analysis


if __name__ == "__main__":
    ensure_project_dirs()
    cleaned = clean_dataset()
    print(f"Cleaned {len(cleaned):,} loans into {CLEAN_DIR}")
