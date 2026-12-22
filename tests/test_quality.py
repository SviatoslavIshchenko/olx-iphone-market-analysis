"""
Automated tests for data quality assessment utilities
in the OLX iPhone Market Analysis project.
"""

import json
from copy import deepcopy
from decimal import Decimal, InvalidOperation

import pytest

from scraper.quality import (
    calculate_completeness,
    check_uniqueness,
    calculate_json_ld_coverage,
    check_title_consistency,
    normalize_html_price,
    normalize_json_price,
    check_price_consistency,
    generate_quality_report
)

# Test module classification
pytestmark = pytest.mark.unit

def test_completeness_full_data():
    """Verify completeness for a fully populated dataset."""

    products = [
        {
            "ad_id": "101",
            "title": "iPhone 13",
            "price": 10000
        },
        {
            "ad_id": "102",
            "title": "iPhone 14",
            "price": 15000
        }
    ]

    result = calculate_completeness(products)

    assert result["total_records"] == 2
    assert result["total_fields"] == 3
    assert result["total_values"] == 6
    assert result["non_missing_values"] == 6
    assert result["missing_values"] == 0
    assert result["completeness_pct"] == 100.0

    assert result["field_completeness"] == {
        "ad_id": {
            "non_missing": 2,
            "missing": 0,
            "completeness_pct": 100.0
        },
        "title": {
            "non_missing": 2,
            "missing": 0,
            "completeness_pct": 100.0
        },
        "price": {
            "non_missing": 2,
            "missing": 0,
            "completeness_pct": 100.0
        }
    }

def test_completeness_missing_values():
    """Verify completeness when some values are missing."""

    products = [
        {
            "ad_id": "101",
            "title": "iPhone 13",
            "price": 10000
        },
        {
            "ad_id": "102",
            "title": None,
            "price": 15000
        },
        {
            "ad_id": "103",
            "title": "   ",
            "price": None
        }
    ]

    result = calculate_completeness(products)

    assert result["total_records"] == 3
    assert result["total_fields"] == 3
    assert result["total_values"] == 9
    assert result["non_missing_values"] == 6
    assert result["missing_values"] == 3
    assert result["completeness_pct"] == 66.67

    assert result["field_completeness"] == {
        "ad_id": {
            "non_missing": 3,
            "missing": 0,
            "completeness_pct": 100.0
        },
        "title": {
            "non_missing": 1,
            "missing": 2,
            "completeness_pct": 33.33
        },
        "price": {
            "non_missing": 2,
            "missing": 1,
            "completeness_pct": 66.67
        }
    }

def test_completeness_empty_dataset():
    """Verify completeness for an empty dataset."""

    products = []

    result = calculate_completeness(products)

    assert result == {
        "total_records": 0,
        "total_fields": 0,
        "total_values": 0,
        "non_missing_values": 0,
        "missing_values": 0,
        "completeness_pct": None,
        "field_completeness": {}
    }

def test_completeness_zero_and_false():
    """Verify that zero and False are not treated as missing."""

    products = [
        {
            "price": 0,
            "has_delivery": False,
            "title": "iPhone 13"
        },
        {
            "price": None,
            "has_delivery": True,
            "title": ""
        },
        {
            "price": 10000,
            "has_delivery": None,
            "title": "   "
        }
    ]

    result = calculate_completeness(products)

    assert result["total_records"] == 3
    assert result["total_fields"] == 3
    assert result["total_values"] == 9
    assert result["non_missing_values"] == 5
    assert result["missing_values"] == 4
    assert result["completeness_pct"] == 55.56

    assert result["field_completeness"] == {
        "price": {
            "non_missing": 2,
            "missing": 1,
            "completeness_pct": 66.67
        },
        "has_delivery": {
            "non_missing": 2,
            "missing": 1,
            "completeness_pct": 66.67
        },
        "title": {
            "non_missing": 1,
            "missing": 2,
            "completeness_pct": 33.33
        }
    }

def test_completeness_different_fields():
    """Verify completeness for records with different fields."""

    products = [
        {
            "ad_id": "101",
            "title": "iPhone 13"
        },
        {
            "ad_id": "102",
            "price": 15000
        }
    ]

    result = calculate_completeness(products)

    assert result["total_records"] == 2
    assert result["total_fields"] == 3
    assert result["total_values"] == 6
    assert result["non_missing_values"] == 4
    assert result["missing_values"] == 2
    assert result["completeness_pct"] == 66.67

    assert result["field_completeness"] == {
        "ad_id": {
            "non_missing": 2,
            "missing": 0,
            "completeness_pct": 100.0
        },
        "title": {
            "non_missing": 1,
            "missing": 1,
            "completeness_pct": 50.0
        },
        "price": {
            "non_missing": 1,
            "missing": 1,
            "completeness_pct": 50.0
        }
    }

def test_completeness_all_values_missing():
    """Verify completeness when all values are missing."""

    products = [
        {
            "ad_id": None,
            "title": "",
            "price": None
        },
        {
            "ad_id": "   ",
            "title": None,
            "price": None
        }
    ]

    result = calculate_completeness(products)

    assert result["total_records"] == 2
    assert result["total_fields"] == 3
    assert result["total_values"] == 6
    assert result["non_missing_values"] == 0
    assert result["missing_values"] == 6
    assert result["completeness_pct"] == 0.0

    assert result["field_completeness"] == {
        "ad_id": {
            "non_missing": 0,
            "missing": 2,
            "completeness_pct": 0.0
        },
        "title": {
            "non_missing": 0,
            "missing": 2,
            "completeness_pct": 0.0
        },
        "price": {
            "non_missing": 0,
            "missing": 2,
            "completeness_pct": 0.0
        }
    }

def test_uniqueness_all_unique():
    """Verify uniqueness when all values are unique."""

    products = [
        {"ad_id": "101"},
        {"ad_id": "102"},
        {"ad_id": "103"},
        {"ad_id": "104"}
    ]

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 4,
        "non_missing_values": 4,
        "missing_values": 0,
        "unique_values": 4,
        "duplicate_records": 0,
        "duplicate_values": {},
        "uniqueness_pct": 100.0
    }

def test_uniqueness_duplicate_values():
    """Verify detection of duplicate values."""

    products = [
        {"ad_id": "101"},
        {"ad_id": "102"},
        {"ad_id": "101"},
        {"ad_id": "103"},
        {"ad_id": "102"},
        {"ad_id": "101"}
    ]

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 6,
        "non_missing_values": 6,
        "missing_values": 0,
        "unique_values": 3,
        "duplicate_records": 3,
        "duplicate_values": {
            "101": 3,
            "102": 2
        },
        "uniqueness_pct": 50.0
    }

def test_uniqueness_missing_values():
    """Verify uniqueness in the presence of missing values."""

    products = [
        {"ad_id": "101"},
        {"ad_id": None},
        {"ad_id": "102"},
        {"ad_id": ""},
        {"ad_id": "   "},
        {"ad_id": "101"},
        {}
    ]

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 7,
        "non_missing_values": 3,
        "missing_values": 4,
        "unique_values": 2,
        "duplicate_records": 1,
        "duplicate_values": {
            "101": 2
        },
        "uniqueness_pct": 66.67
    }

def test_uniqueness_empty_dataset():
    """Verify uniqueness for an empty dataset."""

    products = []

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 0,
        "non_missing_values": 0,
        "missing_values": 0,
        "unique_values": 0,
        "duplicate_records": 0,
        "duplicate_values": {},
        "uniqueness_pct": None
    }

def test_uniqueness_all_values_missing():
    """Verify uniqueness when all values are missing."""

    products = [
        {"ad_id": None},
        {"ad_id": ""},
        {"ad_id": "   "},
        {}
    ]

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 4,
        "non_missing_values": 0,
        "missing_values": 4,
        "unique_values": 0,
        "duplicate_records": 0,
        "duplicate_values": {},
        "uniqueness_pct": None
    }

def test_uniqueness_all_values_identical():
    """Verify uniqueness when all values are identical."""

    products = [
        {"ad_id": "101"},
        {"ad_id": "101"},
        {"ad_id": "101"},
        {"ad_id": "101"},
        {"ad_id": "101"}
    ]

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 5,
        "non_missing_values": 5,
        "missing_values": 0,
        "unique_values": 1,
        "duplicate_records": 4,
        "duplicate_values": {
            "101": 5
        },
        "uniqueness_pct": 20.0
    }

def test_uniqueness_field_not_found():
    """Verify uniqueness for a field absent from all records."""

    products = [
        {"title": "iPhone 13"},
        {"title": "iPhone 14"},
        {"title": "iPhone 15"}
    ]

    result = check_uniqueness(products, "ad_id")

    assert result == {
        "field": "ad_id",
        "total_records": 3,
        "non_missing_values": 0,
        "missing_values": 3,
        "unique_values": 0,
        "duplicate_records": 0,
        "duplicate_values": {},
        "uniqueness_pct": None
    }

def test_uniqueness_url_field():
    """Verify uniqueness assessment for the URL field."""

    products = [
        {
            "ad_id": "101",
            "url": "https://example.com/iphone-13"
        },
        {
            "ad_id": "102",
            "url": "https://example.com/iphone-14"
        },
        {
            "ad_id": "103",
            "url": "https://example.com/iphone-13"
        },
        {
            "ad_id": "104",
            "url": None
        }
    ]

    result = check_uniqueness(products, "url")

    assert result == {
        "field": "url",
        "total_records": 4,
        "non_missing_values": 3,
        "missing_values": 1,
        "unique_values": 2,
        "duplicate_records": 1,
        "duplicate_values": {
            "https://example.com/iphone-13": 2
        },
        "uniqueness_pct": 66.67
    }

def test_json_ld_coverage_full():
    """Verify JSON-LD coverage when all records have JSON-LD."""

    products = [
        {"has_json_ld": True},
        {"has_json_ld": True},
        {"has_json_ld": True}
    ]

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 3,
        "with_json_ld": 3,
        "without_json_ld": 0,
        "coverage_pct": 100.0,
        "without_json_ld_pct": 0.0
    }

def test_json_ld_coverage_none():
    """Verify coverage when no records have JSON-LD."""

    products = [
        {"has_json_ld": False},
        {"has_json_ld": False},
        {"has_json_ld": False}
    ]

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 3,
        "with_json_ld": 0,
        "without_json_ld": 3,
        "coverage_pct": 0.0,
        "without_json_ld_pct": 100.0
    }

def test_json_ld_coverage_partial():
    """Verify coverage for a partially enriched dataset."""

    products = [
        {"has_json_ld": True},
        {"has_json_ld": False},
        {"has_json_ld": True},
        {"has_json_ld": True},
        {"has_json_ld": False}
    ]

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 5,
        "with_json_ld": 3,
        "without_json_ld": 2,
        "coverage_pct": 60.0,
        "without_json_ld_pct": 40.0
    }

def test_json_ld_coverage_invalid_values():
    """Verify strict Boolean validation of JSON-LD flags."""

    products = [
        {"has_json_ld": True},
        {"has_json_ld": False},
        {"has_json_ld": None},
        {"has_json_ld": "True"},
        {"has_json_ld": "False"},
        {"has_json_ld": 1},
        {"has_json_ld": 0},
        {}
    ]

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 8,
        "with_json_ld": 1,
        "without_json_ld": 7,
        "coverage_pct": 12.5,
        "without_json_ld_pct": 87.5
    }

def test_json_ld_coverage_missing_field():
    """Verify coverage when the JSON-LD flag is absent."""

    products = [
        {"ad_id": "101"},
        {"ad_id": "102"},
        {"ad_id": "103"}
    ]

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 3,
        "with_json_ld": 0,
        "without_json_ld": 3,
        "coverage_pct": 0.0,
        "without_json_ld_pct": 100.0
    }

def test_json_ld_coverage_empty_dataset():
    """Verify JSON-LD coverage for an empty dataset."""

    products = []

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 0,
        "with_json_ld": 0,
        "without_json_ld": 0,
        "coverage_pct": None,
        "without_json_ld_pct": None
    }

def test_json_ld_coverage_rounding():
    """Verify percentage rounding to two decimal places."""

    products = [
        {"has_json_ld": True},
        {"has_json_ld": False},
        {"has_json_ld": False}
    ]

    result = calculate_json_ld_coverage(products)

    assert result == {
        "total_records": 3,
        "with_json_ld": 1,
        "without_json_ld": 2,
        "coverage_pct": 33.33,
        "without_json_ld_pct": 66.67
    }

    assert (
        result["with_json_ld"]
        + result["without_json_ld"]
        == result["total_records"]
    )

    assert round(
        result["coverage_pct"]
        + result["without_json_ld_pct"],
        2
    ) == 100.0

def test_title_consistency_all_match():
    """Verify consistency when all titles match."""

    products = [
        {
            "title": "iPhone 13",
            "json_title": "iPhone 13"
        },
        {
            "title": "iPhone 14",
            "json_title": "iPhone 14"
        },
        {
            "title": "iPhone 15",
            "json_title": "iPhone 15"
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 3,
        "matched_records": 3,
        "mismatched_records": 0,
        "not_compared_records": 0,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 100.0,
        "mismatches": []
    }

def test_title_consistency_partial_match():
    """Verify detection of partially matching titles."""

    products = [
        {
            "ad_id": "101",
            "url": "https://example.com/1",
            "title": "iPhone 13",
            "json_title": "iPhone 13"
        },
        {
            "ad_id": "102",
            "url": "https://example.com/2",
            "title": "iPhone 14",
            "json_title": "iPhone 15"
        },
        {
            "ad_id": "103",
            "url": "https://example.com/3",
            "title": "iPhone 12",
            "json_title": "iPhone 12"
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 3,
        "matched_records": 2,
        "mismatched_records": 1,
        "not_compared_records": 0,
        "consistency_pct": 66.67,
        "comparison_coverage_pct": 100.0,
        "mismatches": [
            {
                "ad_id": "102",
                "url": "https://example.com/2",
                "html_title": "iPhone 14",
                "json_title": "iPhone 15"
            }
        ]
    }

def test_title_consistency_all_mismatch():
    """Verify consistency when no compared titles match."""

    products = [
        {
            "ad_id": "101",
            "title": "iPhone 13",
            "json_title": "iPhone 14"
        },
        {
            "ad_id": "102",
            "title": "iPhone 15",
            "json_title": "iPhone 16"
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 2,
        "compared_records": 2,
        "matched_records": 0,
        "mismatched_records": 2,
        "not_compared_records": 0,
        "consistency_pct": 0.0,
        "comparison_coverage_pct": 100.0,
        "mismatches": [
            {
                "ad_id": "101",
                "url": None,
                "html_title": "iPhone 13",
                "json_title": "iPhone 14"
            },
            {
                "ad_id": "102",
                "url": None,
                "html_title": "iPhone 15",
                "json_title": "iPhone 16"
            }
        ]
    }

def test_title_consistency_missing_values():
    """Verify handling of missing and empty titles."""

    products = [
        {
            "title": "iPhone 13",
            "json_title": "iPhone 13"
        },
        {
            "title": None,
            "json_title": "iPhone 14"
        },
        {
            "title": "iPhone 15",
            "json_title": None
        },
        {
            "title": "",
            "json_title": "iPhone 12"
        },
        {
            "title": "iPhone 11",
            "json_title": "   "
        },
        {
            "title": "iPhone 16"
        },
        {}
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 7,
        "compared_records": 1,
        "matched_records": 1,
        "mismatched_records": 0,
        "not_compared_records": 6,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 14.29,
        "mismatches": []
    }

def test_title_consistency_invalid_types():
    """Verify that non-string titles are not compared."""

    products = [
        {
            "title": "iPhone 13",
            "json_title": "iPhone 13"
        },
        {
            "title": 123,
            "json_title": "123"
        },
        {
            "title": "iPhone 14",
            "json_title": 123
        },
        {
            "title": True,
            "json_title": True
        },
        {
            "title": ["iPhone 15"],
            "json_title": "iPhone 15"
        },
        {
            "title": "iPhone 16",
            "json_title": {"name": "iPhone 16"}
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 6,
        "compared_records": 1,
        "matched_records": 1,
        "mismatched_records": 0,
        "not_compared_records": 5,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 16.67,
        "mismatches": []
    }

def test_title_consistency_whitespace():
    """Verify normalization of leading and trailing whitespace."""

    products = [
        {
            "title": "  iPhone 13",
            "json_title": "iPhone 13"
        },
        {
            "title": "iPhone 14  ",
            "json_title": "iPhone 14"
        },
        {
            "title": "\tiPhone 15\n",
            "json_title": "  iPhone 15  "
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 3,
        "matched_records": 3,
        "mismatched_records": 0,
        "not_compared_records": 0,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 100.0,
        "mismatches": []
    }

def test_title_consistency_case_sensitive():
    """Verify case-sensitive title comparison."""

    products = [
        {
            "ad_id": "101",
            "title": "iPhone 14",
            "json_title": "iphone 14"
        },
        {
            "ad_id": "102",
            "title": "IPHONE 15",
            "json_title": "iPhone 15"
        },
        {
            "ad_id": "103",
            "title": "iPhone 16",
            "json_title": "iPhone 16"
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 3,
        "matched_records": 1,
        "mismatched_records": 2,
        "not_compared_records": 0,
        "consistency_pct": 33.33,
        "comparison_coverage_pct": 100.0,
        "mismatches": [
            {
                "ad_id": "101",
                "url": None,
                "html_title": "iPhone 14",
                "json_title": "iphone 14"
            },
            {
                "ad_id": "102",
                "url": None,
                "html_title": "IPHONE 15",
                "json_title": "iPhone 15"
            }
        ]
    }

def test_title_consistency_internal_whitespace():
    """Verify that internal whitespace differences are preserved."""

    products = [
        {
            "ad_id": "101",
            "title": "iPhone  14",
            "json_title": "iPhone 14"
        },
        {
            "ad_id": "102",
            "title": "iPhone 15 Pro",
            "json_title": "iPhone 15 Pro"
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 2,
        "compared_records": 2,
        "matched_records": 1,
        "mismatched_records": 1,
        "not_compared_records": 0,
        "consistency_pct": 50.0,
        "comparison_coverage_pct": 100.0,
        "mismatches": [
            {
                "ad_id": "101",
                "url": None,
                "html_title": "iPhone  14",
                "json_title": "iPhone 14"
            }
        ]
    }

def test_title_consistency_no_comparable_records():
    """Verify consistency when no valid title pairs exist."""

    products = [
        {
            "title": "iPhone 13",
            "json_title": None
        },
        {
            "title": "iPhone 14"
        },
        {
            "title": None,
            "json_title": "iPhone 15"
        }
    ]

    result = check_title_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 0,
        "matched_records": 0,
        "mismatched_records": 0,
        "not_compared_records": 3,
        "consistency_pct": None,
        "comparison_coverage_pct": 0.0,
        "mismatches": []
    }

def test_title_consistency_empty_dataset():
    """Verify title consistency for an empty dataset."""

    products = []

    result = check_title_consistency(products)

    assert result == {
        "total_records": 0,
        "compared_records": 0,
        "matched_records": 0,
        "mismatched_records": 0,
        "not_compared_records": 0,
        "consistency_pct": None,
        "comparison_coverage_pct": None,
        "mismatches": []
    }

@pytest.mark.parametrize(
    "price_raw, expected",
    [
        ("10 000 грн.", Decimal("10000")),
        ("6999 грн.", Decimal("6999")),
        ("650 грн.", Decimal("650")),
        ("40 455 грн.", Decimal("40455")),
        ("0 грн.", Decimal("0")),
        ("1000 грн", Decimal("1000")),
        ("1 000 000 грн.", Decimal("1000000"))
    ]
)
def test_normalize_html_price_standard(price_raw, expected):
    """Verify normalization of standard HTML prices."""

    result = normalize_html_price(price_raw)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price_raw, expected",
    [
        ("2 500 грн. Договірна", Decimal("2500")),
        ("9 500 грн. Договірна", Decimal("9500")),
        ("30 000 грн. Договірна", Decimal("30000")),
        ("3000 грн договірна", Decimal("3000")),
        ("5 000 ГРН. ДОГОВІРНА", Decimal("5000"))
    ]
)
def test_normalize_html_price_negotiable(price_raw, expected):
    """Verify normalization of negotiable HTML prices."""

    result = normalize_html_price(price_raw)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price_raw, expected",
    [
        ("12 500,50 грн.", Decimal("12500.50")),
        ("12 500.50 грн.", Decimal("12500.50")),
        ("999,99 грн.", Decimal("999.99")),
        ("1000,5 грн.", Decimal("1000.5")),
        ("0,01 грн.", Decimal("0.01")),
        ("0.00 грн.", Decimal("0.00"))
    ]
)
def test_normalize_html_price_decimal(price_raw, expected):
    """Verify normalization of fractional HTML prices."""

    result = normalize_html_price(price_raw)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price_raw, expected",
    [
        ("  10 000 грн.  ", Decimal("10000")),
        ("10\u00a0000 грн.", Decimal("10000")),
        ("10\u202f000 грн.", Decimal("10000")),
        ("10   000 грн.", Decimal("10000")),
        ("10\t000 грн.", Decimal("10000")),
        ("\n10 000 грн.\n", Decimal("10000"))
    ]
)
def test_normalize_html_price_whitespace(price_raw, expected):
    """Verify normalization of different whitespace characters."""

    result = normalize_html_price(price_raw)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price_raw",
    [
        "",
        "   ",
        "Обмін",
        "Безкоштовно",
        "Договірна",
        "abc123",
        "100 USD",
        "100 EUR",
        "10 00 грн.",
        "-1000 грн.",
        "1000",
        "1000 грн. додатковий текст",
        "від 1000 грн.",
        "1000,123 грн.",
        "1e4 грн.",
        "10_000 грн."
    ]
)
def test_normalize_html_price_invalid_strings(price_raw):
    """Verify rejection of invalid HTML price strings."""

    result = normalize_html_price(price_raw)

    assert result is None

@pytest.mark.parametrize(
    "price_raw",
    [
        None,
        10000,
        12500.50,
        True,
        False,
        ["10 000 грн."],
        {"price": "10 000 грн."}
    ]
)
def test_normalize_html_price_invalid_types(price_raw):
    """Verify rejection of non-string HTML price values."""

    result = normalize_html_price(price_raw)

    assert result is None

@pytest.mark.parametrize(
    "price, expected",
    [
        (10000, Decimal("10000")),
        (6999, Decimal("6999")),
        (650, Decimal("650")),
        (40455, Decimal("40455")),
        (0, Decimal("0")),
        (1000000, Decimal("1000000"))
    ]
)
def test_normalize_json_price_integer(price, expected):
    """Verify normalization of integer JSON prices."""

    result = normalize_json_price(price)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price, expected",
    [
        (12500.50, Decimal("12500.5")),
        (999.99, Decimal("999.99")),
        (0.1, Decimal("0.1")),
        (0.01, Decimal("0.01")),
        (1000.5, Decimal("1000.5")),
        (0.0, Decimal("0.0")),
        (123.456, Decimal("123.456"))
    ]
)
def test_normalize_json_price_float(price, expected):
    """Verify normalization of floating-point JSON prices."""

    result = normalize_json_price(price)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price, expected",
    [
        ("10000", Decimal("10000")),
        ("12500.50", Decimal("12500.50")),
        (" 10000 ", Decimal("10000")),
        ("0", Decimal("0")),
        ("0.99", Decimal("0.99")),
        ("000100", Decimal("100")),
        ("123.456", Decimal("123.456")),
        ("\t999.99\n", Decimal("999.99"))
    ]
)
def test_normalize_json_price_valid_strings(price, expected):
    """Verify normalization of valid numeric JSON strings."""

    result = normalize_json_price(price)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price, expected",
    [
        (Decimal("10000"), Decimal("10000")),
        (Decimal("12500.50"), Decimal("12500.50")),
        (Decimal("0"), Decimal("0")),
        (Decimal("0.01"), Decimal("0.01")),
        (Decimal("123.456789"), Decimal("123.456789")),
        (Decimal("1E+4"), Decimal("10000"))
    ]
)
def test_normalize_json_price_decimal(price, expected):
    """Verify normalization of existing Decimal values."""

    result = normalize_json_price(price)

    assert result == expected
    assert isinstance(result, Decimal)

@pytest.mark.parametrize(
    "price",
    [
        "",
        "   ",
        "abc",
        "Обмін",
        "100 USD",
        "10000 грн.",
        "12 500",
        "12500,50",
        "1e4",
        "10_000",
        "+1000",
        ".50",
        "1000.",
        "1.2.3",
        "12\t500",
        "10\u00a0000",
        "1000 2000",
        "1,000.50"
    ]
)
def test_normalize_json_price_invalid_strings(price):
    """Verify rejection of invalid numeric JSON strings."""

    result = normalize_json_price(price)

    assert result is None

@pytest.mark.parametrize(
    "price",
    [
        None,
        True,
        False,
        [],
        {},
        [10000],
        {"price": 10000},
        (10000,)
    ]
)
def test_normalize_json_price_invalid_types(price):
    """Verify rejection of unsupported JSON price types."""

    result = normalize_json_price(price)

    assert result is None

@pytest.mark.parametrize(
    "price",
    [
        -1000,
        -0.5,
        "-1000",
        "-0.01",
        Decimal("-100")
    ]
)
def test_normalize_json_price_negative(price):
    """Verify rejection of negative JSON prices."""

    result = normalize_json_price(price)

    assert result is None

@pytest.mark.parametrize(
    "price",
    [
        pytest.param(
            float("nan"),
            id="float_nan"
        ),
        pytest.param(
            float("inf"),
            id="float_positive_infinity"
        ),
        pytest.param(
            float("-inf"),
            id="float_negative_infinity"
        ),
        pytest.param(
            Decimal("NaN"),
            id="decimal_nan"
        ),
        pytest.param(
            Decimal("sNaN"),
            id="decimal_signaling_nan"
        ),
        pytest.param(
            Decimal("Infinity"),
            id="decimal_positive_infinity"
        ),
        pytest.param(
            Decimal("-Infinity"),
            id="decimal_negative_infinity"
        ),
        pytest.param(
            "NaN",
            id="string_nan"
        ),
        pytest.param(
            "Infinity",
            id="string_positive_infinity"
        ),
        pytest.param(
            "-Infinity",
            id="string_negative_infinity"
        )
    ]
)
def test_normalize_json_price_non_finite(price):
    """Verify rejection of non-finite JSON prices."""

    result = normalize_json_price(price)

    assert result is None

def test_price_consistency_all_match():
    """Verify consistency when all comparable prices match."""

    products = [
        {
            "ad_id": "101",
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH"
        },
        {
            "ad_id": "102",
            "price_raw": "2 500 грн. Договірна",
            "json_price": 2500,
            "currency": "UAH"
        },
        {
            "ad_id": "103",
            "price_raw": "12 500,50 грн.",
            "json_price": 12500.5,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 3,
        "matched_records": 3,
        "mismatched_records": 0,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0,
        "not_compared_records": 0,
        "consistency_pct": 100.0,
        "comparison_coverage_pct": 100.0,
        "mismatches": []
    }

def test_price_consistency_partial_match():
    """Verify partial price consistency and mismatch details."""

    products = [
        {
            "ad_id": "101",
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH"
        },
        {
            "ad_id": "102",
            "url": "https://example.com/2",
            "price_raw": "15 000 грн.",
            "json_price": 14500,
            "currency": "UAH"
        },
        {
            "ad_id": "103",
            "url": "https://example.com/3",
            "price_raw": "8 000 грн.",
            "json_price": 8500,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 3,
        "matched_records": 1,
        "mismatched_records": 2,
        "price_mismatch_records": 2,
        "currency_mismatch_records": 0,
        "not_compared_records": 0,
        "consistency_pct": 33.33,
        "comparison_coverage_pct": 100.0,
        "mismatches": [
            {
                "ad_id": "102",
                "url": "https://example.com/2",
                "price_raw": "15 000 грн.",
                "html_price": "15000",
                "json_price": "14500",
                "html_currency": "UAH",
                "json_currency": "UAH",
                "price_difference": "500",
                "reason": "price_mismatch"
            },
            {
                "ad_id": "103",
                "url": "https://example.com/3",
                "price_raw": "8 000 грн.",
                "html_price": "8000",
                "json_price": "8500",
                "html_currency": "UAH",
                "json_currency": "UAH",
                "price_difference": "-500",
                "reason": "price_mismatch"
            }
        ]
    }

def test_price_consistency_all_mismatch():
    """Verify consistency when none of the prices match."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 9000,
            "currency": "UAH"
        },
        {
            "price_raw": "15 000 грн.",
            "json_price": 16000,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 2
    assert result["compared_records"] == 2
    assert result["matched_records"] == 0
    assert result["mismatched_records"] == 2
    assert result["price_mismatch_records"] == 2
    assert result["currency_mismatch_records"] == 0
    assert result["not_compared_records"] == 0
    assert result["consistency_pct"] == 0.0
    assert result["comparison_coverage_pct"] == 100.0
    assert len(result["mismatches"]) == 2

def test_price_consistency_currency_mismatch():
    """Verify detection of currency mismatches."""

    products = [
        {
            "ad_id": "101",
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "USD"
        },
        {
            "ad_id": "102",
            "price_raw": "15 000 грн.",
            "json_price": 15000,
            "currency": "EUR"
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 2
    assert result["compared_records"] == 2
    assert result["matched_records"] == 0
    assert result["mismatched_records"] == 2
    assert result["price_mismatch_records"] == 0
    assert result["currency_mismatch_records"] == 2
    assert result["not_compared_records"] == 0
    assert result["consistency_pct"] == 0.0
    assert result["comparison_coverage_pct"] == 100.0

    assert result["mismatches"] == [
        {
            "ad_id": "101",
            "url": None,
            "price_raw": "10 000 грн.",
            "html_price": "10000",
            "json_price": "10000",
            "html_currency": "UAH",
            "json_currency": "USD",
            "reason": "currency_mismatch"
        },
        {
            "ad_id": "102",
            "url": None,
            "price_raw": "15 000 грн.",
            "html_price": "15000",
            "json_price": "15000",
            "html_currency": "UAH",
            "json_currency": "EUR",
            "reason": "currency_mismatch"
        }
    ]

def test_price_consistency_mixed_mismatches():
    """Verify separate accounting of price and currency mismatches."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH"
        },
        {
            "price_raw": "15 000 грн.",
            "json_price": 14500,
            "currency": "UAH"
        },
        {
            "price_raw": "8 000 грн.",
            "json_price": 8000,
            "currency": "USD"
        },
        {
            "price_raw": "12 000 грн.",
            "json_price": 500,
            "currency": "EUR"
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 4
    assert result["compared_records"] == 4
    assert result["matched_records"] == 1
    assert result["mismatched_records"] == 3
    assert result["price_mismatch_records"] == 1
    assert result["currency_mismatch_records"] == 2
    assert result["not_compared_records"] == 0
    assert result["consistency_pct"] == 25.0
    assert result["comparison_coverage_pct"] == 100.0

    assert [
        mismatch["reason"]
        for mismatch in result["mismatches"]
    ] == [
        "price_mismatch",
        "currency_mismatch",
        "currency_mismatch"
    ]

@pytest.mark.parametrize(
    "price_raw",
    [
        None,
        "",
        "Обмін",
        "Безкоштовно",
        "100 USD",
        "-1000 грн."
    ]
)
def test_price_consistency_invalid_html_price(price_raw):
    """Verify exclusion of invalid HTML prices."""

    products = [
        {
            "price_raw": price_raw,
            "json_price": 10000,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 1
    assert result["compared_records"] == 0
    assert result["matched_records"] == 0
    assert result["mismatched_records"] == 0
    assert result["not_compared_records"] == 1
    assert result["consistency_pct"] is None
    assert result["comparison_coverage_pct"] == 0.0
    assert result["mismatches"] == []

@pytest.mark.parametrize(
    "json_price",
    [
        None,
        "",
        "12 500",
        "12500,50",
        True,
        -1000,
        float("nan"),
        float("inf")
    ]
)
def test_price_consistency_invalid_json_price(json_price):
    """Verify exclusion of invalid JSON prices."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": json_price,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 1
    assert result["compared_records"] == 0
    assert result["matched_records"] == 0
    assert result["mismatched_records"] == 0
    assert result["not_compared_records"] == 1
    assert result["consistency_pct"] is None
    assert result["comparison_coverage_pct"] == 0.0
    assert result["mismatches"] == []

@pytest.mark.parametrize(
    "currency",
    [
        None,
        "",
        "   ",
        "123",
        "UA",
        "UAHH",
        "грн",
        980
    ]
)
def test_price_consistency_invalid_currency(currency):
    """Verify exclusion of invalid currency formats."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": currency
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 1
    assert result["compared_records"] == 0
    assert result["matched_records"] == 0
    assert result["mismatched_records"] == 0
    assert result["currency_mismatch_records"] == 0
    assert result["not_compared_records"] == 1
    assert result["consistency_pct"] is None
    assert result["comparison_coverage_pct"] == 0.0
    assert result["mismatches"] == []

@pytest.mark.parametrize(
    "currency",
    [
        "UAH",
        "uah",
        "Uah",
        " UAH ",
        "\tuah\n"
    ]
)
def test_price_consistency_currency_normalization(currency):
    """Verify normalization of valid currency codes."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": currency
        }
    ]

    result = check_price_consistency(products)

    assert result["compared_records"] == 1
    assert result["matched_records"] == 1
    assert result["mismatched_records"] == 0
    assert result["currency_mismatch_records"] == 0
    assert result["not_compared_records"] == 0
    assert result["consistency_pct"] == 100.0
    assert result["comparison_coverage_pct"] == 100.0

def test_price_consistency_zero_prices():
    """Verify that zero prices are comparable values."""

    products = [
        {
            "price_raw": "0 грн.",
            "json_price": 0,
            "currency": "UAH"
        },
        {
            "price_raw": "0,00 грн.",
            "json_price": 0.0,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 2
    assert result["compared_records"] == 2
    assert result["matched_records"] == 2
    assert result["mismatched_records"] == 0
    assert result["not_compared_records"] == 0
    assert result["consistency_pct"] == 100.0
    assert result["comparison_coverage_pct"] == 100.0

@pytest.mark.parametrize(
    "price_raw, json_price",
    [
        ("12 500,50 грн.", 12500.5),
        ("999,99 грн.", "999.99"),
        ("0,10 грн.", 0.1),
        ("1000,50 грн.", Decimal("1000.500"))
    ]
)
def test_price_consistency_decimal_prices(
    price_raw,
    json_price
):
    """Verify exact comparison of normalized decimal prices."""

    products = [
        {
            "price_raw": price_raw,
            "json_price": json_price,
            "currency": "UAH"
        }
    ]

    result = check_price_consistency(products)

    assert result["compared_records"] == 1
    assert result["matched_records"] == 1
    assert result["mismatched_records"] == 0
    assert result["price_mismatch_records"] == 0
    assert result["consistency_pct"] == 100.0
    assert result["mismatches"] == []

def test_price_consistency_partial_coverage():
    """Verify consistency and comparison coverage separately."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH"
        },
        {
            "price_raw": "15 000 грн.",
            "json_price": 15000,
            "currency": "UAH"
        },
        {
            "price_raw": "8 000 грн.",
            "json_price": None,
            "currency": None
        },
        {
            "price_raw": "Обмін",
            "json_price": None,
            "currency": None
        },
        {
            "price_raw": "12 000 грн."
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == 5
    assert result["compared_records"] == 2
    assert result["matched_records"] == 2
    assert result["mismatched_records"] == 0
    assert result["not_compared_records"] == 3
    assert result["consistency_pct"] == 100.0
    assert result["comparison_coverage_pct"] == 40.0
    assert result["mismatches"] == []

def test_price_consistency_no_comparable_records():
    """Verify results when no records can be compared."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": None,
            "currency": None
        },
        {
            "price_raw": "Обмін"
        },
        {}
    ]

    result = check_price_consistency(products)

    assert result == {
        "total_records": 3,
        "compared_records": 0,
        "matched_records": 0,
        "mismatched_records": 0,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0,
        "not_compared_records": 3,
        "consistency_pct": None,
        "comparison_coverage_pct": 0.0,
        "mismatches": []
    }

def test_price_consistency_empty_dataset():
    """Verify consistency results for an empty dataset."""

    result = check_price_consistency([])

    assert result == {
        "total_records": 0,
        "compared_records": 0,
        "matched_records": 0,
        "mismatched_records": 0,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0,
        "not_compared_records": 0,
        "consistency_pct": None,
        "comparison_coverage_pct": None,
        "mismatches": []
    }

def test_price_consistency_accounting_identities():
    """Verify internal consistency of accounting metrics."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH"
        },
        {
            "price_raw": "15 000 грн.",
            "json_price": 14500,
            "currency": "UAH"
        },
        {
            "price_raw": "8 000 грн.",
            "json_price": 8000,
            "currency": "USD"
        },
        {
            "price_raw": "Обмін"
        },
        {
            "price_raw": "12 000 грн.",
            "json_price": None
        }
    ]

    result = check_price_consistency(products)

    assert result["total_records"] == (
        result["compared_records"]
        + result["not_compared_records"]
    )

    assert result["compared_records"] == (
        result["matched_records"]
        + result["mismatched_records"]
    )

    assert result["mismatched_records"] == (
        result["price_mismatch_records"]
        + result["currency_mismatch_records"]
    )

    assert result["mismatched_records"] == len(
        result["mismatches"]
    )

    assert result["consistency_pct"] == 33.33
    assert result["comparison_coverage_pct"] == 60.0

@pytest.fixture
def clean_products():
    """Return a dataset without data quality issues."""

    return [
        {
            "ad_id": "101",
            "url": "https://example.com/1",
            "title": "iPhone 13",
            "json_title": "iPhone 13",
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "ad_id": "102",
            "url": "https://example.com/2",
            "title": "iPhone 14",
            "json_title": "iPhone 14",
            "price_raw": "15 000 грн.",
            "json_price": 15000,
            "currency": "UAH",
            "has_json_ld": True
        }
    ]

@pytest.fixture
def mixed_products():
    """Return a dataset with multiple data quality issues."""

    return [
        {
            "ad_id": "101",
            "url": "https://example.com/1",
            "title": "iPhone 13",
            "json_title": "iPhone 13",
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "ad_id": "101",
            "url": "https://example.com/2",
            "title": "iPhone 14",
            "json_title": "iPhone 15",
            "price_raw": "15 000 грн.",
            "json_price": 14500,
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "ad_id": "103",
            "url": "https://example.com/3",
            "title": "iPhone 12",
            "json_title": "iPhone 12",
            "price_raw": "8 000 грн.",
            "json_price": 8000,
            "currency": "USD",
            "has_json_ld": True
        },
        {
            "ad_id": "104",
            "url": "https://example.com/4",
            "title": "iPhone 11",
            "json_title": None,
            "price_raw": "Обмін",
            "json_price": None,
            "currency": None,
            "has_json_ld": False
        }
    ]

def test_quality_report_structure(mixed_products):
    """Verify the structure of the quality report."""

    report = generate_quality_report(mixed_products)

    assert isinstance(report, dict)

    assert set(report.keys()) == {
        "summary",
        "completeness",
        "uniqueness",
        "json_ld_coverage",
        "price_normalization",
        "title_consistency",
        "price_consistency"
    }

    assert all(
        isinstance(section, dict)
        for section in report.values()
    )

    assert set(report["uniqueness"].keys()) == {
        "ad_id",
        "url"
    }

    assert set(report["price_normalization"].keys()) == {
        "html",
        "json_ld"
    }

def test_quality_report_clean_dataset(clean_products):
    """Verify report metrics for a clean dataset."""

    report = generate_quality_report(clean_products)

    assert report["summary"] == {
        "total_records": 2,
        "total_fields": 8,
        "total_values": 16,
        "missing_values": 0,
        "completeness_pct": 100.0,
        "ad_id_uniqueness_pct": 100.0,
        "duplicate_ad_id_records": 0,
        "missing_ad_id_records": 0,
        "url_uniqueness_pct": 100.0,
        "duplicate_url_records": 0,
        "missing_url_records": 0,
        "json_ld_coverage_pct": 100.0,
        "html_price_coverage_pct": 100.0,
        "json_price_coverage_pct": 100.0,
        "json_price_validity_pct": 100.0,
        "title_consistency_pct": 100.0,
        "title_comparison_coverage_pct": 100.0,
        "title_mismatch_records": 0,
        "price_consistency_pct": 100.0,
        "price_comparison_coverage_pct": 100.0,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0
    }

def test_quality_report_mixed_dataset(mixed_products):
    """Verify report metrics for a dataset with quality issues."""

    report = generate_quality_report(mixed_products)

    assert report["summary"] == {
        "total_records": 4,
        "total_fields": 8,
        "total_values": 32,
        "missing_values": 3,
        "completeness_pct": 90.62,
        "ad_id_uniqueness_pct": 75.0,
        "duplicate_ad_id_records": 1,
        "missing_ad_id_records": 0,
        "url_uniqueness_pct": 100.0,
        "duplicate_url_records": 0,
        "missing_url_records": 0,
        "json_ld_coverage_pct": 75.0,
        "html_price_coverage_pct": 75.0,
        "json_price_coverage_pct": 75.0,
        "json_price_validity_pct": 100.0,
        "title_consistency_pct": 66.67,
        "title_comparison_coverage_pct": 75.0,
        "title_mismatch_records": 1,
        "price_consistency_pct": 33.33,
        "price_comparison_coverage_pct": 75.0,
        "price_mismatch_records": 1,
        "currency_mismatch_records": 1
    }

    assert report["uniqueness"]["ad_id"][
        "duplicate_values"
    ] == {"101": 2}

    assert len(
        report["title_consistency"]["mismatches"]
    ) == 1

    assert len(
        report["price_consistency"]["mismatches"]
    ) == 2

def test_quality_report_without_json_ld():
    """Verify report metrics when JSON-LD is unavailable."""

    products = [
        {
            "ad_id": "101",
            "url": "https://example.com/1",
            "title": "iPhone 13",
            "price_raw": "10 000 грн.",
            "has_json_ld": False
        },
        {
            "ad_id": "102",
            "url": "https://example.com/2",
            "title": "iPhone 14",
            "price_raw": "15 000 грн.",
            "has_json_ld": False
        }
    ]

    report = generate_quality_report(products)

    summary = report["summary"]

    assert summary["total_records"] == 2
    assert summary["total_fields"] == 5
    assert summary["completeness_pct"] == 100.0

    assert summary["json_ld_coverage_pct"] == 0.0
    assert summary["html_price_coverage_pct"] == 100.0
    assert summary["json_price_coverage_pct"] == 0.0
    assert summary["json_price_validity_pct"] is None

    assert summary["title_consistency_pct"] is None
    assert summary["title_comparison_coverage_pct"] == 0.0

    assert summary["price_consistency_pct"] is None
    assert summary["price_comparison_coverage_pct"] == 0.0

    assert report["price_normalization"]["json_ld"] == {
        "total_records": 2,
        "available_records": 0,
        "valid_prices": 0,
        "invalid_or_missing_prices": 0,
        "unavailable_records": 2,
        "coverage_pct": 0.0,
        "validity_pct": None
    }

def test_quality_report_invalid_json_prices():
    """Verify JSON price validity and coverage metrics."""

    products = [
        {
            "price_raw": "10 000 грн.",
            "json_price": 10000,
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "price_raw": "15 000 грн.",
            "json_price": "invalid",
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "price_raw": "8 000 грн.",
            "json_price": None,
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "price_raw": "12 000 грн.",
            "json_price": None,
            "currency": None,
            "has_json_ld": False
        }
    ]

    report = generate_quality_report(products)

    assert report["price_normalization"]["json_ld"] == {
        "total_records": 4,
        "available_records": 3,
        "valid_prices": 1,
        "invalid_or_missing_prices": 2,
        "unavailable_records": 1,
        "coverage_pct": 25.0,
        "validity_pct": 33.33
    }

    summary = report["summary"]

    assert summary["json_ld_coverage_pct"] == 75.0
    assert summary["json_price_coverage_pct"] == 25.0
    assert summary["json_price_validity_pct"] == 33.33
    assert summary["price_consistency_pct"] == 100.0
    assert summary["price_comparison_coverage_pct"] == 25.0

def test_quality_report_without_numeric_html_prices():
    """Verify metrics when HTML prices cannot be normalized."""

    products = [
        {
            "price_raw": "Обмін",
            "json_price": 10000,
            "currency": "UAH",
            "has_json_ld": True
        },
        {
            "price_raw": "Безкоштовно",
            "json_price": None,
            "currency": None,
            "has_json_ld": False
        },
        {
            "price_raw": None,
            "json_price": None,
            "currency": None,
            "has_json_ld": False
        }
    ]

    report = generate_quality_report(products)

    assert report["price_normalization"]["html"] == {
        "total_records": 3,
        "valid_prices": 0,
        "not_normalized_prices": 3,
        "coverage_pct": 0.0
    }

    assert report["summary"]["html_price_coverage_pct"] == 0.0
    assert report["summary"]["json_price_coverage_pct"] == 33.33
    assert report["summary"]["json_price_validity_pct"] == 100.0
    assert report["summary"]["price_consistency_pct"] is None
    assert report["summary"]["price_comparison_coverage_pct"] == 0.0

def test_quality_report_zero_prices():
    """Verify that zero prices are treated as valid numeric values."""

    products = [
        {
            "price_raw": "0 грн.",
            "json_price": 0,
            "currency": "UAH",
            "has_json_ld": True
        }
    ]

    report = generate_quality_report(products)

    summary = report["summary"]

    assert summary["missing_values"] == 0
    assert summary["completeness_pct"] == 100.0
    assert summary["html_price_coverage_pct"] == 100.0
    assert summary["json_price_coverage_pct"] == 100.0
    assert summary["json_price_validity_pct"] == 100.0
    assert summary["price_consistency_pct"] == 100.0
    assert summary["price_comparison_coverage_pct"] == 100.0

    assert report["price_normalization"]["html"][
        "valid_prices"
    ] == 1

    assert report["price_normalization"]["json_ld"][
        "valid_prices"
    ] == 1

def test_quality_report_missing_identifiers():
    """Verify missing identifier and URL metrics."""

    products = [
        {
            "ad_id": "101",
            "url": "https://example.com/1"
        },
        {
            "ad_id": None,
            "url": ""
        },
        {
            "ad_id": "101",
            "url": "https://example.com/1"
        },
        {
            "ad_id": "   ",
            "url": None
        }
    ]

    report = generate_quality_report(products)

    summary = report["summary"]

    assert summary["total_records"] == 4
    assert summary["missing_ad_id_records"] == 2
    assert summary["duplicate_ad_id_records"] == 1
    assert summary["ad_id_uniqueness_pct"] == 50.0

    assert summary["missing_url_records"] == 2
    assert summary["duplicate_url_records"] == 1
    assert summary["url_uniqueness_pct"] == 50.0

    assert summary["missing_values"] == 4
    assert summary["completeness_pct"] == 50.0

def test_quality_report_empty_dataset():
    """Verify report metrics for an empty dataset."""

    report = generate_quality_report([])

    assert report["summary"] == {
        "total_records": 0,
        "total_fields": 0,
        "total_values": 0,
        "missing_values": 0,
        "completeness_pct": None,
        "ad_id_uniqueness_pct": None,
        "duplicate_ad_id_records": 0,
        "missing_ad_id_records": 0,
        "url_uniqueness_pct": None,
        "duplicate_url_records": 0,
        "missing_url_records": 0,
        "json_ld_coverage_pct": None,
        "html_price_coverage_pct": None,
        "json_price_coverage_pct": None,
        "json_price_validity_pct": None,
        "title_consistency_pct": None,
        "title_comparison_coverage_pct": None,
        "title_mismatch_records": 0,
        "price_consistency_pct": None,
        "price_comparison_coverage_pct": None,
        "price_mismatch_records": 0,
        "currency_mismatch_records": 0
    }

    assert report["completeness"]["field_completeness"] == {}
    assert report["title_consistency"]["mismatches"] == []
    assert report["price_consistency"]["mismatches"] == []

def test_quality_report_summary_consistency(mixed_products):
    """Verify consistency between summary and detailed metrics."""

    report = generate_quality_report(mixed_products)

    summary = report["summary"]
    completeness = report["completeness"]
    uniqueness = report["uniqueness"]
    json_coverage = report["json_ld_coverage"]
    normalization = report["price_normalization"]
    title = report["title_consistency"]
    price = report["price_consistency"]

    assert summary["total_records"] == completeness["total_records"]
    assert summary["total_fields"] == completeness["total_fields"]
    assert summary["total_values"] == completeness["total_values"]
    assert summary["missing_values"] == completeness["missing_values"]
    assert summary["completeness_pct"] == completeness["completeness_pct"]

    assert summary["ad_id_uniqueness_pct"] == (
        uniqueness["ad_id"]["uniqueness_pct"]
    )

    assert summary["duplicate_ad_id_records"] == (
        uniqueness["ad_id"]["duplicate_records"]
    )

    assert summary["missing_ad_id_records"] == (
        uniqueness["ad_id"]["missing_values"]
    )

    assert summary["url_uniqueness_pct"] == (
        uniqueness["url"]["uniqueness_pct"]
    )

    assert summary["duplicate_url_records"] == (
        uniqueness["url"]["duplicate_records"]
    )

    assert summary["missing_url_records"] == (
        uniqueness["url"]["missing_values"]
    )

    assert summary["json_ld_coverage_pct"] == (
        json_coverage["coverage_pct"]
    )

    assert summary["html_price_coverage_pct"] == (
        normalization["html"]["coverage_pct"]
    )

    assert summary["json_price_coverage_pct"] == (
        normalization["json_ld"]["coverage_pct"]
    )

    assert summary["json_price_validity_pct"] == (
        normalization["json_ld"]["validity_pct"]
    )

    assert summary["title_consistency_pct"] == (
        title["consistency_pct"]
    )

    assert summary["title_comparison_coverage_pct"] == (
        title["comparison_coverage_pct"]
    )

    assert summary["title_mismatch_records"] == (
        title["mismatched_records"]
    )

    assert summary["price_consistency_pct"] == (
        price["consistency_pct"]
    )

    assert summary["price_comparison_coverage_pct"] == (
        price["comparison_coverage_pct"]
    )

    assert summary["price_mismatch_records"] == (
        price["price_mismatch_records"]
    )

    assert summary["currency_mismatch_records"] == (
        price["currency_mismatch_records"]
    )

def test_quality_report_accounting_identities(mixed_products):
    """Verify internal accounting identities across report sections."""

    report = generate_quality_report(mixed_products)

    completeness = report["completeness"]
    json_coverage = report["json_ld_coverage"]
    html = report["price_normalization"]["html"]
    json_ld = report["price_normalization"]["json_ld"]
    title = report["title_consistency"]
    price = report["price_consistency"]

    assert completeness["total_values"] == (
        completeness["total_records"]
        * completeness["total_fields"]
    )

    assert completeness["total_values"] == (
        completeness["non_missing_values"]
        + completeness["missing_values"]
    )

    for field in ("ad_id", "url"):

        uniqueness = report["uniqueness"][field]

        assert uniqueness["total_records"] == (
            uniqueness["non_missing_values"]
            + uniqueness["missing_values"]
        )

        assert uniqueness["non_missing_values"] == (
            uniqueness["unique_values"]
            + uniqueness["duplicate_records"]
        )

    assert json_coverage["total_records"] == (
        json_coverage["with_json_ld"]
        + json_coverage["without_json_ld"]
    )

    assert html["total_records"] == (
        html["valid_prices"]
        + html["not_normalized_prices"]
    )

    assert json_ld["total_records"] == (
        json_ld["available_records"]
        + json_ld["unavailable_records"]
    )

    assert json_ld["available_records"] == (
        json_ld["valid_prices"]
        + json_ld["invalid_or_missing_prices"]
    )

    assert json_ld["available_records"] == (
        json_coverage["with_json_ld"]
    )

    for consistency in (title, price):

        assert consistency["total_records"] == (
            consistency["compared_records"]
            + consistency["not_compared_records"]
        )

        assert consistency["compared_records"] == (
            consistency["matched_records"]
            + consistency["mismatched_records"]
        )

        assert consistency["mismatched_records"] == len(
            consistency["mismatches"]
        )

    assert price["mismatched_records"] == (
        price["price_mismatch_records"]
        + price["currency_mismatch_records"]
    )

@pytest.mark.parametrize(
    "dataset_type",
    [
        "clean",
        "mixed",
        "empty"
    ]
)
def test_quality_report_json_serialization(
    dataset_type,
    clean_products,
    mixed_products
):
    """Verify JSON serialization and deserialization."""

    datasets = {
        "clean": clean_products,
        "mixed": mixed_products,
        "empty": []
    }

    products = datasets[dataset_type]

    report = generate_quality_report(products)

    json_report = json.dumps(
        report,
        ensure_ascii=False,
        indent=4,
        allow_nan=False
    )

    assert isinstance(json_report, str)

    restored_report = json.loads(json_report)

    assert isinstance(restored_report, dict)

    assert restored_report == report

def test_quality_report_input_immutability(mixed_products):
    """Verify that report generation does not modify input data."""

    original_products = deepcopy(mixed_products)

    generate_quality_report(mixed_products)

    assert mixed_products == original_products

def test_quality_report_deterministic_results(mixed_products):
    """Verify that identical input produces identical reports."""

    first_report = generate_quality_report(mixed_products)

    second_report = generate_quality_report(mixed_products)

    assert first_report == second_report

def test_normalize_json_price_invalid_operation(monkeypatch):
    """Verify handling of Decimal conversion errors."""

    class FailingDecimal:

        def __new__(cls, value):

            raise InvalidOperation(
                "Simulated conversion error"
            )

    monkeypatch.setattr(
        "scraper.quality.Decimal",
        FailingDecimal
    )

    assert normalize_json_price("12500") is None
