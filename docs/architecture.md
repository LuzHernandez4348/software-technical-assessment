
# MIADS — System Architecture

## 1. Architecture Overview

MIADS is a modular, batch-oriented manufacturing
data intelligence application.

The architecture separates data ingestion, validation,
analytics, anomaly detection, report generation and
presentation into independent responsibilities.

This separation improves maintainability, testability
and extensibility.

## 2. Architectural Layers

```mermaid
flowchart TD
    A[Input Layer] --> B[Processing Layer]
    B --> C[Analytics Layer]
    B --> D[AI Layer]
    C --> E[Output Layer]
    D --> E
    E --> F[Presentation Layer]
```

| Layer | Responsibility |
|---|---|
| Input | Load CSV and JSON datasets |
| Processing | Validate and normalize records |
| Analytics | Calculate manufacturing metrics |
| AI | Detect unusual observations |
| Output | Generate structured reports |
| Presentation | Visualize results |

## 3. Module Responsibilities

### src/main.py

Application entry point and pipeline orchestration.

Responsibilities:

- Parse command-line arguments.
- Coordinate processing and analytics modules.
- Execute hybrid anomaly detection.
- Generate structured output files.
- Handle application errors.
- Return appropriate process exit codes.

### src/processing.py

Data ingestion, validation and cleaning.

Responsibilities:

- Load supported input formats.
- Validate the required dataset schema.
- Identify invalid records.
- Normalize data types.
- Preserve the original dataset.
- Generate traceable error reports.

### src/analytics.py

Manufacturing analytics and KPI calculations.

Responsibilities:

- Calculate required manufacturing metrics.
- Calculate data quality indicators.
- Generate production status distributions.
- Calculate operational metrics.
- Handle empty datasets.

### src/anomaly_detection.py

Hybrid anomaly detection.

Responsibilities:

- Select valid operational records.
- Train the Isolation Forest model.
- Generate anomaly predictions and scores.
- Calculate statistical temperature bounds.
- Identify temperature outliers.
- Combine detection methods.
- Generate anomaly reports and summaries.

### src/explore.py

Exploratory data analysis.

Responsibilities:

- Inspect dataset structure.
- Identify missing values.
- Examine descriptive statistics.
- Investigate duplicate records.
- Explore unusual observations.

### Frontend

The frontend is implemented using HTML, CSS
and JavaScript.

Plotly.js provides interactive visualizations,
while Papa Parse interprets CSV reports.

The frontend does not execute the Python backend.
It consumes previously generated output files.

## 4. Data Validation Strategy

The application applies eight record-level rules.

| Rule | Validation |
|---|---|
| R01 | Valid timestamp |
| R02 | Non-empty machine identifier |
| R03 | Non-empty product identifier |
| R04 | Finite and non-negative cycle time |
| R05 | Supported production status |
| R06 | Finite, non-negative integer defect count |
| R07 | Finite temperature |
| R08 | No repeated identical records |

Each rule produces a Boolean validation result.

A record is invalid when at least one validation
rule fails.

Multiple validation errors may belong to the same
record.

The error rate counts distinct invalid records,
rather than the total number of validation failures.

## 5. Data Cleaning Strategy

A complete-case cleaning approach was selected.

Records failing one or more validation rules are
excluded from manufacturing analytics and anomaly
detection.

The excluded records are preserved in a separate
error report containing their original record index
and validation reasons.

No missing values are imputed.

The original input dataset remains unchanged.

This approach improves traceability but may introduce
selection bias if invalid records are not randomly
distributed.

## 6. Data Errors vs. Anomalies

Invalid data and unusual manufacturing observations
are treated as separate concepts.

Invalid data violates a defined data quality rule.

Anomalous data is structurally valid but exhibits
unusual statistical or multivariate behavior.

For example:

- A negative cycle time is an invalid value.
- An unusually high but finite temperature is a
  potential anomaly.

Extreme temperatures are preserved during cleaning
because no equipment-specific operating limits
were provided.

## 7. Manufacturing Metrics

### Total Records

Number of records in the original input dataset.

### Average Cycle Time

Arithmetic mean of cycle time across valid records.

### Operational Cycle Time

Arithmetic mean of cycle time after excluding
downtime records.

### Total Defects

Sum of defect counts across valid records.

### Production Count by Machine

Number of valid manufacturing records associated
with each machine.

This metric represents record counts and should
not automatically be interpreted as physical units
produced.

### Data Error Rate

```text
Error Rate =
    Invalid Records / Total Input Records * 100
```

Undefined averages and rates are represented as
null in JSON output when appropriate.

## 8. Machine Learning Architecture

### Learning Approach

Unsupervised learning was selected because labeled
equipment failures and confirmed anomaly examples
were not available.

Isolation Forest identifies unusual observations
through randomized partitioning of feature space.

Observations that are easier to isolate may be
classified as anomalies.

### Feature Selection

Three numeric features were selected:

| Feature | Engineering relevance |
|---|---|
| Cycle Time | Production performance |
| Defect Count | Product quality |
| Temperature | Operating conditions |

Downtime records are excluded to avoid mixing
non-operational behavior with production observations.

### Model Configuration

- Number of estimators: 100
- Contamination: 0.01
- Random state: 42
- Maximum samples: auto
- Minimum operational records: 10

The contamination parameter controls the model's
decision threshold. It is not a verified equipment
failure rate.

The fixed random state supports reproducibility
under the same data and software environment.

## 9. Statistical Detection

The interquartile range is calculated as:

```text
IQR = Q3 - Q1
```

Temperature outliers are identified using:

```text
Lower Bound = Q1 - 3 * IQR
Upper Bound = Q3 + 3 * IQR
```

A temperature outside these bounds is flagged
as a statistical outlier.

These bounds are derived from the observed
dataset and do not represent equipment
operating specifications.

## 10. Experimental Methodology

Three complementary analyses were performed.

### Contamination Sensitivity

Evaluated contamination values:

- 0.005
- 0.01
- 0.02
- 0.03
- 0.05

Objective:

Investigate how contamination affects the
number of detected anomalies and the detection
of extreme temperature observations.

### Feature Ablation Study

Evaluated feature configurations:

- All three features.
- Cycle Time and Temperature.
- Temperature only.
- Defect Count only.

Objective:

Investigate the influence of feature selection
on anomaly detection behavior.

### IQR Sensitivity

Evaluated multipliers:

- 1.5
- 3.0

Objective:

Compare the number of statistical alerts and
the resulting hybrid anomaly counts.

The selected configuration balances the
preservation of quality-related features with
a dedicated statistical temperature detector.

The experiments are exploratory and do not
establish generalization performance.

## 11. Hybrid Detection Strategy

```mermaid
flowchart TD
    A[Valid Operational Records] --> B[Isolation Forest]
    A --> C[Temperature IQR]
    B --> D{Either Method Flags Record}
    C --> D
    D -->|Yes| E[Hybrid Anomaly]
    D -->|No| F[Not Flagged]
    E --> G[Traceable Anomaly Report]
```

The hybrid decision uses a logical OR operation.

Detection methods are categorized as:

- Isolation Forest.
- Temperature IQR.
- Both.

Records identified by both methods are counted
only once in the hybrid report.

The Isolation Forest decision score remains
specific to the machine learning model.

It is not a probability of equipment failure.

## 12. Error Handling and Data Integrity

The application includes safeguards for:

- Missing input files.
- Unsupported file formats.
- Missing required columns.
- Invalid manufacturing records.
- Insufficient operational data.
- Empty datasets.
- Accidental input file overwrite.

The command-line application returns a zero
exit code after successful execution and a
non-zero exit code for handled execution errors.

Generated reports are separated from the
original input dataset.

## 13. Software Validation

The testing strategy includes unit tests,
integration tests and command-line tests.

```mermaid
flowchart TD
    A[Software Validation] --> B[Processing Tests]
    A --> C[Analytics Tests]
    A --> D[Anomaly Detection Tests]
    A --> E[Integration and CLI Tests]
```

Recorded automated test results:

| Component | Passed |
|---|---:|
| Processing | 23 |
| Analytics | 15 |
| Anomaly Detection | 23 |
| Integration and CLI | 14 |
| Total | 75 |

The frontend was evaluated through manual
acceptance checks covering navigation,
interactive filtering, chart behavior,
console errors and responsive layout.

## 14. Deployment Architecture

The application uses a static frontend
deployment approach.

```mermaid
flowchart LR
    A[Local Python Pipeline] --> B[Generated Dashboard Reports]
    B --> C[GitHub Repository]
    C --> D[GitHub Pages]
    D --> E[Web Browser]
```


The dashboard consumes precomputed reports generated
from the synthetic assessment dataset.

Python processing and model training occur locally.

GitHub Pages serves the static frontend assets and
the reports required for visualization.

GitHub Pages does not execute the Python backend.


## 15. Engineering Trade-offs

| Decision | Benefit | Limitation |
|---|---|---|
| Complete-case cleaning | Reliable, traceable records | Potential selection bias |
| Isolation Forest | No labeled training data required | No confirmed failure accuracy |
| Temperature IQR | Interpretable statistical alerts | Dataset-dependent thresholds |
| Hybrid OR logic | Complementary detection | Potential additional false alerts |
| Static dashboard | Simple deployment | No real-time backend |
| Modular architecture | Maintainability and testing | Additional module coordination |

## 16. Future Architecture Improvements

Potential extensions include:

- Independent model evaluation datasets.
- Machine-specific operating thresholds.
- Time-series anomaly detection.
- REST API integration.
- Database storage.
- Continuous integration.
- Automated frontend testing.
- Model drift monitoring.
- Real-time manufacturing data ingestion.
