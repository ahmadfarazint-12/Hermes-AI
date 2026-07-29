import pandas as pd
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple, Union

DataFrame = pd.DataFrame


@dataclass
class TransformationStep:
    """Represents a single Power Query-style transformation step."""
    name: str
    operation: str
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TransformationLog:
    """Tracks a sequence of transformation steps applied to a DataFrame."""
    steps: List[TransformationStep] = field(default_factory=list)

    def add_step(self, name: str, operation: str, parameters: Dict[str, Any]) -> None:
        self.steps.append(TransformationStep(name=name, operation=operation, parameters=parameters))

    def undo_last(self) -> None:
        if self.steps:
            self.steps.pop()

    def clear(self) -> None:
        self.steps.clear()

    def get_steps(self) -> List[Dict[str, Any]]:
        return [step.__dict__ for step in self.steps]


def apply_transformation(df: DataFrame, log: TransformationLog, operation: str, **params: Any) -> DataFrame:
    """Apply a named transformation and record the step."""
    operations = {
        "rename_columns": rename_columns,
        "remove_columns": remove_columns,
        "remove_duplicates": remove_duplicates,
        "remove_blank_rows": remove_blank_rows,
        "replace_values": replace_values,
        "fill_missing_values": fill_missing_values,
        "change_data_type": change_data_type,
        "split_column": split_column,
        "merge_columns": merge_columns,
        "trim_spaces": trim_spaces,
        "uppercase": uppercase_columns,
        "lowercase": lowercase_columns,
        "capitalize": capitalize_columns,
        "sort_rows": sort_rows,
        "filter_rows": filter_rows,
        "group_by": group_by,
        "pivot_columns": pivot_columns,
        "unpivot_columns": unpivot_columns,
    }

    if operation not in operations:
        raise ValueError(f"Transformation operation '{operation}' is not supported.")

    transformed = operations[operation](df.copy(), **params)
    log.add_step(name=operation.replace("_", " ").title(), operation=operation, parameters=params)
    return transformed


def rename_columns(df: DataFrame, rename_map: Dict[str, str]) -> DataFrame:
    return df.rename(columns=rename_map)


def remove_columns(df: DataFrame, columns: List[str]) -> DataFrame:
    return df.drop(columns=columns, errors="ignore")


def remove_duplicates(df: DataFrame, subset: Optional[List[str]] = None) -> DataFrame:
    return df.drop_duplicates(subset=subset)


def remove_blank_rows(df: DataFrame, subset: Optional[List[str]] = None) -> DataFrame:
    return df.dropna(how="all", subset=subset)


def replace_values(
    df: DataFrame,
    column: str,
    to_replace: Any,
    value: Any,
    regex: bool = False,
) -> DataFrame:
    df = df.copy()
    df[column] = df[column].replace(to_replace=to_replace, value=value, regex=regex)
    return df


def fill_missing_values(
    df: DataFrame,
    column: Optional[str] = None,
    method: str = "constant",
    value: Any = None,
) -> DataFrame:
    df = df.copy()
    if column:
        if method == "mean":
            df[column] = df[column].fillna(df[column].mean())
        elif method == "median":
            df[column] = df[column].fillna(df[column].median())
        elif method == "mode":
            df[column] = df[column].fillna(df[column].mode().iloc[0] if not df[column].mode().empty else value)
        else:
            df[column] = df[column].fillna(value)
    else:
        if method == "mean":
            return df.fillna(df.mean(numeric_only=True))
        if method == "median":
            return df.fillna(df.median(numeric_only=True))
        if method == "mode":
            return df.fillna(df.mode().iloc[0])
        return df.fillna(value)
    return df


def change_data_type(df: DataFrame, column: str, dtype: str) -> DataFrame:
    df = df.copy()
    if dtype == "datetime":
        df[column] = pd.to_datetime(df[column], errors="coerce")
    else:
        df[column] = df[column].astype(dtype, errors="ignore")
    return df


def split_column(df: DataFrame, column: str, separator: str, new_columns: List[str]) -> DataFrame:
    df = df.copy()
    split_data = df[column].astype(str).str.split(separator, expand=True)
    split_data.columns = new_columns[: split_data.shape[1]]
    for idx, name in enumerate(split_data.columns):
        df[name] = split_data.iloc[:, idx]
    return df


def merge_columns(df: DataFrame, columns: List[str], new_column: str, separator: str = " ") -> DataFrame:
    df = df.copy()
    df[new_column] = df[columns].astype(str).agg(separator.join, axis=1)
    return df


def trim_spaces(df: DataFrame, columns: Optional[List[str]] = None) -> DataFrame:
    df = df.copy()
    target = columns if columns else df.select_dtypes(include=[object]).columns.tolist()
    for col in target:
        df[col] = df[col].astype(str).str.strip()
    return df


def uppercase_columns(df: DataFrame, columns: Optional[List[str]] = None) -> DataFrame:
    df = df.copy()
    target = columns if columns else df.select_dtypes(include=[object]).columns.tolist()
    for col in target:
        df[col] = df[col].astype(str).str.upper()
    return df


def lowercase_columns(df: DataFrame, columns: Optional[List[str]] = None) -> DataFrame:
    df = df.copy()
    target = columns if columns else df.select_dtypes(include=[object]).columns.tolist()
    for col in target:
        df[col] = df[col].astype(str).str.lower()
    return df


def capitalize_columns(df: DataFrame, columns: Optional[List[str]] = None) -> DataFrame:
    df = df.copy()
    target = columns if columns else df.select_dtypes(include=[object]).columns.tolist()
    for col in target:
        df[col] = df[col].astype(str).str.title()
    return df


def sort_rows(df: DataFrame, by: List[str], ascending: bool = True) -> DataFrame:
    return df.sort_values(by=by, ascending=ascending)


def filter_rows(df: DataFrame, query: str) -> DataFrame:
    return df.query(query)


def group_by(
    df: DataFrame,
    by: List[str],
    aggregations: Dict[str, str],
    reset_index: bool = True,
) -> DataFrame:
    grouped = df.groupby(by).agg(aggregations)
    if reset_index:
        grouped = grouped.reset_index()
    return grouped


def pivot_columns(
    df: DataFrame,
    index: List[str],
    columns: str,
    values: str,
    aggfunc: str = "sum",
) -> DataFrame:
    return df.pivot_table(index=index, columns=columns, values=values, aggfunc=aggfunc).reset_index()


def unpivot_columns(df: DataFrame, id_vars: List[str], value_vars: List[str], var_name: str, value_name: str) -> DataFrame:
    return df.melt(id_vars=id_vars, value_vars=value_vars, var_name=var_name, value_name=value_name)


def merge_queries(df_left: DataFrame, df_right: DataFrame, on: Union[str, List[str]], how: str = "inner") -> DataFrame:
    return df_left.merge(df_right, on=on, how=how)


def append_queries(dfs: List[DataFrame]) -> DataFrame:
    return pd.concat(dfs, ignore_index=True, sort=False)


def main() -> None:
    sample = pd.DataFrame(
        {
            "Order ID": [1001, 1002, 1003, 1004],
            "Order Date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"],
            "Sales": [500, 700, 450, 620],
            "Region": ["North", "South", "East", "West"],
        }
    )
    log = TransformationLog()
    transformed = apply_transformation(sample, log, "change_data_type", column="Order Date", dtype="datetime")
    transformed = apply_transformation(transformed, log, "rename_columns", rename_map={"Order ID": "order_id"})
    print(transformed)
    print(log.get_steps())


if __name__ == "__main__":
    main()
