
-- Relational schema for World Bank annual aggregate observations.

CREATE TABLE IF NOT EXISTS observations (

    database_id TEXT NOT NULL
        CHECK (length(trim(database_id)) > 0),

    indicator_id TEXT NOT NULL
        CHECK (length(trim(indicator_id)) > 0),

    country_code TEXT NOT NULL
        CHECK (length(trim(country_code)) > 0),

    year INTEGER NOT NULL
        CHECK (year BETWEEN 1 AND 9999),

    value REAL NOT NULL
        CHECK (
            value BETWEEN -1.7976931348623157e308
                      AND  1.7976931348623157e308
        ),

    unit TEXT NOT NULL
        CHECK (length(trim(unit)) > 0),

    unit_multiplier INTEGER NOT NULL,

    frequency TEXT NOT NULL
        CHECK (frequency = 'A'),

    PRIMARY KEY (
        database_id,
        indicator_id,
        country_code,
        year
    )

) STRICT;
