"""Unit tests for ETL processing."""

from __future__ import annotations

import pandas as pd
import pytest

from src.etl import extract, load, run_etl, transform, validate_columns


def test_extract_reads_alarm_csv(tmp_path) -> None:
    """Extract should read a CSV file into a DataFrame."""
    source_path = tmp_path / "alarms.csv"
    source_path.write_text(
        "Timestamp,Site_ID,Technology,Alarm_Name,Severity,Vendor,Region\n"
        "2026-06-01 10:00:00,SITE-0001,4G,Cell Down,Major,Nokia,North\n",
        encoding="utf-8",
    )

    data = extract(source_path)

    assert len(data) == 1
    assert data.loc[0, "Site_ID"] == "SITE-0001"


def test_extract_raises_for_missing_file(tmp_path) -> None:
    """Extract should raise clearly when the CSV does not exist."""
    with pytest.raises(FileNotFoundError):
        extract(tmp_path / "missing.csv")


def test_transform_validates_cleans_sorts_and_deduplicates(alarm_rows) -> None:
    """Transform should produce a clean, sorted alarm DataFrame."""
    cleaned_data = transform(alarm_rows)

    assert len(cleaned_data) == 2
    assert pd.api.types.is_datetime64_any_dtype(cleaned_data["Timestamp"])
    assert cleaned_data["Site_ID"].tolist() == ["SITE-0001", "SITE-0002"]
    assert cleaned_data.loc[1, "Technology"] == "Unknown"


def test_validate_columns_raises_for_missing_columns() -> None:
    """ETL validation should reject incomplete input schemas."""
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_columns(pd.DataFrame({"Timestamp": []}))


def test_load_writes_processed_csv(tmp_path, alarm_rows) -> None:
    """Load should write processed data to the requested CSV path."""
    output_path = tmp_path / "nested" / "processed_alarms.csv"
    cleaned_data = transform(alarm_rows)

    load(cleaned_data, output_path)

    written_data = pd.read_csv(output_path)
    assert len(written_data) == 2


def test_run_etl_returns_processed_dataframe_and_writes_file(tmp_path) -> None:
    """The full ETL flow should read, clean, and write processed data."""
    source_path = tmp_path / "alarms.csv"
    output_path = tmp_path / "processed_alarms.csv"
    source_path.write_text(
        "Timestamp,Site_ID,Technology,Alarm_Name,Severity,Vendor,Region\n"
        "2026-06-01 10:00:00,SITE-0001,4G,Cell Down,Major,Nokia,North\n",
        encoding="utf-8",
    )

    processed_data = run_etl(source_path, output_path)

    assert len(processed_data) == 1
    assert output_path.exists()
