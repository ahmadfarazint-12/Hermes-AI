import os

# ==========================================================
# HERMES-AI PROJECT STRUCTURE CREATOR
# ==========================================================

project_name = "Hermes-AI"

folders = [
    "assets",
    "uploads",
    "outputs",
    "brain",
    "chat",
    "dashboard",
    "data",
    "models",
    "reports",
    "config",
    "logs",
    "docs",
    "tests"
]

files = {
    "main.py": '''import streamlit as st

st.set_page_config(
    page_title="Hermes-AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Hermes-AI")
st.subheader("Your AI Data Analyst Assistant")

st.success("Project Created Successfully!")
''',

    "requirements.txt": """streamlit
pandas
numpy
plotly
openpyxl
xlsxwriter
scikit-learn
matplotlib
requests
""",

    "README.md": """# 🤖 Hermes-AI

Hermes-AI is an AI-powered Data Analyst Assistant.

## Features

- Excel & CSV Upload
- Data Cleaning
- Data Quality Report
- KPI Dashboard
- AI Insights
- Interactive Charts
- Report Generator
- AI Chat Assistant

Created by Ahmad Faraz
""",

    ".gitignore": """__pycache__/
*.pyc
.env
.venv/
outputs/
logs/
"""
}

# ==========================================================
# CREATE PROJECT
# ==========================================================

os.makedirs(project_name, exist_ok=True)

# Create folders
for folder in folders:
    os.makedirs(os.path.join(project_name, folder), exist_ok=True)

# Create files
for filename, content in files.items():
    filepath = os.path.join(project_name, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

print("=" * 50)
print("✅ Hermes-AI Project Created Successfully!")
print(f"📁 Location: {os.path.abspath(project_name)}")
print("=" * 50)