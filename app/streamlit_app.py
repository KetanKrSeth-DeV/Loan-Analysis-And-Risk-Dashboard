"""Interactive Streamlit dashboard for the synthetic loan portfolio."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import CLEAN_DIR  # noqa: E402
from importlib import import_module  # noqa: E402

add_risk_band = import_module("04_analysis_charts").add_risk_band

st.set_page_config(page_title="Loan Default Risk Dashboard", page_icon="📊", layout="wide")
st.title("Loan Default Analysis and Risk Dashboard")
st.caption("Exploratory analysis of a reproducible, synthetic loan portfolio")

data_path = CLEAN_DIR / "loan_analysis.csv"
if not data_path.exists():
    st.warning("Cleaned data is not available yet. Run the data pipeline from the project folder:")
    st.code(
        "python src/01_generate_data.py\n"
        "python src/02_clean_data.py\n"
        "python sql/load_and_sql.py\n"
        "python src/04_analysis_charts.py",
        language="powershell",
    )
    st.stop()


@st.cache_data
def load_data(path: str, modified_time: float) -> pd.DataFrame:
    del modified_time  # Used as a cache key so regenerated data is reloaded.
    frame = pd.read_csv(path, parse_dates=["application_date"])
    frame["risk_band"] = add_risk_band(frame)
    return frame


data = load_data(str(data_path), data_path.stat().st_mtime)
st.sidebar.header("Filters")
regions = st.sidebar.multiselect("Region", sorted(data["region"].unique()), default=sorted(data["region"].unique()))
purposes = st.sidebar.multiselect("Loan purpose", sorted(data["purpose"].unique()), default=sorted(data["purpose"].unique()))
risk_bands = st.sidebar.multiselect("Descriptive risk band", ["Low", "Medium", "High"], default=["Low", "Medium", "High"])
statuses = st.sidebar.multiselect("Loan status", sorted(data["loan_status"].unique()), default=sorted(data["loan_status"].unique()))
minimum_date = data["application_date"].min().date()
maximum_date = data["application_date"].max().date()
selected_dates = st.sidebar.date_input("Application date range", value=(minimum_date, maximum_date), min_value=minimum_date, max_value=maximum_date)

filtered = data[
    data["region"].isin(regions)
    & data["purpose"].isin(purposes)
    & data["risk_band"].isin(risk_bands)
    & data["loan_status"].isin(statuses)
].copy()
if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[filtered["application_date"].dt.date.between(start_date, end_date)]

resolved = filtered[filtered["loan_status"] != "Current"]
default_rate = 100 * resolved["default_flag"].mean() if len(resolved) else 0.0
metric_cols = st.columns(4)
metric_cols[0].metric("Applications", f"{len(filtered):,}")
metric_cols[1].metric("Resolved loans", f"{len(resolved):,}")
metric_cols[2].metric("Default rate", f"{default_rate:.2f}%", help="Charged Off / (Charged Off + Fully Paid); Current loans are excluded.")
metric_cols[3].metric("Average loan amount", f"${filtered['loan_amount'].mean():,.0f}" if len(filtered) else "—")

left, right = st.columns(2)
with left:
    st.subheader("Default rate by loan purpose")
    purpose_table = (resolved.groupby("purpose")
                     .agg(resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum")))
    if len(purpose_table):
        purpose_table["Default rate (%)"] = 100 * purpose_table["defaults"] / purpose_table["resolved_loans"]
        st.bar_chart(purpose_table["Default rate (%)"].sort_values(ascending=False))
    else:
        st.info("No resolved loans match these filters.")
with right:
    st.subheader("Default rate by region")
    region_table = (resolved.groupby("region")
                    .agg(resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum")))
    if len(region_table):
        region_table["Default rate (%)"] = 100 * region_table["defaults"] / region_table["resolved_loans"]
        st.bar_chart(region_table["Default rate (%)"].sort_values(ascending=False))
    else:
        st.info("No resolved loans match these filters.")

left, right = st.columns(2)
with left:
    st.subheader("Default rate by descriptive risk band")
    risk_table = (resolved.groupby("risk_band")
                  .agg(resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum"))
                  .reindex(["Low", "Medium", "High"]).dropna())
    if len(risk_table):
        risk_table["Default rate (%)"] = 100 * risk_table["defaults"] / risk_table["resolved_loans"]
        st.bar_chart(risk_table["Default rate (%)"])
    else:
        st.info("No resolved loans match these filters.")
with right:
    st.subheader("Monthly default rate")
    monthly = resolved.assign(month=resolved["application_date"].dt.to_period("M").astype(str))
    monthly = monthly.groupby("month").agg(
        resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum")
    )
    if len(monthly):
        monthly["Default rate (%)"] = 100 * monthly["defaults"] / monthly["resolved_loans"]
        st.line_chart(monthly["Default rate (%)"])
    else:
        st.info("No resolved loans match these filters.")

st.subheader("Filtered loan records")
st.dataframe(
    filtered[["loan_id", "application_date", "region", "purpose", "loan_amount", "term_months",
              "interest_rate", "credit_score", "debt_to_income_ratio", "risk_band", "loan_status"]]
    .sort_values("application_date", ascending=False),
    width="stretch",
    hide_index=True,
)
st.caption("Risk bands are simple descriptive segments based on credit score and debt-to-income ratio. They are not a credit decision or a predictive model.")
