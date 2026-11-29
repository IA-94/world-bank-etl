# World Bank ETL Pipeline

[![World Bank ETL Pipeline](https://github.com/IA-94/world-bank-etl/actions/workflows/pipeline.yml/badge.svg?branch=main)](https://github.com/IA-94/world-bank-etl/actions/workflows/pipeline.yml)

## Objective

Develop a reproducible ETL pipeline to extract, transform and load economic and industrial development indicators from the World Bank API, and use the resulting data for exploratory analysis and visualization. The project demonstrates the complete workflow from an external data source to analytical reporting, with automated execution through GitHub Actions.

## Data Source

[World Bank Data360 API](https://data360.worldbank.org/en/api)

### Current Extraction Scope

- Database: World Development Indicators (WDI)
- Indicator: Manufacturing, value added (% of GDP)
- Indicator ID: `WB_WDI_NV_IND_MANF_ZS`
- Country: Chile (CHL)
- Period: 2000–2024
- Frequency: Annual

## Technology Stack

- Python 3.14 (tested with 3.14.8 on Windows and 3.14.10 on Ubuntu)
- Requests
- Pandas 3.1.1
- SQLite (local version: 3.50.4; accessed through Python's `sqlite3` module)
- Matplotlib 3.11.2
- Git and GitHub
- Visual Studio Code
- GitHub Actions and YAML

## Implemented Functionality

### Extraction

- HTTP GET requests with configurable query parameters and request timeout.
- HTTP response status validation.
- JSON deserialization and response structure inspection.
- Data profiling and completeness checks.
- Raw JSON persistence.
- Binary and semantic integrity validation.

### Transformation

- Independent ingestion of persisted raw JSON data.
- Conversion of raw observations into Pandas DataFrames.
- Centralized target schema definition.
- Column selection and renaming.
- Strict numerical and data type conversion.
- Deterministic sorting by composite key.
- Source and processed data validation.
- CSV serialization and schema-aware deserialization.
- Round-trip integrity validation.
- Temporary file persistence and atomic replacement.
- Idempotent processed output for identical raw input.

### Data Quality

The initial extraction returned 25 annual observations, with no missing years, duplicate years or null observation values.

Data quality requirements are defined through centralized configuration and schema specifications and enforced by dedicated validation functions before and after transformation. Invalid datasets are rejected before processed data persistence. The loading stage revalidates the processed dataset, and relational database constraints provide an additional layer of protection.

### Loading

- Independent ingestion and revalidation of processed CSV data.
- SQLite database initialization using version-controlled SQL.
- Database-level data quality constraints.
- Parameterized bulk upserts using `sqlite3.executemany()`.
- Automatic transaction commit and rollback through context managers.
- Idempotent logical database contents for identical input.

### Exploratory Data Analysis and Visualization

- Parameterized SQL queries through read-only SQLite connections.
- Descriptive statistical analysis.
- Absolute and relative change calculations.
- Annual absolute and relative variation analysis.
- Five-year trailing moving average computation.
- Period-level aggregation and comparison.
- Trend, annual change and period comparison visualizations.
- PNG figure generation for analytical reporting.

## Architecture

The project follows a modular, function-based architecture, applying separation of concerns to configuration, extraction, transformation, schema definition, validation, persistence, loading, orchestration and analytical reporting.

The extraction, transformation and loading modules expose reusable functions that can be executed independently of the main pipeline. Persisted intermediate datasets allow stages to be executed separately. The analytical script consumes data directly from the SQLite database.

### Execution Flow

```mermaid
flowchart TD
    W[World Bank Data360 API] --> B[Extract]
    A[etl.py] -.-> B
    B --> C[Raw JSON]
    C --> D[Source validation]
    D --> E[Transform]
    E --> F[Processed data validation]
    F --> G[CSV serialization]
    G --> H[Round-trip validation]
    H --> I[Processed CSV]
    I --> R[Loading-stage revalidation]
    R --> J[Load with upserts]
    J --> M[SQLite database]
    M --> P[analyze.py]
    P --> Q[Analytical figures]

    K[config.py] -.-> B
    K -.-> F
    K -.-> R
    K -.-> J
    K -.-> P
    L[schema.py] -.-> D
    L -.-> E
    L -.-> F
    N[create_observations.sql] -.-> J
```

## Project Structure

```text
world-bank-etl/
├── .github/
│   └── workflows/
│       └── pipeline.yml
├── data/                         # Generated during execution; ignored by Git
│   ├── database/
│   ├── raw/
│   └── processed/
├── pipeline/
│   ├── sql/
│   │   └── create_observations.sql
│   ├── __init__.py
│   ├── config.py
│   ├── extract.py
│   ├── load.py
│   ├── schema.py
│   ├── transform.py
│   └── validation.py
├── reports/
│   └── figures/
│       ├── trend.png
│       ├── annual_changes.png
│       └── period_averages.png
├── .gitignore
├── analyze.py
├── etl.py
├── README.md
└── requirements.txt
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `etl.py` | ETL entry point and orchestration |
| `analyze.py` | Exploratory data analysis, visualization generation and analytical reporting |
| `pipeline/__init__.py` | Python package initialization |
| `pipeline/config.py` | Centralized project and API configuration |
| `pipeline/extract.py` | Data extraction, profiling, persistence and integrity validation |
| `pipeline/schema.py` | Centralized column mappings, target data types, composite key and dimensional requirements |
| `pipeline/transform.py` | Data ingestion, transformation and processed data persistence |
| `pipeline/validation.py` | Source and processed data quality enforcement |
| `pipeline/load.py` | Processed data revalidation, database initialization and transactional upserts |
| `pipeline/sql/create_observations.sql` | Relational database schema and constraints |
| `.github/workflows/pipeline.yml` | Continuous integration and automated pipeline execution |
| `requirements.txt` | Python dependency specification |
| `data/raw/` | Original API responses |
| `data/processed/` | Validated and standardized datasets |
| `data/database/` | Generated SQLite database |
| `reports/figures/` | Analytical visualizations |

Raw data, processed data and database directories are generated during pipeline execution and excluded from Git version control. Selected analytical figures are intentionally tracked so that results can be viewed directly in this README without executing the pipeline.

## Target Schema

The processed dataset contains one annual aggregate indicator observation per database, indicator, country and reference year. The same logical schema is persisted in the SQLite `observations` table.

| Column | Pandas Data Type | SQLite Data Type |
|---|---|---|
| `database_id` | string | TEXT |
| `indicator_id` | string | TEXT |
| `country_code` | string | TEXT |
| `year` | int64 | INTEGER |
| `value` | float64 | REAL |
| `unit` | string | TEXT |
| `unit_multiplier` | int64 | INTEGER |
| `frequency` | string | TEXT |

### Composite Key

The composite primary key consists of `database_id`, `indicator_id`, `country_code` and `year`.

### Data Quality Requirements

- Exact target schema and data types.
- No missing target values.
- Unique composite keys.
- Finite numerical measurements.
- Complete requested temporal coverage.
- Consistent extraction scope.
- Consistent measurement metadata.
- Aggregate annual observations only.

### Relational Database Constraints

The SQLite table uses `STRICT` typing, `NOT NULL` constraints, a composite primary key and `CHECK` constraints for nonempty identifiers and units, valid year ranges, finite numerical measurements and annual frequency.

Parameterized upserts insert new observations and update existing observations with matching composite keys. The database stores the latest loaded values rather than historical versions of each observation.

## Execution

The project uses Python 3.14 and requires internet access to retrieve data from the World Bank API and install dependencies. Execute the following commands from the repository root.

### 1. Clone the repository

```bash
git clone https://github.com/IA-94/world-bank-etl.git
cd world-bank-etl
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Use `python3` instead of `python` when required by the local installation, ensuring that it points to Python 3.14.

### 4. Install and verify dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### 5. Execute the ETL pipeline

```bash
python etl.py
```

### 6. Execute the analysis

```bash
python analyze.py
```

### 7. Generated Outputs

- Raw data: `data/raw/manufacturing_chl_2000_2024.json`
- Processed data: `data/processed/manufacturing_chl_2000_2024.csv`
- Database: `data/database/world_bank.db`
- Analytical figure: `reports/figures/trend.png`
- Analytical figure: `reports/figures/annual_changes.png`
- Analytical figure: `reports/figures/period_averages.png`

## Pipeline Automation

The project implements continuous integration and automated pipeline execution using [GitHub Actions](https://github.com/IA-94/world-bank-etl/actions).

The workflow is defined in `.github/workflows/pipeline.yml` and executes on a GitHub-hosted Ubuntu runner using Python 3.14. It is configured to run on pushes to `main` and `feature/**` branches and supports manual execution through `workflow_dispatch` once the workflow is available on the default branch.

```mermaid
flowchart TD
    A[Git push or manual trigger] --> B[Checkout repository]
    B --> C[Set up Python 3.14]
    C --> D[Install and verify dependencies]
    D --> E[Execute ETL pipeline]
    E --> F[Remove previously tracked figures from runner]
    F --> G[Execute exploratory analysis]
    G --> H[Verify generated outputs]
    H --> I[Upload analytical figures]
```

The workflow uses the non-interactive Matplotlib `Agg` backend to generate figures without a graphical interface. Before executing the analysis, previously committed figures are removed from the temporary runner workspace to ensure that newly generated files are verified.

The workflow verifies that the expected JSON, CSV, SQLite and PNG files exist and are nonempty. The three generated figures are uploaded as the `analytical-figures` artifact, retained for 14 days.

The initial automated run on the `feature/automation` branch completed successfully on Ubuntu 26.04.1 LTS with Python 3.14.10. The runner reconstructed the database with 25 observations, reproduced the analytical results and uploaded all three figures.

The runner is temporary: generated datasets and the SQLite database are not retained after execution. The workflow does not commit generated files back to the repository or deploy a persistent production pipeline.

## Testing and Validation

The pipeline has undergone manual component-level, regression, integration and end-to-end testing, as well as fresh-clone reproducibility testing and automated end-to-end execution using GitHub Actions.

| Test | Result |
|---|---|
| Extraction regression testing | Passed |
| Import safety | Passed |
| Transformation of valid data | Passed |
| Python data quality negative tests | 8/8 passed |
| Original DataFrame preservation | Passed |
| CSV round-trip integrity | Passed |
| Deterministic processed output | Passed |
| End-to-end pipeline execution | Passed |
| Raw-to-processed consistency | Passed |
| Database constraint negative tests | 8/8 passed |
| Database loading idempotency for identical input | Passed |
| CSV-to-database consistency | Passed |
| Repeated end-to-end ETL execution | Passed |
| Fresh-clone execution on Windows | Passed |
| Dependency consistency (`pip check`) | Passed on Windows and Ubuntu |
| Automated ETL and analytical execution on Ubuntu | Passed |
| Automated generated output verification | Passed |
| Automated analytical artifact upload | 3/3 figures uploaded |

Python negative testing covered duplicate observations, missing years, incorrect country codes, invalid dimensional granularity, missing measurements, infinite measurements, fractional years and non-numerical measurements.

Database negative testing covered duplicate composite keys, null measurements, invalid measurement types, fractional and invalid years, invalid frequency, infinite measurements and empty country codes.

A permanent automated unit and regression test suite has not yet been implemented. The CI workflow currently performs a live end-to-end execution and output existence checks, in addition to the validations built into the pipeline.

## Exploratory Data Analysis

The analytical module retrieves validated observations directly from the SQLite database using parameterized SQL queries and Pandas. The analysis examines the evolution of manufacturing value added as a percentage of Chilean GDP between 2000 and 2024.

### Long-Term Trend

![Manufacturing share trend](reports/figures/trend.png)

Manufacturing's share of Chilean GDP decreased from 15.19% in 2000 to 9.37% in 2024, representing a decline of 5.82 percentage points, or 38.31% relative to its initial value.

### Annual Changes

![Annual changes](reports/figures/annual_changes.png)

The largest annual decrease occurred in 2005 (-1.40 percentage points), while the largest annual increase occurred in 2022 (+0.94 percentage points).

### Period Comparison

![Period averages](reports/figures/period_averages.png)

| Period | Average Manufacturing Share |
|---|---:|
| 2000–2008 | 13.49% |
| 2009–2016 | 9.99% |
| 2017–2024 | 9.22% |

The results indicate a substantial initial decline, followed by relative stabilization and a partial recovery after the minimum reached in 2021. The selected periods are exploratory intervals rather than established economic regimes.

A declining share of GDP does not necessarily imply a decline in absolute manufacturing output. These descriptive results do not establish the economic causes of the observed trend.

## Project Status

- [x] Project workspace configuration
- [x] Virtual environment setup and dependency management
- [x] Git version control and GitHub integration
- [x] API data extraction and profiling
- [x] Raw data persistence and integrity validation
- [x] Modular pipeline architecture
- [x] Target schema definition
- [x] Data transformation and quality enforcement
- [x] Processed data persistence and integrity validation
- [x] Relational database initialization and constraints
- [x] Transactional and repeatable database loading
- [x] Manual regression and negative testing
- [x] End-to-end integration testing
- [x] Exploratory data analysis and visualization
- [x] Public GitHub repository publication
- [x] Fresh-clone reproducibility testing
- [x] Cross-platform execution on Windows and Ubuntu
- [x] Continuous integration with GitHub Actions
- [x] Automated analytical artifact generation

## Current Limitations

- Single country and indicator in the current configuration.
- Static extraction configuration, output filenames and analytical periods.
- No pagination support or automatic retry mechanism.
- Restricted to annual aggregate observations.
- No historical raw or processed data versioning, or database observation revision history.
- CSV requires an external schema definition.
- No transactional consistency across the entire pipeline; transaction management applies to database loading.
- No permanent automated unit and regression test suite; dedicated rollback and revised-observation upsert tests remain pending.
- Live automated execution depends on external API availability and source data quality.
- Console-based reporting instead of structured logging.
- No scheduled data refresh or persistent production deployment.
- Cross-platform execution has been verified on Windows and Ubuntu, but not macOS.