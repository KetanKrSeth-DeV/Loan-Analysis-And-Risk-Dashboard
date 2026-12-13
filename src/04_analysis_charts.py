"""Calculate portfolio KPIs and create labeled charts from cleaned loan data."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CHARTS_DIR, CLEAN_DIR, REPORTS_DIR, ensure_project_dirs  # noqa: E402


def add_risk_band(frame: pd.DataFrame) -> pd.Series:
    """Assign transparent descriptive bands from credit score and DTI."""
    low = (frame["credit_score"] >= 720) & (frame["debt_to_income_ratio"] < 25)
    medium = (frame["credit_score"] >= 650) & (frame["debt_to_income_ratio"] < 40)
    return pd.Series("High", index=frame.index).mask(medium, "Medium").mask(low, "Low")


def _rate_table(frame: pd.DataFrame, group: str) -> pd.DataFrame:
    resolved = frame[frame["loan_status"] != "Current"]
    return (resolved.groupby(group, dropna=False)
            .agg(resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum"))
            .assign(default_rate_pct=lambda table: 100 * table["defaults"] / table["resolved_loans"])
            .reset_index().sort_values("default_rate_pct", ascending=False))


def run_analysis(input_path: Path = CLEAN_DIR / "loan_analysis.csv") -> dict:
    ensure_project_dirs()
    frame = pd.read_csv(input_path, parse_dates=["application_date"])
    frame["risk_band"] = add_risk_band(frame)
    resolved = frame[frame["loan_status"] != "Current"]
    defaults = int(resolved["default_flag"].sum())
    resolved_count = len(resolved)
    kpis = {
        "dataset": "synthetic",
        "total_loans": int(len(frame)),
        "resolved_loans": int(resolved_count),
        "current_loans": int((frame["loan_status"] == "Current").sum()),
        "defaults": defaults,
        "default_rate_pct": round(100 * defaults / resolved_count, 2) if resolved_count else 0,
        "total_loan_amount": round(float(frame["loan_amount"].sum()), 2),
        "average_loan_amount": round(float(frame["loan_amount"].mean()), 2),
        "average_credit_score": round(float(frame["credit_score"].mean()), 1),
        "default_rate_denominator": "Fully Paid + Charged Off; Current loans excluded",
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "kpis.json").write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    for group, filename in [
        ("purpose", "default_by_purpose.csv"),
        ("region", "default_by_region.csv"),
        ("risk_band", "default_by_risk_band.csv"),
        ("term_months", "default_by_term.csv"),
    ]:
        _rate_table(frame.assign(risk_band=add_risk_band(frame)), group).to_csv(
            REPORTS_DIR / filename, index=False
        )

    purpose = _rate_table(frame, "purpose").sort_values("default_rate_pct")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(purpose["purpose"], purpose["default_rate_pct"], color="#176B87")
    ax.set(title="Default rate by loan purpose", xlabel="Default rate (%)", ylabel="Loan purpose")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "default_rate_by_purpose.png", dpi=160)
    plt.close(fig)

    region = _rate_table(frame, "region").sort_values("default_rate_pct")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(region["region"], region["default_rate_pct"], color="#3A9679")
    ax.set(title="Default rate by borrower region", xlabel="Default rate (%)", ylabel="Region")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "default_rate_by_region.png", dpi=160)
    plt.close(fig)

    risk = _rate_table(frame, "risk_band").set_index("risk_band").reindex(["Low", "Medium", "High"]).dropna()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(risk.index, risk["default_rate_pct"], color=["#3A9679", "#E6A23C", "#C94C4C"])
    ax.set(title="Default rate by descriptive risk band", xlabel="Risk band", ylabel="Default rate (%)")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "default_rate_by_risk_band.png", dpi=160)
    plt.close(fig)

    monthly = frame.assign(month=frame["application_date"].dt.to_period("M").astype(str))
    monthly = _rate_table(monthly, "month").sort_values("month")
    monthly.to_csv(REPORTS_DIR / "default_by_month.csv", index=False)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(monthly["month"], monthly["default_rate_pct"], color="#7353BA", linewidth=1.8)
    ax.set(title="Monthly default rate by application month", xlabel="Application month", ylabel="Default rate (%)")
    ax.tick_params(axis="x", labelrotation=60)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "monthly_default_rate.png", dpi=160)
    plt.close(fig)

    print(f"Analysis complete: {kpis['total_loans']:,} loans; "
          f"{kpis['default_rate_pct']:.2f}% default rate among resolved loans.")
    return kpis


if __name__ == "__main__":
    run_analysis()
