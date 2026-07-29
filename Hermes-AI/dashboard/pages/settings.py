import streamlit as st

from app.state import AppState
from config.app_config import THEMES
from dashboard.layout import render_panel_header, render_workspace_shell


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Settings",
            "Configure Hermes-AI workspace preferences and integration options.",
        )
        st.markdown(
            "Customize platform preferences for visuals, exports, AI assistant defaults, and data handling."
        )

        state.settings.setdefault("theme", "Dark")
        state.settings.setdefault("language", "English")
        state.settings.setdefault("default_export", "Excel")
        state.settings.setdefault("ai_prompt_template", "Summarize the most important trends from the dataset.")
        state.settings.setdefault("advanced_analytics", True)

        advanced = st.checkbox(
            "Enable advanced analytics mode",
            value=state.settings["advanced_analytics"],
        )
        theme = st.selectbox(
            "App theme",
            THEMES,
            index=THEMES.index(state.settings["theme"]),
        )
        language = st.selectbox(
            "Default language",
            ["English", "Spanish", "French", "German"],
            index=["English", "Spanish", "French", "German"].index(state.settings["language"]),
        )
        export_format = st.selectbox(
            "Default export format",
            ["PDF", "Excel", "PowerPoint", "CSV"],
            index=["PDF", "Excel", "PowerPoint", "CSV"].index(state.settings["default_export"]),
        )
        prompt_template = st.text_area(
            "AI assistant prompt template",
            value=state.settings["ai_prompt_template"],
            height=120,
        )

        if st.button("Save settings"):
            state.settings["advanced_analytics"] = advanced
            state.settings["theme"] = theme
            state.settings["language"] = language
            state.settings["default_export"] = export_format
            state.settings["ai_prompt_template"] = prompt_template
            st.success("Settings saved for this session.")

        st.markdown("---")
        st.markdown("### Current session settings")
        st.write(state.settings)

        if state.transformed_data is not None:
            st.markdown("### Session status")
            st.write(
                f"Loaded datasets: {len(state.raw_datasets)}\n\n"
                f"Current rows: {state.transformed_data.shape[0]:,} | current columns: {state.transformed_data.shape[1]:,}"
            )
        else:
            st.info("No active data session. Upload a dataset to enable advanced settings.")

    render_workspace_shell(main_content=main_content)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
