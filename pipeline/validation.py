
"""Data quality validation for World Bank observations."""

import math

import pandas as pd

from pipeline.schema import (
    COLUMN_MAPPING,
    TARGET_COLUMNS,
    TARGET_DTYPES,
    KEY_COLUMNS,
    AGGREGATE_DIMENSIONS
)


def validate_raw_response(data):
    """Validate the structure of the raw API response."""

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")

    if "count" not in data or "value" not in data:
        raise ValueError("Missing required response fields.")

    observations = data["value"]

    if not isinstance(observations, list):
        raise ValueError("Expected a list of observations.")

    if not all(isinstance(obs, dict) for obs in observations):
        raise ValueError("Invalid observation structure.")

    if type(data["count"]) is not int:
        raise ValueError("Invalid reported observation count.")

    if data["count"] != len(observations):
        raise ValueError("Reported and retrieved counts differ.")


def validate_raw_grain(df):
    """Validate required source fields and dimensional grain."""

    if df.empty:
        raise ValueError("Raw dataset is empty.")

    required_columns = (
        set(COLUMN_MAPPING)
        | set(AGGREGATE_DIMENSIONS)
    )

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing source columns: {sorted(missing_columns)}"
        )

    for column, expected in AGGREGATE_DIMENSIONS.items():

        if expected is None:
            valid = df[column].isna()
        else:
            valid = df[column].eq(expected).fillna(False)

        if not valid.all():
            raise ValueError(
                f"Unexpected dimensional values in {column}."
            )


def validate_processed_data(df, params, metadata):
    """Enforce the processed dataset's data contract."""

    # Schema and column order
    if list(df.columns) != TARGET_COLUMNS:
        raise ValueError("Invalid target schema.")

    # Completeness
    null_columns = df.columns[df.isna().any()].tolist()

    if null_columns:
        raise ValueError(
            f"Missing values in columns: {null_columns}"
        )

    # Data types
    for column, expected_dtype in TARGET_DTYPES.items():

        expected = pd.api.types.pandas_dtype(expected_dtype)

        if df[column].dtype != expected:
            raise ValueError(
                f"Invalid data type in {column}."
            )

    # Numerical validity
    if not df["value"].map(math.isfinite).all():
        raise ValueError("Non-finite measurement values.")

    # Composite key uniqueness
    if df.duplicated(subset=KEY_COLUMNS).any():
        raise ValueError("Duplicate composite keys detected.")

    # Scope and measurement consistency
    expected_values = {
        "database_id": params["DATABASE_ID"],
        "indicator_id": params["INDICATOR"],
        "country_code": params["REF_AREA"],
        **metadata
    }

    for column, expected in expected_values.items():

        if not df[column].eq(expected).all():
            raise ValueError(
                f"Unexpected values in {column}."
            )

    # Temporal coverage
    expected_years = set(
        range(
            params["timePeriodFrom"],
            params["timePeriodTo"] + 1
        )
    )

    actual_years = set(df["year"])

    missing_years = expected_years - actual_years
    unexpected_years = actual_years - expected_years

    if missing_years or unexpected_years:
        raise ValueError(
            f"Invalid temporal coverage. "
            f"Missing: {sorted(missing_years)}. "
            f"Unexpected: {sorted(unexpected_years)}."
        )

    # Observation count
    if len(df) != len(expected_years):
        raise ValueError("Unexpected observation count.")

    print("Processed data validation passed.")
