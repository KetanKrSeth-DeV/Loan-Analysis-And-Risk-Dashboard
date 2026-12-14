"""Interactive Streamlit dashboard for the synthetic loan portfolio."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import CLEAN_DIR  # noqa: E402
from importlib import import_module  # noqa: E402

add_risk_band = import_module("04_analysis_charts").add_risk_band

st.set_page_config(
    page_title="Loan Portfolio | Risk Intelligence",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --ink: #17283f;
        --muted: #6e7d91;
        --line: #e5eaf1;
        --teal: #14877d;
        --navy: #132a43;
        --canvas: #f4f7fb;
    }
    .stApp, [data-testid="stAppViewContainer"] { background: var(--canvas); color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(244,247,251,.92); }
    [data-testid="stMainBlockContainer"] {
        max-width: 1500px; padding-top: 1.45rem; padding-bottom: 3rem;
    }
    [data-testid="stSidebar"] {
        background: #ffffff; border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.35rem; }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p { color: #43546b; }
    [data-testid="stSidebar"] [data-baseweb="tag"] {
        background: #e7f4f2; border: 1px solid #cde7e3; color: #176c66;
    }
    [data-testid="stSidebar"] [data-baseweb="tag"] span { color: #176c66; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { margin-bottom: .35rem; }
    h1, h2, h3 { color: var(--ink); letter-spacing: -.025em; }
    [data-testid="stMetric"] {
        background: #fff; border: 1px solid var(--line); border-radius: 16px;
        padding: 1rem 1.05rem; box-shadow: 0 5px 18px rgba(21,42,67,.035);
    }
    [data-testid="stMetricLabel"] { color: var(--muted); font-size: .84rem; }
    [data-testid="stMetricValue"] { color: var(--ink); font-weight: 720; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #fff; border-color: var(--line); border-radius: 18px;
        box-shadow: 0 5px 18px rgba(21,42,67,.035);
    }
    [data-testid="stDownloadButton"] button, [data-testid="stBaseButton-secondary"] {
        border-radius: 10px; border-color: #dbe4ec; color: #24425d;
    }
    .brand-row { display:flex; align-items:center; gap:11px; margin: 0 0 1.25rem 0; }
    .brand-mark {
        width:38px; height:38px; display:flex; align-items:center; justify-content:center;
        border-radius:12px; background:#e4f3f1; color:#14776f; font-size:19px; font-weight:800;
    }
    .brand-name { color:#1b3048; font-size:15px; font-weight:750; line-height:1.15; }
    .brand-sub { color:#8a98a9; font-size:10px; font-weight:700; letter-spacing:.12em; margin-top:4px; }
    .side-label { color:#8492a4; font-size:10px; font-weight:800; letter-spacing:.13em; text-transform:uppercase; margin:1.3rem 0 .35rem; }
    .hero {
        position:relative; overflow:hidden; padding:30px 34px 29px; margin:0 0 22px;
        border:1px solid rgba(255,255,255,.14); border-radius:22px;
        color:#fff; background:linear-gradient(112deg,#132a43 0%,#183c56 63%,#176b68 100%);
        box-shadow:0 14px 34px rgba(19,42,67,.14);
    }
    .hero:after {
        content:""; position:absolute; width:290px; height:290px; right:-70px; top:-155px;
        border:1px solid rgba(255,255,255,.13); border-radius:50%;
        box-shadow:0 0 0 34px rgba(255,255,255,.035), 0 0 0 70px rgba(255,255,255,.025);
    }
    .hero-eyebrow { color:#a9d9d3; font-size:10px; font-weight:800; letter-spacing:.16em; text-transform:uppercase; }
    .hero-title { position:relative; z-index:1; margin:12px 0 8px; color:#fff; font-size:clamp(27px,3vw,39px); font-weight:750; letter-spacing:-.04em; line-height:1.1; }
    .hero-copy { position:relative; z-index:1; max-width:720px; color:#d2e0e9; font-size:14px; line-height:1.55; }
    .hero-meta { position:relative; z-index:1; display:flex; flex-wrap:wrap; gap:9px; margin-top:19px; }
    .hero-pill { border:1px solid rgba(255,255,255,.18); border-radius:999px; padding:6px 10px; color:#e1ecef; background:rgba(255,255,255,.08); font-size:11px; }
    .section-kicker { color:#178179; font-size:10px; font-weight:850; letter-spacing:.15em; text-transform:uppercase; margin:2px 0 5px; }
    .section-title { color:#1b3048; font-size:20px; font-weight:750; letter-spacing:-.025em; margin:0; }
    .section-copy { color:#7a899a; font-size:12px; margin:4px 0 0; }
    .chart-title { color:#20364d; font-size:15px; font-weight:720; margin:0; }
    .chart-subtitle { color:#8896a7; font-size:11px; margin:3px 0 0; }
    .footnote {
        border-left:3px solid #69b8ad; border-radius:0 10px 10px 0; padding:11px 14px;
        background:#eaf4f3; color:#49666c; font-size:12px; line-height:1.5;
    }
    @media (max-width: 750px) {
        [data-testid="stMainBlockContainer"] { padding-left:1rem; padding-right:1rem; }
        .hero { padding:23px 22px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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
    del modified_time  # Cache key so regenerated data is loaded again.
    frame = pd.read_csv(path, parse_dates=["application_date"])
    frame["risk_band"] = add_risk_band(frame)
    return frame


data = load_data(str(data_path), data_path.stat().st_mtime)

st.sidebar.markdown(
    """
    <div class="brand-row">
      <div class="brand-mark">L</div>
      <div><div class="brand-name">Loan portfolio</div><div class="brand-sub">RISK INTELLIGENCE</div></div>
    </div>
    <div class="side-label">Refine your view</div>
    """,
    unsafe_allow_html=True,
)


def filter_values(label: str, values: list[str], key: str) -> list[str]:
    """Show a compact All option while retaining multi-select filtering."""
    selected = st.sidebar.multiselect(
        label,
        options=["All", *values],
        default=["All"],
        key=key,
        help="Choose All or select one or more values.",
    )
    return values if "All" in selected or not selected else selected


regions = filter_values("Region", sorted(data["region"].dropna().unique().tolist()), "region_filter")
purposes = filter_values("Loan purpose", sorted(data["purpose"].dropna().unique().tolist()), "purpose_filter")
risk_bands = filter_values("Descriptive risk band", ["Low", "Medium", "High"], "risk_filter")
statuses = filter_values("Loan status", sorted(data["loan_status"].dropna().unique().tolist()), "status_filter")

minimum_date = data["application_date"].min().date()
maximum_date = data["application_date"].max().date()
st.sidebar.markdown('<div class="side-label">Application window</div>', unsafe_allow_html=True)
selected_dates = st.sidebar.date_input(
    "Application date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date,
    label_visibility="collapsed",
)

filtered = data[
    data["region"].isin(regions)
    & data["purpose"].isin(purposes)
    & data["risk_band"].isin(risk_bands)
    & data["loan_status"].isin(statuses)
].copy()
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[filtered["application_date"].dt.date.between(start_date, end_date)]

resolved = filtered[filtered["loan_status"] != "Current"]
default_count = int(resolved["default_flag"].sum()) if len(resolved) else 0
default_rate = 100 * resolved["default_flag"].mean() if len(resolved) else 0.0
average_amount = filtered["loan_amount"].mean() if len(filtered) else None
date_span = f"{minimum_date:%b %Y} — {maximum_date:%b %Y}"

st.markdown(
    f"""
    <section class="hero">
      <div class="hero-eyebrow">Credit portfolio · Risk monitor</div>
      <div class="hero-title">Loan portfolio overview</div>
      <div class="hero-copy">A clear view of repayment outcomes, portfolio mix, and observed default patterns across the selected application cohort.</div>
      <div class="hero-meta"><span class="hero-pill">Synthetic demonstration data</span><span class="hero-pill">{date_span}</span><span class="hero-pill">Filterable portfolio view</span></div>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-kicker">Portfolio snapshot</div>', unsafe_allow_html=True)
metric_cols = st.columns(4)
metric_cols[0].metric("Applications in view", f"{len(filtered):,}", help="Loans matching the filters and application date range.")
metric_cols[1].metric("Resolved loans", f"{len(resolved):,}", help="Fully Paid and Charged Off loans; Current loans are excluded.")
metric_cols[2].metric("Observed default rate", f"{default_rate:.2f}%", help="Charged Off divided by Fully Paid plus Charged Off.")
metric_cols[3].metric("Average loan amount", f"{average_amount:,.0f}" if average_amount is not None else "—", help="Shown in synthetic portfolio units; no currency is specified in this dataset.")

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div class="section-kicker">Portfolio signals</div>
    <div class="section-title">Where repayment outcomes differ</div>
    <div class="section-copy">Default rates use resolved loans only. Hover over a chart for the underlying counts.</div>
    """,
    unsafe_allow_html=True,
)


def rate_table(frame: pd.DataFrame, group: str) -> pd.DataFrame:
    table = (
        frame.groupby(group, dropna=False)
        .agg(resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum"))
        .reset_index()
    )
    table["default_rate_pct"] = 100 * table["defaults"] / table["resolved_loans"]
    return table


def chart_style(fig: go.Figure, height: int = 310) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor="rgba(255,255,255,0)",
        font={"family": "Inter, Segoe UI, sans-serif", "size": 11, "color": "#64758a"},
        margin={"l": 8, "r": 20, "t": 12, "b": 12},
        showlegend=False,
        hoverlabel={"bgcolor": "#142c43", "font": {"color": "white"}},
    )
    fig.update_xaxes(showgrid=True, gridcolor="#edf1f5", zeroline=False, title=None)
    fig.update_yaxes(showgrid=False, zeroline=False, title=None)
    return fig


def bar_chart(table: pd.DataFrame, category: str, color: str = "#16877d") -> go.Figure:
    ordered = table.sort_values("default_rate_pct", ascending=True)
    fig = px.bar(
        ordered,
        x="default_rate_pct",
        y=category,
        orientation="h",
        custom_data=["resolved_loans", "defaults"],
        color_discrete_sequence=[color],
    )
    fig.update_traces(
        text=ordered["default_rate_pct"].map(lambda value: f"{value:.1f}%"),
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>Default rate: %{x:.2f}%<br>Resolved loans: %{customdata[0]:,}<br>Defaults: %{customdata[1]:,}<extra></extra>",
    )
    upper = max(float(ordered["default_rate_pct"].max()) * 1.24, 1.0) if len(ordered) else 1.0
    fig.update_xaxes(range=[0, upper], ticksuffix="%", tickformat=".0f")
    return chart_style(fig, height=max(250, 56 * len(ordered)))


chart_left, chart_right = st.columns(2, gap="large")
with chart_left:
    with st.container(border=True):
        st.markdown('<div class="chart-title">By loan purpose</div><div class="chart-subtitle">Observed defaults across resolved loans</div>', unsafe_allow_html=True)
        purpose_table = rate_table(resolved, "purpose") if len(resolved) else pd.DataFrame()
        if len(purpose_table):
            st.plotly_chart(bar_chart(purpose_table, "purpose"), use_container_width=True, config={"displayModeBar": False, "responsive": True})
        else:
            st.info("No resolved loans match these filters.")
with chart_right:
    with st.container(border=True):
        st.markdown('<div class="chart-title">By borrower region</div><div class="chart-subtitle">Regional comparison · resolved loans only</div>', unsafe_allow_html=True)
        region_table = rate_table(resolved, "region") if len(resolved) else pd.DataFrame()
        if len(region_table):
            st.plotly_chart(bar_chart(region_table, "region", "#4886b8"), use_container_width=True, config={"displayModeBar": False, "responsive": True})
        else:
            st.info("No resolved loans match these filters.")

chart_left, chart_right = st.columns(2, gap="large")
with chart_left:
    with st.container(border=True):
        st.markdown('<div class="chart-title">By descriptive risk band</div><div class="chart-subtitle">Bands are rule-based segments, not model predictions</div>', unsafe_allow_html=True)
        risk_table = rate_table(resolved, "risk_band") if len(resolved) else pd.DataFrame()
        if len(risk_table):
            risk_table["risk_band"] = pd.Categorical(risk_table["risk_band"], ["Low", "Medium", "High"], ordered=True)
            risk_table = risk_table.sort_values("risk_band")
            fig = px.bar(
                risk_table,
                x="risk_band",
                y="default_rate_pct",
                color="risk_band",
                color_discrete_map={"Low": "#16877d", "Medium": "#d29a43", "High": "#d36a68"},
                custom_data=["resolved_loans", "defaults"],
            )
            fig.update_traces(
                text=risk_table["default_rate_pct"].map(lambda value: f"{value:.1f}%"),
                textposition="outside",
                cliponaxis=False,
                hovertemplate="%{x}<br>Default rate: %{y:.2f}%<br>Resolved loans: %{customdata[0]:,}<br>Defaults: %{customdata[1]:,}<extra></extra>",
            )
            fig.update_yaxes(ticksuffix="%", rangemode="tozero")
            st.plotly_chart(chart_style(fig, 300), use_container_width=True, config={"displayModeBar": False, "responsive": True})
        else:
            st.info("No resolved loans match these filters.")
with chart_right:
    with st.container(border=True):
        st.markdown('<div class="chart-title">Monthly default rate</div><div class="chart-subtitle">Application month · resolved loan cohort</div>', unsafe_allow_html=True)
        if len(resolved):
            monthly = resolved.assign(month=resolved["application_date"].dt.to_period("M").dt.to_timestamp())
            monthly = monthly.groupby("month").agg(
                resolved_loans=("loan_id", "count"), defaults=("default_flag", "sum")
            ).reset_index()
            monthly["default_rate_pct"] = 100 * monthly["defaults"] / monthly["resolved_loans"]
            fig = go.Figure(
                go.Scatter(
                    x=monthly["month"],
                    y=monthly["default_rate_pct"],
                    mode="lines+markers",
                    line={"color": "#16877d", "width": 2.5, "shape": "spline"},
                    marker={"color": "#16877d", "size": 5, "line": {"color": "white", "width": 1.5}},
                    fill="tozeroy",
                    fillcolor="rgba(22,135,125,.09)",
                    customdata=monthly[["resolved_loans", "defaults"]],
                    hovertemplate="%{x|%b %Y}<br>Default rate: %{y:.2f}%<br>Resolved loans: %{customdata[0]:,}<br>Defaults: %{customdata[1]:,}<extra></extra>",
                )
            )
            fig.update_yaxes(ticksuffix="%", rangemode="tozero")
            st.plotly_chart(chart_style(fig, 300), use_container_width=True, config={"displayModeBar": False, "responsive": True})
        else:
            st.info("No resolved loans match these filters.")

st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div class="section-kicker">Loan register</div>
    <div class="section-title">Explore the records behind the summary</div>
    <div class="section-copy">The table follows your current filters. Download a CSV for further analysis.</div>
    """,
    unsafe_allow_html=True,
)
with st.container(border=True):
    st.download_button(
        "Download filtered records",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_loan_records.csv",
        mime="text/csv",
    )
    display_columns = [
        "loan_id", "application_date", "region", "purpose", "loan_amount", "term_months",
        "interest_rate", "credit_score", "debt_to_income_ratio", "risk_band", "loan_status",
    ]
    st.dataframe(
        filtered[display_columns]
        .rename(columns={
            "loan_id": "Loan ID",
            "application_date": "Application date",
            "region": "Region",
            "purpose": "Purpose",
            "loan_amount": "Loan amount (units)",
            "term_months": "Term (months)",
            "interest_rate": "Interest rate (%)",
            "credit_score": "Credit score",
            "debt_to_income_ratio": "Debt-to-income (%)",
            "risk_band": "Risk band",
            "loan_status": "Loan status",
        })
        .sort_values("Application date", ascending=False),
        use_container_width=True,
        hide_index=True,
        height=390,
    )

st.markdown(
    '<div class="footnote"><strong>Interpretation:</strong> This dashboard uses a reproducible synthetic dataset. Default rate is Charged Off ÷ (Charged Off + Fully Paid); Current loans are excluded. Descriptive risk bands use simple credit-score and debt-to-income rules and are not a credit decision or predictive model. Loan amounts are shown in sample units because the dataset does not define a currency.</div>',
    unsafe_allow_html=True,
)
