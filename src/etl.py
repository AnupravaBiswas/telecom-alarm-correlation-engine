"""ETL entry points for telecom alarm data ingestion."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd


logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "Timestamp",
    "Site_ID",
    "Technology",
    "Alarm_Name",
    "Severity",
    "Vendor",
    "Region",
]

CRITICAL_COLUMNS = ["Timestamp", "Site_ID", "Alarm_Name"]
DEFAULT_INPUT_PATH = Path("data") / "alarms.csv"
DEFAULT_OUTPUT_PATH = Path("output") / "processed_alarms.csv"


def extract(source_path: str | Path = DEFAULT_INPUT_PATH) -> pd.DataFrame:
    """Read alarm data from a CSV file."""
    csv_path = Path(source_path)
    logger.info("Reading alarm data from %s", csv_path)

    if not csv_path.exists():
        logger.error("Input file does not exist: %s", csv_path)
        raise FileNotFoundError(f"Input file does not exist: {csv_path}")

    data = pd.read_csv(csv_path)
    logger.info("Read %d alarm records", len(data))
    return data


def transform(data: pd.DataFrame) -> pd.DataFrame:
    """Validate, clean, de-duplicate, and sort alarm data."""
    logger.info("Transforming %d alarm records", len(data))
    validate_columns(data)

    cleaned_data = data[REQUIRED_COLUMNS].copy()
    cleaned_data = _normalize_missing_values(cleaned_data)
    cleaned_data["Timestamp"] = pd.to_datetime(
        cleaned_data["Timestamp"],
        errors="coerce",
    )

    before_drop_count = len(cleaned_data)
    cleaned_data = cleaned_data.dropna(subset=CRITICAL_COLUMNS)
    logger.info(
        "Dropped %d records with missing critical values",
        before_drop_count - len(cleaned_data),
    )

    before_duplicate_count = len(cleaned_data)
    cleaned_data = cleaned_data.drop_duplicates()
    logger.info(
        "Removed %d duplicate records",
        before_duplicate_count - len(cleaned_data),
    )

    cleaned_data = cleaned_data.sort_values(
        by=["Timestamp", "Site_ID", "Alarm_Name"],
    ).reset_index(drop=True)

    logger.info("Transformation complete with %d alarm records", len(cleaned_data))
    return cleaned_data


def load(
    data: pd.DataFrame,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> None:
    """Write processed alarm data to a CSV file."""
    csv_path = Path(output_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Writing %d processed alarm records to %s", len(data), csv_path)
    data.to_csv(csv_path, index=False)


def run_etl(
    source_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    """Run the full ETL flow and return the processed DataFrame."""
    raw_data = extract(source_path)
    processed_data = transform(raw_data)
    load(processed_data, output_path)
    return processed_data


def validate_columns(data: pd.DataFrame) -> None:
    """Validate that the input data contains the required alarm columns."""
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in data.columns
    ]

    if missing_columns:
        logger.error("Missing required columns: %s", missing_columns)
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")


def _normalize_missing_values(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize blanks and fill non-critical missing values."""
    normalized_data = data.replace(r"^\s*$", pd.NA, regex=True)

    fill_values = {
        "Technology": "Unknown",
        "Severity": "Unknown",
        "Vendor": "Unknown",
        "Region": "Unknown",
    }

    return normalized_data.fillna(value=fill_values)
