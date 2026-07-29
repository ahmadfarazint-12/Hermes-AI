import io
from pathlib import Path
from typing import Iterable, List, Optional, Tuple, Union

import pandas as pd

FileLike = Union[io.BytesIO, io.StringIO, Path, str]

SUPPORTED_ENCODINGS = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]


def detect_file_type(file: FileLike) -> str:
    """Detect whether a file should be loaded as CSV or Excel."""
    name = str(getattr(file, "name", file)).lower()
    if name.endswith((".xls", ".xlsx", ".xlsm", ".xlsb")):
        return "excel"
    if name.endswith(".csv"):
        return "csv"
    raise ValueError("Unsupported file type. Use CSV or Excel files.")


def detect_encoding(raw_bytes: bytes) -> str:
    """Attempt to detect text encoding using a simple fallback strategy."""
    for encoding in SUPPORTED_ENCODINGS:
        try:
            raw_bytes.decode(encoding)
            return encoding
        except Exception:
            continue
    return "utf-8"


def load_dataset(file: FileLike, parse_dates: bool = True) -> pd.DataFrame:
    """Load a single CSV or Excel dataset from file-like object or path."""
    file_type = detect_file_type(file)
    if file_type == "csv":
        return load_csv(file, parse_dates=parse_dates)
    return load_excel(file, parse_dates=parse_dates)


def load_csv(file: FileLike, parse_dates: bool = True) -> pd.DataFrame:
    """Load a CSV file with automatic encoding detection and date parsing."""
    if hasattr(file, "read"):
        raw = file.read()
        if isinstance(raw, str):
            raw_text = raw
            return pd.read_csv(io.StringIO(raw_text), parse_dates=parse_dates, low_memory=False)
        raw_bytes = raw
    else:
        raw_bytes = Path(str(file)).read_bytes()

    encoding = detect_encoding(raw_bytes)
    try:
        return pd.read_csv(io.BytesIO(raw_bytes), encoding=encoding, parse_dates=parse_dates, low_memory=False)
    except Exception:
        return pd.read_csv(io.BytesIO(raw_bytes), encoding="latin-1", parse_dates=parse_dates, low_memory=False)


def load_excel(file: FileLike, parse_dates: bool = True) -> pd.DataFrame:
    """Load an Excel workbook, returning the first sheet as a DataFrame."""
    if hasattr(file, "read"):
        file.seek(0)
        return pd.read_excel(file, engine="openpyxl", parse_dates=parse_dates)
    return pd.read_excel(str(file), engine="openpyxl", parse_dates=parse_dates)


def load_multiple_files(files: Iterable[FileLike]) -> List[pd.DataFrame]:
    """Load multiple datasets and return a list of DataFrames."""
    datasets = []
    for file in files:
        try:
            datasets.append(load_dataset(file))
        except Exception as exc:
            raise ValueError(f"Failed to load {getattr(file, 'name', file)}: {exc}") from exc
    return datasets


def append_datasets(datasets: List[pd.DataFrame]) -> pd.DataFrame:
    """Append multiple datasets into a single DataFrame with union columns."""
    if not datasets:
        return pd.DataFrame()
    return pd.concat(datasets, ignore_index=True, sort=False)


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names for consistency in the analytics workflow."""
    df = df.copy()
    df.columns = [
        str(col).strip().replace(" ", "_").replace("-", "_").lower()
        for col in df.columns
    ]
    return df


def infer_date_columns(df: pd.DataFrame) -> List[str]:
    """Return a list of columns that are likely date columns."""
    date_columns = []
    for col in df.columns:
        series = df[col]
        if pd.api.types.is_datetime64_any_dtype(series):
            date_columns.append(col)
            continue
        if pd.api.types.is_string_dtype(series):
            parsed = pd.to_datetime(series, errors="coerce")
            if parsed.notna().sum() / max(1, len(series)) > 0.8:
                date_columns.append(col)
    return date_columns


def preview_dataset(df: pd.DataFrame, max_rows: int = 1000) -> pd.DataFrame:
    """Return a preview slice of the dataset without modifying the source DataFrame."""
    if len(df) <= max_rows:
        return df.copy()
    return df.head(max_rows).copy()


def profile_dataset(df: pd.DataFrame) -> dict:
    """Return a lightweight profile summary for data import validation."""
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "date_columns": infer_date_columns(df),
        "memory_usage_mb": float(df.memory_usage(deep=True).sum() / 1024**2),
    }


def main() -> None:
    sample = pd.DataFrame(
        {
            "Date": pd.date_range(start="2025-01-01", periods=5, freq="D"),
            "Sales": [100, 200, 150, 300, 250],
            "Region": ["North", "South", "East", "West", "North"],
        }
    )
    profile = profile_dataset(sample)
    print("Sample dataset profile:", profile)


if __name__ == "__main__":
    main()
