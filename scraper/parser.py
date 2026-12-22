import json

from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup, Tag

from config.settings import BASE_URL

def extract_json_ld(soup: BeautifulSoup) -> list[dict | list]:
    """
    Extract structured JSON-LD data from an HTML document.

    Args:
        soup: Parsed BeautifulSoup object.

    Returns:
        List of decoded JSON-LD blocks.

    Raises:
        json.JSONDecodeError: If a JSON-LD block contains invalid JSON.
        ValueError: If a JSON-LD block has an unexpected structure.
    """

    scripts = soup.find_all(
        "script",
        type="application/ld+json"
    )

    json_ld_data = []

    for script in scripts:
        content = script.get_text().strip()

        if not content:
            continue

        data = json.loads(content)

        if not isinstance(data, (dict, list)):
            raise ValueError("Unexpected JSON-LD structure.")

        json_ld_data.append(data)

    return json_ld_data

def create_soup(html: str) -> BeautifulSoup:
    """
    Parse HTML content into a BeautifulSoup object.

    Args:
        html: Raw HTML content.

    Returns:
        Parsed BeautifulSoup object.

    Raises:
        ValueError: If the HTML content is empty.
    """

    if not html.strip():
        raise ValueError("HTML content is empty.")

    return BeautifulSoup(html, "lxml")

def extract_offers(json_ld_data: list[dict | list]) -> list[dict]:
    """
    Extract individual offers from JSON-LD Product blocks.

    Args:
        json_ld_data: Decoded JSON-LD blocks.

    Returns:
        List of individual offer dictionaries.
    """

    offers = []

    for block in json_ld_data:

        if not isinstance(block, dict):
            continue

        if block.get("@type") != "Product":
            continue

        aggregate_offer = block.get("offers")

        if not isinstance(aggregate_offer, dict):
            continue

        nested_offers = aggregate_offer.get("offers")

        if not isinstance(nested_offers, list):
            continue

        for offer in nested_offers:

            if isinstance(offer, dict) and offer.get("@type") == "Offer":
                offers.append(offer)

    return offers

def extract_cards(soup: BeautifulSoup) -> list[Tag]:
    """
    Extract advertisement cards from an OLX HTML document.

    Args:
        soup: Parsed BeautifulSoup object.

    Returns:
        List of HTML advertisement cards.
    """

    cards = soup.select('[data-testid="l-card"]')

    return cards

def extract_text(card: Tag, selector: str) -> str | None:
    """
    Extract text from an HTML element using a CSS selector.

    Args:
        card: HTML advertisement card.
        selector: CSS selector of the target element.

    Returns:
        Extracted text or None if the element is missing or empty.
    """

    element = card.select_one(selector)

    if element is None:
        return None

    text = element.get_text(separator=" ", strip=True)

    return text or None

def normalize_url(url: str | None) -> str | None:
    """
    Normalize an advertisement URL by removing query
    parameters and fragments.

    Args:
        url: Relative or absolute advertisement URL.

    Returns:
        Normalized absolute URL or None.
    """

    if not url or not url.strip():
        return None

    absolute_url = urljoin(BASE_URL, url.strip())

    parts = urlsplit(absolute_url)

    return urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            parts.path,
            "",
            ""
        )
    )

def parse_card(card: Tag) -> dict:
    """
    Extract raw advertisement data from an OLX HTML card.

    Args:
        card: HTML advertisement card.

    Returns:
        Dictionary containing raw advertisement characteristics.
    """

    ad_id = card.get("id")

    title = extract_text(
        card,
        '[data-testid="ad-card-title"] h4'
    )

    price_raw = extract_text(
        card,
        '[data-testid="ad-price"]'
    )

    location_date_raw = extract_text(
        card,
        '[data-testid="location-date"]'
    )

    link = card.select_one(
        '[data-testid="card-title-link"]'
    )

    href = link.get("href") if link is not None else None

    url = normalize_url(href)

    delivery_available = card.select_one(
        '[data-testid="card-delivery-badge"]'
    ) is not None

    raw_text = card.get_text(separator=" | ", strip=True)

    return {
        "ad_id": ad_id,
        "title": title,
        "price_raw": price_raw,
        "location_date_raw": location_date_raw,
        "url": url,
        "delivery_available": delivery_available,
        "raw_text": raw_text
    }

def build_offer_index(offers: list[dict]) -> dict[str, dict]:
    """
    Build an index of JSON-LD offers by normalized URL.

    Args:
        offers: List of individual JSON-LD offers.

    Returns:
        Dictionary mapping normalized URLs to offer dictionaries.
    """

    offer_index = {}

    for offer in offers:

        url = normalize_url(offer.get("url"))

        if url is None:
            continue

        if url in offer_index:
            continue

        offer_index[url] = offer

    return offer_index

def parse_offer(offer: dict | None) -> dict:
    """
    Extract additional advertisement characteristics
    from a JSON-LD offer.

    Args:
        offer: Individual JSON-LD offer or None.

    Returns:
        Dictionary containing additional advertisement
        characteristics.
    """

    has_json_ld = offer is not None

    if offer is None:
        offer = {}

    area = offer.get("areaServed")

    area_raw = (
        area.get("name")
        if isinstance(area, dict)
        else None
    )

    images = offer.get("image")

    if isinstance(images, str):
        images = [images]

    if not isinstance(images, list):
        images = []

    images = [
        image
        for image in images
        if isinstance(image, str) and image.strip()
    ]

    image_count = len(images) if images else None

    image_url = images[0] if images else None

    return {
        "json_title": offer.get("name"),
        "json_price": offer.get("price"),
        "currency": offer.get("priceCurrency"),
        "condition_raw": offer.get("itemCondition"),
        "availability_raw": offer.get("availability"),
        "area_raw": area_raw,
        "image_count": image_count,
        "image_url": image_url,
        "price_valid_until": offer.get("priceValidUntil"),
        "has_json_ld": has_json_ld
    }

def extract_products(html: str) -> list[dict]:
    """
    Extract and enrich advertisement data from
    an OLX HTML document.

    Args:
        html: Raw HTML document.

    Returns:
        List of dictionaries containing advertisement
        characteristics extracted from HTML and JSON-LD.
    """

    soup = create_soup(html)

    cards = extract_cards(soup)

    json_ld_data = extract_json_ld(soup)

    offers = extract_offers(json_ld_data)

    offer_index = build_offer_index(offers)

    products = []

    for card in cards:

        card_data = parse_card(card)

        url = card_data.get("url")

        offer = offer_index.get(url)

        offer_data = parse_offer(offer)

        product = {
            **card_data,
            **offer_data
        }

        products.append(product)

    return products
