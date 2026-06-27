"""Unit tests for root cause detection."""

from __future__ import annotations

import pandas as pd
import pytest

from src.root_cause import identify_root_cause


def test_identify_root_cause_classifies_critical_alarms(tmp_path) -> None:
    """Critical alarms should be classified from the correlation rules."""
    output_path = tmp_path / "root_causes.csv"
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Power Failure",
                "Severity": "Critical",
            },
            {
                "Timestamp": "2026-06-01 10:02:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Cell Down",
                "Severity": "Critical",
            },
            {
                "Timestamp": "2026-06-01 10:04:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "VSWR High",
                "Severity": "Critical",
            },
            {
                "Timestamp": "2026-06-01 10:05:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Battery Low",
                "Severity": "Major",
            },
        ]
    )

    root_causes = identify_root_cause(alarms, output_path)

    assert output_path.exists()
    assert root_causes["Classification"].tolist() == [
        "Root Cause",
        "Correlated Alarm",
        "Independent Alarm",
    ]


def test_identify_root_cause_handles_empty_dataframe(tmp_path) -> None:
    """RCA should return and write an empty result for empty valid input."""
    output_path = tmp_path / "root_causes.csv"
    alarms = pd.DataFrame(
        columns=["Timestamp", "Site_ID", "Alarm_Name", "Severity"]
    )

    root_causes = identify_root_cause(alarms, output_path)

    assert root_causes.empty
    assert list(root_causes.columns) == [
        "Timestamp",
        "Site",
        "Alarm Name",
        "Severity",
        "Classification",
    ]
    assert output_path.exists()


def test_identify_root_cause_raises_for_missing_columns() -> None:
    """RCA should reject incomplete schemas."""
    with pytest.raises(ValueError, match="Missing required RCA columns"):
        identify_root_cause(pd.DataFrame({"Timestamp": []}))
