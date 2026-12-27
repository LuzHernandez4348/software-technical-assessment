
from pathlib import Path

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = [
    "Timestamp",
    "Machine ID",
    "Product ID",
    "Cycle Time",
    "Production Status",
    "Defect Count",
    "Temperature",
]

VALID_STATUSES = {
    "Completed",
    "Rejected",
    "Downtime",
}


def load_data(file_path: str | Path) -> pd.DataFrame:
    """Load manufacturing records from a CSV or JSON file."""

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Input file not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension == ".csv":
        return pd.read_csv(file_path)

    if extension == ".json":
        return pd.read_json(file_path)

    raise ValueError(
        f"Unsupported file format: {extension}"
    )


def validate_schema(df: pd.DataFrame) -> None:
    """Ensure that all required columns are present."""

    missing_columns = []

    for column in REQUIRED_COLUMNS:
        if column not in df.columns:
            missing_columns.append(column)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )


def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Identify invalid records using data quality rules."""

    validate_schema(df)

    timestamps = pd.to_datetime(
        df["Timestamp"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce",
    )

    cycle_time = pd.to_numeric(
        df["Cycle Time"], errors="coerce"
    )

    defect_count = pd.to_numeric(
        df["Defect Count"], errors="coerce"
    )

    temperature = pd.to_numeric(
        df["Temperature"], errors="coerce"
    )

    errors = pd.DataFrame(index=df.index)

    # R01: Invalid or missing timestamp
    errors["invalid_timestamp"] = timestamps.isna()

    # R02: Missing or empty machine ID
    errors["invalid_machine_id"] = (
        df["Machine ID"].isna()
        | df["Machine ID"].astype("string").str.strip().eq("")
    ).fillna(True)

    # R03: Missing or empty product ID
    errors["invalid_product_id"] = (
        df["Product ID"].isna()
        | df["Product ID"].astype("string").str.strip().eq("")
    ).fillna(True)

    # R04: Invalid cycle time
    errors["invalid_cycle_time"] = (
        cycle_time.isna()
        | ~np.isfinite(cycle_time)
        | (cycle_time < 0)
    ).fillna(True)

    # R05: Invalid production status
    errors["invalid_production_status"] = (
        ~df["Production Status"].isin(VALID_STATUSES)
    )

    # R06: Invalid defect count
    errors["invalid_defect_count"] = (
        defect_count.isna()
        | ~np.isfinite(defect_count)
        | (defect_count < 0)
        | (defect_count % 1 != 0)
    ).fillna(True)

    # R07: Invalid temperature
    errors["invalid_temperature"] = (
        temperature.isna()
        | ~np.isfinite(temperature)
    ).fillna(True)

    # R08: Duplicate record
    errors["duplicate_record"] = df.duplicated(
        keep="first"
    )

    return errors



def clean_data(
    df: pd.DataFrame,
    errors: pd.DataFrame,
) -> pd.DataFrame:
    """Remove invalid records and normalize data types."""

    invalid_rows = errors.any(axis=1)

    clean_df = df.loc[~invalid_rows].copy()

    # Convert timestamps to datetime
    clean_df["Timestamp"] = pd.to_datetime(
        clean_df["Timestamp"],
        format="%Y-%m-%d %H:%M:%S",
    )

    # Normalize text columns
    text_columns = [
        "Machine ID",
        "Product ID",
        "Production Status",
    ]

    for column in text_columns:
        clean_df[column] = (
            clean_df[column].astype("string").str.strip()
        )

    # Normalize numeric columns
    clean_df["Cycle Time"] = pd.to_numeric(
        clean_df["Cycle Time"]
    ).astype("float64")

    clean_df["Defect Count"] = pd.to_numeric(
        clean_df["Defect Count"]
    ).astype("int64")

    clean_df["Temperature"] = pd.to_numeric(
        clean_df["Temperature"]
    ).astype("float64")

    return clean_df



def generate_error_report(
    df: pd.DataFrame,
    errors: pd.DataFrame,
) -> pd.DataFrame:
    """Generate a traceable report of invalid records."""

    invalid_rows = errors.any(axis=1)

    error_report = df.loc[invalid_rows].copy()

    error_report.insert(
        0,
        "Record Index",
        error_report.index,
    )

    error_reasons = []

    for index in error_report.index:

        reasons = []

        for rule in errors.columns:
            if errors.loc[index, rule]:
                reasons.append(rule)

        error_reasons.append(", ".join(reasons))

    error_report["Error Reasons"] = error_reasons

    return error_report
 
