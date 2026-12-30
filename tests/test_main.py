
import json
import subprocess
import sys

import pandas as pd
import pytest

from src.main import run_pipeline


@pytest.fixture
def input_file(tmp_path):
    """Create a controlled manufacturing input file."""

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
        "Product ID": ["PRD-001"] * 3,
        "Cycle Time": [50.0, 60.0, -5.0],
        "Production Status": ["Completed"] * 3,
        "Defect Count": [0, 1, 0],
        "Temperature": [40.0, 45.0, 50.0],
    }

    df = pd.DataFrame(data)

    file_path = tmp_path / "input.csv"

    df.to_csv(file_path, index=False)

    return file_path


def test_pipeline_generates_reports(input_file, tmp_path):
    """Verify that only the expected reports are generated."""

    output_dir = tmp_path / "reports"

    run_pipeline(input_file, output_dir)

    generated_files = set()

    for file in output_dir.iterdir():
        generated_files.add(file.name)

    assert generated_files == {
        "results.json",
        "anomaly_report.csv",
    }


def test_pipeline_metrics(input_file, tmp_path):
    """Verify manufacturing metrics and validation results."""

    results = run_pipeline(
        input_file,
        tmp_path / "reports",
    )

    metrics = results["metrics"]

    assert metrics["total_records"] == 3
    assert metrics["valid_records"] == 2
    assert metrics["invalid_records"] == 1
    assert metrics["error_rate"] == pytest.approx(33.33)
    assert metrics["average_cycle_time"] == pytest.approx(55.0)
    assert metrics["total_defects"] == 1

    assert results["validation_summary"]["invalid_cycle_time"] == 1


def test_pipeline_json_content(input_file, tmp_path):
    """Verify that the JSON file matches the returned results."""

    output_dir = tmp_path / "reports"

    results = run_pipeline(input_file, output_dir)

    with (output_dir / "results.json").open(
        encoding="utf-8"
    ) as file:

        saved_results = json.load(file)

    assert saved_results == results


def test_pipeline_preserves_input(input_file, tmp_path):
    """Verify that the original input file is not modified."""

    original_content = input_file.read_bytes()

    run_pipeline(
        input_file,
        tmp_path / "reports",
    )

    assert input_file.read_bytes() == original_content


def test_cli_help():
    """Verify that the help command works."""

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.main",
            "--help",
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "--input" in result.stdout
    assert "--output" in result.stdout


def test_cli_missing_input(tmp_path):
    """Verify the exit code for a missing input file."""

    missing_file = tmp_path / "missing.csv"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.main",
            "--input",
            str(missing_file),
            "--output",
            str(tmp_path / "reports"),
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert "[ERROR]" in result.stdout


def test_cli_success(input_file, tmp_path):
    """Verify successful execution through the CLI."""

    output_dir = tmp_path / "reports"

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.main",
            "--input",
            str(input_file),
            "--output",
            str(output_dir),
        ],
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert "[SUCCESS]" in result.stdout
    assert (output_dir / "results.json").is_file()
    assert (output_dir / "anomaly_report.csv").is_file()


def test_pipeline_insufficient_ml_data(input_file, tmp_path):
    """Verify that insufficient ML data is handled correctly."""

    output_dir = tmp_path / "reports"

    results = run_pipeline(input_file, output_dir)

    summary = results["anomaly_detection"]

    assert summary["status"] == "skipped"
    assert summary["available_records"] == 2
    assert summary["analyzed_records"] == 0
    assert summary["anomaly_rate"] is None

    assert results["metrics"]["valid_records"] == 2

    report = pd.read_csv(
        output_dir / "anomaly_report.csv"
    )

    assert report.empty

    assert "Record Index" in report.columns
    assert "Anomaly Prediction" in report.columns
    assert "Anomaly Score" in report.columns
    assert "Is Anomaly" in report.columns


def test_pipeline_prevents_input_overwrite(input_file, tmp_path):
    """Verify that generated reports cannot overwrite input data."""

    protected_file = tmp_path / "anomaly_report.csv"

    protected_file.write_bytes(
        input_file.read_bytes()
    )

    original_content = protected_file.read_bytes()

    with pytest.raises(ValueError, match="overwrite"):

        run_pipeline(
            protected_file,
            tmp_path,
        )

    assert protected_file.read_bytes() == original_content


def test_pipeline_complete_anomaly_detection(tmp_path):
    """Verify the complete pipeline using controlled synthetic data."""

    records = []

    for index in range(200):

        record = {
            "Timestamp": (
                pd.Timestamp("2026-11-02 06:00:00")
                + pd.Timedelta(minutes=index * 3)
            ),
            "Machine ID": "MC-001",
            "Product ID": "PRD-001",
            "Cycle Time": 55.0 + index % 10,
            "Production Status": "Completed",
            "Defect Count": 0,
            "Temperature": 40.0 + index % 10,
        }

        records.append(record)

    df = pd.DataFrame(records)

    df.loc[198, "Temperature"] = 145.0
    df.loc[199, "Temperature"] = 150.0

    input_path = tmp_path / "manufacturing.csv"

    df.to_csv(input_path, index=False)

    output_dir = tmp_path / "reports"

    results = run_pipeline(input_path, output_dir)

    metrics = results["metrics"]

    assert metrics["total_records"] == 200
    assert metrics["valid_records"] == 200
    assert metrics["invalid_records"] == 0
    assert metrics["error_rate"] == 0.0
    assert metrics["average_cycle_time"] == 59.5
    assert metrics["total_defects"] == 0

    summary = results["anomaly_detection"]

    assert summary["status"] == "completed"
    assert summary["analyzed_records"] == 200
    assert summary["normal_records"] == 198
    assert summary["anomaly_count"] == 2
    assert summary["anomaly_rate"] == pytest.approx(1.0)

    report = pd.read_csv(
        output_dir / "anomaly_report.csv"
    )

    assert len(report) == summary["anomaly_count"]

    assert {198, 199}.issubset(
        set(report["Record Index"])
    )

    assert report["Record Index"].is_unique

    assert report["Anomaly Score"].is_monotonic_increasing



def test_pipeline_json_input(input_file, tmp_path):
    """Verify that JSON input is processed correctly."""

    df = pd.read_csv(input_file)

    json_path = tmp_path / "manufacturing.json"

    df.to_json(
        json_path,
        orient="records",
    )

    results = run_pipeline(
        json_path,
        tmp_path / "reports",
    )

    metrics = results["metrics"]

    assert metrics["total_records"] == 3
    assert metrics["valid_records"] == 2
    assert metrics["invalid_records"] == 1
    assert metrics["average_cycle_time"] == 55.0
    assert metrics["total_defects"] == 1
