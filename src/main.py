
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "sample_data.csv"


def main():
    """Load and explore manufacturing data."""

    df = pd.read_csv(DATA_PATH)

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

    print("\n--- DUPLICATE RECORDS ---")
    print(df.duplicated().sum())

    print("\n--- DESCRIPTIVE STATISTICS ---")
    print(df.describe())


if __name__ == "__main__":
    main()
