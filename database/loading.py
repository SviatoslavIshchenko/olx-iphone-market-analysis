
import hashlib

from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd

from config.settings import DATABASE_FILE
from database.db_manager import get_connection


def to_sql_value(value):
    """Convert pandas and NumPy values to SQLite types."""

    if pd.isna(value):
        return None

    if isinstance(value, (bool, np.bool_)):
        return int(value)

    if isinstance(value, (pd.Timestamp, datetime)):
        return value.isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if isinstance(value, np.generic):
        return value.item()

    return value


def calculate_source_hash(source_path: Path) -> str:
    """Calculate the SHA-256 fingerprint of a source file."""

    with source_path.open("rb") as file:
        return hashlib.file_digest(
            file,
            "sha256",
        ).hexdigest()


def load_dataset(
    df: pd.DataFrame,
    source_path: Path,
    snapshot_date: date,
    date_source: str,
    database_path: Path = DATABASE_FILE,
) -> dict:
    """Load an analytical dataset into SQLite."""

    if df.empty:
        raise ValueError("Dataset is empty.")

    if df["ad_id"].isna().any():
        raise ValueError("Missing advertisement IDs.")

    if not df["ad_id"].is_unique:
        raise ValueError("Duplicate advertisement IDs.")

    if df["url"].isna().any():
        raise ValueError("Missing advertisement URLs.")

    if not df["url"].is_unique:
        raise ValueError("Duplicate advertisement URLs.")

    source_hash = calculate_source_hash(source_path)
    snapshot_date_iso = snapshot_date.isoformat()

    with get_connection(database_path) as connection:

        # Validate the DataFrame schema.
        table_info = connection.execute(
            "PRAGMA table_info(listing_observations)"
        ).fetchall()

        expected_columns = {
            row["name"]
            for row in table_info
        } - {"snapshot_id"}

        if set(df.columns) != expected_columns:
            raise ValueError(
                "Dataset does not match database schema."
            )

        # Start a write transaction.
        connection.execute("BEGIN IMMEDIATE")

        # Prevent duplicate snapshots.
        existing = connection.execute(
            """
            SELECT snapshot_id, snapshot_date, date_source
            FROM snapshots
            WHERE source_sha256 = ?
            """,
            (source_hash,),
        ).fetchone()

        if existing is not None:

            if (
                existing["snapshot_date"] != snapshot_date_iso
                or existing["date_source"] != date_source
            ):
                raise ValueError(
                    "Snapshot metadata conflict."
                )

            return {
                "status": "skipped",
                "snapshot_id": existing["snapshot_id"],
                "observations_inserted": 0,
            }

        # Register the new snapshot.
        cursor = connection.execute(
            """
            INSERT INTO snapshots (
                snapshot_date,
                date_source,
                source_file,
                source_sha256
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                snapshot_date_iso,
                date_source,
                source_path.name,
                source_hash,
            ),
        )

        snapshot_id = cursor.lastrowid

        # Insert or update unique advertisements.
        listing_rows = [
            (
                str(ad_id),
                str(url),
                snapshot_date_iso,
                snapshot_date_iso,
            )
            for ad_id, url in zip(
                df["ad_id"],
                df["url"],
            )
        ]

        connection.executemany(
            """
            INSERT INTO listings (
                ad_id,
                url,
                first_seen_date,
                last_seen_date
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(ad_id) DO UPDATE SET
                url = excluded.url,

                first_seen_date = MIN(
                    listings.first_seen_date,
                    excluded.first_seen_date
                ),

                last_seen_date = MAX(
                    listings.last_seen_date,
                    excluded.last_seen_date
                )
            """,
            listing_rows,
        )

        # Prepare all analytical observations.
        columns = df.columns.tolist()

        sql_columns = ", ".join(
            f'"{column}"'
            for column in columns
        )

        placeholders = ", ".join(
            ["?"] * (len(columns) + 1)
        )

        observation_rows = [
            (
                snapshot_id,
                *[
                    to_sql_value(value)
                    for value in row
                ],
            )
            for row in df.itertuples(
                index=False,
                name=None,
            )
        ]

        connection.executemany(
            f"""
            INSERT INTO listing_observations (
                snapshot_id,
                {sql_columns}
            )
            VALUES ({placeholders})
            """,
            observation_rows,
        )

    return {
        "status": "loaded",
        "snapshot_id": snapshot_id,
        "observations_inserted": len(observation_rows),
    }
