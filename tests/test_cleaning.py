
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scraper.fetcher import load_local_html
from scraper.parser import extract_products

from processing.cleaning import (
    create_dataframe,
    classify_price_type,
    extract_iphone_model,
    extract_storage,
    extract_condition,
    extract_battery_health,
    extract_listing_indicators,
    extract_location,
    extract_listing_date,
    extract_release_year,
    classify_price_segment,
    clean_dataset,
)


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw, expected",
    [
        ("12 500 грн.", "fixed"),
        ("12 500 грн. Договірна", "negotiable"),
        ("Обмін", "exchange"),
        (None, "missing"),
        ("", "missing"),
        ("invalid", "invalid"),
    ],
)
def test_price_classification(raw, expected):
    assert classify_price_type(raw) == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "title, expected",
    [
        ("iPhone 13", "iPhone 13"),
        ("IPHONE 14 PRO MAX", "iPhone 14 Pro Max"),
        ("iPhone 12 mini", "iPhone 12 Mini"),
        ("iPhone 10", "iPhone X"),
        ("iPhone SE 2020", "iPhone SE (2020)"),
        ("iPhone 17 Air", "iPhone Air"),
        ("Samsung Galaxy", None),
    ],
)
def test_model_extraction(title, expected):
    assert extract_iphone_model(title)["iphone_model"] == expected


@pytest.mark.unit
@pytest.mark.parametrize(
    "title, capacity, source",
    [
        ("iPhone 13 128GB", 128, "explicit"),
        ("iPhone 14 Pro 256 ГБ", 256, "explicit"),
        ("iPhone 15 Pro 1TB", 1024, "explicit"),
        ("iPhone 13/128", 128, "inferred"),
        ("iPhone XS 256 gd", 256, "typo"),
        ("iPhone 13", None, None),
        ("iPhone 13 128GB 256GB", None, None),
    ],
)
def test_storage_extraction(title, capacity, source):
    result = extract_storage(title)

    assert result["storage_gb"] == capacity
    assert result["storage_source"] == source


@pytest.mark.unit
def test_condition_extraction():
    result = extract_condition(
        "iPhone 13 | Вживане",
        "https://schema.org/UsedCondition",
    )

    assert result["condition"] == "Used"
    assert result["condition_source"] == "html"
    assert not result["condition_conflict"]


@pytest.mark.unit
def test_condition_conflict():
    result = extract_condition(
        "iPhone 13 | Нове",
        "https://schema.org/UsedCondition",
    )

    assert result["condition"] == "New"
    assert result["condition_conflict"]


@pytest.mark.unit
@pytest.mark.parametrize(
    "title, expected",
    [
        ("iPhone 13 128GB 84%", 84),
        ("iPhone 13 100%акб", 100),
        ("iPhone 6 100% Neverlock", None),
        ("iPhone 14", None),
        ("iPhone 13 81% 85%", None),
    ],
)
def test_battery_health(title, expected):
    assert extract_battery_health(title) == expected


@pytest.mark.unit
def test_problem_indicators():
    result = extract_listing_indicators(
        "iPhone 13 заблокований iCloud"
    )

    assert result["is_locked"]
    assert result["has_problem_indicator"]


@pytest.mark.unit
def test_location_extraction():
    result = extract_location(
        "Івано-Франківськ - Сьогодні о 10:00"
    )

    assert result["city"] == "Івано-Франківськ"
    assert result["district"] is None


@pytest.mark.unit
@pytest.mark.parametrize(
    "raw, expected_date, expected_age",
    [
        (
            "Київ - Сьогодні о 10:00",
            date(2026, 10, 2),
            0,
        ),
        (
            "Київ - Вчора о 10:00",
            date(2026, 10, 1),
            1,
        ),
        (
            "Київ - 14 вересня 2026 р.",
            date(2026, 9, 14),
            18,
        ),
        (
            "Київ - 31 вересня 2026 р.",
            None,
            None,
        ),
    ],
)
def test_listing_dates(raw, expected_date, expected_age):
    result = extract_listing_date(
        raw,
        date(2026, 10, 2),
    )

    assert result["listing_date"] == expected_date
    assert result["listing_age_days"] == expected_age


@pytest.mark.unit
def test_release_year():
    assert extract_release_year("iPhone 13", "13") == 2021

    assert extract_release_year(
        "iPhone SE (2020)", "SE"
    ) == 2020

    assert extract_release_year("iPhone SE", "SE") is None


@pytest.mark.unit
@pytest.mark.parametrize(
    "price, expected",
    [
        (4999, "Budget"),
        (5000, "Lower Mid-range"),
        (10000, "Upper Mid-range"),
        (20000, "Premium"),
        (35000, "High-end"),
        (0, None),
        (-100, None),
        (np.inf, None),
        (None, None),
    ],
)
def test_price_segments(price, expected):
    assert classify_price_segment(price) == expected


@pytest.mark.integration
def test_cleaning_pipeline():
    fixture_path = (
        Path(__file__).parent
        / "fixtures"
        / "olx_sample.html"
    )

    products = extract_products(
        load_local_html(fixture_path)
    )

    original = create_dataframe(products)

    result = clean_dataset(
        products,
        date(2026, 12, 10),
    )

    assert result.shape == (8, 57)
    assert result[original.columns].equals(original)
    assert result["ad_id"].is_unique
    assert result["price"].notna().sum() == 7
    assert result["is_exchange"].sum() == 1

    assert pd.api.types.is_integer_dtype(
        result["storage_gb"]
    )

    assert pd.api.types.is_bool_dtype(
        result["is_regression_ready"]
    )

    assert np.isfinite(
        result["log_price"].dropna()
    ).all()
