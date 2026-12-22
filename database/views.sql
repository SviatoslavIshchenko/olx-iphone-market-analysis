
-- Indexes for analytical queries.

CREATE INDEX IF NOT EXISTS idx_observations_model
ON listing_observations(snapshot_id, iphone_model);

CREATE INDEX IF NOT EXISTS idx_observations_price
ON listing_observations(snapshot_id, price);

CREATE INDEX IF NOT EXISTS idx_observations_city
ON listing_observations(snapshot_id, city);

CREATE INDEX IF NOT EXISTS idx_observations_ad_id
ON listing_observations(ad_id);


-- Latest available market snapshot.

CREATE VIEW IF NOT EXISTS v_latest_snapshot AS
SELECT *
FROM snapshots
ORDER BY snapshot_date DESC, snapshot_id DESC
LIMIT 1;


-- Complete analytical dataset.

CREATE VIEW IF NOT EXISTS v_latest_listings AS
SELECT o.*
FROM listing_observations AS o
INNER JOIN v_latest_snapshot AS s
    ON o.snapshot_id = s.snapshot_id;


-- Market analysis dataset.

CREATE VIEW IF NOT EXISTS v_market_analysis AS
SELECT *
FROM v_latest_listings
WHERE is_analysis_ready = 1;


-- Regression dataset.

CREATE VIEW IF NOT EXISTS v_regression_dataset AS
SELECT *
FROM v_latest_listings
WHERE is_regression_ready = 1;


-- Aggregated model-level price statistics.

CREATE VIEW IF NOT EXISTS v_model_statistics AS
SELECT
    iphone_model,
    COUNT(*) AS listing_count,
    ROUND(AVG(price), 2) AS avg_price,
    MIN(price) AS min_price,
    MAX(price) AS max_price,
    ROUND(MAX(price) - MIN(price), 2) AS price_range,
    ROUND(AVG(storage_gb), 2) AS avg_storage_gb
FROM v_market_analysis
GROUP BY iphone_model;


-- Historical price observations.

CREATE VIEW IF NOT EXISTS v_price_history AS
SELECT
    o.ad_id,
    s.snapshot_date,
    s.date_source,
    o.iphone_model,
    o.price,
    LAG(o.price) OVER (
        PARTITION BY o.ad_id
        ORDER BY s.snapshot_date, s.snapshot_id
    ) AS previous_price
FROM listing_observations AS o
INNER JOIN snapshots AS s
    ON o.snapshot_id = s.snapshot_id;
