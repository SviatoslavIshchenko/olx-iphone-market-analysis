
"""
Reproducible pipeline integration tests.

Verify the complete data extraction and quality assessment
pipeline using a controlled synthetic HTML fixture.
"""

import json
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from scraper.fetcher import load_local_html
from scraper.parser import extract_products
from scraper.quality import (
    normalize_html_price,
    normalize_json_price,
    generate_quality_report,
)


# Test module classification
pytestmark = pytest.mark.integration


# ==============================
# Test Configuration
# ==============================

FIXTURE_FILE = (
    Path(__file__).resolve().parent
    / "fixtures"
    / "olx_sample.html"
)


# ==============================
# Test Fixtures
# ==============================

@pytest.fixture(scope="module")
def raw_html():
    """Load the synthetic HTML fixture."""

    assert FIXTURE_FILE.is_file(), (
        f"Required synthetic fixture not found: {FIXTURE_FILE}"
    )

    return load_local_html(FIXTURE_FILE)


@pytest.fixture(scope="module")
def extracted_products(raw_html):
    """Extract products from the synthetic HTML fixture."""

    return extract_products(raw_html)


@pytest.fixture(scope="module")
def quality_report(extracted_products):
    """Generate the synthetic data quality report."""

    return generate_quality_report(extracted_products)


@pytest.fixture(scope="module")
def products_by_id(extracted_products):
    """Index extracted products by advertisement ID."""

    return {
        product["ad_id"]: product
        for product in extracted_products
    }


# ==============================
# HTML Loading and Extraction
# ==============================

def test_pipeline_fixture_exists():
    """Verify that the required synthetic fixture exists."""

    assert FIXTURE_FILE.is_file()
    assert FIXTURE_FILE.stat().st_size > 0


def test_pipeline_html_loading(raw_html):
    """Verify successful loading of the synthetic HTML."""

    assert isinstance(raw_html, str)
    assert raw_html.strip()
    assert "<html" in raw_html.lower()
    assert "</html>" in raw_html.lower()
    assert "Synthetic OLX iPhone Test Fixture" in raw_html


def test_pipeline_product_extraction(extracted_products):
    """Verify extraction of all synthetic advertisements."""

    assert isinstance(extracted_products, list)
    assert len(extracted_products) == 8

    assert all(
        isinstance(product, dict)
        for product in extracted_products
    )


def test_pipeline_product_schema(extracted_products):
    """Verify the complete product schema."""

    expected_fields = {
        "ad_id",
        "title",
        "price_raw",
        "location_date_raw",
        "url",
        "delivery_available",
        "raw_text",
        "json_title",
        "json_price",
        "currency",
        "condition_raw",
        "availability_raw",
        "area_raw",
        "image_count",
        "image_url",
        "price_valid_until",
        "has_json_ld",
    }

    for product in extracted_products:

        assert len(product) == 17
        assert set(product.keys()) == expected_fields


def test_pipeline_product_order(extracted_products):
    """Verify preservation of the original HTML card order."""

    expected_ids = [
        "1001",
        "1002",
        "1003",
        "1004",
        "1005",
        "1006",
        "1007",
        "1008",
    ]

    actual_ids = [
        product["ad_id"]
        for product in extracted_products
    ]

    assert actual_ids == expected_ids


def test_pipeline_product_index(products_by_id):
    """Verify the advertisement ID index."""

    assert len(products_by_id) == 8

    assert set(products_by_id) == {
        "1001",
        "1002",
        "1003",
        "1004",
        "1005",
        "1006",
        "1007",
        "1008",
    }

    for ad_id, product in products_by_id.items():

        assert product["ad_id"] == ad_id


def test_pipeline_url_normalization(extracted_products):
    """Verify normalization of all advertisement URLs."""

    for product in extracted_products:

        url = product["url"]
        parsed_url = urlsplit(url)

        assert parsed_url.scheme == "https"
        assert parsed_url.netloc == "www.olx.ua"

        assert parsed_url.path == (
            f"/d/obyavlenie/test-{product['ad_id']}.html"
        )

        assert parsed_url.query == ""
        assert parsed_url.fragment == ""


def test_pipeline_relative_url_matching(products_by_id):
    """Verify matching after URL normalization."""

    product = products_by_id["1001"]

    assert product["url"] == (
        "https://www.olx.ua/d/obyavlenie/test-1001.html"
    )

    assert product["has_json_ld"] is True
    assert product["title"] == "iPhone 13"
    assert product["json_title"] == "iPhone 13"


def test_pipeline_delivery_flags(extracted_products):
    """Verify delivery availability flags."""

    flags = [
        product["delivery_available"]
        for product in extracted_products
    ]

    assert all(
        isinstance(flag, bool)
        for flag in flags
    )

    assert flags.count(True) == 6
    assert flags.count(False) == 2


@pytest.mark.parametrize(
    "ad_id, expected_delivery",
    [
        pytest.param("1001", True, id="delivery-1001"),
        pytest.param("1002", True, id="delivery-1002"),
        pytest.param("1003", True, id="delivery-1003"),
        pytest.param("1004", False, id="no-delivery-1004"),
        pytest.param("1005", True, id="delivery-1005"),
        pytest.param("1006", True, id="delivery-1006"),
        pytest.param("1007", True, id="delivery-1007"),
        pytest.param("1008", False, id="no-delivery-1008"),
    ],
)
def test_pipeline_individual_delivery_flags(
    products_by_id,
    ad_id,
    expected_delivery,
):
    """Verify delivery availability for each advertisement."""

    assert (
        products_by_id[ad_id]["delivery_available"]
        is expected_delivery
    )


# ==============================
# JSON-LD and Data Integration
# ==============================

def test_pipeline_json_ld_distribution(extracted_products):
    """Verify JSON-LD availability across all advertisements."""

    flags = [
        product["has_json_ld"]
        for product in extracted_products
    ]

    assert all(
        isinstance(flag, bool)
        for flag in flags
    )

    assert flags.count(True) == 5
    assert flags.count(False) == 3


@pytest.mark.parametrize(
    "ad_id, expected_has_json_ld",
    [
        pytest.param("1001", True, id="json-1001"),
        pytest.param("1002", True, id="json-1002"),
        pytest.param("1003", False, id="no-json-1003"),
        pytest.param("1004", False, id="no-json-1004"),
        pytest.param("1005", True, id="json-1005"),
        pytest.param("1006", True, id="json-1006"),
        pytest.param("1007", True, id="json-1007"),
        pytest.param("1008", False, id="no-json-1008"),
    ],
)
def test_pipeline_individual_json_ld_flags(
    products_by_id,
    ad_id,
    expected_has_json_ld,
):
    """Verify JSON-LD availability for each advertisement."""

    assert (
        products_by_id[ad_id]["has_json_ld"]
        is expected_has_json_ld
    )


def test_pipeline_json_ld_matched_ids(extracted_products):
    """Verify the exact set of matched advertisements."""

    matched_ids = {
        product["ad_id"]
        for product in extracted_products
        if product["has_json_ld"] is True
    }

    assert matched_ids == {
        "1001",
        "1002",
        "1005",
        "1006",
        "1007",
    }


def test_pipeline_json_ld_unmatched_ids(extracted_products):
    """Verify preservation of HTML-only advertisements."""

    unmatched_ids = {
        product["ad_id"]
        for product in extracted_products
        if product["has_json_ld"] is False
    }

    assert unmatched_ids == {
        "1003",
        "1004",
        "1008",
    }


@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param("1001", id="complete-1001"),
        pytest.param("1002", id="complete-1002"),
        pytest.param("1005", id="complete-1005"),
        pytest.param("1006", id="complete-1006"),
        pytest.param("1007", id="complete-1007"),
    ],
)
def test_pipeline_complete_json_ld_fields(
    products_by_id,
    ad_id,
):
    """Verify completeness of matched JSON-LD fields."""

    json_fields = (
        "json_title",
        "json_price",
        "currency",
        "condition_raw",
        "availability_raw",
        "area_raw",
        "image_count",
        "image_url",
        "price_valid_until",
    )

    product = products_by_id[ad_id]

    assert product["has_json_ld"] is True

    for field in json_fields:

        value = product[field]

        assert value is not None

        if isinstance(value, str):
            assert value.strip()


@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param("1003", id="missing-json-1003"),
        pytest.param("1004", id="missing-json-1004"),
        pytest.param("1008", id="missing-json-1008"),
    ],
)
def test_pipeline_missing_json_ld_fields(
    products_by_id,
    ad_id,
):
    """Verify missing values for HTML-only advertisements."""

    json_fields = (
        "json_title",
        "json_price",
        "currency",
        "condition_raw",
        "availability_raw",
        "area_raw",
        "image_count",
        "image_url",
        "price_valid_until",
    )

    product = products_by_id[ad_id]

    assert product["has_json_ld"] is False

    for field in json_fields:
        assert product[field] is None


@pytest.mark.parametrize(
    "ad_id, expected_title, expected_price, expected_currency",
    [
        pytest.param(
            "1001", "iPhone 13", 12500, "UAH",
            id="offer-1001",
        ),
        pytest.param(
            "1002", "iPhone 14", 18000, "UAH",
            id="offer-1002",
        ),
        pytest.param(
            "1005", "iPhone 14 Pro", 23000, "UAH",
            id="offer-1005",
        ),
        pytest.param(
            "1006", "iPhone 15 Pro Max", 30000, "UAH",
            id="offer-1006",
        ),
        pytest.param(
            "1007", "iPhone 11", 7500, "USD",
            id="offer-1007",
        ),
    ],
)
def test_pipeline_json_ld_offer_values(
    products_by_id,
    ad_id,
    expected_title,
    expected_price,
    expected_currency,
):
    """Verify exact JSON-LD offer values."""

    product = products_by_id[ad_id]

    assert product["json_title"] == expected_title
    assert product["json_price"] == expected_price
    assert product["currency"] == expected_currency


@pytest.mark.parametrize(
    "ad_id, expected_area, expected_image_count",
    [
        pytest.param("1001", "Чернівці", 2, id="metadata-1001"),
        pytest.param("1002", "Київ", 1, id="metadata-1002"),
        pytest.param("1005", "Львів", 1, id="metadata-1005"),
        pytest.param("1006", "Одеса", 1, id="metadata-1006"),
        pytest.param("1007", "Харків", 1, id="metadata-1007"),
    ],
)
def test_pipeline_json_ld_metadata(
    products_by_id,
    ad_id,
    expected_area,
    expected_image_count,
):
    """Verify extraction of additional JSON-LD metadata."""

    product = products_by_id[ad_id]

    assert product["condition_raw"] == (
        "https://schema.org/UsedCondition"
    )

    assert product["availability_raw"] == (
        "https://schema.org/InStock"
    )

    assert product["area_raw"] == expected_area
    assert product["image_count"] == expected_image_count

    assert product["image_url"] == (
        f"https://example.com/images/{ad_id}-1.jpg"
    )

    assert product["price_valid_until"] == "2026-12-31"


def test_pipeline_conflicting_prices_preserved(products_by_id):
    """Verify preservation of conflicting source prices."""

    product = products_by_id["1005"]

    assert product["price_raw"] == "22 000 грн."
    assert product["json_price"] == 23000
    assert product["currency"] == "UAH"


def test_pipeline_conflicting_titles_preserved(products_by_id):
    """Verify preservation of conflicting source titles."""

    product = products_by_id["1006"]

    assert product["title"] == "iPhone 15 Pro"
    assert product["json_title"] == "iPhone 15 Pro Max"


def test_pipeline_conflicting_currency_preserved(products_by_id):
    """Verify preservation of conflicting source currencies."""

    product = products_by_id["1007"]

    assert product["price_raw"] == "7 500 грн."
    assert product["json_price"] == 7500
    assert product["currency"] == "USD"


def test_pipeline_html_only_listing_preserved(products_by_id):
    """Verify preservation of an advertisement without JSON-LD."""

    product = products_by_id["1003"]

    assert product["ad_id"] == "1003"
    assert product["title"] == "iPhone 15"
    assert product["price_raw"] == "25 000 грн."
    assert product["has_json_ld"] is False
    assert product["json_price"] is None
    assert product["delivery_available"] is True
    assert "Нове" in product["raw_text"].split(" | ")


def test_pipeline_exchange_listing_preserved(products_by_id):
    """Verify preservation of a non-monetary advertisement."""

    product = products_by_id["1004"]

    assert product["title"] == "iPhone 12"
    assert product["price_raw"] == "Обмін"
    assert product["has_json_ld"] is False
    assert product["json_price"] is None
    assert product["delivery_available"] is False


def test_pipeline_missing_location_preserved(products_by_id):
    """Verify preservation of a listing with missing location."""

    product = products_by_id["1008"]

    assert product["title"] == "iPhone SE"
    assert product["price_raw"] == "5 000 грн."
    assert product["location_date_raw"] is None
    assert product["has_json_ld"] is False
    assert product["delivery_available"] is False


# ==============================
# Data Completeness and Uniqueness
# ==============================

def test_pipeline_overall_completeness(quality_report):
    """Verify overall data completeness metrics."""

    completeness = quality_report["completeness"]

    assert completeness["total_records"] == 8
    assert completeness["total_fields"] == 17
    assert completeness["total_values"] == 136
    assert completeness["non_missing_values"] == 108
    assert completeness["missing_values"] == 28

    assert completeness["completeness_pct"] == pytest.approx(
        79.41
    )

    assert len(completeness["field_completeness"]) == 17

    assert (
        completeness["non_missing_values"]
        + completeness["missing_values"]
        == completeness["total_values"]
    )


@pytest.mark.parametrize(
    "field",
    [
        pytest.param("ad_id", id="ad-id"),
        pytest.param("title", id="title"),
        pytest.param("price_raw", id="price-raw"),
        pytest.param("url", id="url"),
        pytest.param("delivery_available", id="delivery"),
        pytest.param("raw_text", id="raw-text"),
        pytest.param("has_json_ld", id="json-ld-flag"),
    ],
)
def test_pipeline_fully_complete_fields(
    quality_report,
    field,
):
    """Verify fields with no missing values."""

    field_metrics = quality_report[
        "completeness"
    ]["field_completeness"][field]

    assert field_metrics["non_missing"] == 8
    assert field_metrics["missing"] == 0
    assert field_metrics["completeness_pct"] == 100.0


def test_pipeline_location_completeness(quality_report):
    """Verify completeness of the location field."""

    field_metrics = quality_report[
        "completeness"
    ]["field_completeness"]["location_date_raw"]

    assert field_metrics["non_missing"] == 7
    assert field_metrics["missing"] == 1
    assert field_metrics["completeness_pct"] == 87.5


@pytest.mark.parametrize(
    "field",
    [
        pytest.param("json_title", id="json-title"),
        pytest.param("json_price", id="json-price"),
        pytest.param("currency", id="currency"),
        pytest.param("condition_raw", id="condition"),
        pytest.param("availability_raw", id="availability"),
        pytest.param("area_raw", id="area"),
        pytest.param("image_count", id="image-count"),
        pytest.param("image_url", id="image-url"),
        pytest.param("price_valid_until", id="price-validity"),
    ],
)
def test_pipeline_json_ld_field_completeness(
    quality_report,
    field,
):
    """Verify completeness of additional JSON-LD fields."""

    field_metrics = quality_report[
        "completeness"
    ]["field_completeness"][field]

    assert field_metrics["non_missing"] == 5
    assert field_metrics["missing"] == 3
    assert field_metrics["completeness_pct"] == 62.5


@pytest.mark.parametrize(
    "field",
    [
        pytest.param("ad_id", id="unique-ad-id"),
        pytest.param("url", id="unique-url"),
    ],
)
def test_pipeline_field_uniqueness(
    quality_report,
    field,
):
    """Verify uniqueness of advertisement identifiers and URLs."""

    uniqueness = quality_report["uniqueness"][field]

    assert uniqueness["field"] == field
    assert uniqueness["total_records"] == 8
    assert uniqueness["non_missing_values"] == 8
    assert uniqueness["missing_values"] == 0
    assert uniqueness["unique_values"] == 8
    assert uniqueness["duplicate_records"] == 0
    assert uniqueness["duplicate_values"] == {}
    assert uniqueness["uniqueness_pct"] == 100.0


def test_pipeline_json_ld_coverage(quality_report):
    """Verify JSON-LD coverage metrics."""

    coverage = quality_report["json_ld_coverage"]

    assert coverage["total_records"] == 8
    assert coverage["with_json_ld"] == 5
    assert coverage["without_json_ld"] == 3
    assert coverage["coverage_pct"] == 62.5
    assert coverage["without_json_ld_pct"] == 37.5

    assert (
        coverage["with_json_ld"]
        + coverage["without_json_ld"]
        == coverage["total_records"]
    )

    assert (
        coverage["coverage_pct"]
        + coverage["without_json_ld_pct"]
        == pytest.approx(100.0)
    )


# ==============================
# Price Normalization
# ==============================

@pytest.mark.parametrize(
    "ad_id, expected_price",
    [
        pytest.param(
            "1001", Decimal("12500"),
            id="html-price-1001",
        ),
        pytest.param(
            "1002", Decimal("18000"),
            id="html-price-1002",
        ),
        pytest.param(
            "1003", Decimal("25000"),
            id="html-price-1003",
        ),
        pytest.param(
            "1004", None,
            id="html-exchange-1004",
        ),
        pytest.param(
            "1005", Decimal("22000"),
            id="html-price-1005",
        ),
        pytest.param(
            "1006", Decimal("30000"),
            id="html-price-1006",
        ),
        pytest.param(
            "1007", Decimal("7500"),
            id="html-price-1007",
        ),
        pytest.param(
            "1008", Decimal("5000"),
            id="html-price-1008",
        ),
    ],
)
def test_pipeline_html_price_normalization(
    products_by_id,
    ad_id,
    expected_price,
):
    """Verify HTML price normalization for each listing."""

    product = products_by_id[ad_id]

    normalized_price = normalize_html_price(
        product["price_raw"]
    )

    assert normalized_price == expected_price

    if expected_price is not None:
        assert isinstance(normalized_price, Decimal)


@pytest.mark.parametrize(
    "ad_id, expected_price",
    [
        pytest.param(
            "1001", Decimal("12500"),
            id="json-price-1001",
        ),
        pytest.param(
            "1002", Decimal("18000"),
            id="json-price-1002",
        ),
        pytest.param(
            "1003", None,
            id="missing-json-price-1003",
        ),
        pytest.param(
            "1004", None,
            id="missing-json-price-1004",
        ),
        pytest.param(
            "1005", Decimal("23000"),
            id="json-price-1005",
        ),
        pytest.param(
            "1006", Decimal("30000"),
            id="json-price-1006",
        ),
        pytest.param(
            "1007", Decimal("7500"),
            id="json-price-1007",
        ),
        pytest.param(
            "1008", None,
            id="missing-json-price-1008",
        ),
    ],
)
def test_pipeline_json_price_normalization(
    products_by_id,
    ad_id,
    expected_price,
):
    """Verify JSON-LD price normalization for each listing."""

    product = products_by_id[ad_id]

    normalized_price = normalize_json_price(
        product["json_price"]
    )

    assert normalized_price == expected_price

    if expected_price is not None:
        assert isinstance(normalized_price, Decimal)


def test_pipeline_negotiable_price(products_by_id):
    """Verify normalization of a negotiable price."""

    product = products_by_id["1002"]

    assert product["price_raw"] == (
        "18 000 грн. Договірна"
    )

    assert normalize_html_price(
        product["price_raw"]
    ) == Decimal("18000")

    assert normalize_json_price(
        product["json_price"]
    ) == Decimal("18000")

    assert product["currency"] == "UAH"


def test_pipeline_exchange_price(products_by_id):
    """Verify handling of a non-monetary offer."""

    product = products_by_id["1004"]

    assert product["price_raw"] == "Обмін"

    assert normalize_html_price(
        product["price_raw"]
    ) is None

    assert normalize_json_price(
        product["json_price"]
    ) is None

    assert product["has_json_ld"] is False


def test_pipeline_html_numeric_price_distribution(
    extracted_products,
):
    """Verify the distribution of normalized HTML prices."""

    normalized_prices = [
        normalize_html_price(product["price_raw"])
        for product in extracted_products
    ]

    valid_prices = [
        price
        for price in normalized_prices
        if price is not None
    ]

    assert len(normalized_prices) == 8
    assert len(valid_prices) == 7
    assert normalized_prices.count(None) == 1

    assert min(valid_prices) == Decimal("5000")
    assert max(valid_prices) == Decimal("30000")

    assert sum(valid_prices) == Decimal("120000")


def test_pipeline_json_numeric_price_distribution(
    extracted_products,
):
    """Verify the distribution of normalized JSON prices."""

    normalized_prices = [
        normalize_json_price(product["json_price"])
        for product in extracted_products
    ]

    valid_prices = [
        price
        for price in normalized_prices
        if price is not None
    ]

    assert len(normalized_prices) == 8
    assert len(valid_prices) == 5
    assert normalized_prices.count(None) == 3

    assert min(valid_prices) == Decimal("7500")
    assert max(valid_prices) == Decimal("30000")

    # Numerical checksum only.
    # The values contain different currencies.
    assert sum(valid_prices) == Decimal("91000")


def test_pipeline_json_currency_distribution(
    extracted_products,
):
    """Verify preservation of original JSON-LD currencies."""

    currencies = [
        product["currency"]
        for product in extracted_products
    ]

    assert currencies.count("UAH") == 4
    assert currencies.count("USD") == 1
    assert currencies.count(None) == 3


def test_pipeline_foreign_currency_price(products_by_id):
    """Verify numerical normalization of a foreign currency price."""

    product = products_by_id["1007"]

    html_price = normalize_html_price(
        product["price_raw"]
    )

    json_price = normalize_json_price(
        product["json_price"]
    )

    assert html_price == Decimal("7500")
    assert json_price == Decimal("7500")

    assert product["currency"] == "USD"

    # Numerical equality does not imply currency consistency.
    assert html_price == json_price


def test_pipeline_html_price_normalization_report(
    quality_report,
):
    """Verify HTML price normalization metrics."""

    metrics = quality_report[
        "price_normalization"
    ]["html"]

    assert metrics["total_records"] == 8
    assert metrics["valid_prices"] == 7
    assert metrics["not_normalized_prices"] == 1
    assert metrics["coverage_pct"] == 87.5

    assert (
        metrics["valid_prices"]
        + metrics["not_normalized_prices"]
        == metrics["total_records"]
    )


def test_pipeline_json_price_normalization_report(
    quality_report,
):
    """Verify JSON-LD price normalization metrics."""

    metrics = quality_report[
        "price_normalization"
    ]["json_ld"]

    assert metrics["total_records"] == 8
    assert metrics["available_records"] == 5
    assert metrics["valid_prices"] == 5
    assert metrics["invalid_or_missing_prices"] == 0
    assert metrics["unavailable_records"] == 3

    assert metrics["coverage_pct"] == 62.5
    assert metrics["validity_pct"] == 100.0

    assert (
        metrics["available_records"]
        + metrics["unavailable_records"]
        == metrics["total_records"]
    )

    assert (
        metrics["valid_prices"]
        + metrics["invalid_or_missing_prices"]
        == metrics["available_records"]
    )


def test_pipeline_price_normalization_preserves_input(
    extracted_products,
):
    """Verify that price normalization does not modify raw data."""

    original_products = deepcopy(extracted_products)

    for product in extracted_products:

        normalize_html_price(product["price_raw"])
        normalize_json_price(product["json_price"])

    assert extracted_products == original_products


# ==============================
# Title and Price Consistency
# ==============================

def test_pipeline_title_consistency_metrics(quality_report):
    """Verify overall title consistency metrics."""

    metrics = quality_report["title_consistency"]

    assert metrics["total_records"] == 8
    assert metrics["compared_records"] == 5
    assert metrics["matched_records"] == 4
    assert metrics["mismatched_records"] == 1
    assert metrics["not_compared_records"] == 3

    assert metrics["consistency_pct"] == 80.0
    assert metrics["comparison_coverage_pct"] == 62.5

    assert len(metrics["mismatches"]) == 1


def test_pipeline_title_consistency_balance(quality_report):
    """Verify internal consistency of title comparison counts."""

    metrics = quality_report["title_consistency"]

    assert (
        metrics["matched_records"]
        + metrics["mismatched_records"]
        == metrics["compared_records"]
    )

    assert (
        metrics["compared_records"]
        + metrics["not_compared_records"]
        == metrics["total_records"]
    )


@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param("1001", id="title-match-1001"),
        pytest.param("1002", id="title-match-1002"),
        pytest.param("1005", id="title-match-1005"),
        pytest.param("1007", id="title-match-1007"),
    ],
)
def test_pipeline_matching_titles(
    products_by_id,
    quality_report,
    ad_id,
):
    """Verify correctly matched advertisement titles."""

    product = products_by_id[ad_id]

    assert product["title"] == product["json_title"]

    mismatch_ids = {
        item["ad_id"]
        for item in quality_report[
            "title_consistency"
        ]["mismatches"]
    }

    assert ad_id not in mismatch_ids


def test_pipeline_title_mismatch_details(
    products_by_id,
    quality_report,
):
    """Verify detailed information about the title mismatch."""

    product = products_by_id["1006"]

    mismatches = quality_report[
        "title_consistency"
    ]["mismatches"]

    assert len(mismatches) == 1

    mismatch = mismatches[0]

    assert mismatch["ad_id"] == "1006"
    assert mismatch["url"] == product["url"]

    assert mismatch["html_title"] == "iPhone 15 Pro"
    assert mismatch["json_title"] == "iPhone 15 Pro Max"

    assert mismatch["html_title"] != mismatch["json_title"]


@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param("1003", id="title-not-compared-1003"),
        pytest.param("1004", id="title-not-compared-1004"),
        pytest.param("1008", id="title-not-compared-1008"),
    ],
)
def test_pipeline_missing_json_titles_not_mismatches(
    products_by_id,
    quality_report,
    ad_id,
):
    """Verify that missing JSON titles are not mismatches."""

    product = products_by_id[ad_id]

    assert product["title"] is not None
    assert product["json_title"] is None

    mismatch_ids = {
        item["ad_id"]
        for item in quality_report[
            "title_consistency"
        ]["mismatches"]
    }

    assert ad_id not in mismatch_ids


def test_pipeline_price_consistency_metrics(quality_report):
    """Verify overall price consistency metrics."""

    metrics = quality_report["price_consistency"]

    assert metrics["total_records"] == 8
    assert metrics["compared_records"] == 5
    assert metrics["matched_records"] == 3
    assert metrics["mismatched_records"] == 2

    assert metrics["price_mismatch_records"] == 1
    assert metrics["currency_mismatch_records"] == 1
    assert metrics["not_compared_records"] == 3

    assert metrics["consistency_pct"] == 60.0
    assert metrics["comparison_coverage_pct"] == 62.5

    assert len(metrics["mismatches"]) == 2


def test_pipeline_price_consistency_balance(quality_report):
    """Verify internal consistency of price comparison counts."""

    metrics = quality_report["price_consistency"]

    assert (
        metrics["matched_records"]
        + metrics["mismatched_records"]
        == metrics["compared_records"]
    )

    assert (
        metrics["price_mismatch_records"]
        + metrics["currency_mismatch_records"]
        == metrics["mismatched_records"]
    )

    assert (
        metrics["compared_records"]
        + metrics["not_compared_records"]
        == metrics["total_records"]
    )


@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param("1001", id="price-match-1001"),
        pytest.param("1002", id="price-match-1002"),
        pytest.param("1006", id="price-match-1006"),
    ],
)
def test_pipeline_matching_prices(
    products_by_id,
    quality_report,
    ad_id,
):
    """Verify correctly matched prices and currencies."""

    product = products_by_id[ad_id]

    html_price = normalize_html_price(
        product["price_raw"]
    )

    json_price = normalize_json_price(
        product["json_price"]
    )

    assert html_price is not None
    assert json_price is not None
    assert html_price == json_price

    assert product["currency"] == "UAH"

    mismatch_ids = {
        item["ad_id"]
        for item in quality_report[
            "price_consistency"
        ]["mismatches"]
    }

    assert ad_id not in mismatch_ids


def test_pipeline_price_mismatch_details(
    products_by_id,
    quality_report,
):
    """Verify detailed information about the price mismatch."""

    product = products_by_id["1005"]

    mismatches = [
        item
        for item in quality_report[
            "price_consistency"
        ]["mismatches"]
        if item["reason"] == "price_mismatch"
    ]

    assert len(mismatches) == 1

    mismatch = mismatches[0]

    assert mismatch["ad_id"] == "1005"
    assert mismatch["url"] == product["url"]
    assert mismatch["price_raw"] == "22 000 грн."

    assert mismatch["html_price"] == "22000"
    assert mismatch["json_price"] == "23000"

    assert mismatch["html_currency"] == "UAH"
    assert mismatch["json_currency"] == "UAH"

    assert mismatch["reason"] == "price_mismatch"
    assert mismatch["price_difference"] == "-1000"

    assert (
        Decimal(mismatch["html_price"])
        - Decimal(mismatch["json_price"])
        == Decimal(mismatch["price_difference"])
    )


def test_pipeline_currency_mismatch_details(
    products_by_id,
    quality_report,
):
    """Verify detailed information about the currency mismatch."""

    product = products_by_id["1007"]

    mismatches = [
        item
        for item in quality_report[
            "price_consistency"
        ]["mismatches"]
        if item["reason"] == "currency_mismatch"
    ]

    assert len(mismatches) == 1

    mismatch = mismatches[0]

    assert mismatch["ad_id"] == "1007"
    assert mismatch["url"] == product["url"]
    assert mismatch["price_raw"] == "7 500 грн."

    assert mismatch["html_price"] == "7500"
    assert mismatch["json_price"] == "7500"

    assert mismatch["html_currency"] == "UAH"
    assert mismatch["json_currency"] == "USD"

    assert mismatch["reason"] == "currency_mismatch"

    assert "price_difference" not in mismatch


def test_pipeline_price_mismatch_ids(quality_report):
    """Verify the exact set of inconsistent price records."""

    mismatches = quality_report[
        "price_consistency"
    ]["mismatches"]

    mismatch_ids = {
        item["ad_id"]
        for item in mismatches
    }

    assert mismatch_ids == {
        "1005",
        "1007",
    }

    assert len(mismatches) == len(mismatch_ids)


@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param("1003", id="price-not-compared-1003"),
        pytest.param("1004", id="price-not-compared-1004"),
        pytest.param("1008", id="price-not-compared-1008"),
    ],
)
def test_pipeline_missing_json_prices_not_mismatches(
    products_by_id,
    quality_report,
    ad_id,
):
    """Verify that missing JSON prices are not mismatches."""

    product = products_by_id[ad_id]

    assert product["json_price"] is None

    mismatch_ids = {
        item["ad_id"]
        for item in quality_report[
            "price_consistency"
        ]["mismatches"]
    }

    assert ad_id not in mismatch_ids


def test_pipeline_independent_consistency_dimensions(
    quality_report,
):
    """Verify independence of title and price consistency."""

    title_mismatch_ids = {
        item["ad_id"]
        for item in quality_report[
            "title_consistency"
        ]["mismatches"]
    }

    price_mismatch_ids = {
        item["ad_id"]
        for item in quality_report[
            "price_consistency"
        ]["mismatches"]
    }

    assert title_mismatch_ids == {"1006"}
    assert price_mismatch_ids == {"1005", "1007"}

    assert title_mismatch_ids.isdisjoint(
        price_mismatch_ids
    )

    assert title_mismatch_ids | price_mismatch_ids == {
        "1005",
        "1006",
        "1007",
    }


def test_pipeline_consistency_comparison_coverage(
    quality_report,
):
    """Verify comparison coverage across quality dimensions."""

    title_metrics = quality_report["title_consistency"]
    price_metrics = quality_report["price_consistency"]
    json_metrics = quality_report["json_ld_coverage"]

    assert title_metrics["compared_records"] == 5
    assert price_metrics["compared_records"] == 5
    assert json_metrics["with_json_ld"] == 5

    assert (
        title_metrics["comparison_coverage_pct"]
        == price_metrics["comparison_coverage_pct"]
        == json_metrics["coverage_pct"]
        == 62.5
    )


def test_pipeline_consistency_summary_alignment(
    quality_report,
):
    """Verify agreement between summary and detailed metrics."""

    summary = quality_report["summary"]

    title_metrics = quality_report["title_consistency"]
    price_metrics = quality_report["price_consistency"]

    assert (
        summary["title_consistency_pct"]
        == title_metrics["consistency_pct"]
    )

    assert (
        summary["title_comparison_coverage_pct"]
        == title_metrics["comparison_coverage_pct"]
    )

    assert (
        summary["title_mismatch_records"]
        == title_metrics["mismatched_records"]
    )

    assert (
        summary["price_consistency_pct"]
        == price_metrics["consistency_pct"]
    )

    assert (
        summary["price_comparison_coverage_pct"]
        == price_metrics["comparison_coverage_pct"]
    )

    assert (
        summary["price_mismatch_records"]
        == price_metrics["price_mismatch_records"]
    )

    assert (
        summary["currency_mismatch_records"]
        == price_metrics["currency_mismatch_records"]
    )


# ==============================
# Comprehensive Data Quality Report
# ==============================

EXPECTED_QUALITY_SUMMARY = {
    "total_records": 8,
    "total_fields": 17,
    "total_values": 136,
    "missing_values": 28,
    "completeness_pct": 79.41,
    "ad_id_uniqueness_pct": 100.0,
    "duplicate_ad_id_records": 0,
    "missing_ad_id_records": 0,
    "url_uniqueness_pct": 100.0,
    "duplicate_url_records": 0,
    "missing_url_records": 0,
    "json_ld_coverage_pct": 62.5,
    "html_price_coverage_pct": 87.5,
    "json_price_coverage_pct": 62.5,
    "json_price_validity_pct": 100.0,
    "title_consistency_pct": 80.0,
    "title_comparison_coverage_pct": 62.5,
    "title_mismatch_records": 1,
    "price_consistency_pct": 60.0,
    "price_comparison_coverage_pct": 62.5,
    "price_mismatch_records": 1,
    "currency_mismatch_records": 1,
}


def test_pipeline_quality_report_type(quality_report):
    """Verify the data quality report type."""

    assert isinstance(quality_report, dict)


def test_pipeline_quality_report_structure(quality_report):
    """Verify the exact set of report sections."""

    expected_sections = {
        "summary",
        "completeness",
        "uniqueness",
        "json_ld_coverage",
        "price_normalization",
        "title_consistency",
        "price_consistency",
    }

    assert set(quality_report) == expected_sections
    assert len(quality_report) == 7


@pytest.mark.parametrize(
    "section",
    [
        "summary",
        "completeness",
        "uniqueness",
        "json_ld_coverage",
        "price_normalization",
        "title_consistency",
        "price_consistency",
    ],
)
def test_pipeline_quality_report_section_type(
    quality_report,
    section,
):
    """Verify the type of each report section."""

    assert isinstance(quality_report[section], dict)
    assert quality_report[section]


def test_pipeline_quality_report_summary_structure(
    quality_report,
):
    """Verify the exact set of summary metrics."""

    summary = quality_report["summary"]

    assert set(summary) == set(EXPECTED_QUALITY_SUMMARY)
    assert len(summary) == 22


def test_pipeline_quality_report_uniqueness_structure(
    quality_report,
):
    """Verify the structure of uniqueness metrics."""

    uniqueness = quality_report["uniqueness"]

    assert set(uniqueness) == {"ad_id", "url"}

    assert isinstance(uniqueness["ad_id"], dict)
    assert isinstance(uniqueness["url"], dict)


def test_pipeline_quality_report_price_structure(
    quality_report,
):
    """Verify the structure of price normalization metrics."""

    normalization = quality_report["price_normalization"]

    assert set(normalization) == {"html", "json_ld"}

    assert isinstance(normalization["html"], dict)
    assert isinstance(normalization["json_ld"], dict)


@pytest.mark.parametrize(
    "metric, expected_value",
    list(EXPECTED_QUALITY_SUMMARY.items()),
    ids=list(EXPECTED_QUALITY_SUMMARY),
)
def test_pipeline_quality_summary_metric(
    quality_report,
    metric,
    expected_value,
):
    """Verify each summary metric independently."""

    actual_value = quality_report["summary"][metric]

    if isinstance(expected_value, float):
        assert actual_value == pytest.approx(expected_value)
    else:
        assert actual_value == expected_value


def test_pipeline_quality_summary_exact_match(
    quality_report,
):
    """Verify the complete summary against expected values."""

    assert (
        quality_report["summary"]
        == EXPECTED_QUALITY_SUMMARY
    )


def test_pipeline_quality_summary_metric_types(
    quality_report,
):
    """Verify the expected types of summary metrics."""

    summary = quality_report["summary"]

    for metric, expected_value in (
        EXPECTED_QUALITY_SUMMARY.items()
    ):

        actual_value = summary[metric]

        assert type(actual_value) is type(expected_value)


def test_pipeline_quality_summary_percentage_bounds(
    quality_report,
):
    """Verify valid percentage ranges."""

    summary = quality_report["summary"]

    percentage_metrics = {
        metric: value
        for metric, value in summary.items()
        if metric.endswith("_pct")
    }

    assert len(percentage_metrics) == 11

    for value in percentage_metrics.values():

        assert 0.0 <= value <= 100.0


def test_pipeline_quality_summary_count_bounds(
    quality_report,
):
    """Verify non-negative absolute metrics."""

    summary = quality_report["summary"]

    count_metrics = {
        metric: value
        for metric, value in summary.items()
        if not metric.endswith("_pct")
    }

    assert len(count_metrics) == 11

    for value in count_metrics.values():

        assert type(value) is int
        assert value >= 0


def test_pipeline_quality_report_record_counts(
    quality_report,
):
    """Verify record counts across all report sections."""

    report = quality_report

    record_counts = [
        report["summary"]["total_records"],
        report["completeness"]["total_records"],
        report["uniqueness"]["ad_id"]["total_records"],
        report["uniqueness"]["url"]["total_records"],
        report["json_ld_coverage"]["total_records"],
        report["price_normalization"]["html"]["total_records"],
        report["price_normalization"]["json_ld"]["total_records"],
        report["title_consistency"]["total_records"],
        report["price_consistency"]["total_records"],
    ]

    assert len(record_counts) == 9
    assert set(record_counts) == {8}


def test_pipeline_quality_report_completeness_alignment(
    quality_report,
):
    """Verify alignment of summary and completeness metrics."""

    summary = quality_report["summary"]
    completeness = quality_report["completeness"]

    for metric in (
        "total_records",
        "total_fields",
        "total_values",
        "missing_values",
        "completeness_pct",
    ):

        assert summary[metric] == completeness[metric]


def test_pipeline_quality_report_field_balance(
    quality_report,
):
    """Verify aggregate field completeness counts."""

    completeness = quality_report["completeness"]
    fields = completeness["field_completeness"]

    total_non_missing = sum(
        metrics["non_missing"]
        for metrics in fields.values()
    )

    total_missing = sum(
        metrics["missing"]
        for metrics in fields.values()
    )

    assert total_non_missing == 108
    assert total_missing == 28

    assert (
        total_non_missing
        == completeness["non_missing_values"]
    )

    assert (
        total_missing
        == completeness["missing_values"]
    )

    assert (
        total_non_missing + total_missing
        == completeness["total_values"]
    )


@pytest.mark.parametrize(
    "field",
    ["ad_id", "url"],
)
def test_pipeline_quality_report_uniqueness_alignment(
    quality_report,
    field,
):
    """Verify summary and detailed uniqueness metrics."""

    summary = quality_report["summary"]
    uniqueness = quality_report["uniqueness"][field]

    assert (
        summary[f"{field}_uniqueness_pct"]
        == uniqueness["uniqueness_pct"]
    )

    assert (
        summary[f"duplicate_{field}_records"]
        == uniqueness["duplicate_records"]
    )

    assert (
        summary[f"missing_{field}_records"]
        == uniqueness["missing_values"]
    )


def test_pipeline_quality_report_json_coverage_alignment(
    quality_report,
):
    """Verify alignment of JSON-LD coverage metrics."""

    summary = quality_report["summary"]
    coverage = quality_report["json_ld_coverage"]

    assert (
        summary["json_ld_coverage_pct"]
        == coverage["coverage_pct"]
    )

    assert (
        coverage["with_json_ld"]
        == quality_report["price_normalization"][
            "json_ld"
        ]["available_records"]
    )


def test_pipeline_quality_report_normalization_alignment(
    quality_report,
):
    """Verify summary and detailed normalization metrics."""

    summary = quality_report["summary"]

    html_metrics = quality_report[
        "price_normalization"
    ]["html"]

    json_metrics = quality_report[
        "price_normalization"
    ]["json_ld"]

    assert (
        summary["html_price_coverage_pct"]
        == html_metrics["coverage_pct"]
    )

    assert (
        summary["json_price_coverage_pct"]
        == json_metrics["coverage_pct"]
    )

    assert (
        summary["json_price_validity_pct"]
        == json_metrics["validity_pct"]
    )


def test_pipeline_quality_report_completeness_formula(
    quality_report,
):
    """Verify the completeness calculation formula."""

    metrics = quality_report["completeness"]

    expected_pct = round(
        metrics["non_missing_values"]
        / metrics["total_values"]
        * 100,
        2,
    )

    assert metrics["completeness_pct"] == expected_pct
    assert expected_pct == 79.41


def test_pipeline_quality_report_total_values_formula(
    quality_report,
):
    """Verify the total number of data values."""

    summary = quality_report["summary"]

    assert summary["total_values"] == (
        summary["total_records"]
        * summary["total_fields"]
    )


def test_pipeline_quality_report_mismatch_balance(
    quality_report,
):
    """Verify detailed mismatch counts."""

    summary = quality_report["summary"]
    title_metrics = quality_report["title_consistency"]
    price_metrics = quality_report["price_consistency"]

    assert (
        len(title_metrics["mismatches"])
        == summary["title_mismatch_records"]
    )

    assert (
        len(price_metrics["mismatches"])
        == summary["price_mismatch_records"]
        + summary["currency_mismatch_records"]
    )


def test_pipeline_quality_report_preserves_products(
    extracted_products,
):
    """Verify that report generation preserves raw products."""

    original_products = deepcopy(extracted_products)

    report = generate_quality_report(extracted_products)

    assert report["summary"] == EXPECTED_QUALITY_SUMMARY
    assert extracted_products == original_products


# ==============================
# JSON Serialization
# ==============================

@pytest.mark.parametrize(
    "fixture_name",
    [
        pytest.param(
            "extracted_products",
            id="products",
        ),
        pytest.param(
            "quality_report",
            id="quality-report",
        ),
    ],
)
def test_pipeline_json_serialization(
    request,
    fixture_name,
):
    """Verify JSON serialization of pipeline results."""

    data = request.getfixturevalue(fixture_name)

    serialized = json.dumps(
        data,
        ensure_ascii=False,
        indent=4,
        allow_nan=False,
    )

    assert isinstance(serialized, str)
    assert serialized.strip()


@pytest.mark.parametrize(
    "fixture_name",
    [
        pytest.param(
            "extracted_products",
            id="products",
        ),
        pytest.param(
            "quality_report",
            id="quality-report",
        ),
    ],
)
def test_pipeline_json_roundtrip(
    request,
    fixture_name,
):
    """Verify lossless JSON serialization and restoration."""

    original = request.getfixturevalue(fixture_name)

    serialized = json.dumps(
        original,
        ensure_ascii=False,
        allow_nan=False,
    )

    restored = json.loads(serialized)

    assert restored == original
    assert type(restored) is type(original)


def test_pipeline_json_unicode_preservation(
    extracted_products,
):
    """Verify preservation of Ukrainian text."""

    serialized = json.dumps(
        extracted_products,
        ensure_ascii=False,
        allow_nan=False,
    )

    assert "грн." in serialized
    assert "Обмін" in serialized
    assert "Договірна" in serialized

    restored = json.loads(serialized)

    assert restored == extracted_products


def test_pipeline_json_null_preservation(
    extracted_products,
):
    """Verify preservation of missing values."""

    serialized = json.dumps(
        extracted_products,
        ensure_ascii=False,
        allow_nan=False,
    )

    assert "null" in serialized

    restored = json.loads(serialized)

    products = {
        product["ad_id"]: product
        for product in restored
    }

    assert products["1003"]["json_price"] is None
    assert products["1004"]["json_title"] is None
    assert products["1008"]["location_date_raw"] is None


def test_pipeline_json_boolean_preservation(
    extracted_products,
):
    """Verify preservation of Boolean values."""

    serialized = json.dumps(
        extracted_products,
        ensure_ascii=False,
        allow_nan=False,
    )

    restored = json.loads(serialized)

    products = {
        product["ad_id"]: product
        for product in restored
    }

    assert products["1001"]["has_json_ld"] is True
    assert products["1003"]["has_json_ld"] is False

    assert products["1001"]["delivery_available"] is True
    assert products["1004"]["delivery_available"] is False


def test_pipeline_json_summary_types(
    quality_report,
):
    """Verify preservation of summary metric types."""

    restored = json.loads(
        json.dumps(
            quality_report,
            allow_nan=False,
        )
    )

    summary = restored["summary"]

    for metric, expected in EXPECTED_QUALITY_SUMMARY.items():

        assert summary[metric] == expected
        assert type(summary[metric]) is type(expected)


def test_pipeline_json_mismatch_preservation(
    quality_report,
):
    """Verify preservation of detailed inconsistencies."""

    restored = json.loads(
        json.dumps(
            quality_report,
            ensure_ascii=False,
            allow_nan=False,
        )
    )

    assert (
        restored["title_consistency"]["mismatches"]
        == quality_report["title_consistency"]["mismatches"]
    )

    assert (
        restored["price_consistency"]["mismatches"]
        == quality_report["price_consistency"]["mismatches"]
    )

    mismatches = {
        item["ad_id"]: item
        for item in restored[
            "price_consistency"
        ]["mismatches"]
    }

    assert mismatches["1005"]["price_difference"] == "-1000"

    assert mismatches["1007"]["reason"] == "currency_mismatch"

    assert "price_difference" not in mismatches["1007"]


# ==============================
# JSON File Persistence
# ==============================

@pytest.mark.parametrize(
    "fixture_name, filename",
    [
        pytest.param(
            "extracted_products",
            "products.json",
            id="products-file",
        ),
        pytest.param(
            "quality_report",
            "quality_report.json",
            id="quality-report-file",
        ),
    ],
)
def test_pipeline_json_file_roundtrip(
    request,
    tmp_path,
    fixture_name,
    filename,
):
    """Verify JSON file export and restoration."""

    original = request.getfixturevalue(fixture_name)

    output_file = tmp_path / filename

    with output_file.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            original,
            file,
            ensure_ascii=False,
            indent=4,
            allow_nan=False,
        )

    assert output_file.is_file()
    assert output_file.stat().st_size > 0

    with output_file.open(
        "r",
        encoding="utf-8",
    ) as file:

        restored = json.load(file)

    assert restored == original


def test_pipeline_json_file_unicode(
    extracted_products,
    tmp_path,
):
    """Verify UTF-8 encoding in exported JSON files."""

    output_file = tmp_path / "products.json"

    output_file.write_text(
        json.dumps(
            extracted_products,
            ensure_ascii=False,
            indent=4,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    content = output_file.read_text(
        encoding="utf-8"
    )

    assert "грн." in content
    assert "Обмін" in content
    assert "Договірна" in content

    assert json.loads(content) == extracted_products


def test_pipeline_json_export_preserves_input(
    extracted_products,
    quality_report,
    tmp_path,
):
    """Verify that JSON export does not modify input data."""

    original_products = deepcopy(extracted_products)
    original_report = deepcopy(quality_report)

    datasets = {
        "products.json": extracted_products,
        "quality_report.json": quality_report,
    }

    for filename, data in datasets.items():

        output_file = tmp_path / filename

        with output_file.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4,
                allow_nan=False,
            )

    assert extracted_products == original_products
    assert quality_report == original_report


# ==============================
# Deterministic Behavior
# ==============================

def test_pipeline_extraction_determinism(
    extracted_products,
):
    """Verify deterministic product extraction."""

    fixture_file = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "olx_sample.html"
    )

    html = load_local_html(fixture_file)

    first_result = extract_products(html)
    second_result = extract_products(html)

    assert first_result == second_result
    assert first_result == extracted_products


def test_pipeline_quality_report_determinism(
    extracted_products,
    quality_report,
):
    """Verify deterministic quality report generation."""

    first_report = generate_quality_report(
        extracted_products
    )

    second_report = generate_quality_report(
        extracted_products
    )

    assert first_report == second_report
    assert first_report == quality_report


def test_pipeline_json_determinism(
    extracted_products,
):
    """Verify deterministic serialized reports."""

    first_report = generate_quality_report(
        extracted_products
    )

    second_report = generate_quality_report(
        extracted_products
    )

    first_json = json.dumps(
        first_report,
        ensure_ascii=False,
        sort_keys=True,
        allow_nan=False,
    )

    second_json = json.dumps(
        second_report,
        ensure_ascii=False,
        sort_keys=True,
        allow_nan=False,
    )

    assert first_json == second_json


def test_pipeline_repeated_execution(
    extracted_products,
    quality_report,
):
    """Verify reproducibility across repeated executions."""

    fixture_file = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "olx_sample.html"
    )

    for _ in range(5):

        html = load_local_html(fixture_file)

        products = extract_products(html)

        report = generate_quality_report(products)

        assert products == extracted_products
        assert report == quality_report

        assert (
            report["summary"]
            == EXPECTED_QUALITY_SUMMARY
        )


def test_pipeline_product_object_independence():
    """Verify independence of extracted product objects."""

    fixture_file = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "olx_sample.html"
    )

    html = load_local_html(fixture_file)

    first_products = extract_products(html)
    second_products = extract_products(html)

    assert first_products == second_products

    assert first_products is not second_products

    for first, second in zip(
        first_products,
        second_products,
        strict=True,
    ):

        assert first is not second

    first_products[0]["title"] = "Modified title"

    assert (
        first_products[0]["title"]
        != second_products[0]["title"]
    )


def test_pipeline_report_object_independence(
    extracted_products,
):
    """Verify independence of generated report objects."""

    first_report = generate_quality_report(
        extracted_products
    )

    second_report = generate_quality_report(
        extracted_products
    )

    assert first_report == second_report

    assert first_report is not second_report

    assert (
        first_report["summary"]
        is not second_report["summary"]
    )

    first_report["summary"]["total_records"] = -1

    assert (
        second_report["summary"]["total_records"]
        == 8
    )


def test_pipeline_source_file_integrity():
    """Verify that pipeline execution preserves source HTML."""

    fixture_file = (
        Path(__file__).resolve().parent
        / "fixtures"
        / "olx_sample.html"
    )

    original_content = fixture_file.read_bytes()
    original_stat = fixture_file.stat()

    html = load_local_html(fixture_file)

    products = extract_products(html)

    report = generate_quality_report(products)

    assert report["summary"] == EXPECTED_QUALITY_SUMMARY

    current_stat = fixture_file.stat()

    assert fixture_file.read_bytes() == original_content

    assert current_stat.st_size == original_stat.st_size

    assert (
        current_stat.st_mtime_ns
        == original_stat.st_mtime_ns
    )
