
import pandas as pd
import pytest

from src.processing import (
    load_data,
    validate_schema,
    validate_data,
    clean_data,
    generate_error_report,
)


@pytest.fixture
def sample_df():
    """Create a valid manufacturing dataset for testing."""

    data = {
        "Timestamp": [
            "2026-11-02 06:00:00",
            "2026-11-02 06:03:00",
            "2026-11-02 06:06:00",
        ],
        "Machine ID": [
            "MC-001",
            "MC-002",
            "MC-003",
        ],
        "Product ID": [
            "PRD-001",
            "PRD-001",
            "PRD-002",
        ],
        "Cycle Time": [50.0, 60.0, 70.0],
        "Production Status": [
            "Completed",
            "Completed",
            "Rejected",
        ],
        "Defect Count": [0, 0, 1],
        "Temperature": [40.0, 45.0, 50.0],
    }

    return pd.DataFrame(data)


def test_validate_schema_valid(sample_df):
    """Verify that a valid schema is accepted."""

    # Act
    result = validate_schema(sample_df)

    # Assert
    assert result is None


def test_validate_schema_missing_column(sample_df):
    """Verify that missing required columns are rejected."""

    # Arrange
    invalid_df = sample_df.drop(columns=["Temperature"])

    # Act and Assert
    with pytest.raises(ValueError, match="Temperature"):
        validate_schema(invalid_df)


def test_validate_data_valid_records(sample_df):
    """Verify that valid records contain no errors."""

    errors = validate_data(sample_df)

    assert errors.any(axis=1).sum() == 0


def test_invalid_timestamp(sample_df):
    """Verify that invalid timestamps are detected."""

    sample_df.loc[0, "Timestamp"] = "invalid_timestamp"

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_timestamp"]
    assert errors.any(axis=1).sum() == 1


def test_missing_machine_id(sample_df):
    """Verify that missing machine IDs are detected."""

    sample_df.loc[0, "Machine ID"] = None

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_machine_id"]


def test_missing_product_id(sample_df):
    """Verify that empty product IDs are detected."""

    sample_df.loc[0, "Product ID"] = ""

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_product_id"]


def test_negative_cycle_time(sample_df):
    """Verify that negative cycle times are rejected."""

    sample_df.loc[0, "Cycle Time"] = -5.0

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_cycle_time"]


def test_invalid_production_status(sample_df):
    """Verify that unknown production statuses are rejected."""

    sample_df.loc[0, "Production Status"] = "Unknown"

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_production_status"]


def test_negative_defect_count(sample_df):
    """Verify that negative defect counts are rejected."""

    sample_df.loc[0, "Defect Count"] = -1

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_defect_count"]


def test_missing_temperature(sample_df):
    """Verify that missing temperatures are detected."""

    sample_df.loc[0, "Temperature"] = float("nan")

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_temperature"]


def test_duplicate_record(sample_df):
    """Verify that duplicate records are detected."""

    duplicate_df = pd.concat(
        [sample_df, sample_df.iloc[[0]]],
        ignore_index=True,
    )

    errors = validate_data(duplicate_df)

    assert errors.loc[3, "duplicate_record"]
    assert not errors.loc[0, "duplicate_record"]
    assert errors["duplicate_record"].sum() == 1


def test_zero_cycle_time_downtime(sample_df):
    """Verify that zero cycle time is valid during downtime."""

    sample_df.loc[0, "Cycle Time"] = 0.0
    sample_df.loc[0, "Production Status"] = "Downtime"

    errors = validate_data(sample_df)

    assert not errors.loc[0, "invalid_cycle_time"]


def test_high_temperature_is_preserved(sample_df):
    """Verify that high temperatures are not rejected."""

    sample_df.loc[0, "Temperature"] = 145.0

    errors = validate_data(sample_df)

    clean_df = clean_data(sample_df, errors)

    assert not errors.loc[0, "invalid_temperature"]
    assert clean_df.loc[0, "Temperature"] == 145.0


def test_multiple_errors_in_one_record(sample_df):
    """Verify that multiple errors affect only one record."""

    sample_df.loc[0, "Cycle Time"] = -5.0
    sample_df.loc[0, "Defect Count"] = -1

    errors = validate_data(sample_df)

    assert errors.loc[0, "invalid_cycle_time"]
    assert errors.loc[0, "invalid_defect_count"]

    assert errors.sum().sum() == 2
    assert errors.any(axis=1).sum() == 1


def test_clean_data_removes_invalid_records(sample_df):
    """Verify that invalid records are excluded."""

    sample_df.loc[0, "Cycle Time"] = -5.0

    errors = validate_data(sample_df)
    clean_df = clean_data(sample_df, errors)

    assert len(clean_df) == 2
    assert 0 not in clean_df.index
    assert validate_data(clean_df).any(axis=1).sum() == 0


def test_clean_data_preserves_original_data(sample_df):
    """Verify that cleaning does not modify the input."""

    original_df = sample_df.copy(deep=True)

    errors = validate_data(sample_df)
    clean_data(sample_df, errors)

    pd.testing.assert_frame_equal(
        sample_df,
        original_df,
    )


def test_clean_data_normalizes_types(sample_df):
    """Verify that cleaned columns have expected types."""

    errors = validate_data(sample_df)
    clean_df = clean_data(sample_df, errors)

    assert pd.api.types.is_datetime64_any_dtype(
        clean_df["Timestamp"]
    )

    assert str(clean_df["Cycle Time"].dtype) == "float64"
    assert str(clean_df["Defect Count"].dtype) == "int64"
    assert str(clean_df["Temperature"].dtype) == "float64"


def test_error_report_contains_all_reasons(sample_df):
    """Verify that all validation errors are reported."""

    sample_df.loc[0, "Cycle Time"] = -5.0
    sample_df.loc[0, "Defect Count"] = -1

    errors = validate_data(sample_df)
    report = generate_error_report(sample_df, errors)

    assert len(report) == 1
    assert report.iloc[0]["Record Index"] == 0

    reasons = report.iloc[0]["Error Reasons"]

    assert "invalid_cycle_time" in reasons
    assert "invalid_defect_count" in reasons


def test_record_integrity(sample_df):
    """Verify that no records disappear during processing."""

    sample_df.loc[0, "Cycle Time"] = -5.0

    errors = validate_data(sample_df)

    clean_df = clean_data(sample_df, errors)
    report = generate_error_report(sample_df, errors)

    assert len(sample_df) == len(clean_df) + len(report)


def test_load_csv(sample_df, tmp_path):
    """Verify that CSV files can be loaded."""

    file_path = tmp_path / "sample.csv"

    sample_df.to_csv(file_path, index=False)

    result = load_data(file_path)

    assert len(result) == 3
    assert result.columns.tolist() == sample_df.columns.tolist()


def test_load_json(sample_df, tmp_path):
    """Verify that JSON files can be loaded."""

    file_path = tmp_path / "sample.json"

    sample_df.to_json(file_path, orient="records")

    result = load_data(file_path)

    assert len(result) == 3
    assert result.columns.tolist() == sample_df.columns.tolist()


def test_load_missing_file(tmp_path):
    """Verify that missing files raise an exception."""

    file_path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_data(file_path)


def test_load_unsupported_format(tmp_path):
    """Verify that unsupported formats are rejected."""

    file_path = tmp_path / "sample.txt"
    file_path.write_text("Invalid file format")

    with pytest.raises(ValueError, match="Unsupported"):
        load_data(file_path)
