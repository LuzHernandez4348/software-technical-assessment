
import argparse
import json

from pathlib import Path

from src.processing import (
    load_data,
    validate_data,
    clean_data,
    generate_error_report,
)

from src.analytics import calculate_metrics


BASE_DIR = Path(__file__).resolve().parent.parent

DEFAULT_INPUT = BASE_DIR / "data" / "sample_data.csv"

DEFAULT_OUTPUT = BASE_DIR / "output"


def parse_arguments():
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(
        description="Manufacturing Data Intelligence System"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to the input CSV or JSON file",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Directory for generated reports",
    )

    return parser.parse_args()



def run_pipeline(
    input_path: Path,
    output_dir: Path,
) -> dict:
    """Execute the manufacturing data processing pipeline."""

    # Step 1: Load data
    df = load_data(input_path)

    # Step 2: Validate data
    errors = validate_data(df)

    # Step 3: Clean data
    clean_df = clean_data(df, errors)

    # Step 4: Generate error report
    error_report = generate_error_report(df, errors)

    # Step 5: Calculate manufacturing metrics
    metrics = calculate_metrics(df, clean_df, errors)

    # Step 6: Summarize validation errors
    validation_summary = {}

    for rule, count in errors.sum().items():
        validation_summary[rule] = int(count)

    # Step 7: Build structured results
    results = {
        "source_file": input_path.name,
        "metrics": metrics,
        "validation_summary": validation_summary,
    }

    # Step 8: Create output directory
    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Step 9: Export results
    results_path = output_dir / "results.json"

    with results_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        json.dump(
            results,
            file,
            indent=4,
            allow_nan=False,
        )

    clean_df.to_csv(
        output_dir / "clean_data.csv",
        index=False,
    )

    error_report.to_csv(
        output_dir / "error_report.csv",
        index=False,
    )

    return results


def main() -> int:
    """Run the manufacturing intelligence application."""

    args = parse_arguments()

    print("\n=== MANUFACTURING DATA INTELLIGENCE ===")

    print(f"Input file: {args.input}")
    print(f"Output directory: {args.output}")

    try:
        results = run_pipeline(
            args.input,
            args.output,
        )

    except (OSError, ValueError) as error:
        print(f"\n[ERROR] {error}")
        return 1

    metrics = results["metrics"]

    print("\n--- PROCESSING SUMMARY ---")

    print(f"Total records: {metrics['total_records']}")
    print(f"Valid records: {metrics['valid_records']}")
    print(f"Invalid records: {metrics['invalid_records']}")
    print(f"Error rate (%): {metrics['error_rate']}")

    print("\n--- MANUFACTURING METRICS ---")

    print(
        f"Average cycle time: "
        f"{metrics['average_cycle_time']}"
    )

    print(
        f"Operational cycle time: "
        f"{metrics['average_operational_cycle_time']}"
    )

    print(f"Total defects: {metrics['total_defects']}")

    print("\n--- GENERATED FILES ---")

    print("[OK] results.json")
    print("[OK] clean_data.csv")
    print("[OK] error_report.csv")

    print("\n[SUCCESS] Pipeline completed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
