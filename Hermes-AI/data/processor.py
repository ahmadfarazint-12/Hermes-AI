import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Union

DataFrame = pd.DataFrame


def load_dataset(file) -> DataFrame:
    """Load a dataset from an uploaded CSV or Excel file."""
    if hasattr(file, "name") and file.name.lower().endswith(".csv"):
        return pd.read_csv(file)
    return pd.read_excel(file)


def summarize_dataset(df: DataFrame) -> Dict[str, Union[int, str, Dict[str, str]]]:
    """Return high-level dataset metadata for overview cards."""
    memory_usage = df.memory_usage(deep=True).sum()
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "memory_usage": format_memory_usage(memory_usage),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "column_types": df.dtypes.astype(str).to_dict(),
    }


def format_memory_usage(bytes_count: int) -> str:
    """Format memory usage in a human-readable way."""
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(bytes_count)
    for unit in units:
        if value < 1024:
            return f"{value:.2f} {unit}"
        value /= 1024
    return f"{value:.2f} PB"


def detect_data_quality(df: DataFrame) -> Dict[str, Union[int, float, Dict[str, int]]]:
    """Analyze dataset quality and compute scores for common issues."""
    missing_per_column = df.isna().sum().to_dict()
    empty_columns = [col for col in df.columns if df[col].eq("" ).any() or df[col].isna().all()]
    duplicate_columns = _find_duplicate_columns(df)
    invalid_dates = _count_invalid_date_values(df)
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    total_cells = df.shape[0] * df.shape[1]
    issues = sum(missing_per_column.values()) + len(duplicate_columns) + invalid_dates
    quality_score = max(0, 100 - int(issues / max(1, total_cells) * 100))
    return {
        "missing_values": int(sum(missing_per_column.values())),
        "missing_by_column": {k: int(v) for k, v in missing_per_column.items()},
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_columns": duplicate_columns,
        "empty_columns": empty_columns,
        "invalid_dates": invalid_dates,
        "numeric_columns": numeric_columns,
        "quality_score": quality_score,
    }


def _find_duplicate_columns(df: DataFrame) -> List[str]:
    """Return duplicate column labels that have identical values across rows."""
    duplicates = []
    seen = {}
    for column in df.columns:
        values = tuple(df[column].fillna("__missing__").tolist())
        if values in seen:
            duplicates.append(column)
        else:
            seen[values] = column
    return duplicates


def _count_invalid_date_values(df: DataFrame) -> int:
    """Count invalid date-like entries across all date columns."""
    invalid = 0
    for column in df.columns:
        if df[column].dtype == object:
            parsed = pd.to_datetime(df[column], errors="coerce")
            if parsed.notna().any():
                invalid += int(parsed.isna().sum())
    return invalid


def classify_columns(df: DataFrame) -> Dict[str, str]:
    """Automatically classify column types: numeric, text, date, categorical, boolean."""
    classification = {}
    for column in df.columns:
        series = df[column]
        if pd.api.types.is_bool_dtype(series):
            classification[column] = "Boolean"
        elif pd.api.types.is_numeric_dtype(series):
            classification[column] = "Numeric"
        elif pd.api.types.is_datetime64_any_dtype(series):
            classification[column] = "Date"
        elif pd.api.types.is_categorical_dtype(series) or series.nunique(dropna=True) < 20:
            classification[column] = "Category"
        else:
            inferred_date = pd.to_datetime(series, errors="coerce")
            if inferred_date.notna().sum() / max(1, len(series)) > 0.8:
                classification[column] = "Date"
            else:
                classification[column] = "Text"
    return classification


def calculate_kpi_stats(df: DataFrame, column: str) -> Dict[str, Union[int, float, str]]:
    """Compute KPI statistics for a selected numeric column."""
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found in dataset.")
    if not pd.api.types.is_numeric_dtype(df[column]):
        raise ValueError(f"Column '{column}' is not numeric.")
    series = df[column].dropna()
    return {
        "total": float(series.sum()),
        "average": float(series.mean()),
        "maximum": float(series.max()),
        "minimum": float(series.min()),
        "median": float(series.median()),
        "variance": float(series.var()),
        "std_dev": float(series.std()),
        "count": int(series.count()),
    }


def clean_dataset(
    df: DataFrame,
    remove_duplicate_rows: bool = True,
    drop_missing_rows: bool = False,
    fill_missing_strategy: str = "none",
    fill_value: Union[str, int, float, None] = None,
    trim_strings: bool = True,
) -> DataFrame:
    """Clean a dataset with common operations and return a new DataFrame."""
    working = df.copy(deep=True)
    if remove_duplicate_rows:
        working = working.drop_duplicates()
    if drop_missing_rows:
        working = working.dropna()
    elif fill_missing_strategy != "none":
        working = _fill_missing_values(working, fill_missing_strategy, fill_value)
    if trim_strings:
        object_cols = working.select_dtypes(include=[object]).columns
        working[object_cols] = working[object_cols].apply(lambda col: col.str.strip())
    return working


def _fill_missing_values(df: DataFrame, strategy: str, value: Union[str, int, float, None]) -> DataFrame:
    """Fill missing values using a chosen strategy."""
    if strategy == "constant":
        return df.fillna(value)
    if strategy == "mean":
        return df.fillna(df.mean())
    if strategy == "median":
        return df.fillna(df.median())
    if strategy == "mode":
        return df.fillna(df.mode().iloc[0])
    return df
