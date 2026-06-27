"""Smoke tests for the project skeleton."""

from __future__ import annotations

import sqlite3

import pandas as pd
import pytest

from src.clean_data import clean_alarm_data
from src.correlate import correlate_alarms
from src.database import get_connection, initialize_database
from src.etl import extract, run_etl, transform, validate_columns
from src.root_cause import identify_root_cause


def test_placeholder_pipeline_functions_return_dataframes() -> None:
    """Verify placeholder functions are importable and return DataFrames."""
    raw_data = pd.DataFrame(
        {
            "Timestamp": ["2026-06-01 10:00:00"],
            "Site_ID": ["SITE-0001"],
            "Technology": ["4G"],
            "Alarm_Name": ["Cell Down"],
            "Severity": ["Major"],
            "Vendor": ["Nokia"],
            "Region": ["North"],
        }
    )

    assert isinstance(transform(raw_data), pd.DataFrame)
    assert isinstance(clean_alarm_data(raw_data), pd.DataFrame)
    assert isinstance(correlate_alarms(raw_data), pd.DataFrame)
    assert isinstance(identify_root_cause(raw_data), pd.DataFrame)


def test_sqlite_connection_can_be_created(tmp_path) -> None:
    """Verify SQLite connection setup works with a temporary path."""
    database_path = tmp_path / "telecom_alarm_rca.db"

    with get_connection(database_path) as connection:
        assert isinstance(connection, sqlite3.Connection)


def test_extract_reads_csv_file(tmp_path) -> None:
    """Verify extract reads a CSV file into a DataFrame."""
    source_path = tmp_path / "alarms.csv"
    source_path.write_text(
        "Timestamp,Site_ID,Technology,Alarm_Name,Severity,Vendor,Region\n"
        "2026-06-01 10:00:00,SITE-0001,4G,Cell Down,Major,Nokia,North\n",
        encoding="utf-8",
    )

    data = extract(source_path)

    assert len(data) == 1
    assert list(data.columns) == [
        "Timestamp",
        "Site_ID",
        "Technology",
        "Alarm_Name",
        "Severity",
        "Vendor",
        "Region",
    ]


def test_transform_cleans_sorts_and_removes_duplicates() -> None:
    """Verify ETL transform handles timestamps, missing values, and duplicates."""
    raw_data = pd.DataFrame(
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

    cleaned_data = transform(raw_data)

    assert len(cleaned_data) == 2
    assert pd.api.types.is_datetime64_any_dtype(cleaned_data["Timestamp"])
    assert cleaned_data.iloc[0]["Site_ID"] == "SITE-0001"
    assert cleaned_data.iloc[1]["Technology"] == "Unknown"


def test_validate_columns_raises_for_missing_columns() -> None:
    """Verify required input columns are enforced."""
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_columns(pd.DataFrame({"Timestamp": []}))


def test_run_etl_writes_processed_file(tmp_path) -> None:
    """Verify the full ETL flow writes processed alarms to output."""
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


def test_correlate_alarms_matches_parent_before_child_within_window() -> None:
    """Verify rule-based alarm correlation within a 10-minute window."""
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
            {
                "Timestamp": "2026-06-01 10:05:00",
                "Site_ID": "SITE-0002",
                "Alarm_Name": "Cell Down",
            },
        ]
    )

    correlations = correlate_alarms(alarms)

    assert list(correlations.columns) == [
        "Site",
        "Parent Alarm",
        "Child Alarm",
        "Correlation Time",
    ]
    assert len(correlations) == 2
    assert correlations["Site"].tolist() == ["SITE-0001", "SITE-0001"]
    assert correlations["Parent Alarm"].tolist() == [
        "Transmission Link Down",
        "Transmission Link Down",
    ]
    assert correlations["Child Alarm"].tolist() == [
        "Cell Down",
        "O&M Link Failure",
    ]


def test_correlate_alarms_ignores_children_outside_window() -> None:
    """Verify children outside the 10-minute window are not correlated."""
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": "2026-06-01 10:00:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Power Failure",
            },
            {
                "Timestamp": "2026-06-01 10:11:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Battery Low",
            },
            {
                "Timestamp": "2026-06-01 09:59:00",
                "Site_ID": "SITE-0001",
                "Alarm_Name": "Cell Down",
            },
        ]
    )

    correlations = correlate_alarms(alarms)

    assert correlations.empty


def test_correlate_alarms_raises_for_missing_columns() -> None:
    """Verify required correlation columns are enforced."""
    with pytest.raises(ValueError, match="Missing required correlation columns"):
        correlate_alarms(pd.DataFrame({"Timestamp": []}))


def test_identify_root_cause_classifies_critical_alarms(tmp_path) -> None:
    """Verify RCA classifies critical alarms using correlation rules."""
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


def test_identify_root_cause_raises_for_missing_columns() -> None:
    """Verify required RCA columns are enforced."""
    with pytest.raises(ValueError, match="Missing required RCA columns"):
        identify_root_cause(pd.DataFrame({"Timestamp": []}))


def test_initialize_database_creates_tables_indexes_and_inserts_data(
    tmp_path,
) -> None:
    """Verify SQLite schema, indexes, and inserts are created."""
    database_path = tmp_path / "telecom_alarm_rca.db"
    alarms = pd.DataFrame(
        [
            {
                "Timestamp": pd.Timestamp("2026-06-01 10:00:00"),
                "Site_ID": "SITE-0001",
                "Technology": "4G",
                "Alarm_Name": "Power Failure",
                "Severity": "Critical",
                "Vendor": "Nokia",
                "Region": "North",
            }
        ]
    )
    correlated_alarms = pd.DataFrame(
        [
            {
                "Site": "SITE-0001",
                "Parent Alarm": "Power Failure",
                "Child Alarm": "Cell Down",
                "Correlation Time": pd.Timedelta(minutes=2),
            }
        ]
    )
    root_causes = pd.DataFrame(
        [
            {
                "Timestamp": pd.Timestamp("2026-06-01 10:00:00"),
                "Site": "SITE-0001",
                "Alarm Name": "Power Failure",
                "Severity": "Critical",
                "Classification": "Root Cause",
            }
        ]
    )

    initialize_database(
        alarms,
        correlated_alarms,
        root_causes,
        database_path,
    )

    with sqlite3.connect(database_path) as connection:
        table_counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in ["alarms", "correlated_alarms", "root_causes"]
        }
        indexes = {
            row[1]
            for row in connection.execute("PRAGMA index_list('alarms')").fetchall()
        }

    assert table_counts == {
        "alarms": 1,
        "correlated_alarms": 1,
        "root_causes": 1,
    }
    assert {
        "idx_alarms_timestamp",
        "idx_alarms_site_id",
        "idx_alarms_severity",
        "idx_alarms_alarm_name",
    }.issubset(indexes)
