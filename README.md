
# MIADS

## Manufacturing Intelligence & Anomaly Detection System

A Python-based manufacturing data intelligence system
that combines data validation, production analytics,
unsupervised machine learning and statistical outlier
detection with an interactive web dashboard.

Developed by María de la Luz Hernández Campos.

---

## 1. Problem Description

Manufacturing environments generate large amounts of
operational data containing information about production
performance, product quality and equipment behavior.

However, missing values, invalid records, duplicate
observations and unusual operating conditions can affect
the reliability of manufacturing analytics.

MIADS addresses these challenges by providing an
automated pipeline that:

- Loads manufacturing records from CSV or JSON files.
- Identifies missing and invalid data.
- Cleans and structures manufacturing records.
- Calculates production and data quality metrics.
- Detects unusual manufacturing observations.
- Generates traceable and structured reports.
- Presents results through an interactive dashboard.

## 2. Solution Architecture

The application follows a modular architecture:

```mermaid
flowchart TD
    A[CSV or JSON Input] --> B[Data Validation]
    B --> C[Data Cleaning]
    B --> D[Error Report]
    C --> E[Manufacturing Analytics]
    C --> F[Hybrid Anomaly Detection]
    F --> G[Isolation Forest]
    F --> H[Temperature IQR]
    G --> I[Hybrid Anomaly Report]
    H --> I
    E --> J[Structured Results]
    I --> J
    J --> K[Interactive Dashboard]
```

The backend is responsible for data processing,
analytics and anomaly detection.

The frontend consumes previously generated JSON and
CSV reports to visualize manufacturing information.

For additional technical details, see
[Architecture Documentation](docs/architecture.md).

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Pandas | Data processing and analytics |
| NumPy | Numerical operations |
| Scikit-learn | Isolation Forest implementation |
| Pytest | Automated software testing |
| HTML5 | Dashboard structure |
| CSS3 | Dashboard styling |
| JavaScript | Frontend logic and interactivity |
| Plotly.js | Interactive data visualization |
| Papa Parse | CSV parsing |
| Git | Version control |
| GitHub Pages | Static dashboard hosting |

Development environment:

- Python 3.13.7
- Windows
- Visual Studio Code
- Git

## 4. Project Structure

```text
software-technical-assessment/
|
|-- data/
|   |-- sample_data.csv
|
|-- src/
|   |-- __init__.py
|   |-- main.py
|   |-- processing.py
|   |-- analytics.py
|   |-- anomaly_detection.py
|   |-- explore.py
|
|-- tests/
|   |-- test_processing.py
|   |-- test_analytics.py
|   |-- test_anomaly_detection.py
|   |-- test_main.py
|
|-- output/
|   |-- results.json
|   |-- clean_data.csv
|   |-- error_report.csv
|   |-- anomaly_report.csv
|
|-- docs/
|   |-- index.html
|   |-- styles.css
|   |-- dashboard.js
|   |-- architecture.md
|   |-- data/
|       |-- local/
|           |-- results.json
|           |-- anomaly_report.csv
|           |-- contamination_experiments.csv
|           |-- feature_ablation_experiments.csv
|           |-- iqr_experiments.csv
|
|-- requirements.txt
|-- .gitignore
|-- README.md
```

The repository includes the synthetic assessment dataset
and the reports required by the interactive dashboard.

The output directory is generated during pipeline execution.
Generated backend reports, temporary files and the virtual
environment are excluded from version control.


## 5. Installation

Clone the repository and navigate to the project directory.

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows CMD:

```cmd
.venv\Scripts\activate.bat
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## 6. Execution Instructions

Place a compatible manufacturing dataset inside the
data directory or provide its path through the CLI.

Run the application:

```bash
python -m src.main --input data/sample_data.csv
```

Specify a custom output directory:

```bash
python -m src.main --input data/sample_data.csv --output output
```

JSON input is also supported:

```bash
python -m src.main --input data/sample_data.json
```

Display the available command-line arguments:

```bash
python -m src.main --help
```

### Required Input Schema

| Column | Expected content |
|---|---|
| Timestamp | Valid date and time |
| Machine ID | Non-empty machine identifier |
| Product ID | Non-empty product identifier |
| Cycle Time | Finite, non-negative numeric value |
| Production Status | Completed, Rejected or Downtime |
| Defect Count | Non-negative integer |
| Temperature | Finite numeric value |

The application does not assume measurement units
that are not explicitly defined by the input source.

## 7. Generated Reports

| File | Description |
|---|---|
| results.json | Manufacturing metrics and detection summary |
| clean_data.csv | Valid and normalized records |
| error_report.csv | Invalid records and validation reasons |
| anomaly_report.csv | Records flagged by hybrid detection |

The original input dataset is preserved.

## 8. Manufacturing Analytics

The application calculates the following metrics:

- Total input records.
- Average cycle time.
- Total defect count.
- Production record count by machine.
- Percentage of records containing errors.

Additional metrics include:

- Valid and invalid record counts.
- Average operational cycle time.
- Operational production by machine.
- Production status distribution.
- Data validation summary.

Average cycle time includes all valid records.
Operational cycle time excludes downtime records.

The data error rate is calculated using the number
of distinct records containing at least one validation
error divided by the total number of input records.

## 9. Hybrid Anomaly Detection

MIADS combines two complementary detection methods.

### Isolation Forest

An unsupervised machine learning algorithm that
identifies unusual observations based on:

- Cycle Time
- Defect Count
- Temperature

Model configuration:

| Parameter | Value |
|---|---|
| Algorithm | Isolation Forest |
| Number of estimators | 100 |
| Contamination | 0.01 |
| Random state | 42 |
| Maximum samples | auto |

### Temperature IQR

A statistical method that identifies extreme temperature
observations using the interquartile range.

```text
IQR = Q3 - Q1

Lower bound = Q1 - 3 * IQR

Upper bound = Q3 + 3 * IQR
```

### Hybrid Decision

A record is flagged when either detection method
identifies it as unusual.

```text
Hybrid Anomaly = ML Anomaly OR Temperature Outlier
```

The hybrid report identifies the detection method
responsible for each alert without duplicating records.

Downtime records are excluded from anomaly detection.

Anomaly detection is skipped when insufficient
operational records are available.

## 10. Model Evaluation

Three experimental analyses were performed:

| Experiment | Configurations |
|---|---:|
| Contamination sensitivity | 5 |
| Feature ablation study | 4 |
| IQR sensitivity | 2 |
| Total | 11 |

The experiments investigated how contamination,
feature selection and statistical thresholds affect
the number and characteristics of detected anomalies.

The hybrid approach was selected to retain
quality-related information while complementing
multivariate anomaly detection with a dedicated
temperature outlier detection method.

These experiments support the selected design but
do not establish predictive accuracy or optimality.


## 11. Sample Results

The application was executed using the synthetic manufacturing
dataset provided for the technical assessment.

### Manufacturing Metrics

| Metric | Result |
|---|---:|
| Total input records | 2,500 |
| Valid records | 2,484 |
| Invalid records | 16 |
| Data error rate | 0.64% |
| Data quality rate | 99.36% |
| Average cycle time | 57.90 |
| Average operational cycle time | 60.66 |
| Total defects | 383 |
| Operational records | 2,371 |

### Production Count by Machine

| Machine ID | Valid Records | Operational Records |
|---|---:|---:|
| MC-001 | 310 | 289 |
| MC-002 | 312 | 300 |
| MC-003 | 311 | 292 |
| MC-004 | 312 | 292 |
| MC-005 | 307 | 297 |
| MC-006 | 311 | 297 |
| MC-007 | 311 | 304 |
| MC-008 | 310 | 300 |
| Total | 2,484 | 2,371 |

### Production Status Distribution

| Status | Records |
|---|---:|
| Completed | 2,204 |
| Rejected | 167 |
| Downtime | 113 |
| Total | 2,484 |

### Data Validation Results

| Validation Rule | Errors |
|---|---:|
| Invalid timestamp | 2 |
| Invalid machine identifier | 2 |
| Invalid product identifier | 0 |
| Invalid cycle time | 6 |
| Invalid production status | 0 |
| Invalid defect count | 2 |
| Invalid temperature | 3 |
| Duplicate record | 1 |
| Total validation errors | 16 |

### Hybrid Anomaly Detection Results

| Metric | Result |
|---|---:|
| Analyzed operational records | 2,371 |
| Records not flagged | 2,346 |
| Isolation Forest anomalies | 24 |
| Temperature outliers | 2 |
| Detected by both methods | 1 |
| Unique hybrid anomalies | 25 |
| Hybrid anomaly rate | 1.05% |

### Detection Method Distribution

| Detection Method | Records |
|---|---:|
| Isolation Forest only | 23 |
| Temperature IQR only | 1 |
| Both methods | 1 |
| Total unique anomalies | 25 |

### Results Interpretation

The data validation pipeline identified 16 invalid records
while preserving 2,484 valid manufacturing observations.

The hybrid anomaly detection approach identified 25 unique
potential anomalies among 2,371 operational records.

Isolation Forest identified 24 unusual observations, while
the statistical temperature detector identified two extreme
temperature observations.

One record was identified by both methods. The hybrid
approach therefore produced 25 unique alerts without
duplicating observations.

The results demonstrate the functionality of the proposed
system. Detected anomalies represent observations requiring
further investigation, not confirmed equipment failures.


## 12. Automated Testing

The application was validated using Pytest.

Run the complete test suite:

```bash
python -m pytest -v
```

Recorded test results:

| Test Module | Passed | Failed |
|---|---:|---:|
| Data Processing | 23 | 0 |
| Manufacturing Analytics | 15 | 0 |
| Hybrid Anomaly Detection | 23 | 0 |
| System Integration and CLI | 14 | 0 |
| Total | 75 | 0 |

Recorded test pass rate: 100%.

The tests cover data validation, missing values,
invalid records, duplicate detection, metric
calculations, anomaly detection, reproducibility,
report generation, CLI behavior and input preservation.

The dashboard was additionally evaluated through
10 manual frontend acceptance checks.

The test pass rate does not represent code coverage
or machine learning accuracy.

## 13. Interactive Dashboard

The dashboard provides six main sections:

- Manufacturing Overview.
- Production Analytics.
- Data Quality.
- AI Insights.
- Anomaly Investigation.
- System Methodology.

Users can explore manufacturing metrics, interactive
charts, anomaly records, detection methods and the
engineering methodology behind the application.

The dashboard displays previously processed data
and does not perform model training in the browser.


### Live Dashboard

[Open MIADS Interactive Dashboard](https://luzhernandez4348.github.io/software-technical-assessment/)

### Local Dashboard

Start a local HTTP server from the project root:

```bash
python -m http.server 8000 --directory docs
```

Open the following URL in a web browser:

http://localhost:8000/

The dashboard consumes the JSON and CSV reports included
in the docs/data/local directory.


## 14. Known Limitations

- No labeled anomaly dataset is available to calculate
  supervised evaluation metrics.
- Model evaluation was performed on the same dataset
  used for training.
- Detected anomalies are not confirmed equipment failures.
- Statistical temperature bounds are not equipment
  operating specifications.
- Invalid records are excluded from manufacturing
  analytics, which may introduce selection bias.
- The minimum record requirement is an implementation
  safeguard, not a guarantee of statistical reliability.
- The dashboard displays batch-processed information
  rather than real-time manufacturing data.
- Frontend visualization libraries require an internet
  connection when loaded from external CDNs.

## 15. Future Improvements

- Evaluation using independent manufacturing datasets.
- Validation against confirmed equipment failures.
- Machine-specific anomaly detection models.
- Time-series and temporal feature engineering.
- Real-time manufacturing data integration.
- Automated model monitoring and drift detection.
- Continuous integration and automated frontend testing.

## 16. AI Tools and Assistance Disclosure

OpenAI ChatGPT was used throughout the development
process as an AI-assisted engineering and learning tool.

Its assistance included:

- Understanding technical requirements.
- Planning the software architecture.
- Generating and reviewing implementation code.
- Explaining Python and JavaScript concepts.
- Designing automated test cases.
- Troubleshooting implementation issues.
- Designing machine learning experiments.
- Interpreting experimental results.
- Developing the dashboard.
- Preparing technical documentation.

The developer implemented and executed the proposed
solutions locally, reviewed the results, participated
in engineering decisions and validated the application
through automated and manual testing.

AI-generated suggestions were evaluated through
implementation, experimentation and testing.

## Author

María de la Luz Hernández Campos

Manufacturing Data Intelligence
and AI Engineering Project — 2026
