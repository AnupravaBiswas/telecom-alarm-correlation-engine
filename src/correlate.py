"""Alarm correlation entry points."""

from __future__ import annotations

import logging

import pandas as pd


logger = logging.getLogger(__name__)

CORRELATION_WINDOW = pd.Timedelta(minutes=10)
REQUIRED_COLUMNS = ["Timestamp", "Site_ID", "Alarm_Name"]
OUTPUT_COLUMNS = ["Site", "Parent Alarm", "Child Alarm", "Correlation Time"]

CORRELATION_RULES: dict[str, list[str]] = {
    "Transmission Link Down": [
        "Cell Down",
        "TRX Blocked",
        "O&M Link Failure",
    ],
    "Power Failure": [
        "Cell Down",
        "Battery Low",
    ],
    "GPS Sync Lost": [
        "Cell Out of Sync",
    ],
    "BBU Failure": [
        "RRU Failure",
        "Cell Down",
    ],
}


def correlate_alarms(data: pd.DataFrame) -> pd.DataFrame:
    """Correlate child alarms to parent alarms using rule-based matching."""
    logger.info("Starting alarm correlation for %d records", len(data))
    _validate_columns(data)

    if data.empty:
        logger.info("No alarm records provided for correlation")
        return pd.DataFrame(columns=OUTPUT_COLUMNS)

    alarms = data[REQUIRED_COLUMNS].copy()
    alarms["Timestamp"] = pd.to_datetime(
        alarms["Timestamp"],
        errors="coerce",
        format="%Y-%m-%d %H:%M:%S",
    )
    invalid_timestamp_count = alarms["Timestamp"].isna().sum()

    if invalid_timestamp_count:
        logger.warning(
            "Ignoring %d alarm records with invalid timestamps",
            invalid_timestamp_count,
        )

    alarms = alarms.dropna(subset=REQUIRED_COLUMNS)
    alarms = alarms.sort_values(by=["Site_ID", "Timestamp"]).reset_index(drop=True)

    correlations: list[dict[str, object]] = []

    for site, site_alarms in alarms.groupby("Site_ID", sort=False):
        parent_alarms = site_alarms[
            site_alarms["Alarm_Name"].isin(CORRELATION_RULES)
        ]

        for _, parent in parent_alarms.iterrows():
            parent_name = str(parent["Alarm_Name"])
            parent_time = parent["Timestamp"]
            child_names = CORRELATION_RULES[parent_name]
            window_end = parent_time + CORRELATION_WINDOW

            child_matches = site_alarms[
                (site_alarms["Timestamp"] > parent_time)
                & (site_alarms["Timestamp"] <= window_end)
                & (site_alarms["Alarm_Name"].isin(child_names))
            ]

            for _, child in child_matches.iterrows():
                correlations.append(
                    {
                        "Site": site,
                        "Parent Alarm": parent_name,
                        "Child Alarm": child["Alarm_Name"],
                        "Correlation Time": child["Timestamp"] - parent_time,
                    }
                )

    result = pd.DataFrame(correlations, columns=OUTPUT_COLUMNS)
    logger.info("Created %d alarm correlations", len(result))
    return result


def _validate_columns(data: pd.DataFrame) -> None:
    """Validate that required columns exist for correlation."""
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in data.columns
    ]

    if missing_columns:
        logger.error("Missing required correlation columns: %s", missing_columns)
        raise ValueError(
            "Missing required correlation columns: "
            f"{', '.join(missing_columns)}"
        )
