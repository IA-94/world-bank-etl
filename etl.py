import json
from pathlib import Path

import requests

# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# API configuration
BASE_URL = "https://data360api.worldbank.org/data360/data"

params = {
    "DATABASE_ID": "WB_WDI",
    "INDICATOR": "WB_WDI_NV_IND_MANF_ZS",
    "REF_AREA": "CHL",
    "timePeriodFrom": 2000,
    "timePeriodTo": 2024,
    "top": 100
}

# Send HTTP request
response = requests.get(
    BASE_URL,
    params=params,
    timeout=30
)

# Inspect HTTP response
print(f"Request URL: {response.url}")
print(f"Status code: {response.status_code}")

# Validate HTTP response
response.raise_for_status()

# Deserialize JSON response
data = response.json()

# Inspect response structure
observations = data["value"]

print("\n--- Response summary ---")
print(f"Response type: {type(data).__name__}")
print(f"Response keys: {list(data.keys())}")
print(f"Reported observations: {data['count']}")
print(f"Retrieved observations: {len(observations)}")

# Inspect observation structure
if observations:
    first_observation = observations[0]

    print("\n--- Observation structure ---")
    print(f"Number of fields: {len(first_observation)}")

    for key, value in first_observation.items():
        print(f"{key}: {value} ({type(value).__name__})")

# Profile retrieved observations
countries = {obs["REF_AREA"] for obs in observations}
indicators = {obs["INDICATOR"] for obs in observations}
years = [int(obs["TIME_PERIOD"]) for obs in observations]
units = {obs["UNIT_MEASURE"] for obs in observations}

expected_years = set(range(2000, 2025))
retrieved_years = set(years)

missing_years = expected_years - retrieved_years
unexpected_years = retrieved_years - expected_years

missing_values = sum(
    obs["OBS_VALUE"] is None
    for obs in observations
)

duplicate_years = len(years) - len(retrieved_years)

print("\n--- Data profile ---")
print(f"Countries: {countries}")
print(f"Indicators: {indicators}")
print(f"Units: {units}")
print(f"Retrieved years: {sorted(retrieved_years)}")
print(f"Missing years: {sorted(missing_years)}")
print(f"Unexpected years: {sorted(unexpected_years)}")
print(f"Duplicate year occurrences: {duplicate_years}")
print(f"Missing observation values: {missing_values}")

RAW_DIR.mkdir(parents=True, exist_ok=True)

# Define output file
raw_file = RAW_DIR / "manufacturing_chl_2000_2024.json"

# Persist original API response
with raw_file.open("wb") as file:
    file.write(response.content)

print("\n--- Raw data persistence ---")
print(f"Output file: {raw_file}")
print(f"File size: {raw_file.stat().st_size} bytes")

# Verify persisted data integrity
persisted_bytes = raw_file.read_bytes()

binary_match = persisted_bytes == response.content

# Deserialize persisted JSON
with raw_file.open("r", encoding="utf-8") as file:
    persisted_data = json.load(file)

semantic_match = persisted_data == data

print("\n--- Persistence validation ---")
print(f"Original response size: {len(response.content)} bytes")
print(f"Persisted file size: {len(persisted_bytes)} bytes")
print(f"Binary integrity: {binary_match}")
print(f"Semantic integrity: {semantic_match}")
print(f"Persisted observations: {len(persisted_data['value'])}")

# Enforce integrity requirements
if not binary_match or not semantic_match:
    raise ValueError("Raw data integrity validation failed.")

print("Raw data integrity validation passed.")
