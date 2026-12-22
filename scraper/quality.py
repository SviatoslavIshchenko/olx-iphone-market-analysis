"""
Data quality assessment utilities for the OLX
iPhone Market Analysis project.
"""

import re
from decimal import Decimal, InvalidOperation

from collections import Counter

def calculate_completeness(products: list[dict]) -> dict:
    """
    Calculate overall and field-level data completeness.

    Args:
        products: List of extracted advertisement dictionaries.

    Returns:
        Dictionary containing data completeness statistics.
    """

    if not products:
        return {
            "total_records": 0,
            "total_fields": 0,
            "total_values": 0,
            "non_missing_values": 0,
            "missing_values": 0,
            "completeness_pct": None,
            "field_completeness": {}
        }

    fields = list(dict.fromkeys(
        field
        for product in products
        for field in product
    ))

    total_records = len(products)
    total_fields = len(fields)
    total_values = total_records * total_fields

    field_completeness = {}
    total_missing = 0

    for field in fields:

        missing = sum(
            product.get(field) is None
            or (
                isinstance(product.get(field), str)
                and not product[field].strip()
            )
            for product in products
        )

        non_missing = total_records - missing

        completeness_pct = round(
            non_missing / total_records * 100,
            2
        )

        field_completeness[field] = {
            "non_missing": non_missing,
            "missing": missing,
            "completeness_pct": completeness_pct
        }

        total_missing += missing

    total_non_missing = total_values - total_missing

    overall_completeness = (
        round(total_non_missing / total_values * 100, 2)
        if total_values
        else None
    )

    return {
        "total_records": total_records,
        "total_fields": total_fields,
        "total_values": total_values,
        "non_missing_values": total_non_missing,
        "missing_values": total_missing,
        "completeness_pct": overall_completeness,
        "field_completeness": field_completeness
    }

def check_uniqueness(
    products: list[dict],
    field: str
) -> dict:
    """
    Assess data uniqueness for a specified field.

    Args:
        products: List of advertisement dictionaries.
        field: Field used for uniqueness assessment.

    Returns:
        Dictionary containing uniqueness statistics.
    """

    total_records = len(products)

    values = []

    for product in products:

        value = product.get(field)

        if value is None:
            continue

        if isinstance(value, str) and not value.strip():
            continue

        values.append(value)

    non_missing_values = len(values)

    missing_values = total_records - non_missing_values

    value_counts = Counter(values)

    unique_values = len(value_counts)

    duplicate_values = {
        value: count
        for value, count in value_counts.items()
        if count > 1
    }

    duplicate_records = non_missing_values - unique_values

    uniqueness_pct = (
        round(unique_values / non_missing_values * 100, 2)
        if non_missing_values
        else None
    )

    return {
        "field": field,
        "total_records": total_records,
        "non_missing_values": non_missing_values,
        "missing_values": missing_values,
        "unique_values": unique_values,
        "duplicate_records": duplicate_records,
        "duplicate_values": duplicate_values,
        "uniqueness_pct": uniqueness_pct
    }

def calculate_json_ld_coverage(products: list[dict]) -> dict:
    """
    Calculate JSON-LD coverage across advertisements.

    Args:
        products: List of advertisement dictionaries.

    Returns:
        Dictionary containing JSON-LD coverage statistics.
    """

    total_records = len(products)

    with_json_ld = sum(
        product.get("has_json_ld") is True
        for product in products
    )

    without_json_ld = total_records - with_json_ld

    coverage_pct = (
        round(with_json_ld / total_records * 100, 2)
        if total_records
        else None
    )

    without_json_ld_pct = (
        round(without_json_ld / total_records * 100, 2)
        if total_records
        else None
    )

    return {
        "total_records": total_records,
        "with_json_ld": with_json_ld,
        "without_json_ld": without_json_ld,
        "coverage_pct": coverage_pct,
        "without_json_ld_pct": without_json_ld_pct
    }

def check_title_consistency(products: list[dict]) -> dict:
    """
    Assess title consistency between HTML and JSON-LD sources.

    Args:
        products: List of advertisement dictionaries.

    Returns:
        Dictionary containing title consistency statistics
        and detailed information about mismatches.
    """

    total_records = len(products)

    compared_records = 0
    matched_records = 0
    mismatches = []

    for product in products:

        html_title = product.get("title")
        json_title = product.get("json_title")

        if not isinstance(html_title, str):
            continue

        if not isinstance(json_title, str):
            continue

        html_title = html_title.strip()
        json_title = json_title.strip()

        if not html_title or not json_title:
            continue

        compared_records += 1

        if html_title == json_title:

            matched_records += 1

        else:

            mismatches.append(
                {
                    "ad_id": product.get("ad_id"),
                    "url": product.get("url"),
                    "html_title": html_title,
                    "json_title": json_title
                }
            )

    mismatched_records = len(mismatches)

    not_compared_records = (
        total_records - compared_records
    )

    consistency_pct = (
        round(
            matched_records / compared_records * 100,
            2
        )
        if compared_records
        else None
    )

    comparison_coverage_pct = (
        round(
            compared_records / total_records * 100,
            2
        )
        if total_records
        else None
    )

    return {
        "total_records": total_records,
        "compared_records": compared_records,
        "matched_records": matched_records,
        "mismatched_records": mismatched_records,
        "not_compared_records": not_compared_records,
        "consistency_pct": consistency_pct,
        "comparison_coverage_pct": comparison_coverage_pct,
        "mismatches": mismatches
    }

def normalize_html_price(
    price_raw: str | None
) -> Decimal | None:
    """
    Convert a raw HTML price into a numeric UAH value.

    Args:
        price_raw: Raw price string extracted from HTML.

    Returns:
        Normalized price as Decimal, or None if the
        price is missing, non-numeric, or unsupported.
    """

    if not isinstance(price_raw, str):
        return None

    price_raw = " ".join(price_raw.split())

    if not price_raw:
        return None

    pattern = (
        r"(?P<amount>"
        r"(?:[0-9]{1,3}(?: [0-9]{3})+|[0-9]+)"
        r"(?:[.,][0-9]{1,2})?"
        r")"
        r"\s*грн\.?"
        r"(?:\s+Договірна)?"
    )

    match = re.fullmatch(
        pattern,
        price_raw,
        flags=re.IGNORECASE
    )

    if match is None:
        return None

    amount = match.group("amount")

    amount = amount.replace(" ", "")
    amount = amount.replace(",", ".")

    return Decimal(amount)

def normalize_json_price(
    price: int | float | str | Decimal | None
) -> Decimal | None:
    """
    Convert a JSON-LD price into a normalized numeric value.

    Args:
        price: Raw price extracted from JSON-LD.

    Returns:
        Normalized price as Decimal, or None if the
        price is missing, invalid, or negative.
    """

    if isinstance(price, bool):
        return None

    if not isinstance(price, (int, float, str, Decimal)):
        return None

    if isinstance(price, str):

        price = price.strip()

        if not price:
            return None

        if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", price) is None:
            return None

    try:

        normalized_price = Decimal(str(price))

    except InvalidOperation:

        return None

    if not normalized_price.is_finite():
        return None

    if normalized_price < 0:
        return None

    return normalized_price

def check_price_consistency(products: list[dict]) -> dict:
    """
    Assess price consistency between HTML and JSON-LD sources.

    Args:
        products: List of advertisement dictionaries.

    Returns:
        Dictionary containing price consistency statistics
        and detailed information about mismatches.
    """

    total_records = len(products)

    compared_records = 0
    matched_records = 0

    price_mismatch_records = 0
    currency_mismatch_records = 0

    mismatches = []

    for product in products:

        html_price = normalize_html_price(
            product.get("price_raw")
        )

        json_price = normalize_json_price(
            product.get("json_price")
        )

        if html_price is None or json_price is None:
            continue

        currency = product.get("currency")

        if not isinstance(currency, str):
            continue

        currency = currency.strip().upper()

        if re.fullmatch(r"[A-Z]{3}", currency) is None:
            continue

        compared_records += 1

        if currency != "UAH":

            currency_mismatch_records += 1

            mismatches.append(
                {
                    "ad_id": product.get("ad_id"),
                    "url": product.get("url"),
                    "price_raw": product.get("price_raw"),
                    "html_price": str(html_price),
                    "json_price": str(json_price),
                    "html_currency": "UAH",
                    "json_currency": currency,
                    "reason": "currency_mismatch"
                }
            )

            continue

        if html_price == json_price:

            matched_records += 1

        else:

            price_mismatch_records += 1

            mismatches.append(
                {
                    "ad_id": product.get("ad_id"),
                    "url": product.get("url"),
                    "price_raw": product.get("price_raw"),
                    "html_price": str(html_price),
                    "json_price": str(json_price),
                    "html_currency": "UAH",
                    "json_currency": currency,
                    "price_difference": str(
                        html_price - json_price
                    ),
                    "reason": "price_mismatch"
                }
            )

    mismatched_records = len(mismatches)

    not_compared_records = (
        total_records - compared_records
    )

    consistency_pct = (
        round(
            matched_records / compared_records * 100,
            2
        )
        if compared_records
        else None
    )

    comparison_coverage_pct = (
        round(
            compared_records / total_records * 100,
            2
        )
        if total_records
        else None
    )

    return {
        "total_records": total_records,
        "compared_records": compared_records,
        "matched_records": matched_records,
        "mismatched_records": mismatched_records,
        "price_mismatch_records": price_mismatch_records,
        "currency_mismatch_records": currency_mismatch_records,
        "not_compared_records": not_compared_records,
        "consistency_pct": consistency_pct,
        "comparison_coverage_pct": comparison_coverage_pct,
        "mismatches": mismatches
    }

def generate_quality_report(products: list[dict]) -> dict:
    """
    Generate a comprehensive data quality report.

    Args:
        products: List of advertisement dictionaries.

    Returns:
        Structured dictionary containing summary metrics
        and detailed data quality assessment results.
    """

    # 1. Completeness assessment

    completeness = calculate_completeness(products)

    # 2. Uniqueness assessment

    ad_id_uniqueness = check_uniqueness(
        products,
        "ad_id"
    )

    url_uniqueness = check_uniqueness(
        products,
        "url"
    )

    # 3. JSON-LD coverage

    json_ld_coverage = calculate_json_ld_coverage(
        products
    )

    # 4. Title consistency

    title_consistency = check_title_consistency(
        products
    )

    # 5. Price consistency

    price_consistency = check_price_consistency(
        products
    )

    # 6. Price normalization assessment

    total_records = len(products)

    valid_html_prices = sum(
        normalize_html_price(
            product.get("price_raw")
        ) is not None
        for product in products
    )

    json_ld_products = [
        product
        for product in products
        if product.get("has_json_ld") is True
    ]

    valid_json_prices = sum(
        normalize_json_price(
            product.get("json_price")
        ) is not None
        for product in json_ld_products
    )

    total_json_ld_records = len(json_ld_products)

    html_price_coverage_pct = (
        round(
            valid_html_prices / total_records * 100,
            2
        )
        if total_records
        else None
    )

    json_price_coverage_pct = (
        round(
            valid_json_prices / total_records * 100,
            2
        )
        if total_records
        else None
    )

    json_price_validity_pct = (
        round(
            valid_json_prices / total_json_ld_records * 100,
            2
        )
        if total_json_ld_records
        else None
    )

    price_normalization = {
        "html": {
            "total_records": total_records,
            "valid_prices": valid_html_prices,
            "not_normalized_prices": (
                total_records - valid_html_prices
            ),
            "coverage_pct": html_price_coverage_pct
        },
        "json_ld": {
            "total_records": total_records,
            "available_records": total_json_ld_records,
            "valid_prices": valid_json_prices,
            "invalid_or_missing_prices": (
                total_json_ld_records - valid_json_prices
            ),
            "unavailable_records": (
                total_records - total_json_ld_records
            ),
            "coverage_pct": json_price_coverage_pct,
            "validity_pct": json_price_validity_pct
        }
    }

    # 7. Summary metrics

    summary = {
        "total_records": total_records,
        "total_fields": completeness["total_fields"],
        "total_values": completeness["total_values"],
        "missing_values": completeness["missing_values"],
        "completeness_pct": completeness["completeness_pct"],

        "ad_id_uniqueness_pct": (
            ad_id_uniqueness["uniqueness_pct"]
        ),
        "duplicate_ad_id_records": (
            ad_id_uniqueness["duplicate_records"]
        ),
        "missing_ad_id_records": (
            ad_id_uniqueness["missing_values"]
        ),

        "url_uniqueness_pct": (
            url_uniqueness["uniqueness_pct"]
        ),
        "duplicate_url_records": (
            url_uniqueness["duplicate_records"]
        ),
        "missing_url_records": (
            url_uniqueness["missing_values"]
        ),

        "json_ld_coverage_pct": (
            json_ld_coverage["coverage_pct"]
        ),

        "html_price_coverage_pct": (
            html_price_coverage_pct
        ),
        "json_price_coverage_pct": (
            json_price_coverage_pct
        ),
        "json_price_validity_pct": (
            json_price_validity_pct
        ),

        "title_consistency_pct": (
            title_consistency["consistency_pct"]
        ),
        "title_comparison_coverage_pct": (
            title_consistency["comparison_coverage_pct"]
        ),
        "title_mismatch_records": (
            title_consistency["mismatched_records"]
        ),

        "price_consistency_pct": (
            price_consistency["consistency_pct"]
        ),
        "price_comparison_coverage_pct": (
            price_consistency["comparison_coverage_pct"]
        ),
        "price_mismatch_records": (
            price_consistency["price_mismatch_records"]
        ),
        "currency_mismatch_records": (
            price_consistency["currency_mismatch_records"]
        )
    }

    # 8. Comprehensive quality report

    return {
        "summary": summary,
        "completeness": completeness,
        "uniqueness": {
            "ad_id": ad_id_uniqueness,
            "url": url_uniqueness
        },
        "json_ld_coverage": json_ld_coverage,
        "price_normalization": price_normalization,
        "title_consistency": title_consistency,
        "price_consistency": price_consistency
    }
