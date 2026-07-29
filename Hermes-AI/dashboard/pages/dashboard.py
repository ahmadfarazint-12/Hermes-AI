import pandas as pd
import plotly.express as px
import streamlit as st
from typing import Dict, List, Optional

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


DASHBOARD_TITLE = "Industrial Production & Supply Chain Analytics"
DASHBOARD_SUBTITLE = "Multan Region | FY2025 Q3 Performance"
DASHBOARD_ACCENT = "#10b981"
DASHBOARD_HEADER_BG = "#08213d"
DASHBOARD_CARD_BG = "rgba(18, 40, 72, 0.95)"


def detect_date_column(df: pd.DataFrame) -> Optional[str]:
    date_columns = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]
    if date_columns:
        return date_columns[0]
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().sum() / max(1, len(parsed)) > 0.8:
                return col
    return None


def compute_dashboard_metrics(df: pd.DataFrame, primary_metric: str) -> Dict[str, str]:
    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    missing = int(df.isna().sum().sum())
    duplicates = int(df.duplicated().sum())
    primary_series = df[primary_metric].dropna() if primary_metric in df.columns else pd.Series(dtype="float")
    change = "N/A"
    if len(primary_series) > 1:
        first = primary_series.iloc[0]
        last = primary_series.iloc[-1]
        change_val = last - first
        change = f"{change_val:+,.2f}"
    return {
        "Rows": f"{df.shape[0]:,}",
        "Columns": f"{df.shape[1]:,}",
        "Numeric fields": str(len(numeric_columns)),
        "Missing values": f"{missing:,}",
        "Duplicates": str(duplicates),
        "Trend change": change,
    }


def render_dashboard_header() -> None:
    st.markdown(
        f"""
        <div style='background:{DASHBOARD_HEADER_BG}; border-radius:1.25rem; padding:1.2rem 1.5rem; margin-bottom:1.4rem; border:1px solid rgba(255,255,255,0.06);'>
            <div style='display:flex; flex-wrap:wrap; justify-content:space-between; gap:1rem;'>
                <div style='min-width:260px;'>
                    <div style='font-size:0.95rem; letter-spacing:0.14em; text-transform:uppercase; color:#94a3b8; margin-bottom:0.35rem;'>Executive Dashboard</div>
                    <div style='font-size:1.8rem; font-weight:700; color:#ffffff; line-height:1.1;'>{DASHBOARD_TITLE}</div>
                    <div style='font-size:0.95rem; color:#cbd5e1; margin-top:0.35rem;'>{DASHBOARD_SUBTITLE}</div>
                </div>
                <div style='display:flex; gap:0.75rem; align-items:center;'>
                    <div style='background:rgba(16,185,129,0.14); color:{DASHBOARD_ACCENT}; padding:0.8rem 1rem; border-radius:1rem; font-weight:700;'>Updated Q3 2025</div>
                    <div style='background:rgba(255,255,255,0.06); color:#ffffff; padding:0.8rem 1rem; border-radius:1rem; font-weight:600;'>Region: Multan</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard_cards(metrics: Dict[str, str]) -> None:
    card_style = (
        f"background:{DASHBOARD_CARD_BG}; border:1px solid rgba(16,185,129,0.12); border-radius:1.2rem;"
        " padding:1rem 1.15rem; min-height:140px;"
    )
    cols = st.columns(4, gap='large')
    labels = ["Rows", "Columns", "Numeric fields", "Missing values"]
    for index, label in enumerate(labels):
        with cols[index]:
            st.markdown(
                f"<div style='{card_style}'>"
                f"<div style='color:#94a3b8; text-transform:uppercase; letter-spacing:0.12em; font-size:0.78rem; margin-bottom:0.75rem;'>{label}</div>"
                f"<div style='font-size:2.2rem; font-weight:800; color:#ffffff; line-height:1.05;'>{metrics[label]}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )

    cols = st.columns(2, gap='large')
    with cols[0]:
        st.markdown(
            f"<div style='{card_style}'>"
            f"<div style='color:#94a3b8; text-transform:uppercase; letter-spacing:0.12em; font-size:0.78rem; margin-bottom:0.75rem;'>Duplicates</div>"
            f"<div style='font-size:1.8rem; font-weight:700; color:#ffffff; margin-bottom:0.5rem;'>{metrics['Duplicates']}</div>"
            f"<div style='color:#94a3b8; font-size:0.9rem;'>Active duplicate records in dataset.</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with cols[1]:
        trend_color = '#10b981' if metrics['Trend change'].startswith('+') else '#f59e0b'
        st.markdown(
            f"<div style='{card_style}'>"
            f"<div style='color:#94a3b8; text-transform:uppercase; letter-spacing:0.12em; font-size:0.78rem; margin-bottom:0.75rem;'>Trend change</div>"
            f"<div style='font-size:1.8rem; font-weight:700; color:{trend_color}; margin-bottom:0.5rem;'>{metrics['Trend change']}</div>"
            f"<div style='color:#94a3b8; font-size:0.9rem;'>Month-over-month movement for the selected metric.</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


def render_trend_chart(df: pd.DataFrame, date_col: str, y_axis: str) -> None:
    if date_col not in df.columns or y_axis not in df.columns:
        st.warning("Select a valid date and metric column for the trend chart.")
        return

    chart_data = df[[date_col, y_axis]].dropna().copy()
    chart_data[date_col] = pd.to_datetime(chart_data[date_col], errors="coerce")
    chart_data = chart_data.dropna(subset=[date_col])
    if chart_data.empty:
        st.warning("The selected columns do not contain valid trend data.")
        return

    fig = px.line(
        chart_data,
        x=date_col,
        y=y_axis,
        title=f"{y_axis} trend over {date_col}",
        template="plotly_dark",
        color_discrete_sequence=[DASHBOARD_ACCENT],
    )
    fig.update_traces(line=dict(width=3))
    fig.update_layout(
        plot_bgcolor="#04172d",
        paper_bgcolor="#04172d",
        font_color="#f8fafc",
        xaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
        margin=dict(t=50, b=30, l=40, r=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_distribution_chart(df: pd.DataFrame, distribution_col: str) -> None:
    if distribution_col not in df.columns:
        st.warning("Select a valid numeric column for the distribution chart.")
        return

    fig = px.histogram(
        df,
        x=distribution_col,
        nbins=20,
        title=f"Distribution of {distribution_col}",
        template="plotly_dark",
        color_discrete_sequence=[DASHBOARD_ACCENT],
    )
    fig.update_layout(
        plot_bgcolor="#04172d",
        paper_bgcolor="#04172d",
        font_color="#f8fafc",
        xaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.08)"),
        bargap=0.18,
        margin=dict(t=50, b=30, l=40, r=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def render_dashboard_insights(df: pd.DataFrame, primary_metric: str, date_col: Optional[str]) -> None:
    st.markdown("### Automated Insights")
    if df.empty or primary_metric not in df.columns:
        st.warning("No data available for insights.")
        return

    series = df[primary_metric].dropna()
    total = series.sum()
    average = series.mean()
    maximum = series.max()
    minimum = series.min()
    st.write(
        f"- **{primary_metric}** total is **{total:,.2f}**.\n"
        f"- Average {primary_metric} is **{average:,.2f}**.\n"
        f"- High of **{maximum:,.2f}** and low of **{minimum:,.2f}**."
    )
    if date_col:
        st.write(f"- Trend analysis is based on the date field **{date_col}**.")
    if df.isna().sum().sum() > 0:
        st.warning("The dataset contains missing values; clean them to improve forecast reliability.")


def render_page(state: AppState) -> None:
    """Render the main dashboard page within the workspace."""
    def main_content() -> None:
        render_dashboard_header()
        render_panel_header(
            "Dashboard",
            "A business intelligence canvas with interactive KPIs and visual summaries.",
        )
        if state.transformed_data is None:
            st.warning("Import dataset(s) first in Data Sources to populate the dashboard.")
            return

        df = state.transformed_data
        date_col = detect_date_column(df)
        numeric_cols = df.select_dtypes(include="number").columns.tolist()

        if not numeric_cols:
            st.warning("At least one numeric column is required to populate the dashboard.")
            return

        primary_metric = st.selectbox("Select primary metric", numeric_cols, index=0)
        distribution_metric = st.selectbox("Select distribution metric", numeric_cols, index=min(1, len(numeric_cols) - 1))
        metrics = compute_dashboard_metrics(df, primary_metric)

        render_dashboard_cards(metrics)
        st.markdown("---")
        render_trend_chart(df, date_col or numeric_cols[0], primary_metric)
        st.markdown("---")
        render_distribution_chart(df, distribution_metric)

    def right_panel() -> None:
        render_panel_header("Insights Panel", "Intelligent executive summary and chart guidance.")
        if state.transformed_data is None:
            st.info("Load data to enable insights.")
            return
        render_dashboard_insights(state.transformed_data, primary_metric, date_col)

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    sample = pd.DataFrame(
        {
            "order_date": pd.date_range(start="2025-01-01", periods=30, freq="D"),
            "sales": pd.Series(range(300, 330)) + 100,
            "profit": pd.Series(range(50, 80)) + 20,
            "region": ["North", "South", "East", "West"] * 8,
        }
    )
    state = AppState()
    state.transformed_data = sample
    render_page(state)


if __name__ == "__main__":
    main()
