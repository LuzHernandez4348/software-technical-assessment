
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "sample_data.csv"


def main():
    """Load and explore manufacturing data."""

    df = pd.read_csv(DATA_PATH)

    # General dataset exploration
    print("\n--- FIRST FIVE RECORDS ---")
    print(df.head())

    print("\n--- DATASET DIMENSIONS ---")
    print(df.shape)

    print("\n--- COLUMN NAMES ---")
    print(df.columns.tolist())

    print("\n--- DATA TYPES ---")
    print(df.dtypes)

    print("\n--- MISSING VALUES ---")
    print(df.isna().sum())

    print("\n--- DUPLICATE COUNT ---")
    print(df.duplicated().sum())

    print("\n--- DESCRIPTIVE STATISTICS ---")
    print(df.describe())

    # Detailed data quality exploration
    print("\n--- RECORDS WITH MISSING VALUES ---")
    print(df[df.isna().any(axis=1)].to_string())

    print("\n--- INVALID TIMESTAMPS ---")
    timestamps = pd.to_datetime(
        df["Timestamp"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce"
    )
    print(df[timestamps.isna()].to_string())

    print("\n--- NEGATIVE CYCLE TIMES ---")
    print(df[df["Cycle Time"] < 0].to_string())

    print("\n--- NEGATIVE DEFECT COUNTS ---")
    print(df[df["Defect Count"] < 0].to_string())

    # Categorical data exploration
    print("\n--- PRODUCTION STATUS DISTRIBUTION ---")
    print(df["Production Status"].value_counts(dropna=False))

    print("\n--- MACHINE ID DISTRIBUTION ---")
    print(df["Machine ID"].value_counts(dropna=False))

    print("\n--- PRODUCT ID DISTRIBUTION ---")
    print(df["Product ID"].value_counts(dropna=False))

    # Duplicate records
    print("\n--- DUPLICATE RECORDS ---")
    print(df[df.duplicated(keep=False)].to_string())

    # Operational behavior exploration
    print("\n--- ZERO CYCLE TIME BY STATUS ---")
    print(
        df[df["Cycle Time"] == 0]["Production Status"]
        .value_counts()
    )

    print("\n--- TOP 5 HIGHEST TEMPERATURES ---")
    print(df.nlargest(5, "Temperature").to_string())


if __name__ == "__main__":
    main()
