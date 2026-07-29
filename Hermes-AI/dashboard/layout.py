import streamlit as st
from typing import Callable, Dict, List, Optional

from config.app_config import APP_NAME, PALETTE, RIBBON_TABS, SIDE_NAV_ITEMS

LIGHT_PALETTE: Dict[str, str] = {
    "background": "#f8fafc",
    "panel": "rgba(255, 255, 255, 0.95)",
    "panel_border": "rgba(148, 163, 184, 0.3)",
    "text": "#0f172a",
    "muted_text": "#475569",
    "accent": "#2563eb",
    "accent_alt": "#0ea5e9",
    "success": "#16a34a",
    "warning": "#d97706",
    "danger": "#dc2626",
    "card_bg": "rgba(255, 255, 255, 0.92)",
}

CURRENT_PALETTE: Dict[str, str] = PALETTE


def get_theme_palette(theme: str) -> Dict[str, str]:
    if theme.lower() == "light":
        return LIGHT_PALETTE
    return PALETTE


def apply_base_theme(theme: str = "Dark") -> None:
    """Apply the global app theme and glassmorphism styling for Hermes-AI."""
    global CURRENT_PALETTE
    CURRENT_PALETTE = get_theme_palette(theme)
    sidebar_bg = "#0f172a" if theme.lower() == "dark" else "rgba(255, 255, 255, 0.96)"
    body_bg = CURRENT_PALETTE["background"] if theme.lower() == "dark" else LIGHT_PALETTE["background"]
    theme_css = f"""
    <style>
    :root {{
        color-scheme: {'light' if theme.lower() == 'light' else 'dark'};
        color: {CURRENT_PALETTE['text']};
        background-color: {body_bg};
        font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif;
    }}
    html, body, [data-testid='stAppViewContainer'] {{
        background: {body_bg} !important;
        color: {CURRENT_PALETTE['text']} !important;
    }}
    [data-testid='stSidebar'] {{
        background: {sidebar_bg} !important;
        color: {CURRENT_PALETTE['text']} !important;
    }}
    .block-container {{
        padding: 1.5rem 1.5rem 2rem 1.5rem !important;
        max-width: 1600px;
    }}
    .reportview-container .main .block-container {{
        padding-top: 1.5rem !important;
    }}
    .stAppContainer, .element-container, .st-c5 {{
        background: transparent !important;
    }}
    .css-1d391kg {{
        background: transparent !important;
    }}
    .hermes-panel {{
        background: {CURRENT_PALETTE['panel']};
        border: 1px solid {CURRENT_PALETTE['panel_border']};
        border-radius: 1.25rem;
        box-shadow: {CURRENT_PALETTE['shadow']};
        padding: 1.3rem;
        color: {CURRENT_PALETTE['text']};
    }}
    .hermes-ribbon {{
        border-radius: 1.25rem;
        background: {CURRENT_PALETTE['gradient']};
        border: 1px solid rgba(59, 130, 246, 0.16);
        padding: 0.9rem 1rem;
        margin-bottom: 1.25rem;
        display: flex;
        gap: 0.5rem;
        align-items: center;
    }}
    .hermes-ribbon button {{
        color: {CURRENT_PALETTE['text']} !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        border-radius: 0.85rem !important;
        padding: 0.75rem 1rem !important;
        font-weight: 600 !important;
        text-transform: none !important;
        transition: all 0.22s ease !important;
        min-width: 112px;
    }}
    .hermes-ribbon button:hover {{
        background: rgba(37, 99, 235, 0.18) !important;
        border-color: rgba(37, 99, 235, 0.35) !important;
    }}
    .hermes-side-item {{
        display: block;
        padding: 0.9rem 1rem;
        border-radius: 0.95rem;
        transition: background 0.2s ease, color 0.2s ease, transform 0.2s ease;
        margin-bottom: 0.5rem;
        background: rgba(255, 255, 255, 0.015);
        color: {CURRENT_PALETTE['text']};
        font-size: 0.95rem;
        font-weight: 500;
    }}
    .hermes-side-item:hover {{
        background: rgba(37, 99, 235, 0.16);
        color: {CURRENT_PALETTE['text']};
        transform: translateX(1px);
    }}
    .hermes-side-active {{
        background: rgba(37, 99, 235, 0.30);
        color: #ffffff !important;
    }}
    [data-testid='stSidebar'] .stButton>button, [data-testid='stSidebar'] button {{
        width: 100% !important;
        background: rgba(255, 255, 255, 0.04) !important;
        color: {CURRENT_PALETTE['text']} !important;
        border: 1px solid rgba(148, 163, 184, 0.16) !important;
        border-radius: 1rem !important;
        padding: 0.95rem 1rem !important;
        text-align: left !important;
        justify-content: flex-start !important;
        margin-bottom: 0.4rem !important;
        box-shadow: none !important;
        font-weight: 600 !important;
    }}
    [data-testid='stSidebar'] .stButton>button:hover, [data-testid='stSidebar'] button:hover {{
        background: rgba(37, 99, 235, 0.22) !important;
        color: #ffffff !important;
    }}
    [data-testid='stSidebar'] .stButton>button[aria-pressed='true'], [data-testid='stSidebar'] button[aria-pressed='true'] {{
        background: rgba(37, 99, 235, 0.32) !important;
        border-color: rgba(37, 99, 235, 0.45) !important;
        color: #ffffff !important;
    }}
    .hermes-panel-title {{
        font-size: 1.2rem;
        font-weight: 700;
        letter-spacing: 0.01em;
        margin-bottom: 0.75rem;
        color: {CURRENT_PALETTE['heading']};
    }}
    .hermes-subtitle {{
        color: {CURRENT_PALETTE['muted_text']};
        margin-bottom: 1.3rem;
        font-size: 0.98rem;
        line-height: 1.6;
    }}
    .hermes-card {{
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(148, 163, 184, 0.12);
        border-radius: 1rem;
        box-shadow: 0 18px 40px rgba(0, 0, 0, 0.18);
        padding: 1.2rem;
        color: {CURRENT_PALETTE['text']};
    }}
    .hermes-card-heading {{
        color: {CURRENT_PALETTE['heading']};
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 0.75rem;
    }}
    .hermes-card-value {{
        font-size: 2rem;
        font-weight: 700;
        margin-bottom: 0.4rem;
        color: {CURRENT_PALETTE['text']};
    }}
    .hermes-card-delta {{
        color: {CURRENT_PALETTE['success']};
        font-size: 0.95rem;
        font-weight: 600;
    }}
    .stButton>button, .stDownloadButton>button {{
        background: {CURRENT_PALETTE['accent']} !important;
        color: #ffffff !important;
        border-radius: 1rem !important;
        padding: 0.8rem 1.1rem !important;
        border: none !important;
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.18) !important;
        transition: transform 0.18s ease, background 0.18s ease !important;
        font-weight: 600 !important;
    }}
    .stButton>button:hover, .stDownloadButton>button:hover {{
        transform: translateY(-1px) !important;
        background: {CURRENT_PALETTE['accent_alt']} !important;
    }}
    .stTextInput>div>input, .stTextArea>div>textarea, .stSelectbox>div>div>div, .stMultiSelect>div>div>div {{
        background: rgba(255, 255, 255, 0.04) !important;
        color: {CURRENT_PALETTE['text']} !important;
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
        border-radius: 0.9rem !important;
    }}
    .stDataFrame table {{
        border-collapse: collapse !important;
        color: {CURRENT_PALETTE['text']} !important;
    }}
    .stDataFrame table thead tr th {{
        background: rgba(255, 255, 255, 0.06) !important;
        color: {CURRENT_PALETTE['text']} !important;
        border-bottom: 1px solid rgba(148, 163, 184, 0.22) !important;
        font-weight: 700 !important;
    }}
    .stDataFrame table tbody tr td {{
        border-bottom: 1px solid rgba(148, 163, 184, 0.08) !important;
    }}
    .element-container .stMarkdown h1, .element-container .stMarkdown h2, .element-container .stMarkdown h3 {{
        color: {CURRENT_PALETTE['heading']} !important;
        font-weight: 700 !important;
    }}
    .element-container .stMarkdown p, .element-container .stMarkdown li {{
        color: {CURRENT_PALETTE['text']} !important;
        line-height: 1.7 !important;
    }}
    </style>
    """
    st.markdown(theme_css, unsafe_allow_html=True)


def render_top_ribbon(active_tab: str) -> str:
    """Render the top ribbon navigation like a Power BI desktop toolbar."""
    st.markdown("<div class='hermes-ribbon'>", unsafe_allow_html=True)
    cols = st.columns([1] * len(RIBBON_TABS) + [0.8])
    selected = active_tab
    for index, tab in enumerate(RIBBON_TABS):
        if cols[index].button(tab):
            selected = tab
    cols[-1].markdown(
        f"<div style='text-align:right; font-weight:700; font-size:1rem; color:#ffffff;'>{APP_NAME}</div>",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)
    return selected


def render_left_navigation(selected_page: str) -> str:
    """Render the left navigation menu with icons and interactive selection."""
    st.sidebar.markdown("<div class='hermes-panel'>", unsafe_allow_html=True)
    st.sidebar.markdown("<div class='hermes-panel-title'>Navigation</div>", unsafe_allow_html=True)
    page = selected_page
    for item in SIDE_NAV_ITEMS:
        style = "hermes-side-item"
        if item["page"] == selected_page:
            style += " hermes-side-active"
        if st.sidebar.button(f"{item['icon']}  {item['label']}", key=item["page"]):
            page = item["page"]
    st.sidebar.markdown("</div>", unsafe_allow_html=True)
    return page


def render_workspace_shell(
    main_content: Callable[[], None],
    left_panel: Optional[Callable[[], None]] = None,
    right_panel: Optional[Callable[[], None]] = None,
) -> None:
    """Render the main workspace with optional left/right panels."""
    if left_panel or right_panel:
        left_col, center_col, right_col = st.columns([0.9, 2.4, 1.0])
        if left_panel:
            with left_col:
                st.markdown("<div class='hermes-panel'>", unsafe_allow_html=True)
                left_panel()
                st.markdown("</div>", unsafe_allow_html=True)
        with center_col:
            st.markdown("<div class='hermes-panel'>", unsafe_allow_html=True)
            main_content()
            st.markdown("</div>", unsafe_allow_html=True)
        if right_panel:
            with right_col:
                st.markdown("<div class='hermes-panel'>", unsafe_allow_html=True)
                right_panel()
                st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='hermes-panel'>", unsafe_allow_html=True)
        main_content()
        st.markdown("</div>", unsafe_allow_html=True)


def render_panel_header(title: str, subtitle: str = "") -> None:
    """Render a consistent panel header for workspace sections."""
    st.markdown(f"<div class='hermes-panel-title'>{title}</div>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<div class='hermes-subtitle'>{subtitle}</div>", unsafe_allow_html=True)


def render_stat_card(label: str, value: str, delta: str = "") -> None:
    """Render a compact KPI card for dashboard statistics."""
    delta_color = PALETTE['success'] if delta.startswith('+') else PALETTE['muted_text']
    st.markdown(
        f"<div class='hermes-card' style='margin-bottom:1rem;'>"
        f"<div class='hermes-card-heading'>{label}</div>"
        f"<div class='hermes-card-value'>{value}</div>"
        f"<div class='hermes-card-delta' style='color:{delta_color};'>{delta}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def main() -> None:
    apply_base_theme()
    selected_page = render_left_navigation("Home")
    selected_tab = render_top_ribbon("Home")
    render_workspace_shell(
        main_content=lambda: st.write(f"## Content placeholder for {selected_page} | Tab: {selected_tab}"),
    )


if __name__ == "__main__":
    main()
