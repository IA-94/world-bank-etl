
"""Main entry point for the World Bank ETL pipeline."""

from pipeline.config import PROCESSED_FILE
from pipeline.extract import extract
from pipeline.transform import transform, save_processed_data


def main():
    """Execute the ETL pipeline."""

    raw_file = extract()

    df = transform(raw_file)

    save_processed_data(df, PROCESSED_FILE)

    print("\nPipeline execution completed successfully.")


if __name__ == "__main__":
    main()
