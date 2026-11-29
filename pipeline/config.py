"""Project and API configuration."""

from pathlib import Path


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# API configuration
BASE_URL = "https://data360api.worldbank.org/data360/data"

API_PARAMS = {
    "DATABASE_ID": "WB_WDI",
    "INDICATOR": "WB_WDI_NV_IND_MANF_ZS",
    "REF_AREA": "CHL",
    "timePeriodFrom": 2000,
    "timePeriodTo": 2024,
    "top": 100
}

REQUEST_TIMEOUT = 30

# Raw data output
RAW_FILE = RAW_DIR / "manufacturing_chl_2000_2024.json"

# Expected measurement metadata
EXPECTED_METADATA = {
    "unit": "PT_GDP",
    "unit_multiplier": 0,
    "frequency": "A"
}

# Processed data output
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_FILE = (
    PROCESSED_DIR / "manufacturing_chl_2000_2024.csv"
)

# Database configuration
DATABASE_DIR = PROJECT_ROOT / "data" / "database"

DATABASE_FILE = DATABASE_DIR / "world_bank.db"

# SQL schema definition
SQL_DIR = PROJECT_ROOT / "pipeline" / "sql"

DATABASE_SCHEMA_FILE = SQL_DIR / "create_observations.sql"
