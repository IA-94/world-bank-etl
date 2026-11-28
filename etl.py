"""Main entry point for the World Bank ETL pipeline."""

from pipeline.extract import extract


def main():
    """Execute the ETL pipeline."""

    extract()


if __name__ == "__main__":
    main()
