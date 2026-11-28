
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

## Project Structure

```text
world-bank-etl/
├── data/
│   └── raw/
├── .gitignore
├── etl.py
├── README.md
└── requirements.txt
```

The raw data directory is generated during execution
and excluded from Git version control.

## Execution

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment and install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Execute the extraction script:

```bash
python etl.py
```

The raw API response will be saved to:

`data/raw/manufacturing_chl_2000_2024.json`

## Project Status

- [x] Project workspace configuration
- [x] Virtual environment setup
- [x] Dependency management
- [x] Git repository initialization
- [x] API data extraction
- [x] Initial data profiling
- [x] Raw data persistence
- [x] Raw data integrity validation
- [ ] Data transformation
- [ ] Data loading
- [ ] Exploratory data analysis
- [ ] Pipeline deployment

## Current Limitations

- Single country and indicator.
- Procedural implementation.
- No pagination support.
- No automatic retry mechanism.
- Data profiling checks are not yet enforced.
- Raw data is overwritten on each execution.
