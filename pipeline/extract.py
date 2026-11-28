"""Data extraction from the World Bank Data360 API."""

import json

import requests

from pipeline.config import (
    BASE_URL,
    API_PARAMS,
    REQUEST_TIMEOUT,
    RAW_FILE
)


def fetch_data(url, params, timeout):
    """Retrieve data and validate the HTTP response."""

    response = requests.get(
        url,
        params=params,
        timeout=timeout
    )

    print(f"Request URL: {response.url}")
    print(f"Status code: {response.status_code}")

    response.raise_for_status()

    return response


def inspect_response(data):
    """Inspect the response and observation structure."""

    observations = data["value"]

    print("\n--- Response summary ---")
    print(f"Response type: {type(data).__name__}")
    print(f"Response keys: {list(data.keys())}")
    print(f"Reported observations: {data['count']}")
    print(f"Retrieved observations: {len(observations)}")

    if observations:
        first_observation = observations[0]

        print("\n--- Observation structure ---")
        print(f"Number of fields: {len(first_observation)}")

        for key, value in first_observation.items():
            print(f"{key}: {value} ({type(value).__name__})")

    return observations


def profile_data(observations, start_year, end_year):
    """Profile the retrieved observations."""

    countries = {obs["REF_AREA"] for obs in observations}
    indicators = {obs["INDICATOR"] for obs in observations}
    years = [int(obs["TIME_PERIOD"]) for obs in observations]
    units = {obs["UNIT_MEASURE"] for obs in observations}

    expected_years = set(range(start_year, end_year + 1))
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


def save_raw_data(content, raw_file):
    """Persist the original HTTP response body."""

    raw_file.parent.mkdir(parents=True, exist_ok=True)

    with raw_file.open("wb") as file:
        file.write(content)

    print("\n--- Raw data persistence ---")
    print(f"Output file: {raw_file}")
    print(f"File size: {raw_file.stat().st_size} bytes")


def validate_raw_data(raw_file, original_content, original_data):
    """Validate binary and semantic integrity."""

    persisted_bytes = raw_file.read_bytes()

    binary_match = persisted_bytes == original_content

    with raw_file.open("r", encoding="utf-8") as file:
        persisted_data = json.load(file)

    semantic_match = persisted_data == original_data

    print("\n--- Persistence validation ---")
    print(f"Original response size: {len(original_content)} bytes")
    print(f"Persisted file size: {len(persisted_bytes)} bytes")
    print(f"Binary integrity: {binary_match}")
    print(f"Semantic integrity: {semantic_match}")
    print(f"Persisted observations: {len(persisted_data['value'])}")

    if not binary_match or not semantic_match:
        raise ValueError("Raw data integrity validation failed.")

    print("Raw data integrity validation passed.")


def extract():
    """Execute the complete extraction stage."""

    response = fetch_data(
        BASE_URL,
        API_PARAMS,
        REQUEST_TIMEOUT
    )

    data = response.json()

    observations = inspect_response(data)

    profile_data(
        observations,
        API_PARAMS["timePeriodFrom"],
        API_PARAMS["timePeriodTo"]
    )

    save_raw_data(response.content, RAW_FILE)

    validate_raw_data(
        RAW_FILE,
        response.content,
        data
    )

    return RAW_FILE
