
import json
from pathlib import Path

import pandas as pd


# ==========================================
# STRUCTURED DATA PROCESSING
# ==========================================

def load_structured_file(file_path: Path, extension: str):
    """
    Load CSV or Excel data into Pandas DataFrames.

    Excel files may contain multiple sheets.
    """

    extension = extension.lower()

    if extension == ".csv":
        try:
            dataframe = pd.read_csv(file_path, encoding="utf-8-sig")
        except UnicodeDecodeError:
            dataframe = pd.read_csv(file_path, encoding="cp1252")

        return {"Sheet1": dataframe}

    if extension == ".xlsx":
        return pd.read_excel(
            file_path,
            sheet_name=None,
            engine="openpyxl"
        )

    raise ValueError("Unsupported structured file format.")


# ==========================================
# DATAFRAME SUMMARY
# ==========================================

def get_dataframe_summary(dataframe: pd.DataFrame):
    """Generate basic information about a dataset."""

    if dataframe.empty:
        raise ValueError("The uploaded dataset contains no data.")

    dataframe.columns = dataframe.columns.map(str)

    if dataframe.columns.duplicated().any():
        raise ValueError("Duplicate column names are not supported.")

    preview = dataframe.head(5).copy()

    preview = json.loads(
        preview.to_json(
            orient="records",
            date_format="iso",
            force_ascii=False
        )
    )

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
        "preview": preview
    }


# ==========================================
# SAVE STRUCTURED DATA
# ==========================================

def process_structured_file(
    file_path: Path,
    extension: str,
    output_dir: Path
):
    """
    Process CSV or Excel files and save their
    data separately as JSON.

    Returns metadata for every sheet.
    """

    sheets = load_structured_file(file_path, extension)

    output_dir.mkdir(parents=True, exist_ok=True)

    processed_sheets = []

    for sheet_name, dataframe in sheets.items():

        if dataframe.empty:
            continue

        dataframe = dataframe.copy()
        dataframe.columns = dataframe.columns.map(str)

        if dataframe.columns.duplicated().any():
            raise ValueError(
                f"Duplicate column names found in sheet: {sheet_name}"
            )

        safe_sheet_name = (
            "".join(
                character if character.isalnum() else "_"
                for character in str(sheet_name)
            )[:50]
            or "Sheet"
        )

        output_file = output_dir / f"{safe_sheet_name}.json"

        dataframe_json = dataframe.to_json(
            orient="records",
            date_format="iso",
            force_ascii=False
        )

        with output_file.open("w", encoding="utf-8") as file:
            file.write(dataframe_json)

        sheet_info = {
            "sheet_name": str(sheet_name),
            "data_filename": output_file.name,
            **get_dataframe_summary(dataframe)
        }

        processed_sheets.append(sheet_info)

    if not processed_sheets:
        raise ValueError("No usable data found in the uploaded file.")

    return {
        "total_sheets": len(processed_sheets),
        "sheets": processed_sheets
    }
