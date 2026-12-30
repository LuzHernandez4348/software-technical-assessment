
# Manufacturing Data Intelligence

## Unsupervised Machine Learning for Anomaly Detection

A Python-based application that processes manufacturing data,
calculates production metrics and detects unusual operational
observations using Local Outlier Factor (LOF).

Developed by María de la Luz Hernández Campos.

## 1. Problem Description

Manufacturing environments generate operational data containing
information about production performance, product quality and
equipment behavior.

Missing values, invalid records and duplicate observations can
affect the reliability of manufacturing analytics.

This application addresses these challenges by:

- Loading manufacturing data from CSV or JSON files.
- Identifying invalid and missing values.
- Cleaning and structuring manufacturing records.
- Calculating manufacturing and data quality metrics.
- Detecting unusual observations using unsupervised learning.
- Generating structured reports.
- Visualizing results through a web dashboard.

## 2. Solution Architecture

The application follows a modular architecture that separates
data processing, analytics, anomaly detection and visualization.

```mermaid
%%{init: {"flowchart": {"curve": "linear", "nodeSpacing": 50, "rankSpacing": 30}}}%%
flowchart TD
    A[CSV or JSON Input] --> B[Data Loading]
    B --> C[Validation and Cleaning]

    C --> D[Manufacturing Analytics]
    C --> E[Operational Record Selection]

    D --> F[Manufacturing Metrics]
    E --> G[StandardScaler and LOF]

    F --> H[Structured Reports]
    G --> H

    H --> I[Public Project Page]
```

Python performs data processing, metric calculations and
anomaly detection.

The frontend reads the generated reports and presents
the results without executing the Python backend.

For additional technical details, see
[Architecture Documentation](docs/architecture.md).

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Data processing and analytics |
| NumPy | Numerical operations and validation |
| Scikit-learn | Feature scaling and anomaly detection |
| Pytest | Automated software testing |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Data loading and visualization |
| Plotly.js | Interactive charts |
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
|
|-- requirements.txt
|-- .gitignore
|-- README.md
```

The `src` directory contains the application modules.
The `__init__.py` file explicitly defines it as a Python package.

The `explore.py` module supports independent exploratory
data analysis and is not required during pipeline execution.

The `tests` directory contains automated unit and integration
tests.

The `output` directory is generated during application execution
and is excluded from version control.

The `docs/data/local` directory contains the published reports
consumed by the public project page.

## 5. Installation

Clone the repository:

```bash
git clone https://github.com/LuzHernandez4348/software-technical-assessment.git
cd software-technical-assessment
```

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

Place a compatible manufacturing dataset in the data directory
or provide its path through the command-line interface.

Run the application:

```bash
python -m src.main
```

Specify an input file and output directory:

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
| Defect Count | Finite, non-negative integer |
| Temperature | Finite numeric value |

Exact duplicate records are also identified during validation.

The application does not assume measurement units or equipment
operating limits that were not specified in the input data.

## 7. Data Validation and Cleaning

Each record is evaluated using eight validation rules.

A record is considered invalid when at least one rule fails.

The application uses complete-case analysis, excluding invalid
records from manufacturing analytics and anomaly detection.

Valid records are converted to appropriate data types.
Missing values are not imputed.

The first occurrence of an exact duplicate is retained,
subject to the remaining validation rules.

Unusual but valid numerical observations are preserved
for anomaly detection.

The original input dataset remains unchanged.

## 8. Manufacturing Analytics

| Metric | Calculation |
|---|---|
| Total Records | Number of original input records |
| Average Cycle Time | Mean cycle time across valid records |
| Total Defects | Sum of defect counts across valid records |
| Production Count by Machine | Number of valid records per machine |
| Error Rate | Invalid records divided by total input records, multiplied by 100 |

Additional metrics include:

- Valid and invalid record counts.
- Average operational cycle time.
- Operational record count by machine.
- Production status distribution.
- Validation failure counts by rule.

Average cycle time includes all valid records.

Operational cycle time excludes Downtime records but
includes both Completed and Rejected records.

Production counts represent manufacturing records,
not necessarily physical units produced.

The error rate counts each invalid record only once,
even when multiple validation rules fail.

## 9. Anomaly Detection

### Local Outlier Factor

Local Outlier Factor is an unsupervised machine learning
algorithm that identifies unusual observations by comparing
their local density with the density of neighboring observations.

Unsupervised learning was selected because labeled anomalies
and confirmed equipment failures were not available.

### Feature Selection

| Feature | Engineering relevance |
|---|---|
| Cycle Time | Production performance |
| Defect Count | Product quality |
| Temperature | Operating conditions |

Only valid operational records are analyzed.

Downtime records are excluded to avoid mixing operational
and non-operational observations.

### Feature Scaling

StandardScaler is applied before anomaly detection to
standardize the numerical features.

Since LOF relies on distances between observations,
feature scaling reduces the influence of differences
in numerical magnitudes.

The original feature values are preserved for reporting
and engineering interpretation.

### Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Local Outlier Factor |
| Learning type | Unsupervised |
| Feature scaling | StandardScaler |
| Number of neighbors | 20 |
| Contamination | 0.01 |
| Minimum operational records | 21 |

The contamination parameter controls the anomaly decision
threshold. It does not represent a confirmed failure rate.

The minimum record requirement allows the configured number
of neighbors to be used.

### Model Selection

Isolation Forest and Local Outlier Factor were compared
during exploratory development using the same three features
and operational records.

At 1% contamination, both algorithms identified 24 anomalies,
but they flagged different observations.

LOF identified both extreme temperature observations and
was selected for its local density-based approach.

This comparison supports the selected implementation but
does not establish that LOF is more accurate.

### Anomaly Interpretation

The model returns:

- Prediction of 1 for observations not flagged.
- Prediction of -1 for flagged observations.
- An anomaly score based on negative_outlier_factor_.

More negative scores indicate stronger outlier behavior
according to the fitted model.

Detected anomalies require further engineering investigation
and are not confirmed equipment failures.

## 10. Generated Reports

| File | Description |
|---|---|
| results.json | Manufacturing metrics, validation summary and anomaly detection results |
| anomaly_report.csv | Flagged observations, original record indices, predictions and anomaly scores |

The anomaly report is sorted from the most negative
to the least negative LOF score.

## 11. Sample Results

The following results were obtained from the manufacturing
dataset provided for the technical assessment.

### Manufacturing Metrics

| Metric | Result |
|---|---:|
| Total input records | 2,500 |
| Valid records | 2,484 |
| Invalid records | 16 |
| Error rate | 0.64% |
| Average cycle time | 57.90 |
| Average operational cycle time | 60.66 |
| Total defects | 383 |
| Machines | 8 |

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

| Validation Rule | Affected Records |
|---|---:|
| Invalid timestamp | 2 |
| Invalid machine ID | 2 |
| Invalid product ID | 0 |
| Invalid cycle time | 6 |
| Invalid production status | 0 |
| Invalid defect count | 2 |
| Invalid temperature | 3 |
| Duplicate record | 1 |

### Anomaly Detection Results

| Metric | Result |
|---|---:|
| Analyzed operational records | 2,371 |
| Records not flagged | 2,347 |
| Detected anomalies | 24 |
| Anomaly rate | 1.01% |

### Anomalies by Machine

| Machine ID | Detected Anomalies |
|---|---:|
| MC-001 | 2 |
| MC-002 | 2 |
| MC-003 | 2 |
| MC-004 | 4 |
| MC-005 | 0 |
| MC-006 | 2 |
| MC-007 | 2 |
| MC-008 | 10 |
| Total | 24 |

MC-008 contains the largest number of flagged observations.

The two records with a temperature value of 145 received
the most negative LOF scores.

These results identify observations for further investigation,
rather than confirmed machine or product failures.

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
| Anomaly Detection | 11 | 0 |
| System Integration and CLI | 11 | 0 |
| Total | 60 | 0 |

Recorded test pass rate: 100%.

The automated tests use controlled synthetic records
to verify expected software behavior independently
of the assessment dataset.

The tests cover:

- Data validation and cleaning.
- Manufacturing metric calculations.
- Anomaly predictions and scores.
- Insufficient operational data.
- Report generation.
- Command-line execution.
- Input data preservation.

The dashboard was additionally evaluated through manual
frontend validation.

The test pass rate does not represent machine learning
accuracy or code coverage.

## 13. Public Project Page

The public project page provides an interactive dashboard
for presenting the application methodology and results.

It contains four main sections:

- Manufacturing Overview.
- Production Analytics.
- Anomaly Detection.
- Methodology and Validation.

The page displays manufacturing indicators, production
charts, validation results and detected anomalies using
previously generated reports.

### Online Project Page

[Open Manufacturing Data Intelligence Project Page](https://luzhernandez4348.github.io/software-technical-assessment/)

The page is publicly accessible through GitHub Pages
without requiring authentication.


### Local Execution

Start a local HTTP server from the project root:

```bash
python -m http.server 8000 --directory docs
```

Open the following URL:

http://localhost:8000/

To refresh the dashboard with newly generated results,
copy the authorized JSON and CSV reports into
`docs/data/local`.

The frontend does not execute Python or fit machine
learning models in the browser.

## 14. Known Limitations

- No labeled anomalies are available to calculate model accuracy.
- Anomaly detection is performed on the same dataset used to fit the model.
- Detected anomalies require further engineering investigation.
- Excluding invalid records may affect manufacturing metrics.
- Model results depend on feature selection and parameter configuration.
- The minimum record requirement does not guarantee statistical reliability.
- The dashboard displays processed reports rather than live manufacturing data.
- Frontend libraries require an internet connection when loaded from external CDNs.

## 15. AI Tools and Assistance Disclosure
OpenAI ChatGPT was used as an AI-assisted development tool during 
this project to speed up research, architecture exploration, code 
refactoring, test design, dashboard work, and documentation drafts. 
All generated suggestions were reviewed, adapted, executed locally, 
and verified through automated tests and manual checks. I remain 
fully responsible for the final implementation, design decisions, 
and reported results.

## Author

María de la Luz Hernández Campos

Manufacturing Data Intelligence - 2026
