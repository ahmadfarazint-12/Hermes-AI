import pandas as pd
import streamlit as st
from typing import Dict, List, Optional

from app.state import AppState
from dashboard.layout import render_panel_header, render_stat_card, render_workspace_shell


def compute_chat_metrics(df: pd.DataFrame) -> Dict[str, str]:
    date_fields = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]
    numeric_fields = df.select_dtypes(include="number").columns.tolist()
    category_fields = df.select_dtypes(include=["object", "category"]).columns.tolist()
    return {
        "Rows": f"{df.shape[0]:,}",
        "Columns": f"{df.shape[1]:,}",
        "Numeric fields": str(len(numeric_fields)),
        "Category fields": str(len(category_fields)),
        "Missing values": f"{int(df.isna().sum().sum()):,}",
        "Date fields": str(len(date_fields)),
    }


def _find_column_by_name(df: pd.DataFrame, text: str, candidates: List[str]) -> Optional[str]:
    text_lower = text.lower()
    for col in candidates:
        if col.lower() in text_lower:
            return col
    return None


def _format_top_values(series: pd.Series, count: int = 3) -> str:
    top = series.value_counts().head(count)
    return ", ".join([f"{idx} ({val})" for idx, val in top.items()])


def generate_ai_response(df: pd.DataFrame, question: str, prompt_template: str = "", language: str = "English") -> str:
    if not question.strip():
        if prompt_template:
            return f"Try asking a question such as: '{prompt_template}'"
        return "Please ask a question about your data, such as a trend, top category, or missing values."

    text = question.lower()
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    date_cols = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col])]
    category_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()
    target_col = _find_column_by_name(df, text, numeric_cols) or (numeric_cols[0] if numeric_cols else None)
    category_col = _find_column_by_name(df, text, category_cols) or (category_cols[0] if category_cols else None)
    date_col = _find_column_by_name(df, text, date_cols) or (date_cols[0] if date_cols else None)

    if "missing" in text or "null" in text:
        missing_by_col = df.isna().sum()
        top_missing = missing_by_col.sort_values(ascending=False).head(3)
        result = "Missing value overview:\n"
        result += "\n".join([
            f"- {col}: {count} missing" for col, count in top_missing.items() if count > 0
        ])
        return result or "No missing values were detected in the dataset."

    if any(word in text for word in ["rows", "records", "entries"]):
        return f"The dataset contains {df.shape[0]:,} rows and {df.shape[1]:,} columns."

    if any(word in text for word in ["columns", "fields", "features"]):
        return f"The dataset contains the following columns: {', '.join(df.columns.tolist()[:10])}{'...' if len(df.columns) > 10 else ''}."

    if any(word in text for word in ["top", "highest", "max", "best"]):
        if target_col:
            maximum = df[target_col].max()
            row = df.loc[df[target_col].idxmax()].to_dict()
            return (
                f"The highest value for {target_col} is {maximum:,.2f}. "
                f"The row with this value includes {row}."
            )

    if any(word in text for word in ["low", "lowest", "min", "worst"]):
        if target_col:
            minimum = df[target_col].min()
            row = df.loc[df[target_col].idxmin()].to_dict()
            return (
                f"The lowest value for {target_col} is {minimum:,.2f}. "
                f"The row with this value includes {row}."
            )

    if any(word in text for word in ["trend", "growth", "increase", "decrease"]):
        if date_col and target_col:
            ordered = df.dropna(subset=[date_col, target_col]).copy()
            ordered[date_col] = pd.to_datetime(ordered[date_col], errors="coerce")
            ordered = ordered.sort_values(date_col)
            if len(ordered) >= 2:
                start = ordered[target_col].iloc[0]
                end = ordered[target_col].iloc[-1]
                direction = "upward" if end >= start else "downward"
                return (
                    f"The {target_col} trend is {direction} over the available date range. "
                    f"It moves from {start:,.2f} to {end:,.2f} using date field {date_col}."
                )

    if any(word in text for word in ["category", "segment", "group"]):
        if category_col and target_col:
            grouped = df.groupby(category_col)[target_col].sum().sort_values(ascending=False)
            if not grouped.empty:
                top_value = grouped.index[0]
                return (
                    f"The top {category_col} is {top_value}, with a combined {target_col} of {grouped.iloc[0]:,.2f}."
                )

    if any(word in text for word in ["correlation", "relation", "related"]):
        if len(numeric_cols) >= 2:
            corr = df[numeric_cols].corr().round(2)
            return f"Top numeric correlations:\n{corr.to_string()}"

    if any(word in text for word in ["average", "mean", "median"]):
        if target_col:
            mean_value = df[target_col].mean()
            return f"The average value of {target_col} is {mean_value:,.2f}."

    if any(word in text for word in ["count", "frequency", "common"]):
        if category_col:
            return f"Top values for {category_col}: {_format_top_values(df[category_col])}."

    if any(word in text for word in ["recommend", "insight", "advice", "suggest"]):
        missing = int(df.isna().sum().sum())
        duplicates = int(df.duplicated().sum())
        response = (
            f"I recommend reviewing columns with missing values ({missing} total) and removing {duplicates} duplicate rows. "
            f"Then build visualizations on your key numeric fields and compare them across categories."
        )
        return _translate_response(response, language)

    response = (
        f"This dataset contains {df.shape[0]:,} rows and {df.shape[1]:,} columns. "
        f"There are {int(df.isna().sum().sum()):,} missing values and {int(df.duplicated().sum()):,} duplicate rows. "
        f"Try asking about a specific column, category performance, or trend overview."
    )
    return _translate_response(response, language)


def _translate_response(response: str, language: str) -> str:
    if language == "English" or not response:
        return response
    return f"[{language} translation placeholder] {response}"


def render_chat_cards(metrics: Dict[str, str]) -> None:
    cols = st.columns(3)
    items = list(metrics.items())
    for idx, (label, value) in enumerate(items):
        with cols[idx % len(cols)]:
            render_stat_card(label, value)


def render_page(state: AppState) -> None:
    def main_content() -> None:
        render_panel_header(
            "AI Chat",
            "Ask Hermes-AI questions about your data and receive intelligent, dataset-aware answers.",
        )

        if state.transformed_data is None:
            st.warning("Upload data in Data Sources and apply transformations in Power Query before using AI Chat.")
            return

        df = state.transformed_data
        metrics = compute_chat_metrics(df)
        render_chat_cards(metrics)
        st.markdown("---")

        prompt_template = state.settings.get("ai_prompt_template", "Summarize the most important trends from the dataset.")
        language = state.settings.get("language", "English")
        advanced = state.settings.get("advanced_analytics", False)

        st.info(f"AI prompt template: {prompt_template}")
        st.info(f"Response language: {language}")
        if advanced:
            st.info("Advanced analytics mode is enabled for AI responses.")

        question = st.text_input("Ask your question", value="", key="ai_chat_question")
        if st.button("Generate answer"):
            response = generate_ai_response(df, question or prompt_template, prompt_template, language)
            chat_history = st.session_state.get("ai_chat_history", [])
            chat_history.insert(0, {"question": question or prompt_template, "answer": response})
            st.session_state.ai_chat_history = chat_history

        if st.button("Clear history"):
            st.session_state.ai_chat_history = []
            st.success("Chat history cleared.")

        if st.session_state.get("ai_chat_history"):
            st.markdown("### Chat history")
            for entry in st.session_state.ai_chat_history[:5]:
                st.markdown(f"**Q:** {entry['question']}")
                st.markdown(f"**A:** {entry['answer']}")
                st.markdown("---")

    def right_panel() -> None:
        render_panel_header("Prompt Suggestions", "Use these questions to guide Hermes-AI's dataset exploration.")
        st.write(
            "- What is the highest value in sales or the main numeric metric?\n"
            "- Which category has the strongest performance?\n"
            "- Are there any missing values impacting key fields?\n"
            "- Show me the main trend for revenue or volume over time.\n"
            "- What are the top values for the customer or region field?"
        )

    render_workspace_shell(main_content=main_content, right_panel=right_panel)


def main() -> None:
    state = AppState()
    state.transformed_data = pd.DataFrame(
        {
            "date": pd.date_range(start="2025-01-01", periods=12, freq="M"),
            "sales": [1200, 1500, 1600, 1400, 1700, 1800, 2100, 1900, 2200, 2400, 2300, 2500],
            "region": ["North", "South", "East", "West"] * 3,
        }
    )
    render_page(state)


if __name__ == "__main__":
    main()
