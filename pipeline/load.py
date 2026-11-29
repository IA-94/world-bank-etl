
"""Relational database loading for World Bank observations."""

import sqlite3

from contextlib import closing

from pipeline.config import (
    API_PARAMS,
    EXPECTED_METADATA,
    DATABASE_SCHEMA_FILE
)

from pipeline.transform import read_processed_data
from pipeline.validation import validate_processed_data

UPSERT_SQL = """
    INSERT INTO observations (
        database_id,
        indicator_id,
        country_code,
        year,
        value,
        unit,
        unit_multiplier,
        frequency
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)

    ON CONFLICT (
        database_id,
        indicator_id,
        country_code,
        year
    )
    DO UPDATE SET
        value = excluded.value,
        unit = excluded.unit,
        unit_multiplier = excluded.unit_multiplier,
        frequency = excluded.frequency
"""


def connect_database(database_file):
    """Establish a connection to the SQLite database."""

    database_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        database_file,
        autocommit=False
    )

    return connection


def initialize_database(connection):
    """Initialize the relational database schema."""

    sql = DATABASE_SCHEMA_FILE.read_text(
        encoding="utf-8"
    )

    connection.execute(sql).close()


def prepare_records(df):
    """Convert observations into database-compatible records."""

    records = [
        (
            str(row.database_id),
            str(row.indicator_id),
            str(row.country_code),
            int(row.year),
            float(row.value),
            str(row.unit),
            int(row.unit_multiplier),
            str(row.frequency)
        )
        for row in df.itertuples(index=False)
    ]

    return records


def upsert_observations(connection, records):
    """Upsert observations using parameterized bulk execution."""

    with closing(connection.executemany(
        UPSERT_SQL,
        records
    )) as cursor:

        affected_count = cursor.rowcount

    return affected_count


def load(processed_file, database_file):
    """Execute the relational database loading stage."""

    df = read_processed_data(processed_file)

    validate_processed_data(
        df,
        API_PARAMS,
        EXPECTED_METADATA
    )

    records = prepare_records(df)

    with closing(
        connect_database(database_file)
    ) as connection:

        with connection:

            initialize_database(connection)

            affected_count = upsert_observations(
                connection,
                records
            )

            if affected_count != len(records):
                raise ValueError(
                    "Unexpected number of affected observations."
                )

    print("\n--- Database loading ---")
    print(f"Database file: {database_file}")
    print(f"File size: {database_file.stat().st_size} bytes")
    print(f"Prepared observations: {len(records)}")
    print(f"Affected observations: {affected_count}")
    print("Database loading completed successfully.")

    return database_file
