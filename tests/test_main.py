
from pathlib import Path

import pandas as pd
import pytest

import main as app

from database.db_manager import get_connection
from scraper.reporting import load_quality_report


pytestmark = pytest.mark.integration


@pytest.fixture
def pipeline_environment(tmp_path, monkeypatch):
    """Configure an isolated pipeline environment."""

    source_file = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "olx_sample.html"
    )

    assert source_file.is_file()

    paths = {
        "HTML_FILE": source_file,
        "CSV_FILE": tmp_path / "products.csv",
        "EXCEL_FILE": tmp_path / "products.xlsx",
        "DATABASE_FILE": tmp_path / "products.db",
        "QUALITY_REPORT_FILE": tmp_path / "quality.json",
        "LOG_FILE": tmp_path / "pipeline.log",
    }

    for name, path in paths.items():
        monkeypatch.setattr(app, name, path)

    monkeypatch.setattr(
        app,
        "SNAPSHOT_DATE",
        "2026-12-10",
    )

    monkeypatch.setattr(
        app,
        "SNAPSHOT_DATE_SOURCE",
        "synthetic_fixture",
    )

    return paths


def test_pipeline_execution(pipeline_environment):
    """Verify successful end-to-end execution."""

    result = app.run_pipeline()

    assert result["status"] == "success"
    assert result["total_listings"] == 8
    assert result["dataset_columns"] == 57
    assert result["market_observations"] == 7
    assert result["regression_observations"] == 0
    assert result["execution_time_seconds"] >= 0


def test_pipeline_output_files(pipeline_environment):
    """Verify that all analytical artifacts are created."""

    app.run_pipeline()

    for name in [
        "CSV_FILE",
        "EXCEL_FILE",
        "DATABASE_FILE",
        "QUALITY_REPORT_FILE",
    ]:
        path = pipeline_environment[name]

        assert path.is_file()
        assert path.stat().st_size > 0


def test_pipeline_export_consistency(pipeline_environment):
    """Verify consistency of CSV and Excel exports."""

    app.run_pipeline()

    csv_data = pd.read_csv(
        pipeline_environment["CSV_FILE"],
        encoding="utf-8-sig",
    )

    excel_data = pd.read_excel(
        pipeline_environment["EXCEL_FILE"],
        sheet_name="Full Dataset",
    )

    assert csv_data.shape == (8, 57)
    assert excel_data.shape == (8, 57)

    assert list(csv_data.columns) == list(
        excel_data.columns
    )

    assert csv_data["ad_id"].is_unique
    assert excel_data["ad_id"].is_unique

    assert set(csv_data["ad_id"].astype(str)) == set(
        excel_data["ad_id"].astype(str)
    )


def test_pipeline_quality_report(pipeline_environment):
    """Verify the generated quality report."""

    app.run_pipeline()

    report = load_quality_report(
        pipeline_environment["QUALITY_REPORT_FILE"]
    )

    summary = report["quality_report"]["summary"]

    assert summary["total_records"] == 8
    assert summary["total_fields"] == 17

    assert summary["completeness_pct"] == pytest.approx(
        79.41,
        abs=0.01,
    )

    assert summary["json_ld_coverage_pct"] == pytest.approx(
        62.50
    )


def test_pipeline_database_integrity(pipeline_environment):
    """Verify database integrity and analytical views."""

    app.run_pipeline()

    with get_connection(
        pipeline_environment["DATABASE_FILE"]
    ) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_keys = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        full_count = connection.execute(
            "SELECT COUNT(*) FROM v_latest_listings"
        ).fetchone()[0]

        market_count = connection.execute(
            "SELECT COUNT(*) FROM v_market_analysis"
        ).fetchone()[0]

        regression_count = connection.execute(
            "SELECT COUNT(*) FROM v_regression_dataset"
        ).fetchone()[0]

    assert integrity == "ok"
    assert not foreign_keys
    assert full_count == 8
    assert market_count == 7
    assert regression_count == 0


def test_pipeline_idempotency(pipeline_environment):
    """Verify that repeated execution creates no duplicates."""

    first_result = app.run_pipeline()
    second_result = app.run_pipeline()

    assert first_result["database_loading"]["status"] == "loaded"

    assert second_result["database_loading"]["status"] == "skipped"

    assert (
        second_result["database_loading"]["observations_inserted"]
        == 0
    )

    with get_connection(
        pipeline_environment["DATABASE_FILE"]
    ) as connection:

        snapshots = connection.execute(
            "SELECT COUNT(*) FROM snapshots"
        ).fetchone()[0]

        listings = connection.execute(
            "SELECT COUNT(*) FROM listings"
        ).fetchone()[0]

        observations = connection.execute(
            "SELECT COUNT(*) FROM listing_observations"
        ).fetchone()[0]

    assert snapshots == 1
    assert listings == 8
    assert observations == 8


def test_pipeline_missing_source(
    pipeline_environment,
    monkeypatch,
    tmp_path,
):
    """Verify failure handling for a missing source file."""

    monkeypatch.setattr(
        app,
        "HTML_FILE",
        tmp_path / "missing.html",
    )

    with pytest.raises(FileNotFoundError):
        app.run_pipeline()

    assert not pipeline_environment["CSV_FILE"].exists()
    assert not pipeline_environment["DATABASE_FILE"].exists()
