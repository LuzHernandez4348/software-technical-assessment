
import pandas as pd
import pytest

from src.processing import (
    validate_data,
    clean_data,
)

from src.analytics import (
    calculate_total_records,
    calculate_average_cycle_time,
    calculate_total_defects,
    calculate_production_by_machine,
    calculate_error_rate,
    calculate_operational_cycle_time,
    calculate_status_distribution,
    calculate_operational_production,
    calculate_metrics,
)


@pytest.fixture
def sample_df():
    """Create manufacturing records for analytics testing."""

    data = {
        "Timestamp": [
            "2026-11-02 06:00:00",
            "2026-11-02 06:03:00",
            "2026-11-02 06:06:00",
            "2026-11-02 06:09:00",
            "2026-11-02 06:12:00",
        ],
        "Machine ID": [
            "MC-001",
            "MC-001",
            "MC-002",
            "MC-002",
            "MC-003",
        ],
        "Product ID": ["PRD-001"] * 5,
        "Cycle Time": [50.0, 60.0, 70.0, 0.0, -5.0],
        "Production Status": [
            "Completed",
            "Completed",
            "Rejected",
            "Downtime",
            "Completed",
        ],
        "Defect Count": [0, 0, 2, 0, 0],
        "Temperature": [40.0, 45.0, 50.0, 42.0, 43.0],
    }

    return pd.DataFrame(data)


@pytest.fixture
def processed_data(sample_df):
    """Prepare validated and cleaned manufacturing data."""

    errors = validate_data(sample_df)
    clean_df = clean_data(sample_df, errors)

    return sample_df, clean_df, errors


def test_calculate_total_records(sample_df):
    """Verify the total number of input records."""

    result = calculate_total_records(sample_df)

    assert result == 5


def test_calculate_average_cycle_time(processed_data):
    """Verify the average cycle time of valid records."""

    df, clean_df, errors = processed_data

    result = calculate_average_cycle_time(clean_df)

    assert result == pytest.approx(45.0)


def test_calculate_total_defects(processed_data):
    """Verify the total number of defects."""

    df, clean_df, errors = processed_data

    result = calculate_total_defects(clean_df)

    assert result == 2


def test_calculate_production_by_machine(processed_data):
    """Verify production counts by machine."""

    df, clean_df, errors = processed_data

    result = calculate_production_by_machine(clean_df)

    expected = {
        "MC-001": 2,
        "MC-002": 2,
    }

    assert result == expected


def test_calculate_error_rate(processed_data):
    """Verify the percentage of invalid records."""

    df, clean_df, errors = processed_data

    result = calculate_error_rate(errors)

    assert result == pytest.approx(20.0)


def test_calculate_operational_cycle_time(processed_data):
    """Verify cycle time excluding downtime records."""

    df, clean_df, errors = processed_data

    result = calculate_operational_cycle_time(clean_df)

    assert result == pytest.approx(60.0)


def test_calculate_status_distribution(processed_data):
    """Verify the distribution of production statuses."""

    df, clean_df, errors = processed_data

    result = calculate_status_distribution(clean_df)

    expected = {
        "Completed": 2,
        "Rejected": 1,
        "Downtime": 1,
    }

    assert result == expected


def test_calculate_operational_production(processed_data):
    """Verify production counts excluding downtime."""

    df, clean_df, errors = processed_data

    result = calculate_operational_production(clean_df)

    expected = {
        "MC-001": 2,
        "MC-002": 1,
    }

    assert result == expected


def test_average_cycle_time_empty_dataset(sample_df):
    """Verify average cycle time with no records."""

    empty_df = sample_df.iloc[0:0].copy()

    result = calculate_average_cycle_time(empty_df)

    assert result is None


def test_error_rate_empty_dataset(sample_df):
    """Verify error rate with no input records."""

    empty_df = sample_df.iloc[0:0].copy()

    errors = validate_data(empty_df)

    result = calculate_error_rate(errors)

    assert result is None


def test_error_rate_all_invalid(sample_df):
    """Verify error rate when all records are invalid."""

    sample_df["Cycle Time"] = -5.0

    errors = validate_data(sample_df)

    result = calculate_error_rate(errors)

    assert result == pytest.approx(100.0)


def test_error_rate_multiple_errors(sample_df):
    """Verify that multiple errors are not double-counted."""

    sample_df.loc[4, "Defect Count"] = -1

    errors = validate_data(sample_df)

    result = calculate_error_rate(errors)

    assert result == pytest.approx(20.0)


def test_operational_cycle_time_all_downtime(sample_df):
    """Verify cycle time when no operational records exist."""

    sample_df["Production Status"] = "Downtime"
    sample_df["Cycle Time"] = 0.0

    result = calculate_operational_cycle_time(sample_df)

    assert result is None



def test_calculate_metrics(processed_data):
    """Verify the complete analytics output."""

    df, clean_df, errors = processed_data

    metrics = calculate_metrics(df, clean_df, errors)

    assert metrics["total_records"] == 5
    assert metrics["valid_records"] == 4
    assert metrics["invalid_records"] == 1
    assert metrics["error_rate"] == pytest.approx(20.0)

    assert metrics["average_cycle_time"] == pytest.approx(45.0)

    assert metrics[
        "average_operational_cycle_time"
    ] == pytest.approx(60.0)

    assert metrics["total_defects"] == 2

    assert metrics["production_count_by_machine"] == {
        "MC-001": 2,
        "MC-002": 2,
    }

    assert metrics["operational_production_by_machine"] == {
        "MC-001": 2,
        "MC-002": 1,
    }

    assert metrics["production_status_distribution"] == {
        "Completed": 2,
        "Rejected": 1,
        "Downtime": 1,
    }


def test_metrics_integrity(processed_data):
    """Verify consistency between calculated metrics."""

    df, clean_df, errors = processed_data

    metrics = calculate_metrics(df, clean_df, errors)

    assert metrics["total_records"] == (
        metrics["valid_records"]
        + metrics["invalid_records"]
    )

    assert sum(
        metrics["production_count_by_machine"].values()
    ) == metrics["valid_records"]

    assert sum(
        metrics["production_status_distribution"].values()
    ) == metrics["valid_records"]
