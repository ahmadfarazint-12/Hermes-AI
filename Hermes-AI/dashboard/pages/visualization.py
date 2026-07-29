import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from typing import Dict, List, Optional

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell

CHART_TYPES: List[str] = [
    "Bar",
    "Column",
    "Line",
    "Area",
    "Pie",
    "Donut",
    "Scatter",
    "Bubble",
    "Histogram",
    "Box",
    "Treemap",
    "Heatmap",
]


def _build_cards(df: pd.DataFrame, y_axis: str) -> Dict[str, str]:
    numeric = df[y_axis].dropna()
    return {
        "Total": f"{numeric.sum():,.2f}",
        "Average": f"{numeric.mean():,.2f}",
        "Maximum": f"{numeric.max():,.2f}",
        "Minimum": f"{numeric.min():,.2f}",
        "Median": f"{numeric.median():,.2f}",
        "Std Dev": f"{numeric.std():,.2f}",
    }


def render_visual_cards(metrics: Dict[str, str]) -> None:
    st.markdown("### Metric Cards")
    cols = st.columns(3)
    keys = list(metrics.keys())
    for idx, key in enumerate(keys):
        render_stat_card(key, metrics[key], delta="")
        if (idx + 1) % 3 == 0 and idx < len(keys) - 1:
            st.markdown("---")


def render_chart(df: pd.DataFrame, chart_type: str, x_axis: str, y_axis: Optional[str], category: Optional[str]) -> None:
    st.markdown(f"### {chart_type} Visualization")
    if chart_type in ["Pie", "Donut"] and category is None:
        st.warning("Please select a category column for this chart type.")
        return

    if chart_type in ["Bar", "Column", "Line", "Area", "Scatter", "Bubble"] and y_axis is None:
        st.warning("Please select a numeric axis for this visualization.")
        return

    fig = None
    if chart_type == "Bar":
        fig = px.bar(df, x=x_axis, y=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Column":
        fig = px.bar(df, x=x_axis, y=y_axis, color=category, template="plotly_dark", orientation="v")
    elif chart_type == "Line":
        fig = px.line(df, x=x_axis, y=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Area":
        fig = px.area(df, x=x_axis, y=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Pie":
        fig = px.pie(df, names=category, values=y_axis or df.index, title="Pie chart", template="plotly_dark")
    elif chart_type == "Donut":
        fig = px.pie(df, names=category, values=y_axis or df.index, hole=0.45, title="Donut chart", template="plotly_dark")
    elif chart_type == "Scatter":
        fig = px.scatter(df, x=x_axis, y=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Bubble":
        fig = px.scatter(df, x=x_axis, y=y_axis, size=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Histogram":
        fig = px.histogram(df, x=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Box":
        fig = px.box(df, x=x_axis, y=y_axis, color=category, template="plotly_dark")
    elif chart_type == "Treemap":
        fig = px.treemap(df, path=[category or x_axis], values=y_axis, template="plotly_dark")
    elif chart_type == "Heatmap":
        numeric_columns = df.select_dtypes(include="number").columns.tolist()
        if len(numeric_columns) < 2:
            st.warning("At least two numeric columns are required for heatmap.")
            return
        corr = df[numeric_columns].corr()
        fig = go.Figure(data=go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, colorscale="Blues"))
        fig.update_layout(title="Correlation Heatmap", template="plotly_dark")

    if fig is not None:
        fig.update_layout(plot_bgcolor="#081221", paper_bgcolor="#081221", font_color="#e2e8f0")
        st.plotly_chart(fig, use_container_width=True)


def apply_filters(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    working = df.copy()
    if not filters:
        return working

    for col, date_range in filters.get("date", {}).items():
        if date_range and len(date_range) == 2:
            working = working[working[col].between(pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1]))]

    for col, selected_values in filters.get("category", {}).items():
        if selected_values:
            working = working[working[col].isin(selected_values)]

    for col, value_range in filters.get("numeric", {}).items():
        if value_range and len(value_range) == 2:
            working = working[working[col].between(value_range[0], value_range[1])]

    return working


def render_filter_panel(df: pd.DataFrame, state: Optional[AppState] = None, *args) -> None:
    st.markdown("### Filters")
    if state is None:
        state = st.session_state.app_state if hasattr(st, 'session_state') and 'app_state' in st.session_state else AppState()
    date_columns = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]
    current_filters = state.filters or {}
    date_filters = current_filters.get("date", {})
    category_filters = current_filters.get("category", {})
    numeric_filters = current_filters.get("numeric", {})

    selected_date_col = st.selectbox("Date filter column", ["None"] + date_columns, index=0)
    if selected_date_col and selected_date_col != "None":
        parsed = pd.to_datetime(df[selected_date_col], errors="coerce")
        min_date = parsed.min().date()
        max_date = parsed.max().date()
        default_range = date_filters.get(selected_date_col, (min_date, max_date))
        date_range = st.date_input("Date range", value=list(default_range), min_value=min_date, max_value=max_date)
        if len(date_range) == 2:
            date_filters[selected_date_col] = tuple(date_range)

    category_columns = df.select_dtypes(include="object").columns.tolist()
    for category_col in category_columns[:2]:
        default_values = category_filters.get(category_col, [])
        values = st.multiselect(
            f"Choose values for {category_col}",
            df[category_col].dropna().unique().tolist(),
            default=default_values,
        )
        category_filters[category_col] = values

    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    for numeric_col in numeric_columns[:2]:
        min_value = float(df[numeric_col].min())
        max_value = float(df[numeric_col].max())
        default_range = numeric_filters.get(numeric_col, (min_value, max_value))
        selected_range = st.slider(
            f"Range for {numeric_col}",
            min_value=min_value,
            max_value=max_value,
            value=(default_range[0], default_range[1]),
        )
        numeric_filters[numeric_col] = selected_range

    if st.button("Apply filters"):
        state.filters = {"date": date_filters, "category": category_filters, "numeric": numeric_filters}
        st.experimental_rerun()
    if st.button("Clear filters"):
        state.filters = {}
        st.experimental_rerun()

    filtered = apply_filters(df, state.filters or {})
    st.markdown("### Preview Filtered Data")
    st.dataframe(filtered.head(50), height=260)


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Visualization",
            "Create rich visual experiences with interactive charts and drill-down cards.",
        )
        if state.transformed_data is None:
            st.warning("Import and transform data first in Data Sources or Power Query.")
            return

        df = state.transformed_data
        filtered_df = apply_filters(df, state.filters or {})
        numeric_cols = filtered_df.select_dtypes(include="number").columns.tolist()
        all_columns = filtered_df.columns.tolist()
        chart_type = st.selectbox("Select chart type", CHART_TYPES)
        x_axis = st.selectbox("X axis", all_columns, index=0)
        y_axis = st.selectbox("Y axis", ["None"] + numeric_cols, index=1 if len(numeric_cols) > 0 else 0)
        category = st.selectbox("Category / Group by", ["None"] + [col for col in all_columns if col != x_axis], index=0)
        selected_y = None if y_axis == "None" else y_axis
        selected_category = None if category == "None" else category

        if selected_y:
            metrics = _build_cards(filtered_df, selected_y)
            render_visual_cards(metrics)
        else:
            st.info("Select a numeric Y axis to populate chart cards.")

        st.markdown("---")
        render_chart(filtered_df, chart_type, x_axis, selected_y, selected_category)

    def right_panel() -> None:
        render_panel_header("Viz Filters", "Slice the dataset and preview filtered results.")
        if state.transformed_data is None:
            st.warning("Load a dataset first to enable filters.")
            return
        render_filter_panel(state.transformed_data, state)

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    sample = pd.DataFrame(
        {
            "date": pd.date_range(start="2025-01-01", periods=20),
            "sales": [100 + i * 15 for i in range(20)],
            "profit": [30 + i * 5 for i in range(20)],
            "category": ["A", "B", "C", "A", "B"] * 4,
        }
    )
    state.transformed_data = sample
    render_page(state)


if __name__ == "__main__":
    main()
