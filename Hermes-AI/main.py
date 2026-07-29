import streamlit as st

from app.state import AppState
from dashboard.layout import apply_base_theme, render_left_navigation, render_top_ribbon
from dashboard.pages import (
    render_ai_chat_page,
    render_ai_insights_page,
    render_dashboard_page,
    render_data_quality_page,
    render_data_sources_page,
    render_forecasting_page,
    render_home_page,
    render_model_view_page,
    render_power_query_page,
    render_reports_page,
    render_settings_page,
    render_visualization_page,
)

RIBBON_TO_PAGE_MAP = {
    "Home": "Home",
    "Insert": "Data Sources",
    "Model": "Model View",
    "Transform": "Power Query",
    "Visualization": "Visualization",
    "Forecasting": "Forecasting",
    "AI": "AI Insights",
    "Reports": "Reports",
    "Settings": "Settings",
}

PAGE_RENDERERS = {
    "Home": render_home_page,
    "Data Sources": render_data_sources_page,
    "Power Query": render_power_query_page,
    "Dashboard": render_dashboard_page,
    "Visualization": render_visualization_page,
    "Data Quality": render_data_quality_page,
    "AI Insights": render_ai_insights_page,
    "AI Chat": render_ai_chat_page,
    "Forecasting": render_forecasting_page,
    "Model View": render_model_view_page,
    "Reports": render_reports_page,
    "Settings": render_settings_page,
}


def initialize_session() -> None:
    if "app_state" not in st.session_state:
        st.session_state.app_state = AppState()
    if "selected_page" not in st.session_state:
        st.session_state.selected_page = "Home"


def main() -> None:
    st.set_page_config(
        page_title="Hermes AI",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session()
    theme = st.session_state.app_state.settings.get("theme", "Dark")
    apply_base_theme(theme)

    selected_page = render_left_navigation(st.session_state.selected_page)
    st.session_state.selected_page = selected_page

    selected_tab = render_top_ribbon(st.session_state.selected_page)
    if selected_tab in RIBBON_TO_PAGE_MAP:
        selected_page = RIBBON_TO_PAGE_MAP[selected_tab]
        st.session_state.selected_page = selected_page

    st.title("Hermes AI")
    st.markdown("A modern AI business intelligence workspace for data ingestion, transformation, visualization, and reporting.")

    renderer = PAGE_RENDERERS.get(selected_page)
    if renderer:
        renderer(st.session_state.app_state)
    else:
        st.warning("Select a page from the Hermes-AI navigation panel to begin.")


if __name__ == "__main__":
    main()
