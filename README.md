
# World Bank ETL Pipeline

## Objective

Develop a reproducible ETL pipeline to extract,
transform and load economic and industrial
development indicators from the World Bank API.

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

- Python 3.14.8
- Requests
- Git
- Visual Studio Code
- Pandas 3.1.1
- SQLite 3.50.4
- Matplotlib 3.11.2

## Implemented Functionality

### Extraction

- HTTP GET requests with configurable query parameters.
- HTTP response status validation.
- JSON deserialization.
- Response structure inspection.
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

The initial extraction returned 25 annual observations,
with no missing years, duplicate years or null
observation values.

Data quality requirements are defined through centralized
configuration and schema specifications and enforced by
dedicated validation functions before and after transformation.

Invalid datasets are rejected before processed data
persistence.

### Loading

- Independent ingestion and revalidation of processed CSV data.
- SQLite database initialization using version-controlled SQL.
- Database-level data quality constraints.
- Parameterized bulk upserts.
- Automatic transaction commit and rollback.
- Idempotent loading for identical input.

### Exploratory data analysis and visualization

- Descriptive statistical analysis.
- Absolute and relative change calculations.
- Annual absolute and relative variation analysis.
- Moving average computation.
- Period-level aggregation and comparison.
- Trend visualization.
- Annual change visualization.
- Period comparison visualization.

## Architecture

The project follows a modular, function-based architecture,
applying separation of concerns to configuration,
data extraction, transformation, schema definition,
validation, processed data persistence, loading and pipeline
orchestration.

The extraction, transformation and loading modules
expose reusable functions that can be executed
independently of the main pipeline.

### Execution Flow

```mermaid
flowchart TD
    A[etl.py] --> B[Extract]
    B --> C[Raw JSON]
    C --> D[Source validation]
    D --> E[Transform]
    E --> F[Processed data validation]
    F --> G[CSV serialization]
    G --> H[Round-trip validation]
    H --> I[Processed CSV]
    I --> J[Load]
    J --> M[SQLite Database]
    K -.-> J
    N[create_observations.sql] -.-> J

    K[config.py] -.-> B
    K -.-> F
    L[schema.py] -.-> E
    L -.-> D
    L -.-> F
```

## Project Structure

```text
world-bank-etl/
├── data/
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
├── .gitignore
├── analyze.py
├── etl.py
├── README.md
└── requirements.txt
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `etl.py` | Pipeline entry point and orchestration |
| `analyze.py` | Exploratory data analysis, visualization generation and analytical reporting |
| `pipeline/__init__.py` | Python package initialization |
| `pipeline/config.py` | Centralized project and API configuration |
| `pipeline/extract.py` | Data extraction, profiling, persistence and integrity validation |
| `pipeline/load.py` | Data load, integrity validation (second layer) |
| `data/raw/` | Original API responses |
| `requirements.txt` | Python dependency specification |
| `pipeline/schema.py` | Centralized column mappings, target data types, composite key and dimensional requirements |
| `pipeline/transform.py` | Data ingestion, transformation and processed data persistence |
| `pipeline/validation.py` | Source and processed data quality enforcement |
| `data/processed/` | Validated and standardized datasets |
| `data/database` | Loaded and validated database |
| `pipeline/sql/create_observations.sql` | Relational database schema and constraints |

Raw, processed data, and database directories are generated
during pipeline execution and excluded from Git
version control.

## Target Schema

The processed dataset contains one annual aggregate
indicator observation per database, indicator, country
and reference year.

| Column | Data Type |
|---|---|
| database_id | string |
| indicator_id | string |
| country_code | string |
| year | int64 |
| value | float64 |
| unit | string |
| unit_multiplier | int64 |
| frequency | string |

### Composite Key

- database_id
- indicator_id
- country_code
- year

### Data Quality Requirements

- Exact target schema and data types.
- No missing target values.
- Unique composite keys.
- Finite numerical measurements.
- Complete requested temporal coverage.
- Consistent extraction scope.
- Consistent measurement metadata.
- Aggregate annual observations only.

## Execution

### 1. Create a virtual environment

```bash
python -m venv .venv
```

### 2. Activate the virtual environment

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Execute the pipeline

```bash
python etl.py
```

### 5. Execute the analysis

```bash
python analyze.py
```

### 6. Generated Outputs

- Raw data: `data/raw/manufacturing_chl_2000_2024.json`
- Processed data: `data/processed/manufacturing_chl_2000_2024.csv`
- Database: `data/database/world_bank.db`
- Analytical figure: `reports/figures/trend.png`
- Analytical figure: `reports/figures/annual_changes.png`
- Analytical figure: `reports/figures/period_averages.png`

## Testing and Validation

The pipeline has undergone manual component-level,
regression, integration and end-to-end testing.

| Test | Result |
|---|---|
| Extraction regression testing | Passed |
| Import safety | Passed |
| Transformation of valid data | Passed |
| Negative data quality tests | 8/8 passed |
| Original DataFrame preservation | Passed |
| CSV round-trip integrity | Passed |
| Deterministic processed output | Passed |
| End-to-end pipeline execution | Passed |
| Raw-to-processed consistency | Passed |
| Database constraint negative tests | 8/8 passed |
| Database loading idempotency | Passed |
| CSV-to-database consistency | Passed |
| Repeated end-to-end ETL execution | Passed |

Negative testing covered duplicate observations,
missing years, incorrect country codes, invalid
dimensional granularity, missing measurements,
infinite measurements, fractional years and
non-numerical measurements.

Automated tests have not yet been registered in a
permanent test suite.

## Exploratory Data Analysis

The analytical module retrieves validated observations
directly from the SQLite database using parameterized SQL
queries and Pandas.

The analysis examines the evolution of manufacturing
value added as a percentage of Chilean GDP between
2000 and 2024.

### Long-Term Trend

![Manufacturing share trend](reports/figures/trend.png)

Manufacturing's share of Chilean GDP decreased from
15.19% in 2000 to 9.37% in 2024, representing a decline
of 5.82 percentage points, or 38.31% relative to its
initial value.

### Annual Changes

![Annual changes](reports/figures/annual_changes.png)

The largest annual decrease occurred in 2005
(-1.40 percentage points), while the largest annual
increase occurred in 2022 (+0.94 percentage points).

### Period Comparison

![Period averages](reports/figures/period_averages.png)

| Period | Average Manufacturing Share |
|---|---:|
| 2000–2008 | 13.49% |
| 2009–2016 | 9.99% |
| 2017–2024 | 9.22% |

The results indicate a substantial initial decline,
followed by relative stabilization and a partial
recovery after the minimum reached in 2021.

A declining share of GDP does not necessarily imply
a decline in absolute manufacturing output.

## Project Status

- [x] Project workspace configuration
- [x] Virtual environment setup
- [x] Dependency management
- [x] Git repository initialization
- [x] API data extraction
- [x] Initial data profiling
- [x] Raw data persistence
- [x] Raw data integrity validation
- [x] Modular pipeline architecture
- [x] Manual regression testing
- [x] Target schema definition
- [x] Data transformation
- [x] Data quality enforcement
- [x] Processed data persistence
- [x] Negative testing
- [x] End-to-end integration testing
- [x] Data loading
- [x] Exploratory data analysis
- [ ] Pipeline deployment

## Current Limitations

- Single country and indicator.
- Static extraction configuration and output filenames.
- No pagination support.
- No automatic retry mechanism.
- Restricted to annual aggregate observations.
- No historical raw or processed data versioning.
- CSV requires an external schema definition.
- No transactional consistency across pipeline stages.
- No automated test suite.
- Console-based reporting instead of structured logging.
