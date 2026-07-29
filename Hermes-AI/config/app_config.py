from typing import Dict, List

# Hermes AI application metadata and global configuration.
APP_NAME = "Hermes AI"
APP_DESCRIPTION = "AI-Powered Business Intelligence and Data Analytics Platform"
APP_VERSION = "0.1.0"

# Theme palette for dark mode UI components.
PALETTE: Dict[str, str] = {
    "background": "#04172d",
    "surface": "#0b2345",
    "panel": "rgba(11, 29, 59, 0.95)",
    "panel_border": "rgba(37, 99, 235, 0.22)",
    "card_bg": "rgba(7, 21, 44, 0.95)",
    "text": "#f8fafc",
    "muted_text": "#cbd5e1",
    "subtle_text": "#94a3b8",
    "heading": "#ffffff",
    "accent": "#10b981",
    "accent_alt": "#34d399",
    "success": "#10b981",
    "warning": "#fbbf24",
    "danger": "#ef4444",
    "gradient": "linear-gradient(135deg, rgba(16, 185, 129, 0.18), rgba(6, 78, 59, 0.24))",
    "shadow": "0 28px 80px rgba(0, 0, 0, 0.32)",
}

# Ribbon tabs for top navigation.
RIBBON_TABS: List[str] = [
    "Home",
    "Insert",
    "Model",
    "Transform",
    "Visualization",
    "Forecasting",
    "AI",
    "Reports",
    "Settings",
]

# Left navigation menu items.
SIDE_NAV_ITEMS: List[Dict[str, str]] = [
    {"label": "Home", "icon": "🏠", "page": "Home"},
    {"label": "Data Sources", "icon": "📂", "page": "Data Sources"},
    {"label": "Power Query", "icon": "🧹", "page": "Power Query"},
    {"label": "Dashboard", "icon": "📊", "page": "Dashboard"},
    {"label": "Visualization", "icon": "📈", "page": "Visualization"},
    {"label": "Data Quality", "icon": "🧪", "page": "Data Quality"},
    {"label": "Forecasting", "icon": "🔮", "page": "Forecasting"},
    {"label": "Model View", "icon": "📉", "page": "Model View"},
    {"label": "AI Insights", "icon": "🤖", "page": "AI Insights"},
    {"label": "AI Chat", "icon": "💬", "page": "AI Chat"},
    {"label": "Reports", "icon": "📄", "page": "Reports"},
    {"label": "Settings", "icon": "⚙", "page": "Settings"},
]

# Supported file import types for the application.
SUPPORTED_FILE_TYPES: List[str] = ["csv", "xlsx", "xls"]

# Export options available for reports.
EXPORT_FORMATS: List[str] = ["PDF", "Excel", "PowerPoint", "CSV"]

# Supported UI languages and app themes.
LANGUAGES: List[str] = ["English", "Spanish", "French", "German"]
THEMES: List[str] = ["Dark", "Light"]

# Default chart templates and styling.
DEFAULT_CHART_CONFIG: Dict[str, str] = {
    "template": "plotly_dark",
    "background_color": PALETTE["background"],
    "font_color": PALETTE["text"],
}

# Data cleansing step labels for Power Query interface.
POWER_QUERY_STEPS: List[str] = [
    "Source",
    "Renamed Columns",
    "Removed Columns",
    "Removed Duplicates",
    "Removed Blank Rows",
    "Replaced Values",
    "Filled Missing Values",
    "Changed Data Types",
    "Split Columns",
    "Merged Columns",
    "Trimmed Spaces",
    "Uppercased Text",
    "Lowercased Text",
    "Capitalized Text",
    "Sorted Rows",
    "Filtered Rows",
    "Grouped Rows",
    "Pivoted Columns",
    "Unpivoted Columns",
    "Merged Queries",
    "Appended Queries",
]

# Forecasting model defaults.
FORECASTING_MODELS: List[str] = [
    "Sales Forecast",
    "Revenue Forecast",
    "Profit Forecast",
    "Inventory Forecast",
    "Trend Forecast",
]
