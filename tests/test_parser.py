"""
Unit tests for the HTML and JSON-LD parsing functionality
of the OLX iPhone Market Analysis project.
"""

import json

from copy import deepcopy

import pytest

from bs4 import BeautifulSoup, Tag

from urllib.parse import urlsplit

from config.settings import BASE_URL

from scraper.parser import (
    create_soup,
    extract_json_ld,
    extract_offers,
    extract_cards,
    extract_text,
    normalize_url,
    parse_card,
    build_offer_index,
    parse_offer,
    extract_products
)

# Test module classification
pytestmark = pytest.mark.unit

def test_create_soup_valid_html():
    """Verify creation of a BeautifulSoup object."""

    html = (
        "<html>"
        "<body>"
        "<h1>iPhone Market Analysis</h1>"
        "</body>"
        "</html>"
    )

    soup = create_soup(html)

    assert isinstance(soup, BeautifulSoup)

    assert soup.html is not None

    assert soup.body is not None

    assert soup.h1 is not None

    assert soup.h1.get_text() == "iPhone Market Analysis"

def test_create_soup_uses_lxml():
    """Verify that the lxml parser is used."""

    html = "<html><body>Test content</body></html>"

    soup = create_soup(html)

    assert soup.builder.NAME == "lxml"

def test_create_soup_html_structure():
    """Verify correct parsing of nested HTML elements."""

    html = """
    <html>
        <body>
            <div id="products">
                <div class="product">
                    <h4>iPhone 13</h4>
                    <p>10 000 грн.</p>
                </div>
                <div class="product">
                    <h4>iPhone 14</h4>
                    <p>15 000 грн.</p>
                </div>
            </div>
        </body>
    </html>
    """

    soup = create_soup(html)

    container = soup.select_one("#products")

    products = soup.select(".product")

    assert isinstance(container, Tag)

    assert len(products) == 2

    assert all(
        isinstance(product, Tag)
        for product in products
    )

    assert products[0].h4.get_text() == "iPhone 13"

    assert products[1].h4.get_text() == "iPhone 14"

    assert products[0].p.get_text() == "10 000 грн."

    assert products[1].p.get_text() == "15 000 грн."

def test_create_soup_unicode_content():
    """Verify correct parsing of Unicode content."""

    html = """
    <html>
        <body>
            <h1>Продаж мобільних телефонів</h1>
            <p id="city">Чернівці</p>
            <p id="price">25 000 ₴</p>
            <p id="description">Її, Єє, Іі, Ґґ — 📱</p>
        </body>
    </html>
    """

    soup = create_soup(html)

    assert soup.h1.get_text() == (
        "Продаж мобільних телефонів"
    )

    assert soup.select_one("#city").get_text() == (
        "Чернівці"
    )

    assert soup.select_one("#price").get_text() == (
        "25 000 ₴"
    )

    assert soup.select_one("#description").get_text() == (
        "Її, Єє, Іі, Ґґ — 📱"
    )

def test_create_soup_html_fragment():
    """Verify parsing of an incomplete HTML document."""

    html = """
    <div class="product">
        <h4>iPhone 15</h4>
        <p>20 000 грн.</p>
    </div>
    """

    soup = create_soup(html)

    product = soup.select_one(".product")

    assert isinstance(soup, BeautifulSoup)

    assert isinstance(product, Tag)

    assert product.h4.get_text() == "iPhone 15"

    assert product.p.get_text() == "20 000 грн."

def test_create_soup_unclosed_html_tags():
    """Verify parsing of HTML with unclosed tags."""

    html = (
        "<html>"
        "<body>"
        "<div>"
        "<h4>iPhone 14"
    )

    soup = create_soup(html)

    assert isinstance(soup, BeautifulSoup)

    assert soup.div is not None

    assert soup.h4 is not None

    assert soup.h4.get_text() == "iPhone 14"

def test_create_soup_empty_html():
    """Verify that empty HTML raises ValueError."""

    html = ""

    with pytest.raises(ValueError) as exc_info:

        create_soup(html)

    assert str(exc_info.value) == (
        "HTML content is empty."
    )

@pytest.mark.parametrize(
    "html",
    [
        pytest.param(" ", id="single-space"),
        pytest.param("     ", id="multiple-spaces"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param("\r\n", id="windows-newline"),
        pytest.param(" \n\t\r\n ", id="mixed-whitespace")
    ]
)
def test_create_soup_whitespace_only(html):
    """Verify rejection of whitespace-only HTML."""

    with pytest.raises(ValueError) as exc_info:

        create_soup(html)

    assert str(exc_info.value) == (
        "HTML content is empty."
    )

def test_create_soup_deterministic_results():
    """Verify identical parsing results for identical HTML."""

    html = """
    <html>
        <body>
            <h1>iPhone Market</h1>
            <p>10 000 грн.</p>
        </body>
    </html>
    """

    first_soup = create_soup(html)

    second_soup = create_soup(html)

    third_soup = create_soup(html)

    assert first_soup is not second_soup

    assert second_soup is not third_soup

    assert str(first_soup) == str(second_soup)

    assert str(second_soup) == str(third_soup)

    assert first_soup.get_text() == second_soup.get_text()

    assert second_soup.get_text() == third_soup.get_text()

def test_extract_json_ld_single_dict():
    """Verify extraction of a single JSON-LD dictionary."""

    expected_data = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": "iPhone 14"
    }

    html = f"""
    <html>
        <head>
            <script type="application/ld+json">
                {json.dumps(expected_data)}
            </script>
        </head>
        <body></body>
    </html>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert isinstance(result, list)

    assert len(result) == 1

    assert isinstance(result[0], dict)

    assert result == [expected_data]

def test_extract_json_ld_single_list():
    """Verify extraction of a JSON-LD array."""

    expected_data = [
        {
            "@type": "Product",
            "name": "iPhone 13"
        },
        {
            "@type": "Product",
            "name": "iPhone 14"
        }
    ]

    html = f"""
    <script type="application/ld+json">
        {json.dumps(expected_data)}
    </script>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert isinstance(result, list)

    assert len(result) == 1

    assert isinstance(result[0], list)

    assert len(result[0]) == 2

    assert result == [expected_data]

def test_extract_json_ld_multiple_blocks():
    """Verify extraction of multiple JSON-LD blocks."""

    first_block = {
        "@type": "Product",
        "name": "iPhone 13"
    }

    second_block = {
        "@type": "Organization",
        "name": "OLX"
    }

    third_block = [
        {
            "@type": "Product",
            "name": "iPhone 15"
        }
    ]

    html = f"""
    <html>
        <head>
            <script type="application/ld+json">
                {json.dumps(first_block)}
            </script>

            <script type="application/ld+json">
                {json.dumps(second_block)}
            </script>

            <script type="application/ld+json">
                {json.dumps(third_block)}
            </script>
        </head>
        <body></body>
    </html>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert len(result) == 3

    assert result == [
        first_block,
        second_block,
        third_block
    ]

def test_extract_json_ld_nested_product():
    """Verify preservation of nested product structures."""

    expected_data = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": "iPhone Market",
        "offers": {
            "@type": "AggregateOffer",
            "offerCount": 2,
            "offers": [
                {
                    "@type": "Offer",
                    "name": "iPhone 13",
                    "price": 10000,
                    "priceCurrency": "UAH"
                },
                {
                    "@type": "Offer",
                    "name": "iPhone 14",
                    "price": 15000,
                    "priceCurrency": "UAH"
                }
            ]
        }
    }

    html = f"""
    <script type="application/ld+json">
        {json.dumps(expected_data)}
    </script>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert result == [expected_data]

    assert result[0]["@type"] == "Product"

    assert result[0]["offers"]["offerCount"] == 2

    offers = result[0]["offers"]["offers"]

    assert len(offers) == 2

    assert offers[0]["price"] == 10000

    assert offers[1]["price"] == 15000

def test_extract_json_ld_no_blocks():
    """Verify behavior when JSON-LD blocks are absent."""

    html = """
    <html>
        <head>
            <title>iPhone Market</title>
        </head>
        <body>
            <h1>Available products</h1>
            <p>iPhone 14</p>
        </body>
    </html>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert isinstance(result, list)

    assert result == []

def test_extract_json_ld_ignores_other_scripts():
    """Verify that unrelated script elements are ignored."""

    expected_data = {
        "@type": "Product",
        "name": "iPhone 14"
    }

    html = f"""
    <html>
        <head>

            <script>
                console.log("Test JavaScript");
            </script>

            <script type="text/javascript">
                const price = 10000;
            </script>

            <script type="application/json">
                {{"name": "Ignored JSON"}}
            </script>

            <script type="application/ld+json">
                {json.dumps(expected_data)}
            </script>

        </head>
        <body></body>
    </html>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert len(result) == 1

    assert result == [expected_data]

@pytest.mark.parametrize(
    "content",
    [
        pytest.param("", id="empty"),
        pytest.param(" ", id="single-space"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param(" \n\t ", id="mixed-whitespace")
    ]
)
def test_extract_json_ld_empty_blocks(content):
    """Verify that empty JSON-LD blocks are skipped."""

    html = f"""
    <script type="application/ld+json">{content}</script>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert result == []

def test_extract_json_ld_mixed_empty_and_valid_blocks():
    """Verify skipping empty blocks without losing valid data."""

    first_block = {
        "@type": "Product",
        "name": "iPhone 13"
    }

    second_block = {
        "@type": "Product",
        "name": "iPhone 14"
    }

    html = f"""
    <script type="application/ld+json"></script>

    <script type="application/ld+json">
        {json.dumps(first_block)}
    </script>

    <script type="application/ld+json">
    </script>

    <script type="application/ld+json">
        {json.dumps(second_block)}
    </script>

    <script type="application/ld+json"></script>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert len(result) == 2

    assert result == [
        first_block,
        second_block
    ]

def test_extract_json_ld_surrounding_whitespace():
    """Verify handling of whitespace surrounding JSON data."""

    expected_data = {
        "@type": "Product",
        "name": "iPhone 15",
        "price": 20000
    }

    content = (
        " \n\t "
        + json.dumps(expected_data)
        + " \t\n "
    )

    html = f"""
    <script type="application/ld+json">{content}</script>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert result == [expected_data]

@pytest.mark.parametrize(
    "content",
    [
        pytest.param(
            '{"name": "iPhone"',
            id="missing-closing-brace"
        ),
        pytest.param(
            '{"price": }',
            id="missing-value"
        ),
        pytest.param(
            "{'name': 'iPhone'}",
            id="single-quotes"
        ),
        pytest.param(
            '{"price": 10000,}',
            id="trailing-comma"
        ),
        pytest.param(
            "invalid JSON",
            id="invalid-text"
        ),
        pytest.param(
            '[{"name": "iPhone"}',
            id="unclosed-array"
        )
    ]
)
def test_extract_json_ld_invalid_json(content):
    """Verify rejection of malformed JSON data."""

    html = f"""
    <script type="application/ld+json">{content}</script>
    """

    soup = create_soup(html)

    with pytest.raises(json.JSONDecodeError):

        extract_json_ld(soup)

@pytest.mark.parametrize(
    "data",
    [
        pytest.param("iPhone 14", id="string"),
        pytest.param(12500, id="integer"),
        pytest.param(12500.50, id="float"),
        pytest.param(True, id="boolean-true"),
        pytest.param(False, id="boolean-false"),
        pytest.param(None, id="null"),
        pytest.param("", id="empty-string")
    ]
)
def test_extract_json_ld_invalid_structure(data):
    """Verify rejection of unsupported JSON structures."""

    html = f"""
    <script type="application/ld+json">
        {json.dumps(data)}
    </script>
    """

    soup = create_soup(html)

    with pytest.raises(ValueError) as exc_info:

        extract_json_ld(soup)

    assert type(exc_info.value) is ValueError

    assert str(exc_info.value) == (
        "Unexpected JSON-LD structure."
    )

@pytest.mark.parametrize(
    "data",
    [
        pytest.param({}, id="empty-dictionary"),
        pytest.param([], id="empty-list")
    ]
)
def test_extract_json_ld_empty_structures(data):
    """Verify acceptance of empty dictionaries and lists."""

    html = f"""
    <script type="application/ld+json">
        {json.dumps(data)}
    </script>
    """

    soup = create_soup(html)

    result = extract_json_ld(soup)

    assert len(result) == 1

    assert result == [data]

    assert type(result[0]) is type(data)

def test_extract_json_ld_input_immutability():
    """Verify that extraction does not modify the soup object."""

    data = {
        "@type": "Product",
        "name": "iPhone 14",
        "price": 15000
    }

    html = f"""
    <html>
        <head>
            <script type="application/ld+json">
                {json.dumps(data)}
            </script>
        </head>
        <body>
            <h1>iPhone Market</h1>
        </body>
    </html>
    """

    soup = create_soup(html)

    original_html = str(soup)

    original_scripts_count = len(
        soup.find_all("script")
    )

    result = extract_json_ld(soup)

    assert result == [data]

    assert str(soup) == original_html

    assert len(soup.find_all("script")) == (
        original_scripts_count
    )

def test_extract_json_ld_deterministic_results():
    """Verify identical results for repeated extraction."""

    data = {
        "@type": "Product",
        "name": "iPhone 15",
        "offers": {
            "price": 20000,
            "priceCurrency": "UAH"
        }
    }

    html = f"""
    <script type="application/ld+json">
        {json.dumps(data)}
    </script>
    """

    soup = create_soup(html)

    first_result = extract_json_ld(soup)

    second_result = extract_json_ld(soup)

    third_result = extract_json_ld(soup)

    assert first_result == [data]

    assert first_result == second_result

    assert second_result == third_result

    assert first_result is not second_result

    assert first_result[0] is not second_result[0]

def test_extract_offers_single_offer():
    """Verify extraction of a single valid offer."""

    expected_offer = {
        "@type": "Offer",
        "name": "iPhone 14",
        "price": 15000,
        "priceCurrency": "UAH"
    }

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offers": [expected_offer]
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert isinstance(result, list)

    assert len(result) == 1

    assert isinstance(result[0], dict)

    assert result == [expected_offer]

def test_extract_offers_multiple_offers():
    """Verify extraction of multiple offers from one product."""

    expected_offers = [
        {
            "@type": "Offer",
            "name": "iPhone 13",
            "price": 10000
        },
        {
            "@type": "Offer",
            "name": "iPhone 14",
            "price": 15000
        },
        {
            "@type": "Offer",
            "name": "iPhone 15",
            "price": 20000
        }
    ]

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offerCount": 3,
                "offers": expected_offers
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert len(result) == 3

    assert result == expected_offers

    assert [offer["price"] for offer in result] == [
        10000,
        15000,
        20000
    ]

def test_extract_offers_multiple_product_blocks():
    """Verify extraction from multiple Product blocks."""

    first_offer = {
        "@type": "Offer",
        "name": "iPhone 13",
        "price": 10000
    }

    second_offer = {
        "@type": "Offer",
        "name": "iPhone 14",
        "price": 15000
    }

    third_offer = {
        "@type": "Offer",
        "name": "iPhone 15",
        "price": 20000
    }

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "offers": [
                    first_offer,
                    second_offer
                ]
            }
        },
        {
            "@type": "Product",
            "offers": {
                "offers": [
                    third_offer
                ]
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert len(result) == 3

    assert result == [
        first_offer,
        second_offer,
        third_offer
    ]

def test_extract_offers_empty_input():
    """Verify behavior for an empty JSON-LD dataset."""

    json_ld_data = []

    result = extract_offers(json_ld_data)

    assert isinstance(result, list)

    assert result == []

@pytest.mark.parametrize(
    "block",
    [
        pytest.param([], id="empty-list"),
        pytest.param(
            [{"@type": "Product"}],
            id="non-empty-list"
        ),
        pytest.param("Product", id="string"),
        pytest.param(100, id="integer"),
        pytest.param(12.5, id="float"),
        pytest.param(True, id="boolean"),
        pytest.param(None, id="none")
    ]
)
def test_extract_offers_non_dict_blocks(block):
    """Verify skipping of non-dictionary JSON-LD blocks."""

    json_ld_data = [block]

    result = extract_offers(json_ld_data)

    assert result == []

@pytest.mark.parametrize(
    "block_type",
    [
        pytest.param("Organization", id="organization"),
        pytest.param("WebSite", id="website"),
        pytest.param("Offer", id="offer"),
        pytest.param("product", id="lowercase-product"),
        pytest.param("", id="empty-type"),
        pytest.param(None, id="none-type")
    ]
)
def test_extract_offers_non_product_blocks(block_type):
    """Verify skipping of non-Product JSON-LD blocks."""

    json_ld_data = [
        {
            "@type": block_type,
            "offers": {
                "offers": [
                    {
                        "@type": "Offer",
                        "name": "iPhone 14",
                        "price": 15000
                    }
                ]
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert result == []

def test_extract_offers_missing_aggregate_offer():
    """Verify behavior when the offers field is missing."""

    json_ld_data = [
        {
            "@type": "Product",
            "name": "iPhone Market"
        }
    ]

    result = extract_offers(json_ld_data)

    assert result == []

@pytest.mark.parametrize(
    "aggregate_offer",
    [
        pytest.param(None, id="none"),
        pytest.param([], id="empty-list"),
        pytest.param(
            [{"@type": "Offer"}],
            id="non-empty-list"
        ),
        pytest.param("Offer", id="string"),
        pytest.param(10000, id="integer"),
        pytest.param(True, id="boolean")
    ]
)
def test_extract_offers_invalid_aggregate_offer(
    aggregate_offer
):
    """Verify skipping of invalid aggregate offer structures."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": aggregate_offer
        }
    ]

    result = extract_offers(json_ld_data)

    assert result == []

def test_extract_offers_missing_nested_offers():
    """Verify behavior when nested offers are missing."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offerCount": 10
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert result == []

@pytest.mark.parametrize(
    "nested_offers",
    [
        pytest.param(None, id="none"),
        pytest.param({}, id="empty-dict"),
        pytest.param(
            {"@type": "Offer", "price": 10000},
            id="single-offer-dict"
        ),
        pytest.param("Offer", id="string"),
        pytest.param(10000, id="integer"),
        pytest.param(False, id="boolean")
    ]
)
def test_extract_offers_invalid_nested_offers(
    nested_offers
):
    """Verify skipping of invalid nested offer collections."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offers": nested_offers
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert result == []

def test_extract_offers_empty_nested_offers():
    """Verify behavior for an empty nested offer list."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offerCount": 0,
                "offers": []
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert isinstance(result, list)

    assert result == []

@pytest.mark.parametrize(
    "offer",
    [
        pytest.param(None, id="none"),
        pytest.param("Offer", id="string"),
        pytest.param(10000, id="integer"),
        pytest.param(12.5, id="float"),
        pytest.param(True, id="boolean"),
        pytest.param([], id="list"),
        pytest.param({}, id="empty-dict"),
        pytest.param(
            {"@type": "Product"},
            id="product-type"
        ),
        pytest.param(
            {"@type": "Organization"},
            id="organization-type"
        ),
        pytest.param(
            {"@type": "offer"},
            id="lowercase-offer"
        )
    ]
)
def test_extract_offers_invalid_offer_items(offer):
    """Verify skipping of invalid individual offers."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offers": [offer]
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert result == []

def test_extract_offers_mixed_valid_and_invalid_offers():
    """Verify filtering without losing valid offers."""

    first_offer = {
        "@type": "Offer",
        "name": "iPhone 13",
        "price": 10000
    }

    second_offer = {
        "@type": "Offer",
        "name": "iPhone 14",
        "price": 15000
    }

    third_offer = {
        "@type": "Offer",
        "name": "iPhone 15",
        "price": 20000
    }

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "offers": [
                    None,
                    first_offer,
                    "Invalid offer",
                    {"@type": "Product"},
                    second_offer,
                    {},
                    third_offer,
                    []
                ]
            }
        }
    ]

    result = extract_offers(json_ld_data)

    assert len(result) == 3

    assert result == [
        first_offer,
        second_offer,
        third_offer
    ]

    assert all(
        offer["@type"] == "Offer"
        for offer in result
    )

def test_extract_offers_mixed_json_ld_blocks():
    """Verify extraction from heterogeneous JSON-LD blocks."""

    first_offer = {
        "@type": "Offer",
        "name": "iPhone 13",
        "price": 10000
    }

    second_offer = {
        "@type": "Offer",
        "name": "iPhone 14",
        "price": 15000
    }

    json_ld_data = [
        None,

        {
            "@type": "Organization",
            "name": "OLX"
        },

        {
            "@type": "Product",
            "offers": {
                "offers": [first_offer]
            }
        },

        [],

        {
            "@type": "Product"
        },

        {
            "@type": "Product",
            "offers": "Invalid structure"
        },

        {
            "@type": "Product",
            "offers": {
                "offers": None
            }
        },

        {
            "@type": "Product",
            "offers": {
                "offers": [
                    {"@type": "Organization"},
                    second_offer
                ]
            }
        },

        {
            "@type": "WebSite",
            "name": "OLX Market"
        }
    ]

    result = extract_offers(json_ld_data)

    assert len(result) == 2

    assert result == [
        first_offer,
        second_offer
    ]

def test_extract_offers_input_immutability():
    """Verify that extraction does not modify input data."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "@type": "AggregateOffer",
                "offers": [
                    {
                        "@type": "Offer",
                        "name": "iPhone 14",
                        "price": 15000
                    },
                    None,
                    {
                        "@type": "Product"
                    }
                ]
            }
        }
    ]

    original_data = deepcopy(json_ld_data)

    result = extract_offers(json_ld_data)

    assert len(result) == 1

    assert result[0]["name"] == "iPhone 14"

    assert json_ld_data == original_data

def test_extract_offers_deterministic_results():
    """Verify identical results for repeated extraction."""

    json_ld_data = [
        {
            "@type": "Product",
            "offers": {
                "offers": [
                    {
                        "@type": "Offer",
                        "name": "iPhone 13",
                        "price": 10000
                    },
                    {
                        "@type": "Offer",
                        "name": "iPhone 14",
                        "price": 15000
                    }
                ]
            }
        }
    ]

    first_result = extract_offers(json_ld_data)

    second_result = extract_offers(json_ld_data)

    third_result = extract_offers(json_ld_data)

    assert len(first_result) == 2

    assert first_result == second_result

    assert second_result == third_result

    assert first_result is not second_result

    assert second_result is not third_result

def test_extract_cards_single_card():
    """Verify extraction of a single advertisement card."""

    html = """
    <html>
        <body>
            <div data-testid="l-card" id="101">
                <h4>iPhone 14</h4>
            </div>
        </body>
    </html>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert isinstance(result, list)

    assert len(result) == 1

    assert isinstance(result[0], Tag)

    assert result[0].get("id") == "101"

    assert result[0].get("data-testid") == "l-card"

    assert result[0].get_text(strip=True) == "iPhone 14"

def test_extract_cards_multiple_cards():
    """Verify extraction of multiple advertisement cards."""

    html = """
    <html>
        <body>
            <div data-testid="l-card" id="101">
                <h4>iPhone 13</h4>
            </div>

            <div data-testid="l-card" id="102">
                <h4>iPhone 14</h4>
            </div>

            <div data-testid="l-card" id="103">
                <h4>iPhone 15</h4>
            </div>
        </body>
    </html>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert len(result) == 3

    assert all(
        isinstance(card, Tag)
        for card in result
    )

    assert [card.get("id") for card in result] == [
        "101",
        "102",
        "103"
    ]

    assert [
        card.get_text(strip=True)
        for card in result
    ] == [
        "iPhone 13",
        "iPhone 14",
        "iPhone 15"
    ]

def test_extract_cards_no_cards():
    """Verify behavior when advertisement cards are absent."""

    html = """
    <html>
        <body>
            <h1>iPhone Market</h1>

            <p>No advertisements available.</p>

            <div data-testid="navigation">
                Home
            </div>
        </body>
    </html>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert isinstance(result, list)

    assert result == []

def test_extract_cards_ignores_unrelated_elements():
    """Verify that unrelated HTML elements are ignored."""

    html = """
    <html>
        <body>
            <div data-testid="banner">
                Advertisement banner
            </div>

            <div data-testid="l-card" id="101">
                iPhone 13
            </div>

            <div class="l-card" id="fake-card">
                Invalid card
            </div>

            <div data-testid="navigation">
                Navigation menu
            </div>

            <div data-testid="l-card" id="102">
                iPhone 14
            </div>

            <div id="footer">
                Footer content
            </div>
        </body>
    </html>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert len(result) == 2

    assert [card.get("id") for card in result] == [
        "101",
        "102"
    ]

@pytest.mark.parametrize(
    "attributes",
    [
        pytest.param(
            'data-testid="card"',
            id="different-value"
        ),
        pytest.param(
            'data-testid="l-card-extra"',
            id="extra-suffix"
        ),
        pytest.param(
            'data-testid="extra-l-card"',
            id="extra-prefix"
        ),
        pytest.param(
            'data-testid="L-CARD"',
            id="uppercase"
        ),
        pytest.param(
            'data-testid="l-card "',
            id="trailing-space"
        ),
        pytest.param(
            'data-testid=" l-card"',
            id="leading-space"
        ),
        pytest.param(
            'class="l-card"',
            id="class-only"
        ),
        pytest.param(
            'id="l-card"',
            id="id-only"
        )
    ]
)
def test_extract_cards_exact_selector(attributes):
    """Verify exact matching of the data-testid attribute."""

    html = f"""
    <div {attributes}>
        iPhone 14
    </div>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert result == []

@pytest.mark.parametrize(
    "tag_name",
    [
        pytest.param("div", id="div"),
        pytest.param("article", id="article"),
        pytest.param("section", id="section"),
        pytest.param("li", id="list-item")
    ]
)
def test_extract_cards_different_tag_types(tag_name):
    """Verify extraction regardless of the HTML tag name."""

    html = f"""
    <{tag_name} data-testid="l-card" id="101">
        iPhone 14
    </{tag_name}>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert len(result) == 1

    assert isinstance(result[0], Tag)

    assert result[0].name == tag_name

    assert result[0].get("id") == "101"

def test_extract_cards_additional_attributes():
    """Verify extraction of cards with additional attributes."""

    html = """
    <div
        data-testid="l-card"
        id="101"
        class="css-product-card"
        data-category="smartphones"
        data-position="1"
    >
        iPhone 14
    </div>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert len(result) == 1

    card = result[0]

    assert card.get("id") == "101"

    assert card.get("data-testid") == "l-card"

    assert card.get("class") == [
        "css-product-card"
    ]

    assert card.get("data-category") == "smartphones"

    assert card.get("data-position") == "1"

def test_extract_cards_nested_containers():
    """Verify extraction from nested HTML containers."""

    html = """
    <html>
        <body>
            <main>
                <section>
                    <div class="products">

                        <div data-testid="l-card" id="101">
                            iPhone 13
                        </div>

                        <div class="wrapper">

                            <article>

                                <div data-testid="l-card" id="102">
                                    iPhone 14
                                </div>

                            </article>

                        </div>

                    </div>
                </section>
            </main>
        </body>
    </html>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert len(result) == 2

    assert [card.get("id") for card in result] == [
        "101",
        "102"
    ]

def test_extract_cards_empty_card():
    """Verify extraction of an empty advertisement card."""

    html = """
    <div data-testid="l-card" id="101"></div>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    assert len(result) == 1

    assert isinstance(result[0], Tag)

    assert result[0].get("id") == "101"

    assert result[0].get_text(strip=True) == ""

    assert result[0].contents == []

def test_extract_cards_preserves_document_order():
    """Verify preservation of the original document order."""

    html = """
    <div data-testid="l-card" id="305">
        iPhone 15
    </div>

    <div data-testid="l-card" id="101">
        iPhone 11
    </div>

    <div data-testid="l-card" id="204">
        iPhone 13
    </div>

    <div data-testid="l-card" id="102">
        iPhone 12
    </div>
    """

    soup = create_soup(html)

    result = extract_cards(soup)

    actual_ids = [
        card.get("id")
        for card in result
    ]

    expected_ids = [
        "305",
        "101",
        "204",
        "102"
    ]

    assert len(result) == 4

    assert actual_ids == expected_ids

def test_extract_cards_input_immutability():
    """Verify that extraction does not modify the soup object."""

    html = """
    <html>
        <body>
            <div data-testid="l-card" id="101">
                iPhone 13
            </div>

            <div data-testid="banner">
                Advertisement
            </div>

            <div data-testid="l-card" id="102">
                iPhone 14
            </div>
        </body>
    </html>
    """

    soup = create_soup(html)

    original_html = str(soup)

    original_tags_count = len(
        soup.find_all(True)
    )

    result = extract_cards(soup)

    assert len(result) == 2

    assert str(soup) == original_html

    assert len(soup.find_all(True)) == (
        original_tags_count
    )

def test_extract_cards_deterministic_results():
    """Verify identical results for repeated extraction."""

    html = """
    <div data-testid="l-card" id="101">
        iPhone 13
    </div>

    <div data-testid="l-card" id="102">
        iPhone 14
    </div>
    """

    soup = create_soup(html)

    first_result = extract_cards(soup)

    second_result = extract_cards(soup)

    third_result = extract_cards(soup)

    assert len(first_result) == 2

    assert first_result == second_result

    assert second_result == third_result

    assert first_result is not second_result

    assert second_result is not third_result

    assert first_result[0] is second_result[0]

    assert first_result[1] is second_result[1]

def test_extract_text_simple_text():
    """Verify extraction of plain text from an HTML element."""

    html = """
    <div data-testid="l-card">
        <h4>iPhone 14</h4>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert isinstance(result, str)

    assert result == "iPhone 14"

def test_extract_text_product_title():
    """Verify extraction of a product title."""

    html = """
    <div data-testid="l-card">

        <div data-testid="ad-card-title">
            <h4>iPhone 14 Pro 256GB</h4>

            <p data-testid="ad-price">
                25 000 грн.
            </p>
        </div>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(
        card,
        '[data-testid="ad-card-title"] h4'
    )

    assert result == "iPhone 14 Pro 256GB"

    assert "25 000" not in result

    assert "грн." not in result

def test_extract_text_product_price():
    """Verify extraction of the raw product price."""

    html = """
    <div data-testid="l-card">

        <h4>iPhone 14</h4>

        <p data-testid="ad-price">
            15 000 грн. Договірна
        </p>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(
        card,
        '[data-testid="ad-price"]'
    )

    assert result == "15 000 грн. Договірна"

    assert "iPhone" not in result

def test_extract_text_location_and_date():
    """Verify extraction of location and publication date."""

    html = """
    <div data-testid="l-card">

        <p data-testid="location-date">
            Чернівці - Сьогодні о 13:39
        </p>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(
        card,
        '[data-testid="location-date"]'
    )

    assert result == (
        "Чернівці - Сьогодні о 13:39"
    )

@pytest.mark.parametrize(
    "selector",
    [
        pytest.param(
            "h5",
            id="missing-tag"
        ),
        pytest.param(
            ".missing-class",
            id="missing-class"
        ),
        pytest.param(
            "#missing-id",
            id="missing-id"
        ),
        pytest.param(
            '[data-testid="ad-price"]',
            id="missing-price"
        ),
        pytest.param(
            '[data-testid="location-date"]',
            id="missing-location-date"
        )
    ]
)
def test_extract_text_missing_element(selector):
    """Verify behavior when the target element is missing."""

    html = """
    <div data-testid="l-card">

        <h4>iPhone 14</h4>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, selector)

    assert result is None

def test_extract_text_empty_element():
    """Verify behavior for an empty HTML element."""

    html = """
    <div data-testid="l-card">

        <h4></h4>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert card.select_one("h4") is not None

    assert result is None

@pytest.mark.parametrize(
    "content",
    [
        pytest.param(" ", id="single-space"),
        pytest.param("     ", id="multiple-spaces"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param("\u00a0", id="non-breaking-space"),
        pytest.param(" \n\t ", id="mixed-whitespace")
    ]
)
def test_extract_text_whitespace_only(content):
    """Verify rejection of whitespace-only text."""

    html = f"""
    <div data-testid="l-card">
        <h4>{content}</h4>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert result is None

@pytest.mark.parametrize(
    "content",
    [
        pytest.param(
            " iPhone 14",
            id="leading-space"
        ),
        pytest.param(
            "iPhone 14 ",
            id="trailing-space"
        ),
        pytest.param(
            "   iPhone 14   ",
            id="surrounding-spaces"
        ),
        pytest.param(
            "\n iPhone 14 \n",
            id="surrounding-newlines"
        ),
        pytest.param(
            "\t iPhone 14 \t",
            id="surrounding-tabs"
        )
    ]
)
def test_extract_text_strips_whitespace(content):
    """Verify removal of surrounding whitespace."""

    html = f"""
    <div data-testid="l-card">
        <h4>{content}</h4>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert result == "iPhone 14"

@pytest.mark.parametrize(
    "content, expected",
    [
        pytest.param(
            "iPhone <b>14</b>",
            "iPhone 14",
            id="bold-tag"
        ),
        pytest.param(
            "<span>iPhone</span><span>14</span>",
            "iPhone 14",
            id="adjacent-spans"
        ),
        pytest.param(
            "iPhone <strong>14</strong> Pro",
            "iPhone 14 Pro",
            id="mixed-text-and-tags"
        ),
        pytest.param(
            "<span>iPhone <b>14</b></span><i>Pro</i>",
            "iPhone 14 Pro",
            id="nested-tags"
        )
    ]
)
def test_extract_text_nested_elements(
    content,
    expected
):
    """Verify text extraction from nested HTML elements."""

    html = f"""
    <div data-testid="l-card">
        <h4>{content}</h4>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert result == expected

def test_extract_text_preserves_internal_whitespace():
    """Verify preservation of whitespace inside text fragments."""

    html = """
    <div data-testid="l-card">
        <h4>   iPhone    14   Pro   </h4>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert result == "iPhone    14   Pro"

@pytest.mark.parametrize(
    "content, expected",
    [
        pytest.param(
            "Чернівці",
            "Чернівці",
            id="ukrainian-city"
        ),
        pytest.param(
            "Вживане — гарний стан",
            "Вживане — гарний стан",
            id="ukrainian-description"
        ),
        pytest.param(
            "12 500 ₴",
            "12 500 ₴",
            id="currency-symbol"
        ),
        pytest.param(
            "iPhone 14 📱",
            "iPhone 14 📱",
            id="emoji"
        ),
        pytest.param(
            "12&nbsp;500 грн.",
            "12\u00a0500 грн.",
            id="html-entity"
        )
    ]
)
def test_extract_text_unicode_content(
    content,
    expected
):
    """Verify preservation of Unicode text and HTML entities."""

    html = f"""
    <div data-testid="l-card">
        <p>{content}</p>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "p")

    assert result == expected

def test_extract_text_first_matching_element():
    """Verify extraction from the first matching element."""

    html = """
    <div data-testid="l-card">

        <h4>iPhone 13</h4>

        <h4>iPhone 14</h4>

        <h4>iPhone 15</h4>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "h4")

    assert len(card.select("h4")) == 3

    assert result == "iPhone 13"

def test_extract_text_card_scope():
    """Verify that extraction is restricted to the given card."""

    html = """
    <html>
        <body>

            <div data-testid="l-card" id="101">
                <h4>iPhone 13</h4>
            </div>

            <div data-testid="l-card" id="102">
                <h4>iPhone 14</h4>

                <p data-testid="ad-price">
                    15 000 грн.
                </p>
            </div>

        </body>
    </html>
    """

    soup = create_soup(html)

    cards = extract_cards(soup)

    first_card = cards[0]

    second_card = cards[1]

    first_price = extract_text(
        first_card,
        '[data-testid="ad-price"]'
    )

    second_price = extract_text(
        second_card,
        '[data-testid="ad-price"]'
    )

    assert first_price is None

    assert second_price == "15 000 грн."

def test_extract_text_zero_value():
    """Verify that textual zero is not treated as missing."""

    html = """
    <div data-testid="l-card">
        <span>0</span>
    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = extract_text(card, "span")

    assert result == "0"

    assert isinstance(result, str)

    assert result is not None

def test_extract_text_input_immutability():
    """Verify that text extraction does not modify the card."""

    html = """
    <div data-testid="l-card" id="101">

        <h4>iPhone <b>14</b> Pro</h4>

        <p data-testid="ad-price">
            25 000 грн.
        </p>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    original_html = str(card)

    original_soup = str(soup)

    result = extract_text(card, "h4")

    assert result == "iPhone 14 Pro"

    assert str(card) == original_html

    assert str(soup) == original_soup

def test_extract_text_deterministic_results():
    """Verify identical results for repeated text extraction."""

    html = """
    <div data-testid="l-card">

        <h4>iPhone 15 Pro Max</h4>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    first_result = extract_text(card, "h4")

    second_result = extract_text(card, "h4")

    third_result = extract_text(card, "h4")

    assert first_result == "iPhone 15 Pro Max"

    assert first_result == second_result

    assert second_result == third_result

def test_normalize_url_absolute_url():
    """Verify normalization of an absolute URL."""

    url = (
        "https://www.olx.ua/d/uk/obyavlenie/"
        "iphone-14.html"
    )

    result = normalize_url(url)

    assert isinstance(result, str)

    assert result == url

def test_normalize_url_relative_url():
    """Verify conversion of a relative URL to an absolute URL."""

    url = "/d/uk/obyavlenie/iphone-14.html"

    result = normalize_url(url)

    assert result == (
        "https://www.olx.ua/d/uk/obyavlenie/"
        "iphone-14.html"
    )

def test_normalize_url_relative_without_slash():
    """Verify normalization of a relative URL without a leading slash."""

    url = "d/uk/obyavlenie/iphone-14.html"

    result = normalize_url(url)

    assert result == (
        "https://www.olx.ua/d/uk/obyavlenie/"
        "iphone-14.html"
    )

def test_normalize_url_protocol_relative():
    """Verify normalization of a protocol-relative URL."""

    url = "//www.olx.ua/d/uk/iphone-14.html"

    result = normalize_url(url)

    assert result == (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

@pytest.mark.parametrize(
    "query",
    [
        pytest.param(
            "?reason=search",
            id="single-parameter"
        ),
        pytest.param(
            "?reason=search&position=1",
            id="multiple-parameters"
        ),
        pytest.param(
            "?utm_source=google&utm_medium=cpc",
            id="tracking-parameters"
        ),
        pytest.param(
            "?page=2&sort=price",
            id="page-and-sort"
        ),
        pytest.param(
            "?",
            id="empty-query"
        )
    ]
)
def test_normalize_url_removes_query(query):
    """Verify removal of URL query parameters."""

    base_url = (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

    url = base_url + query

    result = normalize_url(url)

    assert result == base_url

    assert urlsplit(result).query == ""

@pytest.mark.parametrize(
    "fragment",
    [
        pytest.param(
            "#details",
            id="details"
        ),
        pytest.param(
            "#description",
            id="description"
        ),
        pytest.param(
            "#photos",
            id="photos"
        ),
        pytest.param(
            "#",
            id="empty-fragment"
        )
    ]
)
def test_normalize_url_removes_fragment(fragment):
    """Verify removal of URL fragments."""

    base_url = (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

    url = base_url + fragment

    result = normalize_url(url)

    assert result == base_url

    assert urlsplit(result).fragment == ""

@pytest.mark.parametrize(
    "suffix",
    [
        pytest.param(
            "?reason=search#details",
            id="query-and-details"
        ),
        pytest.param(
            "?page=2&sort=price#photos",
            id="multiple-query-and-fragment"
        ),
        pytest.param(
            "?utm_source=google#description",
            id="tracking-and-description"
        ),
        pytest.param(
            "?#",
            id="empty-query-and-fragment"
        )
    ]
)
def test_normalize_url_removes_query_and_fragment(
    suffix
):
    """Verify simultaneous removal of query and fragment."""

    base_url = (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

    result = normalize_url(
        base_url + suffix
    )

    assert result == base_url

    parts = urlsplit(result)

    assert parts.query == ""

    assert parts.fragment == ""

@pytest.mark.parametrize(
    "url",
    [
        pytest.param(
            " /d/uk/iphone-14.html",
            id="leading-space"
        ),
        pytest.param(
            "/d/uk/iphone-14.html ",
            id="trailing-space"
        ),
        pytest.param(
            "   /d/uk/iphone-14.html   ",
            id="surrounding-spaces"
        ),
        pytest.param(
            "\n/d/uk/iphone-14.html\n",
            id="surrounding-newlines"
        ),
        pytest.param(
            "\t/d/uk/iphone-14.html\t",
            id="surrounding-tabs"
        )
    ]
)
def test_normalize_url_strips_whitespace(url):
    """Verify removal of surrounding whitespace."""

    result = normalize_url(url)

    assert result == (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

@pytest.mark.parametrize(
    "url",
    [
        pytest.param(None, id="none"),
        pytest.param("", id="empty-string"),
        pytest.param(" ", id="single-space"),
        pytest.param("     ", id="multiple-spaces"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param("\u00a0", id="non-breaking-space"),
        pytest.param(" \n\t ", id="mixed-whitespace")
    ]
)
def test_normalize_url_missing_values(url):
    """Verify handling of missing and empty URLs."""

    result = normalize_url(url)

    assert result is None

@pytest.mark.parametrize(
    "path",
    [
        pytest.param(
            "/d/uk/iphone%2014.html",
            id="encoded-space"
        ),
        pytest.param(
            "/d/uk/iphone%2B14.html",
            id="encoded-plus"
        ),
        pytest.param(
            "/d/uk/iphone%23pro.html",
            id="encoded-hash"
        ),
        pytest.param(
            "/d/uk/iphone%3Fpro.html",
            id="encoded-question-mark"
        )
    ]
)
def test_normalize_url_preserves_encoded_characters(
    path
):
    """Verify preservation of percent-encoded URL characters."""

    url = path + "?reason=search#details"

    result = normalize_url(url)

    assert result == (
        "https://www.olx.ua" + path
    )

    assert urlsplit(result).path == path

def test_normalize_url_preserves_scheme_and_domain():
    """Verify preservation of the original scheme and domain."""

    url = (
        "http://example.com/iphone-14.html"
        "?reason=search#details"
    )

    result = normalize_url(url)

    assert result == (
        "http://example.com/iphone-14.html"
    )

    parts = urlsplit(result)

    assert parts.scheme == "http"

    assert parts.netloc == "example.com"

def test_normalize_url_equivalent_urls():
    """Verify normalization of equivalent advertisement URLs."""

    urls = [
        "/d/uk/iphone-14.html",

        "https://www.olx.ua/d/uk/iphone-14.html",

        "/d/uk/iphone-14.html?reason=search",

        "https://www.olx.ua/d/uk/iphone-14.html#photos",

        " /d/uk/iphone-14.html?position=1#details "
    ]

    normalized_urls = [
        normalize_url(url)
        for url in urls
    ]

    expected = (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

    assert len(normalized_urls) == 5

    assert all(
        url == expected
        for url in normalized_urls
    )

    assert len(set(normalized_urls)) == 1

def test_normalize_url_distinct_advertisements():
    """Verify that distinct advertisements remain distinguishable."""

    urls = [
        "/d/uk/iphone-13-ID101.html?reason=search",

        "/d/uk/iphone-14-ID102.html?reason=search",

        "/d/uk/iphone-15-ID103.html?reason=search"
    ]

    normalized_urls = [
        normalize_url(url)
        for url in urls
    ]

    assert len(normalized_urls) == 3

    assert len(set(normalized_urls)) == 3

    assert normalized_urls == [
        "https://www.olx.ua/d/uk/iphone-13-ID101.html",
        "https://www.olx.ua/d/uk/iphone-14-ID102.html",
        "https://www.olx.ua/d/uk/iphone-15-ID103.html"
    ]

def test_normalize_url_idempotence():
    """Verify that repeated normalization does not change the result."""

    url = (
        " /d/uk/iphone-14.html"
        "?reason=search#details "
    )

    first_result = normalize_url(url)

    second_result = normalize_url(
        first_result
    )

    third_result = normalize_url(
        second_result
    )

    assert first_result == (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

    assert first_result == second_result

    assert second_result == third_result

def test_normalize_url_deterministic_results():
    """Verify identical results for identical input URLs."""

    url = (
        "/d/uk/iphone-14.html"
        "?reason=search#details"
    )

    first_result = normalize_url(url)

    second_result = normalize_url(url)

    third_result = normalize_url(url)

    assert first_result == (
        "https://www.olx.ua/d/uk/iphone-14.html"
    )

    assert first_result == second_result

    assert second_result == third_result

@pytest.fixture
def sample_ad_card():
    """Return a complete synthetic advertisement card."""

    html = """
    <div data-testid="l-card" id="101">

        <a data-testid="card-title-link"
           href="/d/uk/iphone-14-ID101.html?reason=search#details">

            <div data-testid="ad-card-title">

                <h4>iPhone 14 Pro 256GB</h4>

                <p data-testid="ad-price">
                    25 000 грн.
                </p>

            </div>

        </a>

        <span>Вживане</span>

        <p data-testid="location-date">
            Чернівці - Сьогодні о 13:39
        </p>

        <span data-testid="card-delivery-badge">
            OLX Доставка
        </span>

    </div>
    """

    soup = create_soup(html)

    return extract_cards(soup)[0]

def test_parse_card_complete_card(sample_ad_card):
    """Verify parsing of a complete advertisement card."""

    result = parse_card(sample_ad_card)

    expected = {
        "ad_id": "101",
        "title": "iPhone 14 Pro 256GB",
        "price_raw": "25 000 грн.",
        "location_date_raw": (
            "Чернівці - Сьогодні о 13:39"
        ),
        "url": (
            "https://www.olx.ua/d/uk/"
            "iphone-14-ID101.html"
        ),
        "delivery_available": True,
        "raw_text": (
            "iPhone 14 Pro 256GB | "
            "25 000 грн. | "
            "Вживане | "
            "Чернівці - Сьогодні о 13:39 | "
            "OLX Доставка"
        )
    }

    assert result == expected

def test_parse_card_output_schema(sample_ad_card):
    """Verify the exact output dictionary schema."""

    result = parse_card(sample_ad_card)

    expected_fields = {
        "ad_id",
        "title",
        "price_raw",
        "location_date_raw",
        "url",
        "delivery_available",
        "raw_text"
    }

    assert isinstance(result, dict)

    assert len(result) == 7

    assert set(result.keys()) == expected_fields

def test_parse_card_output_types(sample_ad_card):
    """Verify output data types for a complete card."""

    result = parse_card(sample_ad_card)

    assert isinstance(result["ad_id"], str)

    assert isinstance(result["title"], str)

    assert isinstance(result["price_raw"], str)

    assert isinstance(result["location_date_raw"], str)

    assert isinstance(result["url"], str)

    assert isinstance(result["delivery_available"], bool)

    assert isinstance(result["raw_text"], str)

def test_parse_card_missing_ad_id(sample_ad_card):
    """Verify handling of a missing advertisement ID."""

    del sample_ad_card["id"]

    result = parse_card(sample_ad_card)

    assert result["ad_id"] is None

    assert result["title"] == "iPhone 14 Pro 256GB"

    assert len(result) == 7

@pytest.mark.parametrize(
    "ad_id",
    [
        pytest.param(
            "928976501",
            id="numeric-id"
        ),
        pytest.param(
            "000101",
            id="leading-zeros"
        ),
        pytest.param(
            "ID-101",
            id="alphanumeric-id"
        )
    ]
)
def test_parse_card_preserves_ad_id(
    sample_ad_card,
    ad_id
):
    """Verify preservation of the original advertisement ID."""

    sample_ad_card["id"] = ad_id

    result = parse_card(sample_ad_card)

    assert result["ad_id"] == ad_id

    assert isinstance(result["ad_id"], str)

@pytest.mark.parametrize(
    "selector, field",
    [
        pytest.param(
            '[data-testid="ad-card-title"] h4',
            "title",
            id="missing-title"
        ),
        pytest.param(
            '[data-testid="ad-price"]',
            "price_raw",
            id="missing-price"
        ),
        pytest.param(
            '[data-testid="location-date"]',
            "location_date_raw",
            id="missing-location-date"
        )
    ]
)
def test_parse_card_missing_text_field(
    sample_ad_card,
    selector,
    field
):
    """Verify handling of missing HTML elements."""

    element = sample_ad_card.select_one(selector)

    assert element is not None

    element.decompose()

    result = parse_card(sample_ad_card)

    assert result[field] is None

    assert result["ad_id"] == "101"

    assert len(result) == 7

@pytest.mark.parametrize(
    "selector, field",
    [
        pytest.param(
            '[data-testid="ad-card-title"] h4',
            "title",
            id="empty-title"
        ),
        pytest.param(
            '[data-testid="ad-price"]',
            "price_raw",
            id="empty-price"
        ),
        pytest.param(
            '[data-testid="location-date"]',
            "location_date_raw",
            id="empty-location-date"
        )
    ]
)
def test_parse_card_empty_text_field(
    sample_ad_card,
    selector,
    field
):
    """Verify handling of empty HTML elements."""

    element = sample_ad_card.select_one(selector)

    assert element is not None

    element.clear()

    result = parse_card(sample_ad_card)

    assert sample_ad_card.select_one(selector) is not None

    assert result[field] is None

    assert len(result) == 7

def test_parse_card_title_excludes_price(sample_ad_card):
    """Verify that the product title does not include its price."""

    result = parse_card(sample_ad_card)

    assert result["title"] == "iPhone 14 Pro 256GB"

    assert result["price_raw"] == "25 000 грн."

    assert result["price_raw"] not in result["title"]

    assert "грн." not in result["title"]

@pytest.mark.parametrize(
    "price_raw",
    [
        pytest.param(
            "25 000 грн.",
            id="fixed-price"
        ),
        pytest.param(
            "15 000 грн. Договірна",
            id="negotiable-price"
        ),
        pytest.param(
            "Обмін",
            id="exchange"
        ),
        pytest.param(
            "12\u00a0500 грн.",
            id="non-breaking-space"
        )
    ]
)
def test_parse_card_preserves_price(
    sample_ad_card,
    price_raw
):
    """Verify preservation of different raw price formats."""

    price_element = sample_ad_card.select_one(
        '[data-testid="ad-price"]'
    )

    price_element.string = price_raw

    result = parse_card(sample_ad_card)

    assert result["price_raw"] == price_raw

    assert isinstance(result["price_raw"], str)

@pytest.mark.parametrize(
    "location_date",
    [
        pytest.param(
            "Чернівці - Сьогодні о 13:39",
            id="today"
        ),
        pytest.param(
            "Луцьк - Вчора о 10:59",
            id="yesterday"
        ),
        pytest.param(
            "Харків, Холодногірський - 01 жовтня 2026 р.",
            id="district-and-date"
        ),
        pytest.param(
            "Миколаїв, Центральний - Сьогодні о 07:28",
            id="district-and-time"
        )
    ]
)
def test_parse_card_preserves_location_date(
    sample_ad_card,
    location_date
):
    """Verify preservation of location and date formats."""

    element = sample_ad_card.select_one(
        '[data-testid="location-date"]'
    )

    element.string = location_date

    result = parse_card(sample_ad_card)

    assert result["location_date_raw"] == location_date

@pytest.mark.parametrize(
    "href",
    [
        pytest.param(
            "/d/uk/iphone-14-ID101.html",
            id="relative-url"
        ),
        pytest.param(
            "https://www.olx.ua/d/uk/iphone-14-ID101.html",
            id="absolute-url"
        ),
        pytest.param(
            "/d/uk/iphone-14-ID101.html?reason=search",
            id="url-with-query"
        ),
        pytest.param(
            " /d/uk/iphone-14-ID101.html?reason=search#details ",
            id="url-with-whitespace-query-fragment"
        )
    ]
)
def test_parse_card_normalizes_url(
    sample_ad_card,
    href
):
    """Verify normalization of advertisement links."""

    link = sample_ad_card.select_one(
        '[data-testid="card-title-link"]'
    )

    link["href"] = href

    result = parse_card(sample_ad_card)

    assert result["url"] == (
        "https://www.olx.ua/d/uk/iphone-14-ID101.html"
    )

    assert urlsplit(result["url"]).query == ""

    assert urlsplit(result["url"]).fragment == ""

@pytest.mark.parametrize(
    "link_state",
    [
        pytest.param(
            "missing-link",
            id="missing-link-element"
        ),
        pytest.param(
            "missing-href",
            id="missing-href-attribute"
        ),
        pytest.param(
            "",
            id="empty-href"
        ),
        pytest.param(
            "   ",
            id="whitespace-href"
        ),
        pytest.param(
            "\n\t",
            id="mixed-whitespace-href"
        )
    ]
)
def test_parse_card_missing_url(
    sample_ad_card,
    link_state
):
    """Verify handling of missing or empty advertisement links."""

    link = sample_ad_card.select_one(
        '[data-testid="card-title-link"]'
    )

    assert link is not None

    if link_state == "missing-link":

        link.unwrap()

    elif link_state == "missing-href":

        del link["href"]

    else:

        link["href"] = link_state

    result = parse_card(sample_ad_card)

    assert result["url"] is None

    assert result["ad_id"] == "101"

    assert result["title"] == "iPhone 14 Pro 256GB"

    assert len(result) == 7

@pytest.mark.parametrize(
    "badge_state, expected",
    [
        pytest.param(
            "present",
            True,
            id="delivery-available"
        ),
        pytest.param(
            "missing",
            False,
            id="delivery-not-available"
        ),
        pytest.param(
            "empty",
            True,
            id="empty-delivery-badge"
        ),
        pytest.param(
            "different-selector",
            False,
            id="unrelated-badge"
        )
    ]
)
def test_parse_card_delivery_available(
    sample_ad_card,
    badge_state,
    expected
):
    """Verify detection of the delivery badge."""

    badge = sample_ad_card.select_one(
        '[data-testid="card-delivery-badge"]'
    )

    assert badge is not None

    if badge_state == "missing":

        badge.decompose()

    elif badge_state == "empty":

        badge.clear()

    elif badge_state == "different-selector":

        badge["data-testid"] = "other-badge"

    result = parse_card(sample_ad_card)

    assert result["delivery_available"] is expected

    assert isinstance(
        result["delivery_available"],
        bool
    )

def test_parse_card_raw_text():
    """Verify extraction of all raw textual fragments."""

    html = """
    <div data-testid="l-card" id="102">

        <div data-testid="ad-card-title">
            <h4>iPhone <b>14</b> Pro</h4>
        </div>

        <p data-testid="ad-price">
            15 000 грн.
        </p>

        <span>Вживане</span>

        <span>256GB</span>

        <p data-testid="location-date">
            Чернівці - Сьогодні о 10:30
        </p>

    </div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = parse_card(card)

    expected_fragments = [
        "iPhone",
        "14",
        "Pro",
        "15 000 грн.",
        "Вживане",
        "256GB",
        "Чернівці - Сьогодні о 10:30"
    ]

    assert result["raw_text"] == (
        " | ".join(expected_fragments)
    )

    assert result["raw_text"].split(
        " | "
    ) == expected_fragments

    assert result["title"] == "iPhone 14 Pro"

def test_parse_card_empty_card():
    """Verify parsing of a completely empty advertisement card."""

    html = """
    <div data-testid="l-card"></div>
    """

    soup = create_soup(html)

    card = extract_cards(soup)[0]

    result = parse_card(card)

    expected = {
        "ad_id": None,
        "title": None,
        "price_raw": None,
        "location_date_raw": None,
        "url": None,
        "delivery_available": False,
        "raw_text": ""
    }

    assert result == expected

def test_parse_card_independent_cards():
    """Verify independent parsing of multiple advertisements."""

    html = """
    <html>
        <body>

            <div data-testid="l-card" id="101">

                <div data-testid="ad-card-title">
                    <h4>iPhone 13</h4>
                </div>

                <p data-testid="ad-price">
                    10 000 грн.
                </p>

                <a data-testid="card-title-link"
                   href="/iphone-13-ID101.html">
                </a>

                <span data-testid="card-delivery-badge">
                    OLX Доставка
                </span>

            </div>

            <div data-testid="l-card" id="102">

                <div data-testid="ad-card-title">
                    <h4>iPhone 15</h4>
                </div>

                <a data-testid="card-title-link"
                   href="/iphone-15-ID102.html">
                </a>

            </div>

        </body>
    </html>
    """

    soup = create_soup(html)

    cards = extract_cards(soup)

    assert len(cards) == 2

    first_result = parse_card(cards[0])

    second_result = parse_card(cards[1])

    assert first_result["ad_id"] == "101"

    assert first_result["title"] == "iPhone 13"

    assert first_result["price_raw"] == "10 000 грн."

    assert first_result["delivery_available"] is True

    assert second_result["ad_id"] == "102"

    assert second_result["title"] == "iPhone 15"

    assert second_result["price_raw"] is None

    assert second_result["delivery_available"] is False

    assert first_result["url"] != second_result["url"]

    assert "iPhone 15" not in first_result["raw_text"]

    assert "iPhone 13" not in second_result["raw_text"]

def test_parse_card_input_immutability(sample_ad_card):
    """Verify that parsing does not modify the input card."""

    original_html = str(sample_ad_card)

    original_attributes = deepcopy(
        sample_ad_card.attrs
    )

    result = parse_card(sample_ad_card)

    assert result["ad_id"] == "101"

    assert str(sample_ad_card) == original_html

    assert sample_ad_card.attrs == original_attributes

def test_parse_card_deterministic_results(sample_ad_card):
    """Verify identical results for repeated card parsing."""

    first_result = parse_card(sample_ad_card)

    second_result = parse_card(sample_ad_card)

    third_result = parse_card(sample_ad_card)

    assert first_result == second_result

    assert second_result == third_result

    assert first_result["ad_id"] == "101"

    assert first_result["title"] == "iPhone 14 Pro 256GB"

def test_parse_card_independent_output_objects(
    sample_ad_card
):
    """Verify that each call returns an independent dictionary."""

    first_result = parse_card(sample_ad_card)

    second_result = parse_card(sample_ad_card)

    assert first_result == second_result

    assert first_result is not second_result

    first_result["title"] = "Modified title"

    first_result["price_raw"] = "0 грн."

    assert second_result["title"] == (
        "iPhone 14 Pro 256GB"
    )

    assert second_result["price_raw"] == (
        "25 000 грн."
    )

    third_result = parse_card(sample_ad_card)

    assert third_result == second_result

def test_build_offer_index_single_offer():
    """Verify index creation for a single offer."""

    offer = {
        "@type": "Offer",
        "url": "https://www.olx.ua/iphone-14.html",
        "name": "iPhone 14",
        "price": 15000,
        "priceCurrency": "UAH"
    }

    result = build_offer_index([offer])

    expected = {
        "https://www.olx.ua/iphone-14.html": offer
    }

    assert isinstance(result, dict)

    assert len(result) == 1

    assert result == expected

def test_build_offer_index_multiple_offers():
    """Verify indexing of multiple unique offers."""

    offers = [
        {
            "url": "/iphone-13.html",
            "name": "iPhone 13",
            "price": 10000
        },
        {
            "url": "/iphone-14.html",
            "name": "iPhone 14",
            "price": 15000
        },
        {
            "url": "/iphone-15.html",
            "name": "iPhone 15",
            "price": 20000
        }
    ]

    result = build_offer_index(offers)

    assert len(result) == 3

    assert result == {
        "https://www.olx.ua/iphone-13.html": offers[0],
        "https://www.olx.ua/iphone-14.html": offers[1],
        "https://www.olx.ua/iphone-15.html": offers[2]
    }

def test_build_offer_index_empty_input():
    """Verify handling of an empty offer list."""

    result = build_offer_index([])

    assert isinstance(result, dict)

    assert result == {}

    assert len(result) == 0

def test_build_offer_index_missing_url_key():
    """Verify skipping an offer without a URL key."""

    offers = [
        {
            "name": "iPhone 14",
            "price": 15000
        }
    ]

    result = build_offer_index(offers)

    assert result == {}

@pytest.mark.parametrize(
    "url",
    [
        pytest.param(None, id="none"),
        pytest.param("", id="empty-string"),
        pytest.param(" ", id="single-space"),
        pytest.param("    ", id="multiple-spaces"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param("\u00a0", id="non-breaking-space"),
        pytest.param(" \n\t ", id="mixed-whitespace")
    ]
)
def test_build_offer_index_empty_url(url):
    """Verify skipping offers with empty URLs."""

    offers = [
        {
            "url": url,
            "name": "iPhone 14",
            "price": 15000
        }
    ]

    result = build_offer_index(offers)

    assert result == {}

@pytest.mark.parametrize(
    "url",
    [
        pytest.param(
            "/iphone-14.html",
            id="relative-url"
        ),
        pytest.param(
            "https://www.olx.ua/iphone-14.html",
            id="absolute-url"
        ),
        pytest.param(
            "//www.olx.ua/iphone-14.html",
            id="protocol-relative-url"
        ),
        pytest.param(
            "/iphone-14.html?reason=search",
            id="url-with-query"
        ),
        pytest.param(
            "/iphone-14.html#photos",
            id="url-with-fragment"
        ),
        pytest.param(
            " /iphone-14.html?reason=search#photos ",
            id="url-with-whitespace-query-fragment"
        )
    ]
)
def test_build_offer_index_normalized_keys(url):
    """Verify that index keys contain normalized URLs."""

    offer = {
        "url": url,
        "name": "iPhone 14",
        "price": 15000
    }

    result = build_offer_index([offer])

    expected_key = (
        "https://www.olx.ua/iphone-14.html"
    )

    assert list(result.keys()) == [expected_key]

    assert result[expected_key] == offer

    assert result[expected_key]["url"] == url

def test_build_offer_index_duplicate_urls():
    """Verify removal of duplicate index keys."""

    first_offer = {
        "url": "/iphone-14.html",
        "price": 15000
    }

    second_offer = {
        "url": "/iphone-14.html",
        "price": 15000
    }

    result = build_offer_index(
        [first_offer, second_offer]
    )

    expected_key = (
        "https://www.olx.ua/iphone-14.html"
    )

    assert len(result) == 1

    assert result == {
        expected_key: first_offer
    }

    assert result[expected_key] is first_offer

@pytest.mark.parametrize(
    "duplicate_url",
    [
        pytest.param(
            "https://www.olx.ua/iphone-14.html",
            id="absolute-url"
        ),
        pytest.param(
            "/iphone-14.html?reason=search",
            id="query-parameter"
        ),
        pytest.param(
            "/iphone-14.html#photos",
            id="fragment"
        ),
        pytest.param(
            "//www.olx.ua/iphone-14.html",
            id="protocol-relative"
        ),
        pytest.param(
            " /iphone-14.html?position=1#details ",
            id="whitespace-query-fragment"
        )
    ]
)
def test_build_offer_index_equivalent_urls(
    duplicate_url
):
    """Verify detection of equivalent advertisement URLs."""

    first_offer = {
        "url": "/iphone-14.html",
        "price": 15000
    }

    second_offer = {
        "url": duplicate_url,
        "price": 16000
    }

    result = build_offer_index(
        [first_offer, second_offer]
    )

    expected_key = (
        "https://www.olx.ua/iphone-14.html"
    )

    assert len(result) == 1

    assert result[expected_key] == first_offer

    assert result[expected_key]["price"] == 15000

def test_build_offer_index_first_offer_wins():
    """Verify the first-wins duplicate handling policy."""

    offers = [
        {
            "url": "/iphone-14.html",
            "name": "First offer",
            "price": 15000
        },
        {
            "url": "/iphone-14.html",
            "name": "Second offer",
            "price": 17000
        },
        {
            "url": "/iphone-14.html",
            "name": "Third offer",
            "price": 19000
        }
    ]

    result = build_offer_index(offers)

    key = "https://www.olx.ua/iphone-14.html"

    assert len(result) == 1

    assert result[key] is offers[0]

    assert result[key]["name"] == "First offer"

    assert result[key]["price"] == 15000

def test_build_offer_index_distinct_advertisements():
    """Verify that distinct advertisements remain separate."""

    offers = [
        {
            "url": "/iphone-14-ID101.html",
            "name": "iPhone 14",
            "price": 15000
        },
        {
            "url": "/iphone-14-ID102.html",
            "name": "iPhone 14",
            "price": 15000
        },
        {
            "url": "/iphone-14-ID103.html",
            "name": "iPhone 14",
            "price": 15000
        }
    ]

    result = build_offer_index(offers)

    assert len(result) == 3

    assert set(result.keys()) == {
        "https://www.olx.ua/iphone-14-ID101.html",
        "https://www.olx.ua/iphone-14-ID102.html",
        "https://www.olx.ua/iphone-14-ID103.html"
    }

@pytest.mark.parametrize(
    "extra_fields",
    [
        pytest.param(
            {},
            id="url-only"
        ),
        pytest.param(
            {"name": "iPhone 14"},
            id="name-only"
        ),
        pytest.param(
            {"price": None},
            id="missing-price"
        ),
        pytest.param(
            {
                "name": "iPhone 14",
                "price": 15000,
                "priceCurrency": "UAH",
                "image": ["https://example.com/photo.jpg"]
            },
            id="complete-offer"
        )
    ]
)
def test_build_offer_index_preserves_offer_fields(
    extra_fields
):
    """Verify indexing regardless of optional offer fields."""

    offer = {
        "url": "/iphone-14.html",
        **extra_fields
    }

    result = build_offer_index([offer])

    key = "https://www.olx.ua/iphone-14.html"

    assert len(result) == 1

    assert result[key] == offer

    assert set(result[key].keys()) == set(offer.keys())

def test_build_offer_index_mixed_offers():
    """Verify indexing of mixed valid and invalid offers."""

    offers = [
        {
            "name": "Missing URL"
        },
        {
            "url": "/iphone-13.html",
            "price": 10000
        },
        {
            "url": None,
            "price": 5000
        },
        {
            "url": "/iphone-14.html",
            "price": 15000
        },
        {
            "url": "/iphone-13.html?reason=search",
            "price": 12000
        },
        {
            "url": "   ",
            "price": 8000
        },
        {
            "url": "/iphone-15.html",
            "price": 20000
        }
    ]

    result = build_offer_index(offers)

    assert len(result) == 3

    assert result == {
        "https://www.olx.ua/iphone-13.html": offers[1],
        "https://www.olx.ua/iphone-14.html": offers[3],
        "https://www.olx.ua/iphone-15.html": offers[6]
    }

def test_build_offer_index_all_missing_urls():
    """Verify handling of offers without usable URLs."""

    offers = [
        {"name": "iPhone 13"},
        {"url": None},
        {"url": ""},
        {"url": "   "},
        {"url": "\n\t"}
    ]

    result = build_offer_index(offers)

    assert result == {}

    assert isinstance(result, dict)

def test_build_offer_index_preserves_order():
    """Verify preservation of first insertion order."""

    offers = [
        {"url": "/iphone-15.html"},
        {"url": "/iphone-13.html"},
        {"url": "/iphone-15.html?reason=search"},
        {"url": "/iphone-14.html"}
    ]

    result = build_offer_index(offers)

    assert list(result.keys()) == [
        "https://www.olx.ua/iphone-15.html",
        "https://www.olx.ua/iphone-13.html",
        "https://www.olx.ua/iphone-14.html"
    ]

def test_build_offer_index_html_card_lookup(
    sample_ad_card
):
    """Verify lookup of JSON-LD data using a parsed HTML card."""

    offers = [
        {
            "url": (
                "https://www.olx.ua/d/uk/"
                "iphone-14-ID101.html"
            ),
            "name": "iPhone 14 Pro 256GB",
            "price": 25000,
            "priceCurrency": "UAH"
        },
        {
            "url": "/iphone-15-ID102.html",
            "name": "iPhone 15",
            "price": 30000
        }
    ]

    offer_index = build_offer_index(offers)

    card_data = parse_card(sample_ad_card)

    matched_offer = offer_index.get(
        card_data["url"]
    )

    assert matched_offer is not None

    assert matched_offer is offers[0]

    assert matched_offer["name"] == card_data["title"]

    assert matched_offer["price"] == 25000

    assert matched_offer["priceCurrency"] == "UAH"

def test_build_offer_index_input_immutability():
    """Verify that indexing does not modify input offers."""

    offers = [
        {
            "url": "/iphone-14.html?reason=search",
            "price": 15000,
            "areaServed": {
                "name": "Чернівці"
            },
            "image": [
                "https://example.com/photo1.jpg",
                "https://example.com/photo2.jpg"
            ]
        },
        {
            "url": "/iphone-14.html",
            "price": 16000
        },
        {
            "name": "Missing URL"
        }
    ]

    original_offers = deepcopy(offers)

    result = build_offer_index(offers)

    assert len(result) == 1

    assert offers == original_offers

    assert len(offers) == 3

def test_build_offer_index_deterministic_results():
    """Verify deterministic index creation."""

    offers = [
        {
            "url": "/iphone-13.html",
            "price": 10000
        },
        {
            "url": "/iphone-14.html",
            "price": 15000
        },
        {
            "url": "/iphone-13.html?reason=search",
            "price": 12000
        }
    ]

    first_result = build_offer_index(offers)

    second_result = build_offer_index(offers)

    third_result = build_offer_index(offers)

    assert first_result == second_result

    assert second_result == third_result

    assert len(first_result) == 2

    assert list(first_result.keys()) == list(
        second_result.keys()
    )

def test_build_offer_index_independent_output_objects():
    """Verify independent index dictionaries."""

    offers = [
        {
            "url": "/iphone-14.html",
            "price": 15000
        }
    ]

    first_result = build_offer_index(offers)

    second_result = build_offer_index(offers)

    key = "https://www.olx.ua/iphone-14.html"

    assert first_result == second_result

    assert first_result is not second_result

    assert first_result[key] is offers[0]

    assert second_result[key] is offers[0]

    del first_result[key]

    assert first_result == {}

    assert key in second_result

    assert len(offers) == 1

@pytest.fixture
def sample_json_offer():
    """Provide a complete sample JSON-LD offer."""

    return {
        "@type": "Offer",
        "url": (
            "https://www.olx.ua/d/uk/"
            "iphone-14-ID101.html"
        ),
        "name": "iPhone 14 Pro 256GB",
        "price": 25000,
        "priceCurrency": "UAH",
        "itemCondition": "https://schema.org/UsedCondition",
        "availability": "https://schema.org/InStock",
        "areaServed": {
            "@type": "City",
            "name": "Чернівці"
        },
        "image": [
            "https://example.com/photo1.jpg",
            "https://example.com/photo2.jpg",
            "https://example.com/photo3.jpg"
        ],
        "priceValidUntil": "2027-01-31"
    }

def test_parse_offer_complete_offer(sample_json_offer):
    """Verify parsing of a complete JSON-LD offer."""

    result = parse_offer(sample_json_offer)

    expected = {
        "json_title": "iPhone 14 Pro 256GB",
        "json_price": 25000,
        "currency": "UAH",
        "condition_raw": "https://schema.org/UsedCondition",
        "availability_raw": "https://schema.org/InStock",
        "area_raw": "Чернівці",
        "image_count": 3,
        "image_url": "https://example.com/photo1.jpg",
        "price_valid_until": "2027-01-31",
        "has_json_ld": True
    }

    assert isinstance(result, dict)

    assert result == expected

def test_parse_offer_output_schema(sample_json_offer):
    """Verify the exact output schema."""

    result = parse_offer(sample_json_offer)

    expected_fields = {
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

    assert len(result) == 10

    assert set(result.keys()) == expected_fields

def test_parse_offer_output_types(sample_json_offer):
    """Verify output types for a complete offer."""

    result = parse_offer(sample_json_offer)

    assert isinstance(result, dict)

    assert isinstance(result["json_title"], str)

    assert type(result["json_price"]) is int

    assert isinstance(result["currency"], str)

    assert isinstance(result["condition_raw"], str)

    assert isinstance(result["availability_raw"], str)

    assert isinstance(result["area_raw"], str)

    assert type(result["image_count"]) is int

    assert isinstance(result["image_url"], str)

    assert isinstance(result["price_valid_until"], str)

    assert isinstance(result["has_json_ld"], bool)

def test_parse_offer_none():
    """Verify handling of an unavailable JSON-LD offer."""

    result = parse_offer(None)

    expected = {
        "json_title": None,
        "json_price": None,
        "currency": None,
        "condition_raw": None,
        "availability_raw": None,
        "area_raw": None,
        "image_count": None,
        "image_url": None,
        "price_valid_until": None,
        "has_json_ld": False
    }

    assert result == expected

    assert len(result) == 10

def test_parse_offer_empty_dictionary():
    """Verify handling of an empty JSON-LD dictionary."""

    result = parse_offer({})

    assert len(result) == 10

    assert result["has_json_ld"] is True

    assert all(
        value is None
        for key, value in result.items()
        if key != "has_json_ld"
    )

@pytest.mark.parametrize(
    "source_field, output_field",
    [
        pytest.param(
            "name",
            "json_title",
            id="missing-name"
        ),
        pytest.param(
            "price",
            "json_price",
            id="missing-price"
        ),
        pytest.param(
            "priceCurrency",
            "currency",
            id="missing-currency"
        ),
        pytest.param(
            "itemCondition",
            "condition_raw",
            id="missing-condition"
        ),
        pytest.param(
            "availability",
            "availability_raw",
            id="missing-availability"
        ),
        pytest.param(
            "priceValidUntil",
            "price_valid_until",
            id="missing-price-valid-until"
        )
    ]
)
def test_parse_offer_missing_fields(
    sample_json_offer,
    source_field,
    output_field
):
    """Verify handling of missing optional offer fields."""

    expected = parse_offer(sample_json_offer)

    del sample_json_offer[source_field]

    expected[output_field] = None

    result = parse_offer(sample_json_offer)

    assert result == expected

    assert len(result) == 10

    assert result["has_json_ld"] is True

@pytest.mark.parametrize(
    "price",
    [
        pytest.param(25000, id="integer-price"),
        pytest.param(25000.50, id="float-price"),
        pytest.param("25000", id="string-price"),
        pytest.param("25000.50", id="decimal-string"),
        pytest.param(0, id="zero-price"),
        pytest.param(None, id="missing-price")
    ]
)
def test_parse_offer_preserves_price(price):
    """Verify preservation of raw JSON-LD price values."""

    offer = {
        "name": "iPhone 14",
        "price": price,
        "priceCurrency": "UAH"
    }

    result = parse_offer(offer)

    assert result["json_price"] == price

    assert type(result["json_price"]) is type(price)

    assert result["currency"] == "UAH"

def test_parse_offer_area_served():
    """Verify extraction of the area name."""

    offer = {
        "areaServed": {
            "@type": "City",
            "name": "Чернівці",
            "additionalProperty": "Ukraine"
        }
    }

    result = parse_offer(offer)

    assert result["area_raw"] == "Чернівці"

    assert result["has_json_ld"] is True

@pytest.mark.parametrize(
    "area",
    [
        pytest.param(None, id="none"),
        pytest.param({}, id="empty-dictionary"),
        pytest.param(
            {"@type": "City"},
            id="missing-name"
        ),
        pytest.param(
            {"name": None},
            id="none-name"
        ),
        pytest.param("Чернівці", id="string"),
        pytest.param(["Чернівці"], id="list"),
        pytest.param(123, id="integer"),
        pytest.param(True, id="boolean")
    ]
)
def test_parse_offer_invalid_area(area):
    """Verify handling of unsupported area structures."""

    offer = {
        "areaServed": area
    }

    result = parse_offer(offer)

    assert result["area_raw"] is None

    assert result["has_json_ld"] is True

def test_parse_offer_single_image_string():
    """Verify conversion of a single image string."""

    offer = {
        "image": "https://example.com/photo1.jpg"
    }

    result = parse_offer(offer)

    assert result["image_count"] == 1

    assert result["image_url"] == (
        "https://example.com/photo1.jpg"
    )

    assert result["has_json_ld"] is True

def test_parse_offer_single_image_list():
    """Verify handling of a single-image list."""

    offer = {
        "image": [
            "https://example.com/photo1.jpg"
        ]
    }

    result = parse_offer(offer)

    assert result["image_count"] == 1

    assert result["image_url"] == (
        "https://example.com/photo1.jpg"
    )

def test_parse_offer_multiple_images():
    """Verify handling of multiple valid images."""

    offer = {
        "image": [
            "https://example.com/photo1.jpg",
            "https://example.com/photo2.jpg",
            "https://example.com/photo3.jpg"
        ]
    }

    result = parse_offer(offer)

    assert result["image_count"] == 3

    assert result["image_url"] == (
        "https://example.com/photo1.jpg"
    )

@pytest.mark.parametrize(
    "images",
    [
        pytest.param(None, id="none"),
        pytest.param("", id="empty-string"),
        pytest.param("   ", id="spaces"),
        pytest.param("\n\t", id="whitespace"),
        pytest.param([], id="empty-list"),
        pytest.param({}, id="empty-dictionary"),
        pytest.param(
            {"url": "photo.jpg"},
            id="image-dictionary"
        ),
        pytest.param(123, id="integer"),
        pytest.param(12.5, id="float"),
        pytest.param(True, id="boolean"),
        pytest.param(
            ("photo.jpg",),
            id="tuple"
        ),
        pytest.param(
            [None, "", " ", 123],
            id="all-invalid-list-items"
        )
    ]
)
def test_parse_offer_invalid_images(images):
    """Verify handling of unsupported or empty image data."""

    offer = {
        "image": images
    }

    result = parse_offer(offer)

    assert result["image_count"] is None

    assert result["image_url"] is None

    assert result["has_json_ld"] is True

@pytest.mark.parametrize(
    "images, expected_count, expected_url",
    [
        pytest.param(
            ["", "photo1.jpg"],
            1,
            "photo1.jpg",
            id="empty-string"
        ),
        pytest.param(
            ["   ", "photo1.jpg"],
            1,
            "photo1.jpg",
            id="whitespace-string"
        ),
        pytest.param(
            [None, "photo1.jpg"],
            1,
            "photo1.jpg",
            id="none-item"
        ),
        pytest.param(
            [123, "photo1.jpg"],
            1,
            "photo1.jpg",
            id="numeric-item"
        ),
        pytest.param(
            [{"url": "photo0.jpg"}, "photo1.jpg"],
            1,
            "photo1.jpg",
            id="dictionary-item"
        ),
        pytest.param(
            [
                None,
                "",
                "photo1.jpg",
                123,
                "photo2.jpg",
                "\n\t",
                False
            ],
            2,
            "photo1.jpg",
            id="mixed-items"
        )
    ]
)
def test_parse_offer_filters_image_items(
    images,
    expected_count,
    expected_url
):
    """Verify filtering of invalid image list items."""

    offer = {
        "image": images
    }

    result = parse_offer(offer)

    assert result["image_count"] == expected_count

    assert result["image_url"] == expected_url

def test_parse_offer_preserves_image_order():
    """Verify preservation of the original image order."""

    offer = {
        "image": [
            "photo3.jpg",
            "photo1.jpg",
            "photo2.jpg"
        ]
    }

    result = parse_offer(offer)

    assert result["image_count"] == 3

    assert result["image_url"] == "photo3.jpg"

def test_parse_offer_preserves_raw_image_string():
    """Verify preservation of non-empty raw image strings."""

    image = "  https://example.com/photo1.jpg  "

    offer = {
        "image": image
    }

    result = parse_offer(offer)

    assert result["image_count"] == 1

    assert result["image_url"] == image

@pytest.mark.parametrize(
    "offer, expected",
    [
        pytest.param(
            None,
            False,
            id="no-offer"
        ),
        pytest.param(
            {},
            True,
            id="empty-offer"
        ),
        pytest.param(
            {"name": "iPhone 14"},
            True,
            id="name-only"
        ),
        pytest.param(
            {"price": 25000},
            True,
            id="price-only"
        ),
        pytest.param(
            {"price": None},
            True,
            id="missing-price"
        ),
        pytest.param(
            {"image": []},
            True,
            id="empty-images"
        ),
        pytest.param(
            {"areaServed": None},
            True,
            id="missing-area"
        )
    ]
)
def test_parse_offer_has_json_ld(offer, expected):
    """Verify the JSON-LD availability indicator."""

    result = parse_offer(offer)

    assert result["has_json_ld"] is expected

    assert type(result["has_json_ld"]) is bool

def test_parse_offer_input_immutability(sample_json_offer):
    """Verify that parsing does not modify the input offer."""

    sample_json_offer["image"].extend(
        [None, "", "   ", 123]
    )

    original_offer = deepcopy(sample_json_offer)

    result = parse_offer(sample_json_offer)

    assert sample_json_offer == original_offer

    assert result["image_count"] == 3

    assert len(sample_json_offer["image"]) == 7

def test_parse_offer_deterministic_results(sample_json_offer):
    """Verify deterministic parsing results."""

    first_result = parse_offer(sample_json_offer)

    second_result = parse_offer(sample_json_offer)

    third_result = parse_offer(sample_json_offer)

    assert first_result == second_result

    assert second_result == third_result

    assert len(first_result) == 10

def test_parse_offer_independent_output_objects(
    sample_json_offer
):
    """Verify independent output dictionaries."""

    first_result = parse_offer(sample_json_offer)

    second_result = parse_offer(sample_json_offer)

    assert first_result == second_result

    assert first_result is not second_result

    first_result["json_price"] = 30000

    assert second_result["json_price"] == 25000

    assert sample_json_offer["price"] == 25000

def make_test_card(
    ad_id="101",
    title="iPhone 14",
    price="25 000 грн.",
    href="/d/uk/iphone-14-ID101.html",
    location_date="Чернівці - Сьогодні о 10:00",
    delivery=True
):
    """Build a synthetic OLX advertisement card."""

    link = (
        f'<a data-testid="card-title-link" href="{href}">'
        f'{title}</a>'
        if href is not None
        else ""
    )

    delivery_badge = (
        '<span data-testid="card-delivery-badge">'
        'OLX Доставка</span>'
        if delivery
        else ""
    )

    return f"""
        <div data-testid="l-card" id="{ad_id}">

            <div data-testid="ad-card-title">
                <h4>{title}</h4>
            </div>

            <p data-testid="ad-price">
                {price}
            </p>

            <p data-testid="location-date">
                {location_date}
            </p>

            {link}

            {delivery_badge}

        </div>
    """

def make_test_json_ld(offers):
    """Build a JSON-LD Product block with nested offers."""

    data = {
        "@context": "https://schema.org",
        "@type": "Product",
        "offers": {
            "@type": "AggregateOffer",
            "offers": offers
        }
    }

    return (
        '<script type="application/ld+json">'
        + json.dumps(data, ensure_ascii=False)
        + '</script>'
    )

def make_test_html(cards=None, offers=None):
    """Build a complete synthetic HTML document."""

    cards_html = "".join(cards or [])

    json_ld_html = (
        make_test_json_ld(offers)
        if offers is not None
        else ""
    )

    return f"""
        <!DOCTYPE html>

        <html>

            <head>
                {json_ld_html}
            </head>

            <body>
                {cards_html}
            </body>

        </html>
    """

def test_extract_products_single_html_card():
    """Verify extraction of a single HTML-only card."""

    html = make_test_html(
        cards=[make_test_card()]
    )

    result = extract_products(html)

    assert isinstance(result, list)

    assert len(result) == 1

    product = result[0]

    assert product["ad_id"] == "101"

    assert product["title"] == "iPhone 14"

    assert product["price_raw"] == "25 000 грн."

    assert product["location_date_raw"] == (
        "Чернівці - Сьогодні о 10:00"
    )

    assert product["url"] == (
        f"{BASE_URL.rstrip('/')}/d/uk/iphone-14-ID101.html"
    )

    assert product["delivery_available"] is True

    assert product["has_json_ld"] is False

    assert product["json_title"] is None

    assert product["json_price"] is None

    assert len(product) == 17

def test_extract_products_single_matched_offer(
    sample_json_offer
):
    """Verify merging of HTML and JSON-LD data."""

    html = make_test_html(
        cards=[make_test_card()],
        offers=[sample_json_offer]
    )

    result = extract_products(html)

    assert len(result) == 1

    product = result[0]

    assert product["ad_id"] == "101"

    assert product["title"] == "iPhone 14"

    assert product["price_raw"] == "25 000 грн."

    assert product["json_title"] == "iPhone 14 Pro 256GB"

    assert product["json_price"] == 25000

    assert product["currency"] == "UAH"

    assert product["area_raw"] == "Чернівці"

    assert product["image_count"] == 3

    assert product["image_url"] == (
        "https://example.com/photo1.jpg"
    )

    assert product["has_json_ld"] is True

    assert len(product) == 17

def test_extract_products_multiple_html_cards():
    """Verify extraction of multiple HTML-only cards."""

    cards = [
        make_test_card(
            ad_id="101",
            title="iPhone 13"
        ),
        make_test_card(
            ad_id="102",
            title="iPhone 14",
            href="/d/uk/iphone-14-ID102.html"
        ),
        make_test_card(
            ad_id="103",
            title="iPhone 15",
            href="/d/uk/iphone-15-ID103.html"
        )
    ]

    html = make_test_html(cards=cards)

    result = extract_products(html)

    assert len(result) == 3

    assert [p["ad_id"] for p in result] == [
        "101", "102", "103"
    ]

    assert [p["title"] for p in result] == [
        "iPhone 13",
        "iPhone 14",
        "iPhone 15"
    ]

    assert all(
        p["has_json_ld"] is False
        for p in result
    )

def test_extract_products_partial_json_ld_coverage():
    """Verify extraction with partially available JSON-LD."""

    cards = [
        make_test_card(
            ad_id="101",
            href="/d/uk/iphone-ID101.html"
        ),
        make_test_card(
            ad_id="102",
            href="/d/uk/iphone-ID102.html"
        ),
        make_test_card(
            ad_id="103",
            href="/d/uk/iphone-ID103.html"
        )
    ]

    offers = [
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-ID101.html",
            "price": 20000
        },
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-ID103.html",
            "price": 30000
        }
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 3

    assert [p["has_json_ld"] for p in result] == [
        True, False, True
    ]

    assert [p["json_price"] for p in result] == [
        20000, None, 30000
    ]

def test_extract_products_full_json_ld_coverage():
    """Verify extraction when every card has an offer."""

    cards = [
        make_test_card(
            ad_id=str(ad_id),
            href=f"/d/uk/iphone-ID{ad_id}.html"
        )
        for ad_id in [101, 102, 103]
    ]

    offers = [
        {
            "@type": "Offer",
            "url": f"/d/uk/iphone-ID{ad_id}.html",
            "price": price
        }
        for ad_id, price in [
            (101, 20000),
            (102, 25000),
            (103, 30000)
        ]
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 3

    assert all(
        p["has_json_ld"] is True
        for p in result
    )

    assert [p["json_price"] for p in result] == [
        20000, 25000, 30000
    ]

def test_extract_products_no_cards():
    """Verify extraction from a page without cards."""

    html = make_test_html()

    result = extract_products(html)

    assert isinstance(result, list)

    assert result == []

def test_extract_products_json_ld_only(
    sample_json_offer
):
    """Verify that JSON-LD alone does not create products."""

    html = make_test_html(
        cards=[],
        offers=[sample_json_offer]
    )

    result = extract_products(html)

    assert result == []

@pytest.mark.parametrize(
    "html",
    [
        pytest.param("", id="empty-string"),
        pytest.param(" ", id="single-space"),
        pytest.param("   ", id="multiple-spaces"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param(" \n\t ", id="mixed-whitespace")
    ]
)
def test_extract_products_empty_html(html):
    """Verify propagation of empty HTML errors."""

    with pytest.raises(
        ValueError,
        match="^HTML content is empty[.]$"
    ):
        extract_products(html)

def test_extract_products_output_schema(
    sample_json_offer
):
    """Verify a consistent 17-field product schema."""

    cards = [
        make_test_card(),
        make_test_card(
            ad_id="102",
            href="/d/uk/iphone-ID102.html"
        )
    ]

    html = make_test_html(
        cards=cards,
        offers=[sample_json_offer]
    )

    result = extract_products(html)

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

    assert len(result) == 2

    assert result[0]["has_json_ld"] is True

    assert result[1]["has_json_ld"] is False

    for product in result:

        assert isinstance(product, dict)

        assert len(product) == 17

        assert set(product.keys()) == expected_fields

def test_extract_products_preserves_card_order():
    """Verify preservation of the original card order."""

    cards = [
        make_test_card(
            ad_id=str(ad_id),
            href=f"/d/uk/iphone-ID{ad_id}.html"
        )
        for ad_id in [305, 101, 204]
    ]

    offers = [
        {
            "@type": "Offer",
            "url": f"/d/uk/iphone-ID{ad_id}.html",
            "price": price
        }
        for ad_id, price in [
            (101, 10000),
            (204, 20000),
            (305, 30000)
        ]
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert [p["ad_id"] for p in result] == [
        "305", "101", "204"
    ]

    assert [p["json_price"] for p in result] == [
        30000, 10000, 20000
    ]

@pytest.mark.parametrize(
    "card_url, offer_url",
    [
        pytest.param(
            "/d/uk/iphone-ID101.html",
            "/d/uk/iphone-ID101.html",
            id="identical-relative-urls"
        ),
        pytest.param(
            "/d/uk/iphone-ID101.html",
            "https://www.olx.ua/d/uk/iphone-ID101.html",
            id="relative-and-absolute"
        ),
        pytest.param(
            "/d/uk/iphone-ID101.html?reason=listing",
            "/d/uk/iphone-ID101.html",
            id="card-query"
        ),
        pytest.param(
            "/d/uk/iphone-ID101.html",
            "/d/uk/iphone-ID101.html?tracking=123",
            id="offer-query"
        ),
        pytest.param(
            "/d/uk/iphone-ID101.html#details",
            "/d/uk/iphone-ID101.html#photos",
            id="different-fragments"
        ),
        pytest.param(
            "/d/uk/iphone-ID101.html?source=search#details",
            "//www.olx.ua/d/uk/iphone-ID101.html",
            id="mixed-url-formats"
        )
    ]
)
def test_extract_products_normalized_url_matching(
    card_url,
    offer_url
):
    """Verify matching of equivalent normalized URLs."""

    cards = [
        make_test_card(href=card_url)
    ]

    offers = [
        {
            "@type": "Offer",
            "url": offer_url,
            "price": 25000
        }
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 1

    product = result[0]

    assert product["has_json_ld"] is True

    assert product["json_price"] == 25000

    assert product["url"] == (
        f"{BASE_URL.rstrip('/')}/d/uk/iphone-ID101.html"
    )

def test_extract_products_unmatched_json_ld_offer():
    """Verify that unmatched offers are ignored."""

    cards = [
        make_test_card(
            ad_id="101",
            href="/d/uk/iphone-ID101.html"
        )
    ]

    offers = [
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-ID999.html",
            "price": 50000
        }
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 1

    assert result[0]["ad_id"] == "101"

    assert result[0]["has_json_ld"] is False

    assert result[0]["json_price"] is None

def test_extract_products_duplicate_json_ld_offers():
    """Verify the first-offer-wins matching policy."""

    cards = [
        make_test_card()
    ]

    offers = [
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-14-ID101.html",
            "price": 25000
        },
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-14-ID101.html?tracking=123",
            "price": 30000
        }
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 1

    assert result[0]["has_json_ld"] is True

    assert result[0]["json_price"] == 25000

def test_extract_products_card_without_url(
    sample_json_offer
):
    """Verify extraction of a card without a URL."""

    cards = [
        make_test_card(href=None)
    ]

    html = make_test_html(
        cards=cards,
        offers=[sample_json_offer]
    )

    result = extract_products(html)

    assert len(result) == 1

    product = result[0]

    assert product["ad_id"] == "101"

    assert product["title"] == "iPhone 14"

    assert product["url"] is None

    assert product["has_json_ld"] is False

    assert product["json_price"] is None

def test_extract_products_incomplete_json_ld_offer():
    """Verify merging of incomplete JSON-LD data."""

    cards = [
        make_test_card()
    ]

    offers = [
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-14-ID101.html"
        }
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 1

    product = result[0]

    assert product["has_json_ld"] is True

    assert product["title"] == "iPhone 14"

    assert product["json_title"] is None

    assert product["json_price"] is None

    assert product["currency"] is None

    assert product["image_count"] is None

    assert len(product) == 17

def test_extract_products_preserves_data_discrepancies():
    """Verify preservation of conflicting source values."""

    cards = [
        make_test_card(
            title="iPhone 14",
            price="25 000 грн."
        )
    ]

    offers = [
        {
            "@type": "Offer",
            "url": "/d/uk/iphone-14-ID101.html",
            "name": "iPhone 14 Pro",
            "price": 27000,
            "priceCurrency": "UAH"
        }
    ]

    html = make_test_html(
        cards=cards,
        offers=offers
    )

    result = extract_products(html)

    assert len(result) == 1

    product = result[0]

    assert product["title"] == "iPhone 14"

    assert product["json_title"] == "iPhone 14 Pro"

    assert product["price_raw"] == "25 000 грн."

    assert product["json_price"] == 27000

    assert product["has_json_ld"] is True

def test_extract_products_invalid_json_ld():
    """Verify propagation of malformed JSON-LD errors."""

    html = f"""
        <html>

            <head>

                <script type="application/ld+json">
                    {{"@type": "Product",
                </script>

            </head>

            <body>
                {make_test_card()}
            </body>

        </html>
    """

    with pytest.raises(json.JSONDecodeError):

        extract_products(html)

def test_extract_products_invalid_json_ld_structure():
    """Verify propagation of JSON-LD structure errors."""

    html = f"""
        <html>

            <head>

                <script type="application/ld+json">
                    123
                </script>

            </head>

            <body>
                {make_test_card()}
            </body>

        </html>
    """

    with pytest.raises(
        ValueError,
        match="^Unexpected JSON-LD structure[.]$"
    ):
        extract_products(html)

def test_extract_products_deterministic_results(
    sample_json_offer
):
    """Verify deterministic product extraction."""

    html = make_test_html(
        cards=[make_test_card()],
        offers=[sample_json_offer]
    )

    first_result = extract_products(html)

    second_result = extract_products(html)

    third_result = extract_products(html)

    assert first_result == second_result

    assert second_result == third_result

    assert len(first_result) == 1

    assert len(first_result[0]) == 17

def test_extract_products_independent_output_objects():
    """Verify independence of extracted product objects."""

    cards = [
        make_test_card(
            ad_id="101",
            title="iPhone 14"
        ),
        make_test_card(
            ad_id="102",
            title="iPhone 15",
            href="/d/uk/iphone-ID102.html"
        )
    ]

    html = make_test_html(cards=cards)

    first_result = extract_products(html)

    second_result = extract_products(html)

    assert first_result == second_result

    assert first_result is not second_result

    assert first_result[0] is not second_result[0]

    assert first_result[0] is not first_result[1]

    first_result[0]["title"] = "Modified title"

    assert second_result[0]["title"] == "iPhone 14"

    assert first_result[1]["title"] == "iPhone 15"

    assert extract_products(html)[0]["title"] == "iPhone 14"
