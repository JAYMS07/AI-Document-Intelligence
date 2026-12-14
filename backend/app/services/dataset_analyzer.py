
import json
from pathlib import Path

import pandas as pd


class DatasetAnalyzer:

    def load_dataframe(self, dataset_dir: Path, filename: str):
        """Load a processed dataset sheet from JSON."""

        file_path = dataset_dir / filename

        if not file_path.exists():
            raise FileNotFoundError("Dataset sheet not found.")

        dataframe = pd.read_json(file_path, orient="records")

        if dataframe.empty:
            raise ValueError("Dataset contains no records.")

        return dataframe

    def get_dataset_context(self, dataframe: pd.DataFrame):
        """Generate dataset information for AI analysis."""

        return {
            "total_rows": int(len(dataframe)),
            "total_columns": int(len(dataframe.columns)),
            "columns": [
                {
                    "name": str(column),
                    "data_type": str(dataframe[column].dtype),
                    "missing_values": int(dataframe[column].isna().sum())
                }
                for column in dataframe.columns
            ],
            "sample_data": json.loads(
                dataframe.head(10).to_json(
                    orient="records",
                    date_format="iso",
                    force_ascii=False
                )
            )
        }

    def analyze(self, dataframe: pd.DataFrame, operation: dict):
        """Perform explicitly allowed Pandas operations."""

        action = operation.get("action")

        if action == "count":
            return {
                "result": int(len(dataframe))
            }

        if action == "average":
            column = operation.get("column")

            if column not in dataframe.columns:
                raise ValueError("Column not found.")

            if not pd.api.types.is_numeric_dtype(dataframe[column]):
                raise ValueError("Average requires a numeric column.")

            return {
                "column": column,
                "result": float(dataframe[column].mean())
            }

        if action == "sum":
            column = operation.get("column")

            if column not in dataframe.columns:
                raise ValueError("Column not found.")

            if not pd.api.types.is_numeric_dtype(dataframe[column]):
                raise ValueError("Sum requires a numeric column.")

            return {
                "column": column,
                "result": float(dataframe[column].sum())
            }

        if action == "group_count":
            column = operation.get("column")

            if column not in dataframe.columns:
                raise ValueError("Column not found.")

            result = (
                dataframe[column]
                .value_counts(dropna=False)
                .head(100)
                .to_dict()
            )

            return {
                "column": column,
                "result": result
            }

        if action == "maximum":
            column = operation.get("column")

            if column not in dataframe.columns:
                raise ValueError("Column not found.")

            if not pd.api.types.is_numeric_dtype(dataframe[column]):
                raise ValueError("Maximum requires a numeric column.")

            return {
                "column": column,
                "result": float(dataframe[column].max())
            }

        if action == "minimum":
            column = operation.get("column")

            if column not in dataframe.columns:
                raise ValueError("Column not found.")

            if not pd.api.types.is_numeric_dtype(dataframe[column]):
                raise ValueError("Minimum requires a numeric column.")

            return {
                "column": column,
                "result": float(dataframe[column].min())
            }

        raise ValueError("Unsupported analysis operation.")


dataset_analyzer = DatasetAnalyzer()
