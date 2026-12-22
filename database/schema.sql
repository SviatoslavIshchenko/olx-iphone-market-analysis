
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS snapshots (
    snapshot_id INTEGER PRIMARY KEY,
    snapshot_date TEXT NOT NULL,
    date_source TEXT NOT NULL,
    source_file TEXT NOT NULL,
    source_sha256 TEXT NOT NULL UNIQUE,
    loaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS listings (
    ad_id TEXT PRIMARY KEY NOT NULL,
    url TEXT NOT NULL UNIQUE,
    first_seen_date TEXT NOT NULL,
    last_seen_date TEXT NOT NULL,

    CHECK (first_seen_date <= last_seen_date)
);

CREATE TABLE IF NOT EXISTS listing_observations (
    snapshot_id INTEGER NOT NULL,
    ad_id TEXT NOT NULL,

    title TEXT,
    price_raw TEXT,
    location_date_raw TEXT,
    url TEXT,
    delivery_available INTEGER,
    raw_text TEXT,

    json_title TEXT,
    json_price REAL,
    currency TEXT,
    condition_raw TEXT,
    availability_raw TEXT,
    area_raw TEXT,
    image_count INTEGER,
    image_url TEXT,
    price_valid_until TEXT,
    has_json_ld INTEGER,

    price REAL,
    price_type TEXT,
    price_currency TEXT,
    is_negotiable INTEGER,
    is_exchange INTEGER,

    title_normalized TEXT,
    iphone_model TEXT,
    iphone_series TEXT,
    iphone_variant TEXT,
    storage_gb INTEGER,
    storage_source TEXT,

    condition TEXT,
    condition_source TEXT,
    condition_conflict INTEGER,
    battery_health_pct INTEGER,
    is_locked INTEGER,
    is_neverlock INTEGER,
    needs_repair INTEGER,
    has_problem_indicator INTEGER,
    is_store_listing INTEGER,
    has_warranty INTEGER,

    city TEXT,
    district TEXT,
    location_normalized TEXT,
    listing_date TEXT,
    listing_time TEXT,
    listing_date_type TEXT,
    listing_age_days INTEGER,

    release_year INTEGER,
    model_age_years INTEGER,
    price_segment TEXT,
    log_price REAL,
    log_storage REAL,
    price_per_gb REAL,
    is_premium_variant INTEGER,
    is_new INTEGER,
    is_kyiv INTEGER,
    is_valid_price INTEGER,
    is_analysis_ready INTEGER,
    is_regression_ready INTEGER,

    PRIMARY KEY (snapshot_id, ad_id),

    FOREIGN KEY (snapshot_id)
        REFERENCES snapshots(snapshot_id)
        ON DELETE CASCADE,

    FOREIGN KEY (ad_id)
        REFERENCES listings(ad_id),

    CHECK (price IS NULL OR price >= 0),
    CHECK (storage_gb IS NULL OR storage_gb > 0),
    CHECK (listing_age_days IS NULL OR listing_age_days >= 0),
    CHECK (model_age_years IS NULL OR model_age_years >= 0),
    CHECK (
        battery_health_pct IS NULL
        OR battery_health_pct BETWEEN 1 AND 100
    )
);
