
"""Schema definition for processed World Bank data."""


# Source-to-target column mapping
COLUMN_MAPPING = {
    "DATABASE_ID": "database_id",
    "INDICATOR": "indicator_id",
    "REF_AREA": "country_code",
    "TIME_PERIOD": "year",
    "OBS_VALUE": "value",
    "UNIT_MEASURE": "unit",
    "UNIT_MULT": "unit_multiplier",
    "FREQ": "frequency"
}

# Target column order
TARGET_COLUMNS = list(COLUMN_MAPPING.values())

# Target Pandas data types
TARGET_DTYPES = {
    "database_id": "string",
    "indicator_id": "string",
    "country_code": "string",
    "year": "int64",
    "value": "float64",
    "unit": "string",
    "unit_multiplier": "int64",
    "frequency": "string"
}

# Composite key
KEY_COLUMNS = [
    "database_id",
    "indicator_id",
    "country_code",
    "year"
]

# Required source dimensions for aggregate observations
AGGREGATE_DIMENSIONS = {
    "SEX": "_T",
    "AGE": "_T",
    "URBANISATION": "_T",
    "COMP_BREAKDOWN_1": "_Z",
    "COMP_BREAKDOWN_2": "_Z",
    "COMP_BREAKDOWN_3": "_Z",
    "SEGMENT": None,
    "EV_CRITERIA": None
}
