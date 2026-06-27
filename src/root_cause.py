"""Root cause analysis entry points."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from src.correlate import CORRELATION_RULES


logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = ["Timestamp", "Site_ID", "Alarm_Name", "Severity"]
OUTPUT_COLUMNS = [
    "Timestamp",
    "Site",
    "Alarm Name",
    "Severity",
    "Classification",
]
DEFAULT_OUTPUT_PATH = Path("output") / "root_causes.csv"


def identify_root_cause(
    alarms: pd.DataFrame,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    """Classify critical alarms as root, correlated, or independent alarms."""
    logger.info("Starting root cause classification for %d records", len(alarms))
    _validate_columns(alarms)

    if alarms.empty:
        logger.info("No alarm records provided for root cause classification")
        result = pd.DataFrame(columns=OUTPUT_COLUMNS)
        _write_root_causes(result, output_path)
        return result

    critical_alarms = alarms[REQUIRED_COLUMNS].copy()
    critical_alarms["Timestamp"] = pd.to_datetime(
        critical_alarms["Timestamp"],
        errors="coerce",
    )
    critical_alarms = critical_alarms.dropna(subset=["Timestamp", "Site_ID"])
    critical_alarms = critical_alarms[
        critical_alarms["Severity"].astype(str).str.casefold() == "critical"
    ]

    logger.info("Found %d critical alarm records", len(critical_alarms))

    result = pd.DataFrame(
        [
            {
                "Timestamp": row["Timestamp"],
                "Site": row["Site_ID"],
                "Alarm Name": row["Alarm_Name"],
                "Severity": row["Severity"],
                "Classification": _classify_alarm(str(row["Alarm_Name"])),
            }
            for _, row in critical_alarms.sort_values(
                by=["Site_ID", "Timestamp", "Alarm_Name"]
            ).iterrows()
        ],
        columns=OUTPUT_COLUMNS,
    )

    _write_root_causes(result, output_path)
    logger.info("Root cause classification complete with %d rows", len(result))
    return result


def _classify_alarm(alarm_name: str) -> str:
    """Classify a single alarm name using the correlation rule map."""
    child_alarms = {
        child_alarm
        for child_alarm_list in CORRELATION_RULES.values()
        for child_alarm in child_alarm_list
    }

    if alarm_name in CORRELATION_RULES:
        return "Root Cause"

    if alarm_name in child_alarms:
        return "Correlated Alarm"

    return "Independent Alarm"


def _validate_columns(alarms: pd.DataFrame) -> None:
    """Validate required input columns for root cause analysis."""
    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in alarms.columns
    ]

    if missing_columns:
        logger.error("Missing required RCA columns: %s", missing_columns)
        raise ValueError(
            f"Missing required RCA columns: {', '.join(missing_columns)}"
        )


def _write_root_causes(data: pd.DataFrame, output_path: str | Path) -> None:
    """Write root cause classifications to CSV."""
    csv_path = Path(output_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(csv_path, index=False)
    logger.info("Wrote root cause output to %s", csv_path)
