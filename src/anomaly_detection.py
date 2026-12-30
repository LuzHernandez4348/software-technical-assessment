
import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import LocalOutlierFactor


FEATURE_COLUMNS = [
    "Cycle Time",
    "Defect Count",
    "Temperature",
]

DEFAULT_CONTAMINATION = 0.01

N_NEIGHBORS = 20

MIN_TRAINING_RECORDS = N_NEIGHBORS + 1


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


def predict_anomalies(
    operational_df: pd.DataFrame,
    contamination: float = DEFAULT_CONTAMINATION,
) -> pd.DataFrame:
    """Detect anomalies using Local Outlier Factor."""

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    if len(operational_df) < MIN_TRAINING_RECORDS:
        raise ValueError(
            "Insufficient records for anomaly detection."
        )

    features = operational_df[FEATURE_COLUMNS]

    scaler = StandardScaler()

    scaled_features = scaler.fit_transform(features)

    model = LocalOutlierFactor(
        n_neighbors=N_NEIGHBORS,
        contamination=contamination,
    )

    predictions = model.fit_predict(scaled_features)

    results = operational_df.copy()

    results["Anomaly Prediction"] = predictions

    results["Anomaly Score"] = model.negative_outlier_factor_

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
            anomaly_count / total_records * 100,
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


def get_model_configuration(
    contamination: float,
) -> dict:
    """Return the anomaly detection configuration."""

    return {
        "algorithm": "Local Outlier Factor",
        "features": FEATURE_COLUMNS.copy(),
        "scaling": "StandardScaler",
        "n_neighbors": N_NEIGHBORS,
        "contamination": contamination,
    }


def generate_skipped_result(
    operational_df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict]:
    """Return an empty report when records are insufficient."""

    report = operational_df.iloc[0:0].copy()

    report.insert(
        0,
        "Record Index",
        report.index,
    )

    report["Anomaly Prediction"] = pd.Series(dtype="int64")
    report["Anomaly Score"] = pd.Series(dtype="float64")
    report["Is Anomaly"] = pd.Series(dtype="bool")

    summary = {
        "status": "skipped",
        "reason": "Insufficient operational records.",
        "available_records": len(operational_df),
        "analyzed_records": 0,
        "normal_records": 0,
        "anomaly_count": 0,
        "anomaly_rate": None,
        "anomalies_by_machine": {},
        "model_configuration": None,
    }

    return report, summary


def run_anomaly_detection(
    clean_df: pd.DataFrame,
    contamination: float = DEFAULT_CONTAMINATION,
) -> tuple[pd.DataFrame, dict]:
    """Execute the anomaly detection process."""

    if not 0 < contamination <= 0.5:
        raise ValueError(
            "Contamination must be between 0 and 0.5."
        )

    operational_df = prepare_anomaly_data(clean_df)

    if len(operational_df) < MIN_TRAINING_RECORDS:
        return generate_skipped_result(operational_df)

    predictions_df = predict_anomalies(
        operational_df,
        contamination,
    )

    report = generate_anomaly_report(predictions_df)

    summary = calculate_anomaly_summary(predictions_df)

    summary["model_configuration"] = get_model_configuration(
        contamination
    )

    summary["status"] = "completed"

    summary["reason"] = None

    summary["available_records"] = len(operational_df)

    return report, summary
