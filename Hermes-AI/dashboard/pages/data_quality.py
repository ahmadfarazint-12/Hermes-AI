import pandas as pd
import streamlit as st

from app.state import AppState
from data.processor import classify_columns, clean_dataset, detect_data_quality, summarize_dataset
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def render_quality_cards(quality: dict) -> None:
    metrics = {
        "Quality Score": f"{quality['quality_score']} / 100",
        "Missing values": str(quality["missing_values"]),
        "Duplicate rows": str(quality["duplicate_rows"]),
        "Empty columns": str(len(quality["empty_columns"])),
    }
    cols = st.columns(len(metrics))
    for index, (label, value) in enumerate(metrics.items()):
        with cols[index]:
            render_stat_card(label, value)


def render_column_health(df: pd.DataFrame, quality: dict) -> None:
    if not quality["missing_by_column"]:
        st.info("No missing values were detected in the current dataset.")
    else:
        missing_series = pd.Series(quality["missing_by_column"]).sort_values(ascending=False)
        st.markdown("### Missing values by column")
        st.bar_chart(missing_series)

    st.markdown("### Data health details")
    st.write(
        {
            "Duplicate columns": quality["duplicate_columns"],
            "Empty columns": quality["empty_columns"],
            "Invalid date entries": quality["invalid_dates"],
        }
    )


def render_classification_overview(df: pd.DataFrame) -> None:
    classification = classify_columns(df)
    st.markdown("### Column classification")
    st.dataframe(pd.DataFrame.from_dict(classification, orient="index", columns=["Type"]).reset_index().rename(columns={"index": "Column"}), height=240)


def render_duplicate_samples(df: pd.DataFrame) -> None:
    duplicated = df[df.duplicated(keep=False)]
    if duplicated.empty:
        st.info("No duplicate rows were detected in the current dataset.")
        return
    st.markdown("### Duplicate row examples")
    st.dataframe(duplicated.head(10), height=260)


def render_cleaning_toolkit(df: pd.DataFrame, state: AppState) -> None:
    st.markdown("### Data cleaning toolkit")
    remove_dups = st.checkbox("Remove duplicate rows", value=True)
    missing_strategy = st.selectbox(
        "Missing value strategy",
        ["Keep missing values", "Drop rows with missing values", "Fill mean", "Fill median", "Fill mode", "Fill constant"],
        index=0,
    )
    fill_value = None
    if missing_strategy == "Fill constant":
        fill_value = st.text_input("Replacement value for missing data", value="0")
    trim_strings = st.checkbox("Trim text whitespace", value=True)

    if st.button("Apply cleaning"):
        cleaned = clean_dataset(
            df,
            remove_duplicate_rows=remove_dups,
            drop_missing_rows=(missing_strategy == "Drop rows with missing values"),
            fill_missing_strategy={
                "Keep missing values": "none",
                "Drop rows with missing values": "none",
                "Fill mean": "mean",
                "Fill median": "median",
                "Fill mode": "mode",
                "Fill constant": "constant",
            }[missing_strategy],
            fill_value=fill_value,
            trim_strings=trim_strings,
        )
        state.transformed_data = cleaned
        st.success("Cleaning rules applied. The transformed dataset has been updated.")
        st.experimental_rerun()


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Data Quality",
            "Inspect completeness, duplicates, and validation issues across your dataset.",
        )
        if state.transformed_data is None:
            st.warning("Load data in Data Sources and apply Power Query transformations to evaluate quality.")
            return

        df = state.transformed_data
        summary = summarize_dataset(df)
        quality = detect_data_quality(df)

        st.markdown("### Dataset summary")
        st.write(
            {
                "Rows": summary["rows"],
                "Columns": summary["columns"],
                "Memory usage": summary["memory_usage"],
            }
        )

        st.markdown("---")
        render_quality_cards(quality)
        st.markdown("---")
        render_classification_overview(df)
        st.markdown("---")
        render_column_health(df, quality)
        st.markdown("---")
        render_duplicate_samples(df)
        st.markdown("---")
        render_cleaning_toolkit(df, state)

        if quality["missing_values"] > 0 or quality["duplicate_rows"] > 0 or quality["invalid_dates"] > 0:
            st.markdown("### Recommendations")
            if quality["missing_values"] > 0:
                st.write("- Use the cleaning toolkit to fill or drop missing values in key columns.")
            if quality["duplicate_rows"] > 0:
                st.write("- Remove duplicate rows to keep metrics accurate and avoid double-counting.")
            if quality["invalid_dates"] > 0:
                st.write("- Normalize date values in Power Query and revisit the dataset after cleaning.")
        else:
            st.success("The current dataset appears clean and ready for analysis.")

    def right_panel() -> None:
        render_panel_header("Quality tips", "Best practices for building reliable models and dashboards.")
        st.write(
            "- Validate data types before visualization.\n"
            "- Remove duplicates only after confirming record uniqueness.\n"
            "- Clean high-missing columns first, then re-check summary metrics.\n"
            "- Use Data Sources to import supplemental lookup tables for enrichment."
        )

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
