import streamlit as st
from typing import Dict, List

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def render_feature_grid(features: List[Dict[str, str]]) -> None:
    cols = st.columns(4)
    for index, feature in enumerate(features):
        with cols[index % len(cols)]:
            st.markdown(
                f"<div style='padding:1rem; border-radius:1rem; background:rgba(255,255,255,0.04);'>"
                f"<div style='font-size:1.05rem; font-weight:700; margin-bottom:0.75rem;'>{feature['title']}</div>"
                f"<div style='color:#cbd5e1; line-height:1.6;'>{feature['description']}</div>"
                f"</div>",
                unsafe_allow_html=True,
            )


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Welcome to Hermes-AI",
            "A modern AI business intelligence platform for data ingestion, transformation, visualization, and reporting.",
        )

        metrics = [
            {"label": "Active Datasets", "value": str(max(1, len(state.raw_datasets)))},
            {"label": "Insight Cards", "value": "8"},
            {"label": "Forecast Models", "value": "3"},
            {"label": "AI Assistants", "value": "2"},
        ]

        cols = st.columns(4)
        for index, metric in enumerate(metrics):
            with cols[index]:
                render_stat_card(metric["label"], metric["value"], delta=metric.get("delta", ""))

        st.markdown("---")
        feature_cards = [
            {
                "title": "Automatic Data Profiling",
                "description": "Upload and inspect your business data with quality scoring and typing.",
            },
            {
                "title": "Power Query Workflow",
                "description": "Shape, clean, and transform your dataset with reusable steps.",
            },
            {
                "title": "Interactive Visualizations",
                "description": "Build charts and dashboards with just a few clicks.",
            },
            {
                "title": "AI-driven Insights",
                "description": "Get executive summaries, trend analysis, and anomaly detection instantly.",
            },
        ]
        render_feature_grid(feature_cards)

        st.markdown("---")
        if state.transformed_data is not None:
            st.markdown("### Current dataset preview")
            st.dataframe(state.get_active_preview(max_rows=10), height=250)
        else:
            st.info("Upload data in Data Sources to begin exploring analytics and AI insights.")

    render_workspace_shell(main_content=main_content)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
