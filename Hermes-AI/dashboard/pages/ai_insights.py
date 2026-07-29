import pandas as pd
import plotly.express as px
import streamlit as st
from typing import Dict, List, Optional

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def detect_date_column(df: pd.DataFrame) -> Optional[str]:
    """Detect the most likely date column in the dataset."""
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            return col
        if pd.api.types.is_string_dtype(df[col]):
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().sum() / max(1, len(parsed)) > 0.8:
                return col
    return None


def compute_ai_cards(df: pd.DataFrame, target_column: str) -> Dict[str, str]:
    series = df[target_column].dropna()
    return {
        "Total": f"{series.sum():,.2f}",
        "Average": f"{series.mean():,.2f}",
        "Growth %": f"{(series.pct_change().mean() * 100):.2f}%" if len(series) > 1 else "N/A",
        "Max": f"{series.max():,.2f}",
        "Min": f"{series.min():,.2f}",
        "Std Dev": f"{series.std():,.2f}",
    }


def render_ai_cards(metrics: Dict[str, str]) -> None:
    cols = st.columns(3)
    items = list(metrics.items())
    for idx, (label, value) in enumerate(items):
        with cols[idx % 3]:
            render_stat_card(label, value)


def render_trend_summary(df: pd.DataFrame, date_col: Optional[str], target_col: str) -> None:
    if date_col is None:
        st.warning("No date column detected for trend analysis.")
        return

    st.markdown(f"#### Trend Analysis for {target_col}")
    data = df[[date_col, target_col]].dropna()
    data[date_col] = pd.to_datetime(data[date_col], errors="coerce")
    if data[date_col].isna().all():
        st.warning("Unable to parse date values for trend analysis.")
        return

    data = data.sort_values(date_col)
    fig = px.line(data, x=date_col, y=target_col, title=f"{target_col} Trend over Time", template="plotly_dark")
    fig.update_layout(plot_bgcolor="#081221", paper_bgcolor="#081221", font_color="#e2e8f0")
    st.plotly_chart(fig, use_container_width=True)


def render_top_attributes(df: pd.DataFrame, numeric_cols: List[str]) -> None:
    if not numeric_cols:
        st.info("No numeric columns available for top attribute analysis.")
        return

    st.markdown("#### Top performing dimensions")
    category_cols = df.select_dtypes(include="object").columns.tolist()
    if not category_cols:
        st.info("No category columns found for dimension-based insights.")
        return

    top_dimension = category_cols[0]
    top_metric = numeric_cols[0]
    grouped = df.groupby(top_dimension)[top_metric].sum().sort_values(ascending=False)
    top_value = grouped.index[0]
    st.write(
        f"- Best performing {top_dimension}: **{top_value}** with total **{grouped.iloc[0]:,.2f} {top_metric}**."
    )
    if len(grouped) > 1:
        second_value = grouped.index[1]
        st.write(
            f"- Second best {top_dimension}: **{second_value}** with **{grouped.iloc[1]:,.2f} {top_metric}**."
        )


def render_anomaly_detection(df: pd.DataFrame, target_col: str) -> None:
    series = df[target_col].dropna()
    if len(series) < 5:
        st.info("Not enough data points to detect anomalies.")
        return

    std = series.std(ddof=0)
    if std == 0 or pd.isna(std):
        st.info("No variance in the selected metric; anomaly detection is not meaningful.")
        return

    z_scores = (series - series.mean()) / std
    anomalies = series.loc[z_scores.abs() > 2].to_frame()
    if anomalies.empty:
        st.success("No major anomalies detected in the selected metric.")
        return

    st.markdown("#### Anomaly detection")
    st.write(
        f"Detected {len(anomalies)} outlier point(s) in {target_col}."
    )
    st.dataframe(anomalies.reset_index(drop=True), height=180)


def render_category_breakdown(df: pd.DataFrame, target_col: str) -> None:
    category_cols = df.select_dtypes(include="object").columns.tolist()
    if not category_cols:
        return

    top_dimension = category_cols[0]
    grouped = df.groupby(top_dimension)[target_col].sum().sort_values(ascending=False).head(5)
    st.markdown(f"#### {top_dimension} breakdown for {target_col}")
    fig = px.bar(
        grouped.reset_index(),
        x=top_dimension,
        y=target_col,
        title=f"Top {top_dimension} contributions",
        template="plotly_dark",
    )
    fig.update_layout(plot_bgcolor="#081221", paper_bgcolor="#081221", font_color="#e2e8f0")
    st.plotly_chart(fig, use_container_width=True)


def render_natural_language_insights(df: pd.DataFrame, target_col: str, date_col: Optional[str]) -> None:
    st.markdown("### Executive Summary")
    total = df[target_col].sum()
    mean = df[target_col].mean()
    max_val = df[target_col].max()
    min_val = df[target_col].min()
    derived_text = (
        f"The dataset contains {len(df):,} records and {df.shape[1]} fields. "
        f"The primary metric {target_col} totals {total:,.2f} with an average of {mean:,.2f}. "
    )
    if date_col:
        derived_text += f"Trend analysis uses date field {date_col} and highlights recent seasonality. "
    st.write(derived_text)

    if df.isna().sum().sum() > 0:
        st.warning("There are missing values present; consider fixing them in Power Query for more accurate AI insights.")


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "AI Insights",
            "Automatically analyze business performance and generate executive-level intelligence.",
        )
        if state.transformed_data is None:
            st.warning("Load and transform data before generating AI insights.")
            return

        df = state.transformed_data
        numeric_cols = df.select_dtypes(include="number").columns.tolist()
        if not numeric_cols:
            st.warning("Need numeric columns for AI-powered insights.")
            return

        target_col = st.selectbox("Select primary metric", numeric_cols, index=0)
        date_col = detect_date_column(df)
        metrics = compute_ai_cards(df, target_col)
        render_ai_cards(metrics)
        st.markdown("---")
        render_trend_summary(df, date_col, target_col)
        st.markdown("---")
        render_anomaly_detection(df, target_col)
        st.markdown("---")
        render_category_breakdown(df, target_col)
        st.markdown("---")
        render_top_attributes(df, numeric_cols)
        st.markdown("---")
        render_natural_language_insights(df, target_col, date_col)

    def right_panel() -> None:
        render_panel_header("AI Chat", "Ask questions about the dataset and receive data-aware answers.")
        st.write(
            "- What is the highest value for the selected metric?\n"
            "- Which category is leading performance?\n"
            "- Show monthly performance trends.\n"
            "- Recommend the next focus area based on the data."
        )

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    state.transformed_data = pd.DataFrame(
        {
            "date": pd.date_range(start="2025-01-01", periods=12, freq="M"),
            "sales": [1200, 1500, 1600, 1400, 1700, 1800, 2100, 1900, 2200, 2400, 2300, 2500],
            "profit": [300, 360, 410, 380, 430, 470, 520, 490, 560, 610, 590, 640],
            "region": ["North", "South", "East", "West"] * 3,
        }
    )
    render_page(state)


if __name__ == "__main__":
    main()
