
# Manufacturing Data Intelligence - System Architecture

## 1. System Overview

Manufacturing Data Intelligence is a modular Python application
that processes manufacturing records, calculates production
metrics and detects unusual operational observations using
unsupervised machine learning.

The application processes datasets in batches and separates
data processing, analytics, anomaly detection, report generation
and visualization.

This separation improves maintainability and testability.

## 2. System Architecture

```mermaid
flowchart TD
    A[CSV or JSON Input] --> B[Data Validation]
    B --> C[Data Cleaning]
    B --> D[Validation Summary]
    C --> E[Manufacturing Analytics]
    C --> F[Operational Record Selection]
    F --> G[StandardScaler]
    G --> H[Local Outlier Factor]
    H --> I[Anomaly Report]
    E --> J[Structured Results]
    D --> J
    H --> J
    J --> K[Web Dashboard]
    I --> K
```

| Component | Responsibility |
|---|---|
| Data Input | Load manufacturing records |
| Data Processing | Validate, clean and normalize data |
| Analytics | Calculate manufacturing metrics |
| Anomaly Detection | Identify unusual operational observations |
| Output | Generate JSON and CSV reports |
| Dashboard | Visualize processed results |

## 3. Module Responsibilities

### src/__init__.py

Defines the `src` directory as a regular Python package.

The file is intentionally empty because no package-level
initialization logic is required.

### src/main.py

Application entry point and pipeline orchestration.

Responsibilities:

- Parse command-line arguments.
- Coordinate the processing and analytics modules.
- Execute anomaly detection.
- Generate structured output files.
- Handle execution errors.
- Return appropriate process exit codes.

### src/processing.py

Data ingestion, validation and cleaning.

Responsibilities:

- Load CSV and JSON files.
- Validate the required dataset schema.
- Identify invalid and duplicate records.
- Normalize data types.
- Preserve the original dataset.

The module also provides an error report function for
diagnostic purposes, although the main pipeline does not
export a separate error report.

### src/analytics.py

Manufacturing metric calculations.

Responsibilities:

- Calculate production metrics.
- Calculate data quality indicators.
- Generate production status distributions.
- Calculate operational metrics.
- Handle empty datasets.

### src/anomaly_detection.py

Unsupervised anomaly detection.

Responsibilities:

- Select valid operational records.
- Standardize numerical features.
- Apply Local Outlier Factor.
- Generate anomaly predictions and scores.
- Generate anomaly reports and summaries.
- Handle insufficient operational data.

### src/explore.py

Exploratory data analysis.

This module supports initial dataset inspection,
descriptive statistics and data quality investigation.

It is independent of the main application pipeline.

### Frontend

The frontend consists of three main files:

| File | Responsibility |
|---|---|
| index.html | Dashboard structure and content |
| styles.css | Visual appearance and responsive layout |
| dashboard.js | Report loading, formatting and visualization |

The frontend consumes previously generated reports.
It does not execute the Python backend.

## 4. Data Validation and Cleaning

### Schema Validation

The application requires seven columns:

- Timestamp
- Machine ID
- Product ID
- Cycle Time
- Production Status
- Defect Count
- Temperature

Missing required columns prevent pipeline execution.

### Record Validation

Eight validation rules are applied to individual records.

| Rule | Validation |
|---|---|
| R01 | Valid timestamp |
| R02 | Non-empty machine identifier |
| R03 | Non-empty product identifier |
| R04 | Finite, non-negative cycle time |
| R05 | Completed, Rejected or Downtime status |
| R06 | Finite, non-negative integer defect count |
| R07 | Finite temperature |
| R08 | No repeated exact duplicate records |

Each rule generates a Boolean validation result.

A record is invalid when at least one rule fails.

Multiple validation failures may belong to the same record.

The error rate counts distinct invalid records rather
than the total number of validation failures.

### Cleaning Strategy

The application uses complete-case analysis.

Records failing one or more validation rules are excluded
from manufacturing analytics and anomaly detection.

The cleaning process:

1. Identifies invalid records.
2. Retains valid records.
3. Converts columns to appropriate data types.
4. Preserves the original record indices.

Missing values are not imputed.

The first occurrence of an exact duplicate is retained,
provided it satisfies the other validation rules.

The original input file remains unchanged.

### Invalid Data vs. Anomalies

Invalid data violates an explicit data validation rule.

Anomalous data satisfies the validation rules but exhibits
unusual behavior relative to other observations.

Examples:

- A negative cycle time is invalid.
- A high but finite temperature may be anomalous.

Extreme numerical values are preserved when they satisfy
the validation rules because equipment-specific operating
limits were not provided.

## 5. Manufacturing Analytics

### Total Records

Number of records in the original input dataset.

### Valid and Invalid Records

Valid records satisfy all eight validation rules.

Invalid records fail at least one validation rule.

```text
Total Records = Valid Records + Invalid Records
```

### Error Rate

```text
Error Rate (%) = Invalid Records / Total Records * 100
```

Each invalid record is counted only once.

### Average Cycle Time

Arithmetic mean of cycle time across all valid records,
including Completed, Rejected and Downtime records.

```text
Average Cycle Time =
    Sum of valid cycle times / Number of valid records
```

### Operational Cycle Time

Arithmetic mean of cycle time across valid Completed
and Rejected records.

Downtime records are excluded.

```text
Operational Cycle Time =
    Sum of operational cycle times / Operational records
```

### Total Defects

Sum of defect counts across all valid records.

### Production Count by Machine

Number of valid manufacturing records associated
with each machine.

These counts represent manufacturing observations
and should not automatically be interpreted as
physical units produced.

### Operational Production by Machine

Number of valid Completed and Rejected records
associated with each machine.

### Production Status Distribution

Number of valid records associated with each
supported production status.

Undefined averages and rates are represented as
null in JSON output when appropriate.

## 6. Anomaly Detection

### Learning Approach

Unsupervised machine learning was selected because
labeled anomalies and confirmed equipment failures
were not available.

The final implementation uses Local Outlier Factor
(LOF) from Scikit-learn.

LOF identifies unusual observations by comparing
their local density with the density of neighboring
observations.

Observations located in relatively low-density regions
may be classified as anomalies.

### Operational Record Selection

Only valid Completed and Rejected records are
included in anomaly detection.

Downtime records are excluded because they may
represent different operating conditions.

### Feature Selection

| Feature | Engineering relevance |
|---|---|
| Cycle Time | Production performance |
| Defect Count | Product quality |
| Temperature | Operating conditions |

Machine ID, Product ID, Timestamp and Production Status
are retained for traceability but are not used as
numerical model features.

### Feature Scaling

LOF relies on distances between observations.

StandardScaler is applied to reduce the influence
of differences in numerical feature scales.

For each feature:

```text
Standardized Value = (Original Value - Mean) / Standard Deviation
```

Scaling is performed using the selected operational dataset.

The original feature values are preserved in the
anomaly report.

### Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Local Outlier Factor |
| Feature scaling | StandardScaler |
| Number of neighbors | 20 |
| Contamination | 0.01 |
| Distance metric | Euclidean |
| Minimum operational records | 21 |

The number of neighbors defines the local neighborhood
used to evaluate each observation.

The contamination parameter controls the decision
threshold based on an expected proportion of outliers.

It does not represent a confirmed equipment failure rate.

At least 21 operational records are required so that
each observation can have 20 other observations
available as neighbors.

This minimum is an implementation safeguard rather
than a guarantee of statistical reliability.

### Detection Workflow

```mermaid
flowchart TD
    A[Valid Records] --> B[Select Operational Records]
    B --> C{At Least 21 Records?}
    C -->|No| D[Skip Anomaly Detection]
    C -->|Yes| E[Select Numerical Features]
    E --> F[StandardScaler]
    F --> G[LOF fit_predict]
    G --> H[Predictions and Scores]
    H --> I[Anomaly Report and Summary]
```

The model is fitted and evaluated on the same
operational dataset for outlier detection.

### Predictions and Scores

| Output | Meaning |
|---|---|
| Prediction = 1 | Observation not flagged |
| Prediction = -1 | Observation flagged as anomalous |
| Anomaly Score | Negative outlier factor |
| Is Anomaly | Boolean anomaly indicator |

Typical inlier scores are close to -1.

More negative scores indicate stronger outlier behavior
according to the fitted model.

The anomaly score is not a probability of failure.

The classification threshold depends on the fitted
model and contamination configuration.

### Model Selection

Isolation Forest and Local Outlier Factor were compared
during exploratory development using the same operational
records and numerical features.

At 1% contamination:

| Observation | Isolation Forest | LOF |
|---|---:|---:|
| Detected anomalies | 24 | 24 |
| Extreme temperature observations flagged | 1 of 2 | 2 of 2 |

Isolation Forest primarily highlighted observations
with higher defect counts.

LOF highlighted unusual local behavior, including
both extreme temperature observations.

LOF was selected as the final implementation.

The comparison was exploratory and does not establish
superior model accuracy or generalization performance.

## 7. Structured Output

The application generates two output files.

### results.json

Contains:

- Source file name.
- Manufacturing metrics.
- Validation failure counts.
- Anomaly detection summary.
- Model configuration when detection is completed.
- Anomaly detection execution status.

### anomaly_report.csv

Contains:

- Original record index.
- Original manufacturing columns.
- Anomaly prediction.
- Anomaly score.
- Boolean anomaly indicator.

Only flagged observations are included.

Records are sorted from the most negative to the
least negative LOF score.

When anomaly detection is skipped, an empty report
with the expected columns is generated.

## 8. Dashboard Architecture

The dashboard is a static web application developed
using HTML, CSS and JavaScript.

```mermaid
flowchart LR
    A[Python Application] --> B[results.json]
    A --> C[anomaly_report.csv]
    B --> D[JavaScript]
    C --> D
    D --> E[Web Dashboard]
```

JavaScript loads the generated reports using the
Fetch API.

Plotly.js renders the charts.

Papa Parse reads the CSV anomaly report.

The dashboard contains four main sections:

1. Manufacturing Overview.
2. Production Analytics.
3. Anomaly Detection.
4. Methodology and Validation.

The frontend verifies that the number of anomaly
records in the CSV report matches the anomaly count
in the JSON summary.

This check detects count inconsistencies but does not
guarantee that both reports originated from the same
pipeline execution.

The dashboard displays precomputed results and does
not perform model fitting or manufacturing calculations.

## 9. Error Handling and Data Integrity

The application includes safeguards for:

- Missing input files.
- Unsupported file formats.
- Missing required columns.
- Invalid manufacturing records.
- Empty datasets.
- Insufficient operational records.
- Accidental input file overwrite.

The command-line application returns:

| Exit Code | Meaning |
|---|---|
| 0 | Successful execution |
| 1 | Handled execution error |

Insufficient operational data does not prevent the
calculation of manufacturing metrics.

In this situation, anomaly detection is skipped
and its execution status is included in the output.

## 10. Software Validation

The application uses Pytest for automated software
validation.

```mermaid
flowchart TD
    A[Pytest] --> B[Processing]
    A --> C[Analytics]
    A --> D[Anomaly Detection]
    A --> E[Integration]
```

Software validation is independent of the manufacturing
data processing pipeline.

The recorded test results are documented in the project
and displayed as static information on the public page.


| Test Module | Passed | Failed |
|---|---:|---:|
| Data Processing | 23 | 0 |
| Manufacturing Analytics | 15 | 0 |
| Anomaly Detection | 11 | 0 |
| System Integration and CLI | 11 | 0 |
| Total | 60 | 0 |

The automated tests use controlled synthetic records
to verify expected software behavior independently
of the assessment dataset.

Anomaly detection tests include a controlled dataset
of 200 records with two deliberately unusual
temperature observations.

The assessment dataset is used separately to
demonstrate the complete application.

Run the automated tests:

```bash
python -m pytest -v
```

The frontend is evaluated through manual checks
covering metric consistency, chart rendering,
report visualization, navigation and responsive layout.

The recorded software test pass rate does not
represent model accuracy or code coverage.

## 11. Deployment Architecture

The application uses a static deployment approach.

```mermaid
flowchart LR
    A[Local Python Pipeline] --> B[Generated Reports]
    B --> C[Dashboard Files]
    C --> D[GitHub Pages]
    D --> E[Web Browser]
```

Python processing and anomaly detection occur locally.

GitHub Pages serves the frontend files and the
authorized reports required for visualization.

GitHub Pages does not execute the Python backend.

## 12. Design Decisions and Limitations

| Decision | Benefit | Limitation |
|---|---|---|
| Complete-case analysis | Consistent analytical dataset | Loss of partially valid information |
| Local Outlier Factor | Detects unusual local behavior without labels | Sensitive to features and neighborhood configuration |
| StandardScaler | Reduces numerical scale differences | Sensitive to extreme values |
| Fixed contamination | Provides a defined detection threshold | Actual anomaly proportion is unknown |
| Batch processing | Simple and reproducible execution | No real-time monitoring |
| Static dashboard | Simple visualization and deployment | Requires updated reports |
| Modular architecture | Maintainability and testability | Requires coordination between modules |

Additional limitations:

- No labeled anomalies are available for accuracy evaluation.
- The model is fitted and evaluated on the same dataset.
- Detected anomalies are not confirmed equipment failures.
- Equipment-specific operating limits were not provided.
- The minimum record requirement does not guarantee
  statistical reliability.


The current implementation focuses on manufacturing
analytics and unsupervised anomaly detection.
