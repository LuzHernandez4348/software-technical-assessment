
import pandas as pd

import math

from sklearn.ensemble import IsolationForest


FEATURE_COLUMNS = [
    "Cycle Time",
    "Defect Count",
    "Temperature",
]

DEFAULT_CONTAMINATION = 0.01

RANDOM_STATE = 42

MIN_TRAINING_RECORDS = 10

DEFAULT_IQR_MULTIPLIER = 3.0

def prepare_anomaly_data(
    clean_df: pd.DataFrame,
) -> pd.DataFrame:
    """Select valid operational records for anomaly detection."""

    operational_df = clean_df.loc[
        clean_df["Production Status"].isin(
            ["Completed", "Rejected"]
        )
    ].copy()

    return operational_df


def train_anomaly_model(
    operational_df: pd.DataFrame,
    contamination: float = DEFAULT_CONTAMINATION,
) -> IsolationForest:
    """Train an Isolation Forest anomaly detection model."""

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    if len(operational_df) < MIN_TRAINING_RECORDS:
        raise ValueError(
            "Insufficient records for anomaly detection."
        )

    features = operational_df[FEATURE_COLUMNS]

    model = IsolationForest(
        n_estimators=100,
        contamination=contamination,
        random_state=RANDOM_STATE,
        max_samples="auto",
    )

    model.fit(features)

    return model



def predict_anomalies(
    model: IsolationForest,
    operational_df: pd.DataFrame,
) -> pd.DataFrame:
    """Predict anomalies and calculate anomaly scores."""

    results = operational_df.copy()

    features = results[FEATURE_COLUMNS]

    predictions = model.predict(features)

    scores = model.decision_function(features)

    results["Anomaly Prediction"] = predictions

    results["Anomaly Score"] = scores

    results["Is Anomaly"] = (
        results["Anomaly Prediction"] == -1
    )

    return results



def generate_anomaly_report(
    predictions_df: pd.DataFrame,
) -> pd.DataFrame:
    """Generate a report containing detected anomalies."""

    anomaly_report = predictions_df.loc[
        predictions_df["Is Anomaly"]
    ].copy()

    anomaly_report.insert(
        0,
        "Record Index",
        anomaly_report.index,
    )

    anomaly_report = anomaly_report.sort_values(
        by="Anomaly Score",
        ascending=True,
    )

    return anomaly_report


def calculate_anomaly_summary(
    predictions_df: pd.DataFrame,
) -> dict:
    """Calculate anomaly detection summary metrics."""

    total_records = len(predictions_df)

    anomaly_count = int(
        predictions_df["Is Anomaly"].sum()
    )

    normal_count = total_records - anomaly_count

    if total_records == 0:
        anomaly_rate = None

    else:
        anomaly_rate = round(
            (anomaly_count / total_records) * 100,
            2,
        )

    anomaly_records = predictions_df.loc[
        predictions_df["Is Anomaly"]
    ]

    machine_counts = (
        anomaly_records.groupby("Machine ID")
        .size()
        .sort_index()
    )

    anomalies_by_machine = {}

    for machine_id, count in machine_counts.items():
        anomalies_by_machine[str(machine_id)] = int(count)

    summary = {
        "analyzed_records": total_records,
        "normal_records": normal_count,
        "anomaly_count": anomaly_count,
        "anomaly_rate": anomaly_rate,
        "anomalies_by_machine": anomalies_by_machine,
    }

    return summary



def calculate_temperature_bounds(
    operational_df: pd.DataFrame,
    multiplier: float = DEFAULT_IQR_MULTIPLIER,
) -> dict:
    """Calculate statistical temperature bounds using IQR."""

    if not math.isfinite(multiplier) or multiplier <= 0:
        raise ValueError(
            "IQR multiplier must be greater than zero."
        )

    if operational_df.empty:
        raise ValueError(
            "Cannot calculate bounds for an empty dataset."
        )

    temperature = operational_df["Temperature"]

    q1 = float(temperature.quantile(0.25))

    q3 = float(temperature.quantile(0.75))

    iqr = q3 - q1

    lower_bound = q1 - multiplier * iqr

    upper_bound = q3 + multiplier * iqr

    bounds = {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "multiplier": multiplier,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
    }

    return bounds


def detect_temperature_outliers(
    predictions_df: pd.DataFrame,
    bounds: dict,
) -> pd.DataFrame:
    """Identify extreme temperatures using IQR bounds."""

    results = predictions_df.copy()

    lower_bound = bounds["lower_bound"]

    upper_bound = bounds["upper_bound"]

    results["Temperature Outlier"] = (
        (results["Temperature"] < lower_bound)
        | (results["Temperature"] > upper_bound)
    )

    return results


def combine_anomaly_detections(
    predictions_df: pd.DataFrame,
) -> pd.DataFrame:
    """Combine machine learning and statistical detections."""

    results = predictions_df.copy()

    results["Hybrid Anomaly"] = (
        results["Is Anomaly"]
        | results["Temperature Outlier"]
    )

    detection_methods = []

    for index, row in results.iterrows():

        ml_detected = row["Is Anomaly"]

        iqr_detected = row["Temperature Outlier"]

        if ml_detected and iqr_detected:
            method = "Both"

        elif ml_detected:
            method = "Isolation Forest"

        elif iqr_detected:
            method = "Temperature IQR"

        else:
            method = "None"

        detection_methods.append(method)

    results["Detection Method"] = detection_methods

    return results


def generate_hybrid_report(
    hybrid_df: pd.DataFrame,
) -> pd.DataFrame:
    """Generate a report of all unique hybrid anomalies."""

    report = hybrid_df.loc[
        hybrid_df["Hybrid Anomaly"]
    ].copy()

    report.insert(
        0,
        "Record Index",
        report.index,
    )

    report = report.sort_values(
        by=["Temperature Outlier", "Anomaly Score"],
        ascending=[False, True],
    )

    return report


def calculate_hybrid_summary(
    hybrid_df: pd.DataFrame,
    bounds: dict,
) -> dict:
    """Calculate hybrid anomaly detection metrics."""

    total_records = len(hybrid_df)

    ml_count = int(
        hybrid_df["Is Anomaly"].sum()
    )

    iqr_count = int(
        hybrid_df["Temperature Outlier"].sum()
    )

    both_count = int(
        (
            hybrid_df["Is Anomaly"]
            & hybrid_df["Temperature Outlier"]
        ).sum()
    )

    hybrid_count = int(
        hybrid_df["Hybrid Anomaly"].sum()
    )

    normal_count = total_records - hybrid_count

    if total_records == 0:
        anomaly_rate = None

    else:
        anomaly_rate = round(
            hybrid_count / total_records * 100,
            2,
        )

    anomaly_records = hybrid_df.loc[
        hybrid_df["Hybrid Anomaly"]
    ]

    machine_counts = (
        anomaly_records.groupby("Machine ID")
        .size()
        .sort_index()
    )

    anomalies_by_machine = {}

    for machine_id, count in machine_counts.items():
        anomalies_by_machine[str(machine_id)] = int(count)

    summary = {
        "analyzed_records": total_records,
        "normal_records": normal_count,
        "ml_anomalies": ml_count,
        "temperature_outliers": iqr_count,
        "detected_by_both": both_count,
        "ml_only": ml_count - both_count,
        "iqr_only": iqr_count - both_count,
        "hybrid_anomalies": hybrid_count,
        "hybrid_anomaly_rate": anomaly_rate,
        "anomalies_by_machine": anomalies_by_machine,
        "temperature_bounds": bounds,
    }

    return summary


def run_anomaly_detection(
    clean_df: pd.DataFrame,
    contamination: float = DEFAULT_CONTAMINATION,
    multiplier: float = DEFAULT_IQR_MULTIPLIER,
) -> tuple[pd.DataFrame, dict]:
    """Execute the complete hybrid anomaly detection process."""

    operational_df = prepare_anomaly_data(clean_df)

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    if not math.isfinite(multiplier) or multiplier <= 0:
        raise ValueError(
            "IQR multiplier must be greater than zero."
        )

    if len(operational_df) < MIN_TRAINING_RECORDS:
        return generate_skipped_result(
            operational_df
        )

    model = train_anomaly_model(
        operational_df,
        contamination=contamination,
    )

    predictions_df = predict_anomalies(
        model,
        operational_df,
    )

    bounds = calculate_temperature_bounds(
        operational_df,
        multiplier=multiplier,
    )

    statistical_df = detect_temperature_outliers(
        predictions_df,
        bounds,
    )

    hybrid_df = combine_anomaly_detections(
        statistical_df
    )

    report = generate_hybrid_report(hybrid_df)

    summary = calculate_hybrid_summary(
        hybrid_df,
        bounds,
    )

    summary["model_configuration"] = {
        "algorithm": "Isolation Forest",
        "features": FEATURE_COLUMNS.copy(),
        "n_estimators": 100,
        "contamination": contamination,
        "random_state": RANDOM_STATE,
        "max_samples": "auto",
    }


    summary["status"] = "completed"

    summary["reason"] = None

    summary["available_records"] = len(operational_df)

    return report, summary



def generate_skipped_result(
    operational_df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    """Return an empty report when training data is insufficient."""

    report = operational_df.iloc[0:0].copy()

    report.insert(
        0,
        "Record Index",
        report.index,
    )

    report["Anomaly Prediction"] = pd.Series(dtype="int64")
    report["Anomaly Score"] = pd.Series(dtype="float64")
    report["Is Anomaly"] = pd.Series(dtype="bool")
    report["Temperature Outlier"] = pd.Series(dtype="bool")
    report["Hybrid Anomaly"] = pd.Series(dtype="bool")
    report["Detection Method"] = pd.Series(dtype="string")

    summary = {
        "status": "skipped",
        "reason": "Insufficient operational records.",
        "available_records": len(operational_df),
        "analyzed_records": 0,
        "normal_records": 0,
        "ml_anomalies": 0,
        "temperature_outliers": 0,
        "detected_by_both": 0,
        "ml_only": 0,
        "iqr_only": 0,
        "hybrid_anomalies": 0,
        "hybrid_anomaly_rate": None,
        "anomalies_by_machine": {},
        "temperature_bounds": None,
        "model_configuration": None,
    }

    return report, summary

