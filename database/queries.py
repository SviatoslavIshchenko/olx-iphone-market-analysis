
from pathlib import Path

import pandas as pd

from config.settings import DATABASE_FILE
from database.db_manager import get_connection


ANALYTICAL_QUERIES = {

    # 1. Key market indicators.

    "market_overview": """
        SELECT
            COUNT(*) AS listing_count,
            ROUND(AVG(price), 2) AS avg_price,
            MIN(price) AS min_price,
            MAX(price) AS max_price,
            ROUND(AVG(storage_gb), 2) AS avg_storage_gb,
            ROUND(AVG(model_age_years), 2) AS avg_model_age
        FROM v_market_analysis
    """,

    # 2. Model-level market statistics.

    "model_statistics": """
        SELECT *
        FROM v_model_statistics
        ORDER BY listing_count DESC, avg_price DESC
    """,

    # 3. Price segment structure.

    "price_segments": """
        SELECT
            price_segment,
            COUNT(*) AS listing_count,
            ROUND(
                100.0 * COUNT(*) / SUM(COUNT(*)) OVER (),
                2
            ) AS market_share_pct,
            ROUND(AVG(price), 2) AS avg_price
        FROM v_market_analysis
        GROUP BY price_segment
        ORDER BY avg_price
    """,

    # 4. Price statistics by product condition.

    "condition_statistics": """
        SELECT
            condition,
            COUNT(*) AS listing_count,
            ROUND(AVG(price), 2) AS avg_price,
            MIN(price) AS min_price,
            MAX(price) AS max_price
        FROM v_market_analysis
        GROUP BY condition
        ORDER BY avg_price DESC
    """,

    # 5. Geographic price differentiation.

    "city_statistics": """
        SELECT
            city,
            COUNT(*) AS listing_count,
            ROUND(AVG(price), 2) AS avg_price,
            MIN(price) AS min_price,
            MAX(price) AS max_price
        FROM v_market_analysis
        GROUP BY city
        HAVING COUNT(*) >= 2
        ORDER BY listing_count DESC, avg_price DESC
    """,

    # 6. Price ranking within comparable product groups.

    "price_ranking": """
        SELECT
            ad_id,
            iphone_model,
            storage_gb,
            condition,
            price,

            COUNT(*) OVER (
                PARTITION BY
                    iphone_model,
                    storage_gb,
                    condition
            ) AS group_size,

            DENSE_RANK() OVER (
                PARTITION BY
                    iphone_model,
                    storage_gb,
                    condition
                ORDER BY price
            ) AS price_rank

        FROM v_regression_dataset

        ORDER BY
            iphone_model,
            storage_gb,
            condition,
            price
    """,

    # 7. Relative price benchmarking.

    "price_benchmarking": """
        WITH model_benchmarks AS (
            SELECT
                iphone_model,
                storage_gb,
                condition,
                COUNT(*) AS group_size,
                AVG(price) AS benchmark_price
            FROM v_regression_dataset
            GROUP BY
                iphone_model,
                storage_gb,
                condition
            HAVING COUNT(*) >= 3
        )

        SELECT
            o.ad_id,
            o.iphone_model,
            o.storage_gb,
            o.condition,
            o.price,
            b.group_size,
            ROUND(b.benchmark_price, 2)
                AS benchmark_price,

            ROUND(
                o.price - b.benchmark_price,
                2
            ) AS price_difference,

            ROUND(
                100.0 * (
                    o.price - b.benchmark_price
                ) / NULLIF(b.benchmark_price, 0),
                2
            ) AS price_deviation_pct

        FROM v_regression_dataset AS o

        INNER JOIN model_benchmarks AS b
            ON o.iphone_model = b.iphone_model
            AND o.storage_gb = b.storage_gb
            AND o.condition = b.condition

        ORDER BY price_deviation_pct
    """,
}


def run_analytical_query(
    query_name: str,
    database_path: Path = DATABASE_FILE,
) -> pd.DataFrame:
    """Execute a predefined analytical SQL query."""

    if query_name not in ANALYTICAL_QUERIES:
        raise ValueError(
            f"Unknown analytical query: {query_name}"
        )

    with get_connection(database_path) as connection:

        return pd.read_sql_query(
            ANALYTICAL_QUERIES[query_name],
            connection,
        )
