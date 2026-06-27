"""SQLite persistence setup for the Telecom Alarm RCA project."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path

import pandas as pd


DEFAULT_DATABASE_PATH = Path("data") / "telecom_alarm_rca.db"
logger = logging.getLogger(__name__)


def get_connection(database_path: Path = DEFAULT_DATABASE_PATH) -> sqlite3.Connection:
    """Create a SQLite connection for the configured database path."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(database_path)


def create_tables(connection: sqlite3.Connection) -> None:
    """Create SQLite tables for alarms, correlations, and root causes."""
    logger.info("Creating database tables")
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS alarms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Timestamp TEXT NOT NULL,
            Site_ID TEXT NOT NULL,
            Technology TEXT,
            Alarm_Name TEXT NOT NULL,
            Severity TEXT,
            Vendor TEXT,
            Region TEXT
        );

        CREATE TABLE IF NOT EXISTS correlated_alarms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Site TEXT NOT NULL,
            Parent_Alarm TEXT NOT NULL,
            Child_Alarm TEXT NOT NULL,
            Correlation_Time TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS root_causes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Timestamp TEXT NOT NULL,
            Site TEXT NOT NULL,
            Alarm_Name TEXT NOT NULL,
            Severity TEXT NOT NULL,
            Classification TEXT NOT NULL
        );
        """
    )
    connection.commit()


def create_indexes(connection: sqlite3.Connection) -> None:
    """Create indexes for frequently queried alarm fields."""
    logger.info("Creating database indexes")
    connection.executescript(
        """
        CREATE INDEX IF NOT EXISTS idx_alarms_timestamp
            ON alarms (Timestamp);
        CREATE INDEX IF NOT EXISTS idx_alarms_site_id
            ON alarms (Site_ID);
        CREATE INDEX IF NOT EXISTS idx_alarms_severity
            ON alarms (Severity);
        CREATE INDEX IF NOT EXISTS idx_alarms_alarm_name
            ON alarms (Alarm_Name);
        """
    )
    connection.commit()


def insert_alarms(
    connection: sqlite3.Connection,
    alarms: pd.DataFrame,
    replace: bool = True,
) -> None:
    """Insert processed alarm records into the alarms table."""
    required_columns = [
        "Timestamp",
        "Site_ID",
        "Technology",
        "Alarm_Name",
        "Severity",
        "Vendor",
        "Region",
    ]
    _validate_columns(alarms, required_columns, "alarms")

    if replace:
        connection.execute("DELETE FROM alarms")

    records = _prepare_dataframe_for_sql(alarms[required_columns])
    records.to_sql("alarms", connection, if_exists="append", index=False)
    connection.commit()
    logger.info("Inserted %d alarm records", len(records))


def insert_correlated_alarms(
    connection: sqlite3.Connection,
    correlated_alarms: pd.DataFrame,
    replace: bool = True,
) -> None:
    """Insert correlated alarm records into the correlated_alarms table."""
    required_columns = ["Site", "Parent Alarm", "Child Alarm", "Correlation Time"]
    _validate_columns(correlated_alarms, required_columns, "correlated_alarms")

    if replace:
        connection.execute("DELETE FROM correlated_alarms")

    records = correlated_alarms[required_columns].rename(
        columns={
            "Parent Alarm": "Parent_Alarm",
            "Child Alarm": "Child_Alarm",
            "Correlation Time": "Correlation_Time",
        }
    )
    records = _prepare_dataframe_for_sql(records)
    records.to_sql("correlated_alarms", connection, if_exists="append", index=False)
    connection.commit()
    logger.info("Inserted %d correlated alarm records", len(records))


def insert_root_causes(
    connection: sqlite3.Connection,
    root_causes: pd.DataFrame,
    replace: bool = True,
) -> None:
    """Insert root cause records into the root_causes table."""
    required_columns = [
        "Timestamp",
        "Site",
        "Alarm Name",
        "Severity",
        "Classification",
    ]
    _validate_columns(root_causes, required_columns, "root_causes")

    if replace:
        connection.execute("DELETE FROM root_causes")

    records = root_causes[required_columns].rename(
        columns={"Alarm Name": "Alarm_Name"}
    )
    records = _prepare_dataframe_for_sql(records)
    records.to_sql("root_causes", connection, if_exists="append", index=False)
    connection.commit()
    logger.info("Inserted %d root cause records", len(records))


def initialize_database(
    alarms: pd.DataFrame,
    correlated_alarms: pd.DataFrame,
    root_causes: pd.DataFrame,
    database_path: Path = DEFAULT_DATABASE_PATH,
) -> None:
    """Create schema, indexes, and load processed data into SQLite."""
    logger.info("Initializing SQLite database at %s", database_path)

    with get_connection(database_path) as connection:
        create_tables(connection)
        insert_alarms(connection, alarms)
        insert_correlated_alarms(connection, correlated_alarms)
        insert_root_causes(connection, root_causes)
        create_indexes(connection)


def _validate_columns(
    data: pd.DataFrame,
    required_columns: list[str],
    table_name: str,
) -> None:
    """Validate that a DataFrame contains required columns."""
    missing_columns = [
        column for column in required_columns if column not in data.columns
    ]

    if missing_columns:
        logger.error(
            "Missing columns for %s insert: %s",
            table_name,
            missing_columns,
        )
        raise ValueError(
            f"Missing columns for {table_name}: {', '.join(missing_columns)}"
        )


def _prepare_dataframe_for_sql(data: pd.DataFrame) -> pd.DataFrame:
    """Convert pandas scalar types to SQLite-friendly text values."""
    prepared_data = data.copy()

    for column in prepared_data.columns:
        if pd.api.types.is_datetime64_any_dtype(prepared_data[column]):
            prepared_data[column] = prepared_data[column].dt.strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        elif pd.api.types.is_timedelta64_dtype(prepared_data[column]):
            prepared_data[column] = prepared_data[column].astype(str)

    return prepared_data
