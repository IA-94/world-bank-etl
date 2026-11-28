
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

## Implemented Functionality

### Extraction

- HTTP GET requests with configurable query parameters.
- HTTP response status validation.
- JSON deserialization.
- Response structure inspection.
- Data profiling and completeness checks.
- Raw JSON persistence.
- Binary and semantic integrity validation.

### Data Quality

The initial extraction returned 25 annual observations,
with no missing years, duplicate years or null
observation values.

## Architecture

The project follows a modular, function-based architecture,
applying separation of concerns to configuration,
data extraction and pipeline orchestration.

The extraction module exposes reusable functions that
can be executed independently of the main pipeline.

### Execution Flow

```mermaid
flowchart TD
    A[etl.py] --> B[extract]
    C[config.py] -. Configuration .-> B
    B --> D[Fetch data]
    D --> E[Deserialize JSON]
    E --> F[Inspect response]
    F --> G[Profile data]
    G --> H[Persist raw data]
    H --> I[Validate integrity]
    I --> J[Raw JSON file]
```

## Project Structure

```text
world-bank-etl/
├── data/
│   └── raw/
├── pipeline/
│   ├── __init__.py
│   ├── config.py
│   └── extract.py
├── .gitignore
├── etl.py
├── README.md
└── requirements.txt
```

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `etl.py` | Pipeline entry point and orchestration |
| `pipeline/__init__.py` | Python package initialization |
| `pipeline/config.py` | Centralized project and API configuration |
| `pipeline/extract.py` | Data extraction, profiling, persistence and integrity validation |
| `data/raw/` | Original API responses |
| `requirements.txt` | Python dependency specification |

The raw data directory is generated during execution
and excluded from Git version control.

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

The raw API response will be saved to:

`data/raw/manufacturing_chl_2000_2024.json`

## Testing and Validation

The extraction module has undergone manual regression
testing following its architectural refactoring.

Verified results:

- HTTP request execution.
- Correct output path resolution.
- Complete retrieval of 25 annual observations.
- Consistent data profiling results.
- Binary and semantic integrity validation.
- Identical SHA-256 hashes before and after refactoring.
- Independent execution of the data profiling function.

Automated regression tests have not yet been implemented.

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
- [ ] Data transformation
- [ ] Data loading
- [ ] Exploratory data analysis
- [ ] Pipeline deployment

## Current Limitations

- Single country and indicator.
- Static extraction configuration and output filename.
- No pagination support.
- No automatic retry mechanism.
- Data profiling checks are not yet enforced.
- Raw data is overwritten on each execution.
- No automated test suite.
- Console-based reporting instead of structured logging.
