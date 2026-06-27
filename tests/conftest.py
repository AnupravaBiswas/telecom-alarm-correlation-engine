"""Shared pytest fixtures for Telecom Alarm RCA tests."""

from __future__ import annotations

import pandas as pd
import pytest


@pytest.fixture
def alarm_rows() -> pd.DataFrame:
    """Return representative raw alarm rows for unit tests."""
    return pd.DataFrame(
        [
            {
                "Timestamp": "2026-06-01 10:05:00",
                "Site_ID": "SITE-0002",
                "Technology": "",
                "Alarm_Name": "Power Failure",
                "Severity": "Critical",
                "Vendor": "Ericsson",
                "Region": "South",
            },
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Technology": "4G",
                "Alarm_Name": "Cell Down",
                "Severity": "Major",
                "Vendor": "Nokia",
                "Region": "North",
            },
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Technology": "4G",
                "Alarm_Name": "Cell Down",
                "Severity": "Major",
                "Vendor": "Nokia",
                "Region": "North",
            },
            {
                "Timestamp": "not-a-date",
                "Site_ID": "SITE-0003",
                "Technology": "5G",
                "Alarm_Name": "RRU Failure",
                "Severity": "Critical",
                "Vendor": "Huawei",
                "Region": "East",
            },
        ]
    )
