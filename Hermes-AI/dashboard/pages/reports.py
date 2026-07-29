import io
from typing import Dict, List, Optional

import pandas as pd
import plotly.express as px
import streamlit as st

from app.state import AppState
from config.app_config import EXPORT_FORMATS
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def build_report_summary(df: pd.DataFrame) -> Dict[str, str]:
    numeric_count = len(df.select_dtypes(include="number").columns)
    categorical_count = len(df.select_dtypes(exclude="number").columns)
    return {
        "Rows": f"{df.shape[0]:,}",
        "Columns": f"{df.shape[1]:,}",
        "Numeric fields": str(numeric_count),
        "Categorical fields": str(categorical_count),
        "Missing values": f"{int(df.isna().sum().sum()):,}",
        "Duplicate rows": f"{int(df.duplicated().sum()):,}",
    }


def build_value_count_insights(df: pd.DataFrame, max_columns: int = 2) -> List[pd.DataFrame]:
    categorical = df.select_dtypes(include="object").columns.tolist()
    insights = []
    for col in categorical[:max_columns]:
        counts = df[col].fillna("<Missing>").value_counts().head(5).reset_index()
        counts.columns = [col, "count"]
        insights.append(counts)
    return insights


def build_missing_value_chart(df: pd.DataFrame) -> Optional[px.bar]:
    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values(ascending=False)
    if missing.empty:
        return None

    fig = px.bar(
        x=missing.index,
        y=missing.values,
        labels={"x": "Column", "y": "Missing values"},
        title="Missing values by column",
        template="plotly_dark",
    )
    fig.update_layout(plot_bgcolor="#081221", paper_bgcolor="#081221", font_color="#e2e8f0")
    return fig


def export_excel(df: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Data")
        summary = pd.DataFrame(
            {
                "Metric": ["Rows", "Columns", "Numeric fields", "Categorical fields", "Missing values", "Duplicate rows"],
                "Value": [
                    df.shape[0],
                    df.shape[1],
                    len(df.select_dtypes(include="number").columns),
                    len(df.select_dtypes(exclude="number").columns),
                    int(df.isna().sum().sum()),
                    int(df.duplicated().sum()),
                ],
            }
        )
        summary.to_excel(writer, index=False, sheet_name="Summary")
    return buffer.getvalue()


def export_csv(df: pd.DataFrame) -> str:
    return df.to_csv(index=False)


def render_export_controls(df: pd.DataFrame, default_format: str) -> None:
    st.markdown("### Export report")
    export_format = st.selectbox("Choose export format", EXPORT_FORMATS, index=EXPORT_FORMATS.index(default_format))
    if export_format == "Excel":
        excel_bytes = export_excel(df)
        st.download_button(
            label="Download Excel report",
            data=excel_bytes,
            file_name="hermes_ai_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    elif export_format == "CSV":
        csv_text = export_csv(df)
        st.download_button(
            label="Download CSV report",
            data=csv_text,
            file_name="hermes_ai_report.csv",
            mime="text/csv",
        )
    else:
        st.button(f"Generate {export_format} report")
        if export_format == "PowerPoint":
            st.info("PowerPoint export will be available in the next release with visual slide templates.")
        else:
            st.info("PDF export will be available in the next release with formatted report styling.")


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Reports",
            "Create executive reports and export data summaries for stakeholders.",
        )
        if state.transformed_data is None:
            st.warning("Load data first in Data Sources before generating reports.")
            return

        df = state.transformed_data
        metrics = build_report_summary(df)
        cols = st.columns(4)
        for index, (label, value) in enumerate(metrics.items()):
            with cols[index % 4]:
                render_stat_card(label, value)

        missing_chart = build_missing_value_chart(df)
        if missing_chart is not None:
            st.markdown("---")
            st.plotly_chart(missing_chart, use_container_width=True)

        value_insights = build_value_count_insights(df)
        if value_insights:
            st.markdown("---")
            st.markdown("### Top categorical values")
            for insight in value_insights:
                st.dataframe(insight, height=180)

        st.markdown("---")
        st.markdown("### Current dataset sample")
        st.dataframe(state.get_active_preview(max_rows=10), height=260)
        st.markdown("---")

        default_export = state.settings.get("default_export", "Excel") if hasattr(state, "settings") else "Excel"
        render_export_controls(df, default_export)

    render_workspace_shell(main_content=main_content)


def main() -> None:
    state = AppState()
    sample = pd.DataFrame(
        {
            "date": pd.date_range(start="2025-01-01", periods=6, freq="M"),
            "revenue": [1000, 1200, 1100, 1300, 1400, 1500],
            "profit": [220, 260, 240, 270, 300, 320],
            "region": ["North", "South", "East", "West", "North", "South"],
        }
    )
    state.transformed_data = sample
    render_page(state)


if __name__ == "__main__":
    main()
