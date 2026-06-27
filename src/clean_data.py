"""Data cleaning entry points for telecom alarm records."""

from __future__ import annotations

import logging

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


def clean_alarm_data(data: pd.DataFrame) -> pd.DataFrame:
    """Clean alarm data by normalizing values, timestamps, and duplicates."""
    logger.info("Cleaning %d alarm records", len(data))
    _validate_columns(data)

    cleaned_data = data[REQUIRED_COLUMNS].copy()
    cleaned_data = cleaned_data.replace(r"^\s*$", pd.NA, regex=True)
    cleaned_data = cleaned_data.fillna(
        {
            "Technology": "Unknown",
            "Severity": "Unknown",
            "Vendor": "Unknown",
            "Region": "Unknown",
        }
    )
    cleaned_data["Timestamp"] = pd.to_datetime(
        cleaned_data["Timestamp"],
        errors="coerce",
    )
    cleaned_data = cleaned_data.dropna(subset=CRITICAL_COLUMNS)
    cleaned_data = cleaned_data.drop_duplicates()
    cleaned_data = cleaned_data.sort_values(
        by=["Timestamp", "Site_ID", "Alarm_Name"]
    ).reset_index(drop=True)

    logger.info("Cleaned alarm data contains %d records", len(cleaned_data))
    return cleaned_data


def _validate_columns(data: pd.DataFrame) -> None:
    """Validate required columns for alarm cleaning."""
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in data.columns
    ]

    if missing_columns:
        logger.error("Missing required cleaning columns: %s", missing_columns)
        raise ValueError(
            f"Missing required cleaning columns: {', '.join(missing_columns)}"
        )
