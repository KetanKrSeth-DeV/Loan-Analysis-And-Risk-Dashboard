"""Generate a deterministic, fictional loan portfolio for project practice."""

from __future__ import annotations

import csv
import math
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BORROWER_COLUMNS, LOAN_COLUMNS, RAW_DIR, ensure_project_dirs  # noqa: E402

SEED = 42
BASE_RECORDS = 1_200


class FixedRNG:
    """Small deterministic generator whose algorithm is documented and portable."""

    def __init__(self, seed: int = SEED):
        self.state = seed & 0xFFFFFFFF

    def random(self) -> float:
        self.state = (1664525 * self.state + 1013904223) & 0xFFFFFFFF
        return self.state / 4_294_967_296

    def randint(self, low: int, high: int) -> int:
        return low + int(self.random() * (high - low + 1))

    def uniform(self, low: float, high: float) -> float:
        return low + self.random() * (high - low)

    def choice(self, values: list):
        return values[int(self.random() * len(values))]

    def normal(self, mean: float, standard_deviation: float) -> float:
        u1 = max(self.random(), 1e-12)
        u2 = self.random()
        z = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
        return mean + standard_deviation * z

    def sample_indices(self, population_size: int, count: int) -> list[int]:
        pool = list(range(population_size))
        for i in range(population_size - 1, 0, -1):
            j = self.randint(0, i)
            pool[i], pool[j] = pool[j], pool[i]
        return pool[:count]


def bounded(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def generate_dataset(output_dir: Path = RAW_DIR, seed: int = SEED) -> dict[str, int]:
    """Create raw CSVs and deliberately add a small set of quality issues."""
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = FixedRNG(seed)
    borrowers: list[dict] = []
    home_ownership = ["RENT", "MORTGAGE", "OWN", "OTHER"]
    regions = ["North", "South", "East", "West", "Central"]
    purposes = [
        "Debt Consolidation", "Home Improvement", "Medical", "Education",
        "Auto", "Small Business",
    ]
    purpose_risk = {
        "Debt Consolidation": 0.18, "Home Improvement": -0.16,
        "Medical": 0.26, "Education": 0.12, "Auto": -0.10,
        "Small Business": 0.22,
    }

    for number in range(1, BASE_RECORDS + 1):
        credit_score = int(bounded(round(rng.normal(680, 65)), 300, 850))
        dti = round(bounded(rng.normal(27, 12), 1, 75), 2)
        borrowers.append({
            "borrower_id": f"B{number:05d}",
            "age": rng.randint(21, 69),
            "annual_income": round(bounded(math.exp(rng.normal(math.log(68_000), 0.48)), 18_000, 240_000), 2),
            "employment_length_years": int(bounded(round(rng.normal(8, 6)), 0, 35)),
            "credit_score": credit_score,
            "debt_to_income_ratio": dti,
            "home_ownership": rng.choice(home_ownership),
            "region": rng.choice(regions),
        })

    loans: list[dict] = []
    first_day = date(2019, 1, 1)
    date_span = (date(2025, 12, 31) - first_day).days
    for number, borrower in enumerate(borrowers, start=1):
        purpose = rng.choice(purposes)
        amount = round(bounded(math.exp(rng.normal(math.log(14_000), 0.72)), 1_000, 60_000), 2)
        term = rng.choice([12, 24, 36, 48, 60])
        rate = round(bounded(
            7.0 + (690 - borrower["credit_score"]) * 0.022
            + (borrower["debt_to_income_ratio"] - 25) * 0.055
            + rng.normal(0, 1.6),
            5.0, 29.0,
        ), 2)
        log_odds = (
            -2.0
            + 0.012 * (650 - borrower["credit_score"])
            + 0.026 * (borrower["debt_to_income_ratio"] - 25)
            + 0.065 * (rate - 12)
            + purpose_risk[purpose]
        )
        default_probability = bounded(1 / (1 + math.exp(-log_odds)), 0.03, 0.75)
        is_current = rng.random() < 0.18
        defaults = rng.random() < default_probability
        status = "Current" if is_current else ("Charged Off" if defaults else "Fully Paid")
        application_date = first_day + timedelta(days=rng.randint(0, date_span))
        loans.append({
            "loan_id": f"L{number:05d}",
            "borrower_id": borrower["borrower_id"],
            "application_date": application_date.isoformat(),
            "loan_amount": amount,
            "term_months": term,
            "interest_rate": rate,
            "purpose": purpose,
            "loan_status": status,
            "default_flag": int(status == "Charged Off"),
        })

    # Inject missing, invalid, and inconsistent fields for cleaning practice.
    for index in rng.sample_indices(BASE_RECORDS, 24):
        borrowers[index]["annual_income"] = ""
    for index in rng.sample_indices(BASE_RECORDS, 10):
        borrowers[index]["credit_score"] = 120
    for index in rng.sample_indices(BASE_RECORDS, 8):
        borrowers[index]["age"] = 16
    for index in rng.sample_indices(BASE_RECORDS, 10):
        borrowers[index]["employment_length_years"] = 99
    for index in rng.sample_indices(BASE_RECORDS, 10):
        borrowers[index]["debt_to_income_ratio"] = 110
    for index in rng.sample_indices(BASE_RECORDS, 36):
        borrowers[index]["home_ownership"] = f" {borrowers[index]['home_ownership'].lower()} "
    for index in rng.sample_indices(BASE_RECORDS, 36):
        borrowers[index]["region"] = f" {borrowers[index]['region'].upper()} "

    for index in rng.sample_indices(BASE_RECORDS, 18):
        loans[index]["loan_amount"] = ""
    for index in rng.sample_indices(BASE_RECORDS, 12):
        loans[index]["term_months"] = 999
    for index in rng.sample_indices(BASE_RECORDS, 12):
        loans[index]["interest_rate"] = 70
    for index in rng.sample_indices(BASE_RECORDS, 48):
        loans[index]["purpose"] = f" {loans[index]['purpose'].lower()} "
    for index in rng.sample_indices(BASE_RECORDS, 18):
        loans[index]["loan_status"] = f" {loans[index]['loan_status'].lower()} "

    # Append exact duplicates; the cleaner should keep one row per key.
    borrowers.extend(dict(row) for row in borrowers[:12])
    loans.extend(dict(row) for row in loans[:12])
    _write_csv(output_dir / "borrowers.csv", BORROWER_COLUMNS, borrowers)
    _write_csv(output_dir / "loans.csv", LOAN_COLUMNS, loans)
    return {"borrower_rows": len(borrowers), "loan_rows": len(loans), "seed": seed}


if __name__ == "__main__":
    ensure_project_dirs()
    summary = generate_dataset()
    print(f"Generated {summary['borrower_rows']:,} borrower rows and "
          f"{summary['loan_rows']:,} loan rows in {RAW_DIR}")
