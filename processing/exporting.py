
from pathlib import Path

import pandas as pd

from config.settings import CSV_FILE, EXCEL_FILE


def export_to_csv(
    df: pd.DataFrame,
    output_path: Path = CSV_FILE,
) -> Path:
    """Export the complete analytical dataset to CSV."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig",
        date_format="%Y-%m-%d",
    )

    return output_path


def export_to_excel(
    df: pd.DataFrame,
    output_path: Path = EXCEL_FILE,
) -> Path:
    """Export analytical datasets to an Excel workbook."""

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    datasets = {
        "Full Dataset": df,
        "Market Analysis": df.loc[
            df["is_analysis_ready"]
        ],
        "Regression Dataset": df.loc[
            df["is_regression_ready"]
        ],
    }

    with pd.ExcelWriter(
        output_path,
        engine="openpyxl",
        date_format="YYYY-MM-DD",
        datetime_format="YYYY-MM-DD",
    ) as writer:

        for sheet_name, dataset in datasets.items():

            dataset.to_excel(
                writer,
                sheet_name=sheet_name,
                index=False,
            )

            worksheet = writer.sheets[sheet_name]

            worksheet.freeze_panes = "A2"
            worksheet.auto_filter.ref = worksheet.dimensions

            # Preserve scraped text as text, not formulas.
            for row in worksheet.iter_rows():
                for cell in row:
                    if cell.data_type == "f":
                        cell.data_type = "s"

    return output_path
