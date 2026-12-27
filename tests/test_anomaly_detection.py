
import json

import pandas as pd
import pytest

from src.anomaly_detection import (
    prepare_anomaly_data,
    train_anomaly_model,
    predict_anomalies,
    generate_anomaly_report,
    calculate_anomaly_summary,
    calculate_temperature_bounds,
    detect_temperature_outliers,
    combine_anomaly_detections,
    generate_hybrid_report,
    calculate_hybrid_summary,
    run_anomaly_detection,
)


@pytest.fixture
def sample_df():
    """Create controlled manufacturing data for ML testing."""

    records = []

    for index in range(100):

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

    df.loc[98, "Temperature"] = 145.0

    df.loc[99, "Temperature"] = 150.0

    return df



@pytest.fixture
def prediction_sample():
    """Create controlled detection combinations."""

    data = {
        "Machine ID": [
            "MC-001",
            "MC-001",
            "MC-002",
            "MC-002",
        ],
        "Temperature": [
            45.0,
            45.0,
            145.0,
            150.0,
        ],
        "Is Anomaly": [
            False,
            True,
            False,
            True,
        ],
        "Anomaly Score": [
            0.10,
            -0.10,
            0.05,
            -0.20,
        ],
    }

    return pd.DataFrame(data)



def test_prepare_anomaly_data_excludes_downtime(sample_df):

    sample_df.loc[0, "Production Status"] = "Downtime"

    result = prepare_anomaly_data(sample_df)

    assert len(result) == 99

    assert 0 not in result.index

    assert "Downtime" not in result["Production Status"].values


def test_prepare_anomaly_data_preserves_rejected(sample_df):

    sample_df.loc[0, "Production Status"] = "Rejected"

    result = prepare_anomaly_data(sample_df)

    assert len(result) == 100

    assert result.loc[0, "Production Status"] == "Rejected"


def test_train_anomaly_model_configuration(sample_df):

    model = train_anomaly_model(sample_df)

    assert len(model.estimators_) == 100

    assert model.random_state == 42

    assert model.contamination == 0.01

    assert list(model.feature_names_in_) == [
        "Cycle Time",
        "Defect Count",
        "Temperature",
    ]


def test_train_anomaly_model_invalid_contamination(sample_df):

    with pytest.raises(ValueError, match="Contamination"):

        train_anomaly_model(
            sample_df,
            contamination=0,
        )


def test_train_anomaly_model_insufficient_records(sample_df):

    small_df = sample_df.head(5)

    with pytest.raises(ValueError, match="Insufficient"):

        train_anomaly_model(small_df)

#pruebas de predicción

def test_predict_anomalies_valid_predictions(sample_df):

    model = train_anomaly_model(sample_df)

    result = predict_anomalies(model, sample_df)

    assert len(result) == len(sample_df)

    assert set(result["Anomaly Prediction"]).issubset(
        {-1, 1}
    )


def test_predict_anomalies_score_consistency(sample_df):

    model = train_anomaly_model(sample_df)

    result = predict_anomalies(model, sample_df)

    expected = result["Anomaly Score"] < 0

    assert result["Is Anomaly"].equals(expected)


def test_model_reproducibility(sample_df):

    model_a = train_anomaly_model(sample_df)

    model_b = train_anomaly_model(sample_df)

    result_a = predict_anomalies(model_a, sample_df)

    result_b = predict_anomalies(model_b, sample_df)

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

    assert report["Is Anomaly"].all()


def test_calculate_anomaly_summary(prediction_sample):

    summary = calculate_anomaly_summary(
        prediction_sample
    )

    assert summary["analyzed_records"] == 4

    assert summary["normal_records"] == 2

    assert summary["anomaly_count"] == 2

    assert summary["anomaly_rate"] == pytest.approx(50.0)



def test_calculate_temperature_bounds():

    df = pd.DataFrame({
        "Temperature": [
            10.0,
            20.0,
            30.0,
            40.0,
            50.0,
        ],
    })

    bounds = calculate_temperature_bounds(df)

    assert bounds["q1"] == pytest.approx(20.0)

    assert bounds["q3"] == pytest.approx(40.0)

    assert bounds["iqr"] == pytest.approx(20.0)

    assert bounds["lower_bound"] == pytest.approx(-40.0)

    assert bounds["upper_bound"] == pytest.approx(100.0)


def test_calculate_temperature_bounds_invalid_multiplier(sample_df):

    with pytest.raises(ValueError, match="multiplier"):

        calculate_temperature_bounds(
            sample_df,
            multiplier=0,
        )


def test_calculate_temperature_bounds_empty_dataset(sample_df):

    empty_df = sample_df.iloc[0:0]

    with pytest.raises(ValueError, match="empty"):

        calculate_temperature_bounds(empty_df)


def test_detect_temperature_outliers(prediction_sample):

    bounds = {
        "lower_bound": 20.0,
        "upper_bound": 80.0,
    }

    result = detect_temperature_outliers(
        prediction_sample,
        bounds,
    )

    assert result["Temperature Outlier"].tolist() == [
        False,
        False,
        True,
        True,
    ]


def test_temperature_outlier_boundary_values():

    df = pd.DataFrame({
        "Temperature": [
            19.99,
            20.0,
            80.0,
            80.01,
        ],
    })

    bounds = {
        "lower_bound": 20.0,
        "upper_bound": 80.0,
    }

    result = detect_temperature_outliers(df, bounds)

    assert result["Temperature Outlier"].tolist() == [
        True,
        False,
        False,
        True,
    ]


def test_combine_anomaly_detections(prediction_sample):

    prediction_sample["Temperature Outlier"] = [
        False,
        False,
        True,
        True,
    ]

    result = combine_anomaly_detections(
        prediction_sample
    )

    assert result["Hybrid Anomaly"].tolist() == [
        False,
        True,
        True,
        True,
    ]

    assert result["Detection Method"].tolist() == [
        "None",
        "Isolation Forest",
        "Temperature IQR",
        "Both",
    ]


def test_generate_hybrid_report_unique_alerts(prediction_sample):

    prediction_sample["Temperature Outlier"] = [
        False,
        False,
        True,
        True,
    ]

    hybrid_df = combine_anomaly_detections(
        prediction_sample
    )

    report = generate_hybrid_report(hybrid_df)

    assert len(report) == 3

    assert report["Record Index"].is_unique

    assert report["Hybrid Anomaly"].all()


def test_calculate_hybrid_summary(prediction_sample):

    bounds = {
        "lower_bound": 20.0,
        "upper_bound": 80.0,
    }

    statistical_df = detect_temperature_outliers(
        prediction_sample,
        bounds,
    )

    hybrid_df = combine_anomaly_detections(
        statistical_df
    )

    summary = calculate_hybrid_summary(
        hybrid_df,
        bounds,
    )

    assert summary["analyzed_records"] == 4

    assert summary["normal_records"] == 1

    assert summary["ml_anomalies"] == 2

    assert summary["temperature_outliers"] == 2

    assert summary["detected_by_both"] == 1

    assert summary["ml_only"] == 1

    assert summary["iqr_only"] == 1

    assert summary["hybrid_anomalies"] == 3

    assert summary["hybrid_anomaly_rate"] == pytest.approx(75.0)

    assert summary["anomalies_by_machine"] == {
        "MC-001": 1,
        "MC-002": 2,
    }



def test_run_anomaly_detection_extreme_temperatures(sample_df):

    report, summary = run_anomaly_detection(sample_df)

    assert summary["status"] == "completed"

    assert summary["analyzed_records"] == 100

    assert summary["temperature_outliers"] == 2

    assert {98, 99}.issubset(
        set(report["Record Index"])
    )

    assert summary["hybrid_anomalies"] == len(report)


def test_run_anomaly_detection_small_dataset(sample_df):

    small_df = sample_df.head(5)

    report, summary = run_anomaly_detection(small_df)

    assert report.empty

    assert summary["status"] == "skipped"

    assert summary["available_records"] == 5

    assert summary["analyzed_records"] == 0

    assert summary["hybrid_anomaly_rate"] is None


def test_run_anomaly_detection_all_downtime(sample_df):

    sample_df["Production Status"] = "Downtime"

    report, summary = run_anomaly_detection(sample_df)

    assert report.empty

    assert summary["status"] == "skipped"

    assert summary["available_records"] == 0

    assert summary["analyzed_records"] == 0



def test_run_anomaly_detection_preserves_input(sample_df):

    original_df = sample_df.copy(deep=True)

    run_anomaly_detection(sample_df)

    pd.testing.assert_frame_equal(
        sample_df,
        original_df,
    )


def test_anomaly_summary_json_serialization(sample_df):

    report, summary = run_anomaly_detection(sample_df)

    json_text = json.dumps(
        summary,
        allow_nan=False,
    )

    restored_summary = json.loads(json_text)

    assert restored_summary == summary
