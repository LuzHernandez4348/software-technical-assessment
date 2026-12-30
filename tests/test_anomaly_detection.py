
import json

import numpy as np
import pandas as pd
import pytest

from src.anomaly_detection import (
    prepare_anomaly_data,
    predict_anomalies,
    generate_anomaly_report,
    calculate_anomaly_summary,
    run_anomaly_detection,
)


@pytest.fixture
def sample_df():
    """Create controlled manufacturing data for anomaly testing."""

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

    return df


@pytest.fixture
def prediction_sample():
    """Create controlled predictions for report testing."""

    return pd.DataFrame({
        "Machine ID": [
            "MC-001",
            "MC-001",
            "MC-002",
            "MC-002",
        ],
        "Anomaly Prediction": [1, -1, 1, -1],
        "Anomaly Score": [-1.0, -2.0, -1.1, -3.0],
        "Is Anomaly": [False, True, False, True],
    })


def test_prepare_anomaly_data(sample_df):

    sample_df.loc[0, "Production Status"] = "Downtime"
    sample_df.loc[1, "Production Status"] = "Rejected"

    result = prepare_anomaly_data(sample_df)

    assert len(result) == 199
    assert 0 not in result.index
    assert result.loc[1, "Production Status"] == "Rejected"


def test_predict_anomalies_valid_predictions(sample_df):

    result = predict_anomalies(sample_df)

    assert len(result) == len(sample_df)

    assert set(result["Anomaly Prediction"]) == {-1, 1}

    assert np.isfinite(result["Anomaly Score"]).all()

    expected = result["Anomaly Prediction"] == -1

    assert result["Is Anomaly"].equals(expected)


def test_predict_anomalies_invalid_contamination(sample_df):

    with pytest.raises(ValueError, match="Contamination"):

        predict_anomalies(
            sample_df,
            contamination=0,
        )


def test_predict_anomalies_insufficient_records(sample_df):

    with pytest.raises(ValueError, match="Insufficient"):

        predict_anomalies(sample_df.head(20))


def test_model_reproducibility(sample_df):

    result_a = predict_anomalies(sample_df)
    result_b = predict_anomalies(sample_df)

    pd.testing.assert_series_equal(
        result_a["Anomaly Prediction"],
        result_b["Anomaly Prediction"],
    )

    pd.testing.assert_series_equal(
        result_a["Anomaly Score"],
        result_b["Anomaly Score"],
    )


def test_generate_anomaly_report(prediction_sample):

    report = generate_anomaly_report(prediction_sample)

    assert len(report) == 2

    assert report["Record Index"].tolist() == [3, 1]

    assert report["Record Index"].is_unique

    assert report["Is Anomaly"].all()


def test_calculate_anomaly_summary(prediction_sample):

    summary = calculate_anomaly_summary(prediction_sample)

    assert summary["analyzed_records"] == 4
    assert summary["normal_records"] == 2
    assert summary["anomaly_count"] == 2
    assert summary["anomaly_rate"] == pytest.approx(50.0)

    assert summary["anomalies_by_machine"] == {
        "MC-001": 1,
        "MC-002": 1,
    }


def test_run_anomaly_detection(sample_df):

    report, summary = run_anomaly_detection(sample_df)

    assert summary["status"] == "completed"
    assert summary["analyzed_records"] == 200
    assert summary["anomaly_count"] == 2
    assert summary["normal_records"] == 198
    assert summary["anomaly_rate"] == pytest.approx(1.0)

    assert {198, 199}.issubset(
        set(report["Record Index"])
    )

    assert summary["anomaly_count"] == len(report)

    configuration = summary["model_configuration"]

    assert configuration["algorithm"] == "Local Outlier Factor"
    assert configuration["n_neighbors"] == 20
    assert configuration["contamination"] == 0.01
    assert configuration["scaling"] == "StandardScaler"


def test_run_anomaly_detection_small_dataset(sample_df):

    report, summary = run_anomaly_detection(
        sample_df.head(5)
    )

    assert report.empty
    assert summary["status"] == "skipped"
    assert summary["available_records"] == 5
    assert summary["analyzed_records"] == 0
    assert summary["anomaly_rate"] is None


def test_run_anomaly_detection_all_downtime(sample_df):

    sample_df["Production Status"] = "Downtime"

    report, summary = run_anomaly_detection(sample_df)

    assert report.empty
    assert summary["status"] == "skipped"
    assert summary["available_records"] == 0
    assert summary["analyzed_records"] == 0


def test_input_integrity_and_serialization(sample_df):

    original_df = sample_df.copy(deep=True)

    report, summary = run_anomaly_detection(sample_df)

    pd.testing.assert_frame_equal(
        sample_df,
        original_df,
    )

    json_text = json.dumps(
        summary,
        allow_nan=False,
    )

    assert json.loads(json_text) == summary
