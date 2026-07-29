import streamlit as st
from typing import Dict, Iterable, List, Optional

# Shared dark theme styling for the Hermes-AI dashboard
DARK_THEME_CSS = """
<style>
:root {
    color-scheme: dark;
    color: #e2e8f0;
    background-color: #0b1120;
}
body, .stApp, .css-1d391kg, .block-container, .reportview-container .main {
    background: linear-gradient(180deg, #0a0f1c 0%, #111827 100%);
    color: #e2e8f0;
}
.stApp, .stMarkdown, .stText, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown p,
.stTextInput, .stSelectbox, .stMultiSelect, .stTextArea, .stDateInput {
    color: #e2e8f0 !important;
}
[data-testid="stAppViewContainer"] {
    background: transparent;
}
[data-testid="stSidebar"] {
    background: #0f172a;
    border-right: 1px solid rgba(148, 163, 184, 0.18);
}
.stSidebar .css-1avcm0n,
.stSidebar .css-ffhzg2 {
    color: #e2e8f0 !important;
}
.stButton button,
.css-1emrehy.edgvbvh3 {
    background-color: #2563eb !important;
    color: white !important;
    border-radius: 0.85rem !important;
    padding: 0.8rem 1rem !important;
    font-weight: 600 !important;
}
.stButton button:hover,
.css-1emrehy.edgvbvh3:hover {
    background-color: #1d4ed8 !important;
}
section[data-testid="stVerticalBlock"] {
    padding: 1rem 1rem 1.5rem 1rem;
}
.reportview-container .main .block-container {
    padding-top: 1rem;
    padding-left: 1rem;
    padding-right: 1rem;
    padding-bottom: 1rem;
}
.css-10trblm,
.css-1emrehy.edgvbvh3,
.css-1adrfps.edgvbvh3 {
    background-color: rgba(255, 255, 255, 0.06) !important;
    border-radius: 1rem !important;
    border: 1px solid rgba(148, 163, 184, 0.14) !important;
    color: #e2e8f0 !important;
}
.stMetric {
    background: rgba(59, 130, 246, 0.1) !important;
}
.streamlit-expanderHeader,
.stExpanderHeader {
    color: #e2e8f0 !important;
}
.stMarkdown, .stText {
    color: #e2e8f0 !important;
}
</style>
"""

PAGE_OPTIONS = [
    "Home",
    "Upload",
    "Data Quality",
    "Overview",
    "Visualization",
    "AI Insights",
]


def apply_custom_theme() -> None:
    """Inject custom dark theme styles into a Streamlit page."""
    st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)


def render_sidebar(selected_page: str = "Home") -> str:
    """Render the left navigation sidebar used across the dashboard."""
    st.sidebar.title("Hermes-AI")
    st.sidebar.markdown(
        "Hermes-AI is an AI-powered analytics platform for business intelligence, forecasting, and dataset management."
    )
    st.sidebar.divider()
    page = st.sidebar.radio("Navigation", PAGE_OPTIONS, index=PAGE_OPTIONS.index(selected_page))
    st.sidebar.divider()
    st.sidebar.caption("Platform settings")
    st.sidebar.checkbox("Dark mode", value=True, disabled=True)
    st.sidebar.selectbox("Language", ["English", "Spanish", "French"], index=0)
    if st.sidebar.button("Reset session"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.experimental_rerun()
    return page


def render_section_header(title: str, subtitle: Optional[str] = None) -> None:
    """Render a section heading with optional subtitle text."""
    st.markdown(f"## {title}")
    if subtitle:
        st.markdown(f"<p style='color:#cbd5e1;'>{subtitle}</p>", unsafe_allow_html=True)


def render_metrics(metrics: List[Dict[str, str]], columns: int = 3) -> None:
    """Render a row of KPI metric cards."""
    cols = st.columns(columns)
    for index, metric in enumerate(metrics):
        current = cols[index % columns]
        current.markdown(
            f"<div style='padding:1rem; border-radius:1rem; background:rgba(15,23,42,0.9); border:1px solid rgba(148,163,184,0.12);'>"
            f"<div style='font-size:1rem; color:#94a3b8;'>{metric['label']}</div>"
            f"<div style='font-size:2rem; font-weight:700; margin-top:0.3rem;'>{metric['value']}</div>"
            f"<div style='color:#22c55e; margin-top:0.4rem;'>{metric.get('delta', '')}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


def render_feature_grid(features: Iterable[Dict[str, str]]) -> None:
    """Render a responsive grid of feature cards."""
    cols = st.columns(4)
    for index, feature in enumerate(features):
        current = cols[index % len(cols)]
        current.markdown(
            f"<div style='padding:1rem; border-radius:1rem; background:rgba(15,23,42,0.85); border:1px solid rgba(148,163,184,0.12);'>"
            f"<div style='font-size:1.05rem; font-weight:700; margin-bottom:0.75rem;'>{feature['title']}</div>"
            f"<div style='color:#cbd5e1; line-height:1.6;'>{feature['description']}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )


def format_memory_usage(memory_bytes: int) -> str:
    """Convert a byte count to a human-readable memory size."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if memory_bytes < 1024:
            return f"{memory_bytes:.2f} {unit}"
        memory_bytes /= 1024
    return f"{memory_bytes:.2f} PB"


def main() -> None:
    """Quick local test runner for the module."""
    apply_custom_theme()
    st.title("Hermes-AI UI Module Test")
    render_section_header("UI Helpers Loaded", "This file is ready to support the Hermes-AI dashboard.")
    render_metrics(
        [
            {"label": "Active Datasets", "value": "1", "delta": "+1"},
            {"label": "Insights", "value": "24", "delta": "+4"},
            {"label": "Forecasts", "value": "3", "delta": "Stable"},
        ]
    )


if __name__ == "__main__":
    main()
