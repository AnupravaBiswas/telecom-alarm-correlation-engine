"""Unit tests for SQLite persistence."""

from __future__ import annotations

import sqlite3

import pandas as pd
import pytest

from src.database import (
    create_indexes,
    create_tables,
    get_connection,
    initialize_database,
    insert_alarms,
    insert_correlated_alarms,
    insert_root_causes,
)


def test_get_connection_creates_sqlite_connection(tmp_path) -> None:
    """Connection helper should create parent folders and open SQLite."""
    database_path = tmp_path / "nested" / "telecom_alarm_rca.db"

    with get_connection(database_path) as connection:
        assert isinstance(connection, sqlite3.Connection)

    assert database_path.exists()


def test_initialize_database_creates_tables_indexes_and_inserts_data(
    tmp_path,
) -> None:
    """Initialize should create schema, indexes, and insert all datasets."""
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


def test_insert_helpers_validate_required_columns(tmp_path) -> None:
    """Insert helpers should reject incomplete DataFrames."""
    database_path = tmp_path / "telecom_alarm_rca.db"

    with get_connection(database_path) as connection:
        create_tables(connection)
        create_indexes(connection)

        with pytest.raises(ValueError, match="Missing columns for alarms"):
            insert_alarms(connection, pd.DataFrame({"Timestamp": []}))

        with pytest.raises(
            ValueError,
            match="Missing columns for correlated_alarms",
        ):
            insert_correlated_alarms(connection, pd.DataFrame({"Site": []}))

        with pytest.raises(ValueError, match="Missing columns for root_causes"):
            insert_root_causes(connection, pd.DataFrame({"Timestamp": []}))
