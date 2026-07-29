import pandas as pd
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from data.ingest import FileLike, append_datasets, infer_date_columns, load_dataset, normalize_columns, preview_dataset
from data.transform import TransformationLog, apply_transformation


@dataclass
class DataSourceInfo:
    name: str
    source_type: str
    rows: int
    columns: int
    preview: pd.DataFrame = field(default_factory=pd.DataFrame)


@dataclass
class AppState:
    """Holds the current Hermes-AI session state."""
    raw_datasets: List[pd.DataFrame] = field(default_factory=list)
    data_sources: List[DataSourceInfo] = field(default_factory=list)
    transformed_data: Optional[pd.DataFrame] = None
    transformation_log: TransformationLog = field(default_factory=TransformationLog)
    active_page: str = "Home"
    selected_visual: Optional[str] = None
    filters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    settings: Dict[str, Any] = field(default_factory=lambda: {
        "theme": "Dark",
        "language": "English",
        "default_export": "Excel",
        "ai_prompt_template": "Summarize the most important trends from the dataset.",
        "advanced_analytics": True,
    })

    def add_source(self, file: FileLike, name: Optional[str] = None) -> None:
        """Load a file and register it as a data source."""
        df = load_dataset(file)
        if df.empty:
            raise ValueError("The dataset is empty and cannot be imported.")
        df = normalize_columns(df)
        source_name = name or str(getattr(file, "name", file))
        preview = preview_dataset(df, max_rows=100)
        info = DataSourceInfo(
            name=source_name,
            source_type="Excel" if str(source_name).lower().endswith((".xls", ".xlsx")) else "CSV",
            rows=int(df.shape[0]),
            columns=int(df.shape[1]),
            preview=preview,
        )
        self.raw_datasets.append(df)
        self.data_sources.append(info)
        self._refresh_transformed_data()

    def append_source(self, file: FileLike, name: Optional[str] = None) -> None:
        """Append another dataset to the current raw sources."""
        df = load_dataset(file)
        df = normalize_columns(df)
        self.raw_datasets.append(df)
        source_name = name or str(getattr(file, "name", file))
        preview = preview_dataset(df, max_rows=100)
        self.data_sources.append(
            DataSourceInfo(
                name=source_name,
                source_type="Excel" if str(source_name).lower().endswith((".xls", ".xlsx")) else "CSV",
                rows=int(df.shape[0]),
                columns=int(df.shape[1]),
                preview=preview,
            )
        )
        self._refresh_transformed_data()

    def _refresh_transformed_data(self) -> None:
        """Sync the combined transformed data from raw sources."""
        if not self.raw_datasets:
            self.transformed_data = None
            return
        self.transformed_data = append_datasets(self.raw_datasets)
        self.metadata["date_columns"] = infer_date_columns(self.transformed_data)
        self.metadata["source_count"] = len(self.raw_datasets)

    def apply_step(self, operation: str, **params: Any) -> None:
        """Apply a Power Query transformation step to the transformed dataset."""
        if self.transformed_data is None:
            raise ValueError("No data is available to transform.")
        self.transformed_data = apply_transformation(self.transformed_data, self.transformation_log, operation, **params)
        self.metadata["last_step"] = operation
        self.metadata["step_count"] = len(self.transformation_log.steps)

    def undo_step(self) -> None:
        """Undo the last transformation step and restore the previous dataset state."""
        if not self.transformation_log.steps:
            return
        self.transformation_log.undo_last()
        self.transformed_data = self.raw_datasets[0].copy() if self.raw_datasets else None
        for step in self.transformation_log.steps:
            self.transformed_data = apply_transformation(self.transformed_data, self.transformation_log, step.operation, **step.parameters)
        self.metadata["step_count"] = len(self.transformation_log.steps)

    def reset_workflow(self) -> None:
        """Reset the imported data and transformation workflow."""
        self.raw_datasets.clear()
        self.data_sources.clear()
        self.transformed_data = None
        self.transformation_log.clear()
        self.filters.clear()
        self.selected_visual = None
        self.metadata.clear()
        self.settings = AppState().settings

    def get_active_preview(self, max_rows: int = 1000) -> Optional[pd.DataFrame]:
        """Return a preview of the current transformed dataset."""
        if self.transformed_data is None:
            return None
        return preview_dataset(self.transformed_data, max_rows=max_rows)

    def get_data_source_summary(self) -> List[Dict[str, Any]]:
        """Return a summary of loaded data sources."""
        return [
            {
                "name": source.name,
                "type": source.source_type,
                "rows": source.rows,
                "columns": source.columns,
            }
            for source in self.data_sources
        ]


def main() -> None:
    state = AppState()
    sample = pd.DataFrame(
        {"date": ["2025-01-01", "2025-01-02"], "sales": [120, 250], "region": ["North", "South"]}
    )
    state.raw_datasets.append(sample)
    state._refresh_transformed_data()
    print("Meta:", state.metadata)
    print("Preview:\n", state.get_active_preview())


if __name__ == "__main__":
    main()
