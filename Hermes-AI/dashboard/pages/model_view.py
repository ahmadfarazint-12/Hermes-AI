import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def summarize_table(df: pd.DataFrame) -> dict:
    return {
        "Rows": f"{df.shape[0]:,}",
        "Columns": f"{df.shape[1]:,}",
        "Unique fields": str(df.nunique(dropna=True).sum()),
        "Missing cells": f"{int(df.isna().sum().sum()):,}",
        "Numeric features": str(len(df.select_dtypes(include="number").columns)),
    }


def detect_relationships(tables: list[pd.DataFrame], names: list[str]) -> list[dict]:
    relationships = []
    for left_index, left_df in enumerate(tables[:-1]):
        for right_index, right_df in enumerate(tables[left_index + 1 :], start=left_index + 1):
            common = set(left_df.columns) & set(right_df.columns)
            if not common:
                continue

            join_candidates = []
            for col in sorted(common):
                if left_df[col].notna().all() and right_df[col].notna().all():
                    left_unique = left_df[col].nunique(dropna=True)
                    right_unique = right_df[col].nunique(dropna=True)
                    if left_unique / max(1, len(left_df)) > 0.7 and right_unique / max(1, len(right_df)) > 0.7:
                        join_candidates.append(col)

            relationships.append({
                "left": names[left_index],
                "right": names[right_index],
                "common_columns": sorted(common),
                "keys": join_candidates,
            })
    return relationships


def build_relationship_graph(relationships: list[dict]) -> go.Figure:
    nodes = []
    edges = []
    node_index = {}

    for relation in relationships:
        for endpoint in (relation["left"], relation["right"]):
            if endpoint not in node_index:
                node_index[endpoint] = len(nodes)
                nodes.append(endpoint)

        left_idx = node_index[relation["left"]]
        right_idx = node_index[relation["right"]]
        edges.append((left_idx, right_idx, relation))

    x = [i * 2 for i in range(len(nodes))]
    y = [0 for _ in nodes]

    fig = go.Figure()
    for source, target, relation in edges:
        fig.add_trace(
            go.Scatter(
                x=[x[source], x[target]],
                y=[y[source], y[target]],
                mode="lines+markers",
                marker=dict(size=14, color="#38bdf8"),
                line=dict(width=2, color="#60a5fa"),
                hoverinfo="text",
                text=[
                    f"{relation['left']} ⇄ {relation['right']}<br>Common: {', '.join(relation['common_columns'])}",
                    f"{relation['left']} ⇄ {relation['right']}<br>Keys: {', '.join(relation['keys']) or 'None'}",
                ],
            )
        )

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="markers+text",
            marker=dict(size=30, color="#2563eb"),
            text=nodes,
            textposition="top center",
            hoverinfo="text",
            textfont=dict(color="#e2e8f0"),
        )
    )

    fig.update_layout(
        margin=dict(l=20, r=20, t=20, b=20),
        paper_bgcolor="#081221",
        plot_bgcolor="#081221",
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        showlegend=False,
    )
    return fig


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "Model View",
            "Visualize table relationships, schema, and inferred key candidates across your datasets.",
        )

        if state.transformed_data is None and not state.raw_datasets:
            st.warning("Import and transform data first to build a model view.")
            return

        if state.raw_datasets:
            source_names = [f"Source {index + 1}" for index in range(len(state.raw_datasets))]
            summaries = [summarize_table(df) for df in state.raw_datasets]

            st.markdown("### Source table summaries")
            for name, summary in zip(source_names, summaries):
                st.markdown(f"**{name}**")
                st.write(summary)

            relationships = detect_relationships(state.raw_datasets, source_names)
            if relationships:
                st.markdown("### Detected relationships")
                for relation in relationships:
                    join_text = ", ".join(relation["keys"]) if relation["keys"] else "None"
                    st.markdown(
                        f"- **{relation['left']} ⇄ {relation['right']}**: common columns = {', '.join(relation['common_columns'])}. Likely join keys: {join_text}."
                    )

                st.markdown("### Relationship graph")
                graph = build_relationship_graph(relationships)
                st.plotly_chart(graph, use_container_width=True)
            else:
                st.info("No direct table relationships were detected between loaded sources.")

        if state.transformed_data is not None:
            st.markdown("---")
            st.markdown("### Transformed model schema")
            schema = {
                col: str(dtype)
                for col, dtype in state.transformed_data.dtypes.astype(str).items()
            }
            st.write(schema)

            columns = state.transformed_data.columns.tolist()
            if columns:
                st.markdown("### Sample rows from the transformed model")
                st.dataframe(state.get_active_preview(max_rows=10), height=260)

            st.markdown("---")
            st.markdown("### Key candidate suggestions")
            if state.raw_datasets:
                if relationships:
                    st.write(
                        "Hermes-AI suggests linking tables on the shared columns above. "
                        "Use these fields as natural keys in your model relationships."
                    )
                else:
                    st.write(
                        "No strong join candidates were found across sources. "
                        "Consider adding explicit keys or cleaning shared lookup fields."
                    )
            else:
                st.write(
                    "Model view is based on a single transformed dataset. "
                    "Use Data Sources to add more tables and infer relationships."
                )

    def right_panel() -> None:
        render_panel_header("Model Tips", "Best practices for shaping your data model.")
        st.write(
            "- Keep primary keys unique and consistent across source tables.\n"
            "- Use common columns like customer_id, order_id, or date for joins.\n"
            "- Transform data before modeling to avoid mismatched types.\n"
            "- Review the inferred schema and reconcile any unexpected text/date types."
        )

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    render_page(state)


if __name__ == "__main__":
    main()
