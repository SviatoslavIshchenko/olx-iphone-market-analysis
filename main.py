
import logging
from datetime import date
from time import perf_counter

from config.settings import (
    PROJECT_NAME,
    HTML_FILE,
    CSV_FILE,
    EXCEL_FILE,
    DATABASE_FILE,
    QUALITY_REPORT_FILE,
    LOG_FILE,
    SNAPSHOT_DATE,
    SNAPSHOT_DATE_SOURCE,
)

from scraper.fetcher import load_local_html
from scraper.parser import extract_products
from scraper.quality import generate_quality_report

from scraper.reporting import (
    generate_report_metadata,
    build_report_document,
    save_quality_report,
    load_quality_report,
)

from processing.cleaning import clean_dataset

from processing.exporting import (
    export_to_csv,
    export_to_excel,
)

from database.db_manager import (
    initialize_database,
    initialize_views,
    get_connection,
)

from database.loading import (
    load_dataset,
    calculate_source_hash,
)

from database.queries import run_analytical_query


logger = logging.getLogger(__name__)


def configure_logging():
    """Configure console and file logging."""

    LOG_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                LOG_FILE,
                encoding="utf-8",
            ),
        ],
        force=True,
    )


def run_pipeline():
    """Execute the complete data processing pipeline."""

    start_time = perf_counter()

    snapshot_date = date.fromisoformat(
        SNAPSHOT_DATE
    )

    logger.info("=" * 65)
    logger.info(PROJECT_NAME)
    logger.info("PIPELINE STARTED")
    logger.info("=" * 65)

    logger.info(
        "Snapshot date: %s (%s)",
        snapshot_date,
        SNAPSHOT_DATE_SOURCE,
    )

    # 1. Load source HTML

    logger.info("Step 1/8: Loading source HTML")

    source_hash = calculate_source_hash(HTML_FILE)

    html = load_local_html(HTML_FILE)

    logger.info(
        "HTML loaded: %s characters",
        f"{len(html):,}",
    )

    # 2. Extract products

    logger.info("Step 2/8: Extracting products")

    products = extract_products(html)

    if not products:
        raise ValueError(
            "No product listings were extracted."
        )

    logger.info(
        "Extracted listings: %d",
        len(products),
    )

    # 3. Assess data quality

    logger.info("Step 3/8: Assessing data quality")

    quality_report = generate_quality_report(
        products
    )

    quality_summary = quality_report["summary"]

    metadata = generate_report_metadata(
        HTML_FILE
    )

    if metadata["source_sha256"].lower() != source_hash.lower():
        raise RuntimeError(
            "Source file changed during extraction."
        )

    report_document = build_report_document(
        quality_report,
        metadata,
    )

    save_quality_report(
        report_document,
        QUALITY_REPORT_FILE,
    )

    saved_report = load_quality_report(
        QUALITY_REPORT_FILE
    )

    if saved_report != report_document:
        raise RuntimeError(
            "Quality report round-trip validation failed."
        )

    logger.info(
        "Data completeness: %.2f%%",
        quality_summary["completeness_pct"],
    )

    logger.info(
        "JSON-LD coverage: %.2f%%",
        quality_summary["json_ld_coverage_pct"],
    )

    logger.info(
        "Quality report saved: %s",
        QUALITY_REPORT_FILE.name,
    )

    # 4. Clean data and engineer features

    logger.info(
        "Step 4/8: Cleaning data and engineering features"
    )

    df = clean_dataset(
        products,
        snapshot_date,
    )

    if len(df) != len(products):
        raise RuntimeError(
            "Unexpected change in dataset size."
        )

    if df["ad_id"].isna().any():
        raise ValueError(
            "Missing listing IDs detected."
        )

    if not df["ad_id"].is_unique:
        raise ValueError(
            "Duplicate listing IDs detected."
        )

    market_count = int(
        df["is_analysis_ready"].sum()
    )

    regression_count = int(
        df["is_regression_ready"].sum()
    )

    logger.info(
        "Cleaned dataset: %d rows, %d columns",
        df.shape[0],
        df.shape[1],
    )

    logger.info(
        "Market analysis observations: %d",
        market_count,
    )

    logger.info(
        "Regression observations: %d",
        regression_count,
    )

    # 5. Export analytical datasets

    logger.info("Step 5/8: Exporting datasets")

    export_to_csv(df, CSV_FILE)
    export_to_excel(df, EXCEL_FILE)

    logger.info("CSV saved: %s", CSV_FILE.name)
    logger.info("Excel saved: %s", EXCEL_FILE.name)

    # 6. Initialize and populate SQLite

    logger.info(
        "Step 6/8: Initializing SQLite database"
    )

    initialize_database(DATABASE_FILE)

    if calculate_source_hash(HTML_FILE).lower() != source_hash.lower():
        raise RuntimeError(
            "Source file changed before database loading."
        )

    loading_result = load_dataset(
        df=df,
        source_path=HTML_FILE,
        snapshot_date=snapshot_date,
        date_source=SNAPSHOT_DATE_SOURCE,
        database_path=DATABASE_FILE,
    )

    initialize_views(DATABASE_FILE)

    logger.info(
        "Database loading result: %s",
        loading_result,
    )

    # 7. Validate analytical outputs

    logger.info(
        "Step 7/8: Validating analytical outputs"
    )

    with get_connection(DATABASE_FILE) as connection:

        integrity_result = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        foreign_key_errors = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    if integrity_result != "ok":
        raise RuntimeError(
            "SQLite integrity check failed."
        )

    if foreign_key_errors:
        raise RuntimeError(
            "SQLite foreign key validation failed."
        )

    for output_path in [
        CSV_FILE,
        EXCEL_FILE,
        QUALITY_REPORT_FILE,
        DATABASE_FILE,
    ]:
        if (
            not output_path.is_file()
            or output_path.stat().st_size == 0
        ):
            raise RuntimeError(
                f"Invalid output file: {output_path.name}"
            )

    market_overview = run_analytical_query(
        "market_overview",
        DATABASE_FILE,
    )

    if market_overview.empty:
        raise RuntimeError(
            "Market overview query returned no results."
        )

    logger.info("SQLite integrity check: PASSED")
    logger.info("Foreign key validation: PASSED")
    logger.info("Output file validation: PASSED")
    logger.info("Analytical SQL query: PASSED")

    # 8. Generate pipeline summary

    elapsed_time = perf_counter() - start_time

    summary = {
        "status": "success",
        "total_listings": len(products),
        "dataset_columns": df.shape[1],
        "market_observations": market_count,
        "regression_observations": regression_count,
        "completeness_pct": quality_summary[
            "completeness_pct"
        ],
        "json_ld_coverage_pct": quality_summary[
            "json_ld_coverage_pct"
        ],
        "database_loading": loading_result,
        "execution_time_seconds": round(
            elapsed_time, 3
        ),
    }

    logger.info("Step 8/8: Pipeline summary")
    logger.info("=" * 65)

    logger.info(
        "Total listings: %d",
        summary["total_listings"],
    )

    logger.info(
        "Analytical variables: %d",
        summary["dataset_columns"],
    )

    logger.info(
        "Market observations: %d",
        summary["market_observations"],
    )

    logger.info(
        "Regression observations: %d",
        summary["regression_observations"],
    )

    logger.info(
        "Execution time: %.3f seconds",
        elapsed_time,
    )

    logger.info("=" * 65)
    logger.info("PIPELINE COMPLETED SUCCESSFULLY")
    logger.info("=" * 65)

    return summary


def main():
    """Application entry point."""

    try:
        configure_logging()
        run_pipeline()

    except Exception:
        logger.exception("PIPELINE FAILED")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
