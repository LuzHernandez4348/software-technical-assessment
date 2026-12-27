import pandas as pd


def calculate_total_records(df: pd.DataFrame) -> int:
    """Calculate the total number of input records."""

    return len(df)



def calculate_average_cycle_time(
    clean_df: pd.DataFrame,
) -> float | None:
    """Calculate the average cycle time of valid records."""

    if clean_df.empty:
        return None

    average = clean_df["Cycle Time"].mean()

    return round(float(average), 2)



def calculate_total_defects(
    clean_df: pd.DataFrame,
) -> int:
    """Calculate the total number of defects."""

    total_defects = clean_df["Defect Count"].sum()

    return int(total_defects)



def calculate_production_by_machine(
    clean_df: pd.DataFrame,
) -> dict[str, int]:
    """Count valid production records by machine."""

    machine_counts = (
        clean_df.groupby("Machine ID")
        .size()
        .sort_index()
    )

    production = {}

    for machine_id, count in machine_counts.items():
        production[str(machine_id)] = int(count)

    return production



def calculate_error_rate(
    errors: pd.DataFrame,
) -> float | None:
    """Calculate the percentage of records with errors."""

    total_records = len(errors)

    if total_records == 0:
        return None

    invalid_records = errors.any(axis=1).sum()

    error_rate = (
        invalid_records / total_records
    ) * 100

    return round(float(error_rate), 2)


def calculate_operational_cycle_time(
    clean_df: pd.DataFrame,
) -> float | None:
    """Calculate average cycle time excluding downtime."""

    operational_df = clean_df.loc[
        clean_df["Production Status"] != "Downtime"
    ]

    return calculate_average_cycle_time(operational_df)



def calculate_status_distribution(
    clean_df: pd.DataFrame,
) -> dict[str, int]:
    """Count valid records by production status."""

    distribution = {}

    for status in ["Completed", "Rejected", "Downtime"]:

        count = (
            clean_df["Production Status"] == status
        ).sum()

        distribution[status] = int(count)

    return distribution


def calculate_operational_production(
    clean_df: pd.DataFrame,
) -> dict[str, int]:
    """Count completed and rejected records by machine."""

    operational_df = clean_df.loc[
        clean_df["Production Status"].isin(
            ["Completed", "Rejected"]
        )
    ]

    return calculate_production_by_machine(
        operational_df
    )



def calculate_metrics(
    df: pd.DataFrame,
    clean_df: pd.DataFrame,
    errors: pd.DataFrame,
) -> dict:
    """Generate manufacturing and data quality metrics."""

    metrics = {
        "total_records": calculate_total_records(df),

        "valid_records": len(clean_df),

        "invalid_records": int(
            errors.any(axis=1).sum()
        ),

        "error_rate": calculate_error_rate(errors),

        "average_cycle_time":
            calculate_average_cycle_time(clean_df),

        "average_operational_cycle_time":
            calculate_operational_cycle_time(clean_df),

        "total_defects":
            calculate_total_defects(clean_df),

        "production_count_by_machine":
            calculate_production_by_machine(clean_df),

        "operational_production_by_machine":
            calculate_operational_production(clean_df),

        "production_status_distribution":
            calculate_status_distribution(clean_df),
    }

    return metrics
