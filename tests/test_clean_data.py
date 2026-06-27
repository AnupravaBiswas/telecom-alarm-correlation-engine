"""Unit tests for alarm data cleaning."""

from __future__ import annotations

import pandas as pd
import pytest

from src.clean_data import clean_alarm_data


def test_clean_alarm_data_normalizes_missing_values(alarm_rows) -> None:
    """Cleaning should normalize blanks and remove unusable records."""
    cleaned_data = clean_alarm_data(alarm_rows)

    assert len(cleaned_data) == 2
    assert cleaned_data.loc[1, "Technology"] == "Unknown"
    assert pd.api.types.is_datetime64_any_dtype(cleaned_data["Timestamp"])


def test_clean_alarm_data_sorts_by_timestamp(alarm_rows) -> None:
    """Cleaning should sort alarms chronologically after parsing timestamps."""
    cleaned_data = clean_alarm_data(alarm_rows)

    assert cleaned_data.loc[0, "Timestamp"] == pd.Timestamp("2026-06-01 10:00:00")
    assert cleaned_data.loc[1, "Timestamp"] == pd.Timestamp("2026-06-01 10:05:00")


def test_clean_alarm_data_raises_for_missing_columns() -> None:
    """Cleaning should reject incomplete schemas."""
    with pytest.raises(ValueError, match="Missing required cleaning columns"):
        clean_alarm_data(pd.DataFrame({"Timestamp": []}))
