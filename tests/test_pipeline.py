"""End-to-end data checks for the synthetic loan-risk project."""

from __future__ import annotations

import importlib.util
import csv
from contextlib import closing
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "sql"))


def load_numbered_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


generator = load_numbered_module("generate_data", ROOT / "src" / "01_generate_data.py")
cleaner = load_numbered_module("clean_data", ROOT / "src" / "02_clean_data.py")
from load_and_sql import load_database  # noqa: E402


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.raw = self.base / "raw"
        self.clean = self.base / "clean"
        self.reports = self.base / "reports"
        generator.generate_dataset(self.raw, seed=42)
        self.frame = cleaner.clean_dataset(
            raw_dir=self.raw,
            clean_dir=self.clean,
            log_path=self.reports / "cleaning_log.json",
        )

    def tearDown(self):
        self.temp.cleanup()

    def test_cleaning_removes_duplicates_and_repairs_values(self):
        self.assertEqual(len(self.frame), 1_200)
        self.assertFalse(self.frame["loan_id"].duplicated().any())
        self.assertFalse(self.frame.isna().any().any())
        self.assertTrue(self.frame["term_months"].isin([12, 24, 36, 48, 60]).all())
        self.assertTrue(self.frame["loan_amount"].between(1, 500_000).all())
        self.assertTrue(self.frame["interest_rate"].between(0.1, 40).all())
        self.assertTrue(self.frame["credit_score"].between(300, 850).all())
        self.assertTrue(self.frame["debt_to_income_ratio"].between(0, 100).all())
        self.assertTrue(self.frame["age"].between(18, 100).all())
        self.assertTrue(self.frame["employment_length_years"].between(0, 50).all())
        self.assertTrue(self.frame["loan_status"].isin(["Fully Paid", "Charged Off", "Current"]).all())
        self.assertTrue(self.frame["home_ownership"].isin(["Rent", "Mortgage", "Own", "Other"]).all())
        self.assertTrue(self.frame["region"].isin(["North", "South", "East", "West", "Central", "Other"]).all())
        self.assertTrue((self.frame["default_flag"] == self.frame["loan_status"].eq("Charged Off").astype(int)).all())
        log = json.loads((self.reports / "cleaning_log.json").read_text(encoding="utf-8"))
        self.assertEqual(log["source_files"]["loans.csv"]["duplicate_rows_removed"], 12)
        self.assertEqual(log["source_files"]["borrowers.csv"]["duplicate_rows_removed"], 12)
        self.assertTrue((self.reports / "cleaning_log.csv").exists())

    def test_fixed_seed_generation_is_repeatable(self):
        first = self.base / "first"
        second = self.base / "second"
        generator.generate_dataset(first, seed=901)
        generator.generate_dataset(second, seed=901)
        for filename in ("borrowers.csv", "loans.csv"):
            self.assertEqual((first / filename).read_bytes(), (second / filename).read_bytes())

    def test_sql_and_python_kpis_agree(self):
        database = self.base / "loan_risk.db"
        load_database(self.clean, database, self.reports)
        resolved = self.frame[self.frame["loan_status"] != "Current"]
        expected_defaults = int(resolved["default_flag"].sum())
        expected_rate = round(100 * expected_defaults / len(resolved), 2)
        with closing(sqlite3.connect(database)) as connection:
            sql_resolved, sql_defaults, sql_rate = connection.execute("""
                SELECT COUNT(*), SUM(default_flag), ROUND(100.0 * SUM(default_flag) / COUNT(*), 2)
                FROM fact_loan WHERE loan_status <> 'Current'
            """).fetchone()
        self.assertEqual(sql_resolved, len(resolved))
        self.assertEqual(sql_defaults, expected_defaults)
        self.assertAlmostEqual(sql_rate, expected_rate, places=2)
        with closing(sqlite3.connect(database)) as connection:
            sql_total = connection.execute("SELECT COUNT(*) FROM fact_loan").fetchone()[0]
            orphan_count = connection.execute("""
                SELECT COUNT(*) FROM fact_loan l
                LEFT JOIN dim_borrower b USING (borrower_id)
                WHERE b.borrower_id IS NULL
            """).fetchone()[0]
        self.assertEqual(sql_total, len(self.frame))
        self.assertEqual(orphan_count, 0)


class ReportingResult(unittest.TextTestResult):
    """Save each test outcome as the coursework submission's test log."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rows = []

    def addSuccess(self, test):
        self.rows.append({"test": test.id(), "status": "PASS", "details": ""})
        super().addSuccess(test)

    def addFailure(self, test, err):
        self.rows.append({"test": test.id(), "status": "FAIL", "details": self._exc_info_to_string(err, test)})
        super().addFailure(test, err)

    def addError(self, test, err):
        self.rows.append({"test": test.id(), "status": "ERROR", "details": self._exc_info_to_string(err, test)})
        super().addError(test, err)

    def addSkip(self, test, reason):
        self.rows.append({"test": test.id(), "status": "SKIP", "details": reason})
        super().addSkip(test, reason)

    def stopTestRun(self):
        super().stopTestRun()
        output = ROOT / "reports" / "tests.csv"
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["test", "status", "details"])
            writer.writeheader()
            writer.writerows(self.rows)


if __name__ == "__main__":
    runner = unittest.TextTestRunner(verbosity=2, resultclass=ReportingResult)
    result = runner.run(unittest.defaultTestLoader.loadTestsFromTestCase(PipelineTests))
    raise SystemExit(not result.wasSuccessful())
