
import sqlite3

from datetime import date
from pathlib import Path

import pytest

from scraper.fetcher import load_local_html
from scraper.parser import extract_products
from processing.cleaning import clean_dataset

from database.db_manager import (
    initialize_database,
    initialize_views,
    get_connection,
)

from database.loading import load_dataset

from database.queries import (
    ANALYTICAL_QUERIES,
    run_analytical_query,
)


pytestmark = pytest.mark.integration

SNAPSHOT_DATE = date(2026, 12, 10)
DATE_SOURCE = "synthetic_fixture"


@pytest.fixture
def prepared_database(tmp_path):
    """Create an isolated database and analytical dataset."""

    database_path = tmp_path / "test_market.db"

    source_path = (
        Path(__file__).parent
        / "fixtures"
        / "olx_sample.html"
    )

    products = extract_products(
        load_local_html(source_path)
    )

    df = clean_dataset(
        products,
        SNAPSHOT_DATE,
    )

    initialize_database(database_path)
    initialize_views(database_path)

    return database_path, source_path, df


@pytest.fixture
def loaded_database(prepared_database):
    """Create a database containing one snapshot."""

    database_path, source_path, df = prepared_database

    load_dataset(
        df,
        source_path,
        SNAPSHOT_DATE,
        DATE_SOURCE,
        database_path,
    )

    return prepared_database


def test_database_initialization(prepared_database):

    database_path, _, _ = prepared_database

    assert database_path.is_file()

    with get_connection(database_path) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0] == 1


def test_initial_data_load(prepared_database):

    database_path, source_path, df = prepared_database

    result = load_dataset(
        df,
        source_path,
        SNAPSHOT_DATE,
        DATE_SOURCE,
        database_path,
    )

    assert result["status"] == "loaded"
    assert result["observations_inserted"] == len(df)

    with get_connection(database_path) as connection:

        assert connection.execute(
            "SELECT COUNT(*) FROM listings"
        ).fetchone()[0] == len(df)

        assert connection.execute(
            "SELECT COUNT(*) FROM listing_observations"
        ).fetchone()[0] == len(df)

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()


def test_duplicate_snapshot(loaded_database):

    database_path, source_path, df = loaded_database

    result = load_dataset(
        df,
        source_path,
        SNAPSHOT_DATE,
        DATE_SOURCE,
        database_path,
    )

    assert result["status"] == "skipped"
    assert result["observations_inserted"] == 0

    with get_connection(database_path) as connection:

        assert connection.execute(
            "SELECT COUNT(*) FROM snapshots"
        ).fetchone()[0] == 1

        assert connection.execute(
            "SELECT COUNT(*) FROM listing_observations"
        ).fetchone()[0] == len(df)


def test_duplicate_advertisement_ids(prepared_database):

    database_path, source_path, df = prepared_database

    invalid_df = df.copy()

    invalid_df.loc[
        invalid_df.index[1], "ad_id"
    ] = invalid_df.iloc[0]["ad_id"]

    with pytest.raises(
        ValueError,
        match="Duplicate advertisement IDs",
    ):
        load_dataset(
            invalid_df,
            source_path,
            SNAPSHOT_DATE,
            DATE_SOURCE,
            database_path,
        )


def test_transaction_rollback(prepared_database):

    database_path, source_path, df = prepared_database

    invalid_df = df.copy()

    invalid_df.loc[
        invalid_df.index[0], "price"
    ] = -100

    with pytest.raises(sqlite3.IntegrityError):

        load_dataset(
            invalid_df,
            source_path,
            SNAPSHOT_DATE,
            DATE_SOURCE,
            database_path,
        )

    with get_connection(database_path) as connection:

        for table in [
            "snapshots",
            "listings",
            "listing_observations",
        ]:
            count = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            assert count == 0


def test_analytical_views(loaded_database):

    database_path, _, df = loaded_database

    expected_counts = {
        "v_latest_listings": len(df),
        "v_market_analysis": int(
            df["is_analysis_ready"].sum()
        ),
        "v_regression_dataset": int(
            df["is_regression_ready"].sum()
        ),
    }

    with get_connection(database_path) as connection:

        for view, expected in expected_counts.items():

            count = connection.execute(
                f"SELECT COUNT(*) FROM {view}"
            ).fetchone()[0]

            assert count == expected


@pytest.mark.parametrize(
    "query_name",
    list(ANALYTICAL_QUERIES),
)
def test_analytical_queries(
    loaded_database,
    query_name,
):

    database_path, _, _ = loaded_database

    result = run_analytical_query(
        query_name,
        database_path,
    )

    assert len(result.columns) > 0


def test_market_overview(loaded_database):

    database_path, _, df = loaded_database

    expected = df.loc[
        df["is_analysis_ready"], "price"
    ]

    result = run_analytical_query(
        "market_overview",
        database_path,
    ).iloc[0]

    assert result["listing_count"] == len(expected)

    assert result["avg_price"] == pytest.approx(
        round(float(expected.mean()), 2),
        abs=0.01,
    )


def test_multiple_snapshots(
    loaded_database,
    tmp_path,
):

    database_path, source_path, df = loaded_database

    second_date = date(2026, 12, 11)

    second_source = tmp_path / "second_snapshot.html"

    second_source.write_bytes(
        source_path.read_bytes()
        + b"\n<!-- Second synthetic snapshot -->"
    )

    products = extract_products(
        load_local_html(second_source)
    )

    second_df = clean_dataset(
        products,
        second_date,
    )

    result = load_dataset(
        second_df,
        second_source,
        second_date,
        DATE_SOURCE,
        database_path,
    )

    assert result["status"] == "loaded"

    with get_connection(database_path) as connection:

        assert connection.execute(
            "SELECT COUNT(*) FROM snapshots"
        ).fetchone()[0] == 2

        assert connection.execute(
            "SELECT COUNT(*) FROM listings"
        ).fetchone()[0] == len(df)

        assert connection.execute(
            "SELECT COUNT(*) FROM listing_observations"
        ).fetchone()[0] == 2 * len(df)

        assert connection.execute(
            "SELECT COUNT(*) FROM v_latest_listings"
        ).fetchone()[0] == len(df)

        assert connection.execute(
            "SELECT snapshot_date FROM v_latest_snapshot"
        ).fetchone()[0] == second_date.isoformat()

        assert connection.execute(
            """
            SELECT COUNT(previous_price)
            FROM v_price_history
            """
        ).fetchone()[0] == int(
            df["price"].notna().sum()
        )

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
