"""Unit tests for rule-based alarm correlation."""

from __future__ import annotations

import pandas as pd
import pytest

from src.correlate import correlate_alarms


def test_correlates_parent_to_children_within_ten_minutes() -> None:
    """Parent alarms should correlate to configured child alarms at the site."""
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Transmission Link Down",
            },
            {
                "Timestamp": "2026-06-01 10:04:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Cell Down",
            },
            {
                "Timestamp": "2026-06-01 10:09:30",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "O&M Link Failure",
            },
        ]
    )

    correlations = correlate_alarms(alarms)

    assert len(correlations) == 2
    assert correlations["Parent Alarm"].unique().tolist() == [
        "Transmission Link Down"
    ]
    assert correlations["Child Alarm"].tolist() == [
        "Cell Down",
        "O&M Link Failure",
    ]


def test_does_not_correlate_children_before_parent_or_after_window() -> None:
    """Only child alarms after the parent within 10 minutes should match."""
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Power Failure",
            },
            {
                "Timestamp": "2026-06-01 09:59:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Cell Down",
            },
            {
                "Timestamp": "2026-06-01 10:11:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Battery Low",
            },
        ]
    )

    assert correlate_alarms(alarms).empty


def test_does_not_correlate_across_sites() -> None:
    """Child alarms at a different site should not correlate."""
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "BBU Failure",
            },
            {
                "Timestamp": "2026-06-01 10:02:00",
                "Site_ID": "SITE-0002",
                "Alarm_Name": "RRU Failure",
            },
        ]
    )

    assert correlate_alarms(alarms).empty


def test_ignores_invalid_timestamps() -> None:
    """Invalid timestamps should be skipped during correlation."""
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": "not-a-date",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Power Failure",
            },
            {
                "Timestamp": "2026-06-01 10:02:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Cell Down",
            },
        ]
    )

    assert correlate_alarms(alarms).empty


def test_correlate_alarms_raises_for_missing_columns() -> None:
    """Correlation should reject incomplete schemas."""
    with pytest.raises(ValueError, match="Missing required correlation columns"):
        correlate_alarms(pd.DataFrame({"Timestamp": []}))
