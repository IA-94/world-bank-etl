
"""Transformation of World Bank raw data."""

import json
from tempfile import TemporaryDirectory

import pandas as pd

from pipeline.schema import (
    COLUMN_MAPPING,
    TARGET_COLUMNS,
    TARGET_DTYPES,
    KEY_COLUMNS
)

from pipeline.config import API_PARAMS, EXPECTED_METADATA

from pipeline.validation import (
    validate_raw_response,
    validate_raw_grain,
    validate_processed_data
)

def read_raw_data(raw_file):
    """Read persisted raw JSON data."""

    with raw_file.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data


def create_dataframe(data):
    """Convert raw observations into a Pandas DataFrame."""

    observations = data["value"]

    df = pd.DataFrame(observations)

    return df


def select_and_rename_columns(df):
    """Select required columns and standardize their names."""

    selected_df = df[list(COLUMN_MAPPING.keys())].copy()

    selected_df = selected_df.rename(columns=COLUMN_MAPPING)

    return selected_df[TARGET_COLUMNS]


def convert_data_types(df):
    """Convert columns to their target data types."""

    converted_df = df.copy()

    for column in ["year", "unit_multiplier"]:
        numeric_values = pd.to_numeric(
            converted_df[column],
            errors="raise"
        )

        if numeric_values.isna().any():
            raise ValueError(f"Missing integer values in {column}.")

        if numeric_values.mod(1).ne(0).any():
            raise ValueError(f"Non-integer values in {column}.")

        if (
            numeric_values.lt(-(2 ** 63)).any()
            or numeric_values.ge(2 ** 63).any()
        ):
            raise ValueError(f"Integer values out of range in {column}.")

        converted_df[column] = numeric_values

    converted_df["value"] = pd.to_numeric(
        converted_df["value"],
        errors="raise"
    )

    converted_df = converted_df.astype(TARGET_DTYPES)

    return converted_df


def sort_observations(df):
    """Sort observations by their composite key."""

    sorted_df = df.sort_values(
        by=KEY_COLUMNS
    ).reset_index(drop=True)

    return sorted_df


def transform(raw_file):
    """Execute and validate the data transformation stage."""

    data = read_raw_data(raw_file)

    validate_raw_response(data)

    df = create_dataframe(data)

    validate_raw_grain(df)

    df = select_and_rename_columns(df)

    df = convert_data_types(df)

    df = sort_observations(df)

    validate_processed_data(
        df,
        API_PARAMS,
        EXPECTED_METADATA
    )

    return df


def read_processed_data(processed_file):
    """Read processed data using the target schema."""

    df = pd.read_csv(
        processed_file,
        dtype=TARGET_DTYPES,
        encoding="utf-8",
        float_precision="round_trip"
    )

    return df

def save_processed_data(df, processed_file):
    """Persist and verify a transformed dataset."""

    processed_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with TemporaryDirectory(
        dir=processed_file.parent
    ) as directory:

        temporary_file = (
            processed_file.__class__(directory)
            / processed_file.name
        )

        df.to_csv(
            temporary_file,
            index=False,
            encoding="utf-8",
            lineterminator="\n"
        )

        persisted_df = read_processed_data(temporary_file)

        pd.testing.assert_frame_equal(
            df,
            persisted_df,
            check_exact=True
        )

        temporary_file.replace(processed_file)

    print("\n--- Processed data persistence ---")
    print(f"Output file: {processed_file}")
    print(f"File size: {processed_file.stat().st_size} bytes")
    print(f"Persisted observations: {len(persisted_df)}")
    print("Processed data integrity validation passed.")
