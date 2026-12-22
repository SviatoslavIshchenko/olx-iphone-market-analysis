"""
Integration tests for the OLX iPhone Market Analysis project.

Verify the interaction between the HTML loading,
product extraction and data quality assessment modules.
"""

import json
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit

from decimal import Decimal

import pytest

from scraper.fetcher import load_local_html
from scraper.parser import extract_products
from scraper.quality import (
    normalize_html_price,
    normalize_json_price,
    generate_quality_report
)

# Test module classification
pytestmark = [
    pytest.mark.integration,
    pytest.mark.snapshot,
]

PROJECT_ROOT = Path(__file__).resolve().parents[1]

HTML_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "olx_iphone.html"
)


@pytest.fixture(scope="module")
def raw_html():
    """Load the local OLX HTML snapshot."""

    if not HTML_FILE.is_file():
        pytest.skip(
            f"Optional HTML snapshot not found: {HTML_FILE}"
        )

    return load_local_html(HTML_FILE)


@pytest.fixture(scope="module")
def extracted_products(raw_html):
    """Extract advertisements from the HTML snapshot."""

    return extract_products(raw_html)

@pytest.fixture(scope="module")
def quality_report(extracted_products):
    """Generate the data quality report."""

    return generate_quality_report(extracted_products)

def test_integration_html_loading(raw_html):
    """Verify successful loading of the local HTML snapshot."""

    assert isinstance(raw_html, str)

    assert raw_html.strip()

    assert "<html" in raw_html.lower()

    assert "</html>" in raw_html.lower()

def test_integration_product_extraction(extracted_products):
    """Verify successful extraction of OLX advertisements."""

    assert isinstance(extracted_products, list)

    assert len(extracted_products) > 0

    assert all(
        isinstance(product, dict)
        for product in extracted_products
    )

    assert len(extracted_products) == 51

def test_integration_product_schema(extracted_products):
    """Verify the extracted product schema."""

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
        "has_json_ld"
    }

    for product in extracted_products:

        assert len(product) == 17

        assert set(product.keys()) == expected_fields

def test_integration_html_fields_completeness(quality_report):
    """Verify completeness of the primary HTML fields."""

    html_fields = (
        "ad_id",
        "title",
        "price_raw",
        "location_date_raw",
        "url",
        "delivery_available",
        "raw_text"
    )

    completeness = quality_report["completeness"]

    field_completeness = completeness["field_completeness"]

    for field in html_fields:

        assert field in field_completeness

        assert field_completeness[field] == {
            "non_missing": 51,
            "missing": 0,
            "completeness_pct": 100.0
        }

def test_integration_ad_id_uniqueness(
    extracted_products,
    quality_report
):
    """Verify uniqueness of extracted advertisement IDs."""

    ad_ids = [
        product["ad_id"]
        for product in extracted_products
    ]

    assert len(ad_ids) == 51

    assert all(
        isinstance(ad_id, str) and ad_id.strip()
        for ad_id in ad_ids
    )

    assert len(set(ad_ids)) == 51

    assert quality_report["uniqueness"]["ad_id"] == {
        "field": "ad_id",
        "total_records": 51,
        "non_missing_values": 51,
        "missing_values": 0,
        "unique_values": 51,
        "duplicate_records": 0,
        "duplicate_values": {},
        "uniqueness_pct": 100.0
    }

def test_integration_url_uniqueness_and_normalization(
    extracted_products,
    quality_report
):
    """Verify uniqueness and normalization of product URLs."""

    urls = [
        product["url"]
        for product in extracted_products
    ]

    assert len(urls) == 51

    assert len(set(urls)) == 51

    for url in urls:

        assert isinstance(url, str)

        parsed_url = urlsplit(url)

        assert parsed_url.scheme == "https"

        assert parsed_url.netloc == "www.olx.ua"

        assert parsed_url.path

        assert parsed_url.query == ""

        assert parsed_url.fragment == ""

    assert quality_report["uniqueness"]["url"] == {
        "field": "url",
        "total_records": 51,
        "non_missing_values": 51,
        "missing_values": 0,
        "unique_values": 51,
        "duplicate_records": 0,
        "duplicate_values": {},
        "uniqueness_pct": 100.0
    }

def test_integration_json_ld_flag(
    extracted_products,
    quality_report
):
    """Verify JSON-LD availability flags and coverage."""

    flags = [
        product["has_json_ld"]
        for product in extracted_products
    ]

    assert len(flags) == 51

    assert all(
        isinstance(flag, bool)
        for flag in flags
    )

    assert flags.count(True) == 20

    assert flags.count(False) == 31

    assert quality_report["json_ld_coverage"] == {
        "total_records": 51,
        "with_json_ld": 20,
        "without_json_ld": 31,
        "coverage_pct": 39.22,
        "without_json_ld_pct": 60.78
    }

def test_integration_json_ld_fields(
    extracted_products,
    quality_report
):
    """Verify consistency of JSON-LD flags and optional fields."""

    json_fields = (
        "json_title",
        "json_price",
        "currency",
        "condition_raw",
        "availability_raw",
        "area_raw",
        "image_count",
        "image_url",
        "price_valid_until"
    )

    for product in extracted_products:

        if product["has_json_ld"]:

            for field in json_fields:

                assert product[field] is not None

        else:

            for field in json_fields:

                assert product[field] is None

    field_completeness = quality_report[
        "completeness"
    ]["field_completeness"]

    for field in json_fields:

        assert field_completeness[field] == {
            "non_missing": 20,
            "missing": 31,
            "completeness_pct": 39.22
        }

def test_integration_html_price_normalization(
    extracted_products,
    quality_report
):
    """Verify HTML price normalization on the real dataset."""

    normalized_prices = []
    not_normalized_products = []

    for product in extracted_products:

        price = normalize_html_price(
            product["price_raw"]
        )

        if price is None:

            not_normalized_products.append(product)

        else:

            normalized_prices.append(price)

    assert len(normalized_prices) == 50

    assert len(not_normalized_products) == 1

    assert all(
        isinstance(price, Decimal)
        for price in normalized_prices
    )

    assert all(
        price.is_finite() and price >= 0
        for price in normalized_prices
    )

    assert min(normalized_prices) == Decimal("200")

    assert max(normalized_prices) == Decimal("53200")

    exchange_product = not_normalized_products[0]

    assert exchange_product["ad_id"] == "928976501"

    assert exchange_product["price_raw"] == "Обмін"

    assert quality_report["price_normalization"]["html"] == {
        "total_records": 51,
        "valid_prices": 50,
        "not_normalized_prices": 1,
        "coverage_pct": 98.04
    }

def test_integration_json_price_normalization(
    extracted_products,
    quality_report
):
    """Verify JSON price normalization on the real dataset."""

    json_ld_products = [
        product
        for product in extracted_products
        if product["has_json_ld"] is True
    ]

    normalized_prices = [
        normalize_json_price(product["json_price"])
        for product in json_ld_products
    ]

    assert len(json_ld_products) == 20

    assert len(normalized_prices) == 20

    assert all(
        isinstance(price, Decimal)
        for price in normalized_prices
    )

    assert all(
        price.is_finite() and price >= 0
        for price in normalized_prices
    )

    assert all(
        product["currency"] == "UAH"
        for product in json_ld_products
    )

    assert min(normalized_prices) == Decimal("200")

    assert max(normalized_prices) == Decimal("30000")

    assert quality_report["price_normalization"]["json_ld"] == {
        "total_records": 51,
        "available_records": 20,
        "valid_prices": 20,
        "invalid_or_missing_prices": 0,
        "unavailable_records": 31,
        "coverage_pct": 39.22,
        "validity_pct": 100.0
    }

def test_integration_title_consistency(
    extracted_products,
    quality_report
):
    """Verify title consistency between HTML and JSON-LD."""

    comparable_products = [
        product
        for product in extracted_products
        if product["has_json_ld"] is True
    ]

    assert len(comparable_products) == 20

    for product in comparable_products:

        html_title = product["title"]

        json_title = product["json_title"]

        assert isinstance(html_title, str)

        assert isinstance(json_title, str)

        assert html_title.strip()

        assert json_title.strip()

        assert html_title.strip() == json_title.strip()

    assert quality_report["title_consistency"] == {
        "total_records": 51,
        "compared_records": 20,
        "matched_records": 20,
        "mismatched_records": 0,
        "not_compared_records": 31,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 39.22,
        "mismatches": []
    }

def test_integration_price_consistency(
    extracted_products,
    quality_report
):
    """Verify price consistency between HTML and JSON-LD."""

    comparable_products = [
        product
        for product in extracted_products
        if product["has_json_ld"] is True
    ]

    assert len(comparable_products) == 20

    for product in comparable_products:

        html_price = normalize_html_price(
            product["price_raw"]
        )

        json_price = normalize_json_price(
            product["json_price"]
        )

        assert html_price is not None

        assert json_price is not None

        assert product["currency"] == "UAH"

        assert html_price == json_price

    assert quality_report["price_consistency"] == {
        "total_records": 51,
        "compared_records": 20,
        "matched_records": 20,
        "mismatched_records": 0,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0,
        "not_compared_records": 31,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 39.22,
        "mismatches": []
    }

def test_integration_quality_report_summary(quality_report):
    """Verify the complete quality report summary."""

    assert quality_report["summary"] == {
        "total_records": 51,
        "total_fields": 17,
        "total_values": 867,
        "missing_values": 279,
        "completeness_pct": 67.82,
        "ad_id_uniqueness_pct": 100.0,
        "duplicate_ad_id_records": 0,
        "missing_ad_id_records": 0,
        "url_uniqueness_pct": 100.0,
        "duplicate_url_records": 0,
        "missing_url_records": 0,
        "json_ld_coverage_pct": 39.22,
        "html_price_coverage_pct": 98.04,
        "json_price_coverage_pct": 39.22,
        "json_price_validity_pct": 100.0,
        "title_consistency_pct": 100.0,
        "title_comparison_coverage_pct": 39.22,
        "title_mismatch_records": 0,
        "price_consistency_pct": 100.0,
        "price_comparison_coverage_pct": 39.22,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0
    }

    completeness = quality_report["completeness"]

    assert completeness["non_missing_values"] == 588

    assert completeness["total_values"] == (
        completeness["non_missing_values"]
        + completeness["missing_values"]
    )

def test_integration_quality_report_json_serialization(
    quality_report,
    tmp_path
):
    """Verify JSON report serialization and file persistence."""

    json_report = json.dumps(
        quality_report,
        ensure_ascii=False,
        indent=4,
        allow_nan=False
    )

    assert isinstance(json_report, str)

    restored_report = json.loads(json_report)

    assert restored_report == quality_report

    report_file = tmp_path / "data_quality_report.json"

    report_file.write_text(
        json_report,
        encoding="utf-8"
    )

    assert report_file.is_file()

    assert report_file.stat().st_size > 0

    saved_report = json.loads(
        report_file.read_text(encoding="utf-8")
    )

    assert saved_report == quality_report

    assert saved_report["summary"]["total_records"] == 51

    assert saved_report["summary"]["completeness_pct"] == 67.82

def test_integration_input_data_immutability(raw_html):
    """Verify that the quality assessment preserves input data."""

    products = extract_products(raw_html)

    original_products = deepcopy(products)

    first_report = generate_quality_report(products)

    assert products == original_products

    second_report = generate_quality_report(products)

    assert products == original_products

    assert first_report == second_report

    re_extracted_products = extract_products(raw_html)

    assert re_extracted_products == original_products

    current_html = load_local_html(HTML_FILE)

    assert current_html == raw_html
