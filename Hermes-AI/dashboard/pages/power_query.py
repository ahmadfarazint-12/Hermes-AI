import streamlit as st
from typing import Any, Dict, List, Optional

from app.state import AppState
from data.transform import TransformationLog, apply_transformation
from dashboard.layout import render_panel_header, render_workspace_shell

AVAILABLE_OPERATIONS: List[Dict[str, Any]] = [
    {"label": "Rename Columns", "operation": "rename_columns"},
    {"label": "Remove Columns", "operation": "remove_columns"},
    {"label": "Remove Duplicates", "operation": "remove_duplicates"},
    {"label": "Remove Blank Rows", "operation": "remove_blank_rows"},
    {"label": "Replace Values", "operation": "replace_values"},
    {"label": "Fill Missing Values", "operation": "fill_missing_values"},
    {"label": "Change Data Type", "operation": "change_data_type"},
    {"label": "Split Column", "operation": "split_column"},
    {"label": "Merge Columns", "operation": "merge_columns"},
    {"label": "Trim Spaces", "operation": "trim_spaces"},
    {"label": "Uppercase Text", "operation": "uppercase"},
    {"label": "Lowercase Text", "operation": "lowercase"},
    {"label": "Capitalize Text", "operation": "capitalize"},
    {"label": "Sort Rows", "operation": "sort_rows"},
    {"label": "Filter Rows", "operation": "filter_rows"},
    {"label": "Group By", "operation": "group_by"},
    {"label": "Pivot Columns", "operation": "pivot_columns"},
    {"label": "Unpivot Columns", "operation": "unpivot_columns"},
]


def render_step_panel(log: TransformationLog) -> None:
    """Render the Power Query steps panel."""
    render_panel_header("Transformation Steps", "Track every change in your dataset pipeline.")
    if not log.steps:
        st.info("No transformation steps applied yet.")
        return

    for index, step in enumerate(log.steps, start=1):
        st.markdown(
            f"<div style='padding:0.85rem; margin-bottom:0.5rem; border-radius:0.85rem; background:rgba(255,255,255,0.04);'>"
            f"<strong>Step {index}:</strong> {step.name}<br>"
            f"<span style='color:#94a3b8;'>Operation: {step.operation}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )


def render_transformation_controls(state: AppState) -> None:
    """Render UI controls to apply Power Query transformations."""
    render_panel_header("Power Query", "Apply a transformation step to the current dataset.")
    if state.transformed_data is None:
        st.warning("Load a dataset first in the Data Sources page to use Power Query.")
        return

    operation = st.selectbox("Transformation operation", [item["label"] for item in AVAILABLE_OPERATIONS])
    operation_key = next(item["operation"] for item in AVAILABLE_OPERATIONS if item["label"] == operation)
    columns = state.transformed_data.columns.tolist()

    st.markdown("### Parameters")
    params: Dict[str, Any] = {}
    if operation_key == "rename_columns":
        rename_map = st.text_area(
            "Rename map (column:new_name, one per line)", ""
        )
        if st.button("Apply Rename"):
            mapping = {}
            for line in rename_map.splitlines():
                if ":" in line:
                    src, dest = line.split(":", 1)
                    mapping[src.strip()] = dest.strip()
            if mapping:
                state.apply_step("rename_columns", rename_map=mapping)
                st.success("Rename columns applied.")
    elif operation_key == "remove_columns":
        selected = st.multiselect("Columns to remove", columns)
        if st.button("Remove Columns") and selected:
            state.apply_step("remove_columns", columns=selected)
            st.success("Columns removed.")
    elif operation_key == "remove_duplicates":
        subset = st.multiselect("Deduplicate based on columns (optional)", columns)
        if st.button("Remove Duplicates"):
            state.apply_step("remove_duplicates", subset=subset or None)
            st.success("Duplicate removal applied.")
    elif operation_key == "remove_blank_rows":
        subset = st.multiselect("Check blank rows in columns (optional)", columns)
        if st.button("Remove Blank Rows"):
            state.apply_step("remove_blank_rows", subset=subset or None)
            st.success("Blank rows removed.")
    elif operation_key == "replace_values":
        column = st.selectbox("Column", columns)
        to_replace = st.text_input("Value to replace")
        value = st.text_input("Replacement value")
        regex = st.checkbox("Use regex", value=False)
        if st.button("Replace Values"):
            state.apply_step("replace_values", column=column, to_replace=to_replace, value=value, regex=regex)
            st.success("Replace values applied.")
    elif operation_key == "fill_missing_values":
        column = st.selectbox("Column (optional)", [""] + columns)
        method = st.selectbox("Method", ["constant", "mean", "median", "mode"])
        value = st.text_input("Constant value (when applicable)")
        if st.button("Fill Missing Values"):
            state.apply_step("fill_missing_values", column=column if column else None, method=method, value=value or None)
            st.success("Missing values filled.")
    elif operation_key == "change_data_type":
        column = st.selectbox("Column", columns)
        dtype = st.selectbox("Data type", ["int", "float", "str", "datetime"])
        if st.button("Change Data Type"):
            state.apply_step("change_data_type", column=column, dtype=dtype)
            st.success("Data type updated.")
    elif operation_key == "split_column":
        column = st.selectbox("Column", columns)
        separator = st.text_input("Separator", ",")
        new_columns = st.text_input("New column names (comma separated)")
        if st.button("Split Column"):
            state.apply_step(
                "split_column",
                column=column,
                separator=separator,
                new_columns=[name.strip() for name in new_columns.split(",") if name.strip()],
            )
            st.success("Column split applied.")
    elif operation_key == "merge_columns":
        selected = st.multiselect("Columns to merge", columns)
        new_column = st.text_input("New column name")
        separator = st.text_input("Separator", " ")
        if st.button("Merge Columns") and selected and new_column:
            state.apply_step("merge_columns", columns=selected, new_column=new_column, separator=separator)
            st.success("Columns merged.")
    elif operation_key == "trim_spaces":
        selected = st.multiselect("Columns to trim", columns)
        if st.button("Trim Spaces"):
            state.apply_step("trim_spaces", columns=selected or None)
            st.success("Trim spaces applied.")
    elif operation_key == "uppercase":
        selected = st.multiselect("Columns to uppercase", columns)
        if st.button("Uppercase Text"):
            state.apply_step("uppercase", columns=selected or None)
            st.success("Uppercase transformation applied.")
    elif operation_key == "lowercase":
        selected = st.multiselect("Columns to lowercase", columns)
        if st.button("Lowercase Text"):
            state.apply_step("lowercase", columns=selected or None)
            st.success("Lowercase transformation applied.")
    elif operation_key == "capitalize":
        selected = st.multiselect("Columns to capitalize", columns)
        if st.button("Capitalize Text"):
            state.apply_step("capitalize", columns=selected or None)
            st.success("Capitalize transformation applied.")
    elif operation_key == "sort_rows":
        selected = st.multiselect("Sort by columns", columns)
        ascending = st.checkbox("Ascending", value=True)
        if st.button("Sort Rows") and selected:
            state.apply_step("sort_rows", by=selected, ascending=ascending)
            st.success("Rows sorted.")
    elif operation_key == "filter_rows":
        query = st.text_area("Query expression", "")
        if st.button("Filter Rows") and query:
            state.apply_step("filter_rows", query=query)
            st.success("Filter applied.")
    elif operation_key == "group_by":
        by = st.multiselect("Group by columns", columns)
        aggregation_name = st.selectbox("Aggregation function", ["sum", "mean", "count", "max", "min"])
        metric_column = st.selectbox("Metric column", columns)
        if st.button("Group By") and by and metric_column:
            state.apply_step("group_by", by=by, aggregations={metric_column: aggregation_name})
            st.success("Group by applied.")
    elif operation_key == "pivot_columns":
        index = st.multiselect("Index columns", columns)
        columns_param = st.selectbox("Columns field", columns)
        values = st.selectbox("Values field", columns)
        aggfunc = st.selectbox("Aggregation", ["sum", "mean", "max", "min"])
        if st.button("Pivot Columns") and index and columns_param and values:
            state.apply_step("pivot_columns", index=index, columns=columns_param, values=values, aggfunc=aggfunc)
            st.success("Pivot applied.")
    elif operation_key == "unpivot_columns":
        id_vars = st.multiselect("ID columns", columns)
        value_vars = st.multiselect("Value columns", columns)
        var_name = st.text_input("Variable name", "attribute")
        value_name = st.text_input("Value name", "value")
        if st.button("Unpivot Columns") and id_vars and value_vars:
            state.apply_step("unpivot_columns", id_vars=id_vars, value_vars=value_vars, var_name=var_name, value_name=value_name)
            st.success("Unpivot applied.")

    if st.button("Undo Last Step"):
        state.undo_step()
        st.success("Last step undone.")


def render_preview_panel(state: AppState) -> None:
    """Render a preview of the transformed dataset for Power Query."""
    render_panel_header("Query Preview", "Inspect current data after each transformation step.")
    preview = state.get_active_preview(max_rows=300)
    if preview is None:
        st.warning("No transformed dataset is available yet.")
        return
    st.dataframe(preview, height=500)


def render_page(state: AppState) -> None:
    """Render the Power Query page inside the Hermes-AI workspace."""
    def main_content() -> None:
        render_transformation_controls(state)

    def right_panel() -> None:
        render_preview_panel(state)

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
