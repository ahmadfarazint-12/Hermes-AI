import streamlit as st
from typing import List

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def render_source_summary(state: AppState) -> None:
    """Render a summary of the currently loaded data sources."""
    source_summary = state.get_data_source_summary()
    if not source_summary:
        st.info("No data sources loaded yet. Use the import panel to upload Excel or CSV files.")
        return

    st.markdown("### Loaded Data Sources")
    for source in source_summary:
        st.markdown(
            f"<div style='padding:1rem; border-radius:1rem; background:rgba(255,255,255,0.04); margin-bottom:0.75rem;'>"
            f"<div style='font-weight:700; color:#ffffff;'>{source['name']}</div>"
            f"<div style='color:#94a3b8; margin-top:0.4rem;'>Type: {source['type']} | Rows: {source['rows']} | Columns: {source['columns']}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


def render_import_panel(state: AppState) -> None:
    """Render the import panel for uploading files and managing sources."""
    render_panel_header("Data Sources", "Import Excel/CSV files and manage raw sources for your analytics workflow.")
    uploaded_files = st.file_uploader(
        "Drag and drop or click to upload files",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        for file in uploaded_files:
            try:
                state.add_source(file)
                st.success(f"Imported {file.name} successfully.")
            except Exception as exc:
                st.error(f"Failed to import {file.name}: {exc}")

    if state.transformed_data is not None:
        combined_rows = state.transformed_data.shape[0]
        combined_columns = state.transformed_data.shape[1]
        render_stat_card("Combined Rows", f"{combined_rows:,}")
        render_stat_card("Combined Columns", f"{combined_columns:,}")
        if state.metadata.get("date_columns"):
            render_stat_card("Date Columns", ", ".join(state.metadata["date_columns"]))

    render_source_summary(state)


def render_preview_panel(state: AppState) -> None:
    """Render a preview of the combined transformed dataset."""
    if state.transformed_data is None:
        st.warning("Upload at least one file to preview the combined dataset.")
        return

    st.markdown("### Dataset Preview")
    st.dataframe(state.get_active_preview(max_rows=500), height=550)


def render_page(state: AppState) -> None:
    """Render the Data Sources page as a part of the Hermes-AI workspace."""
    def main_content() -> None:
        render_import_panel(state)

    def right_panel() -> None:
        render_preview_panel(state)

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
