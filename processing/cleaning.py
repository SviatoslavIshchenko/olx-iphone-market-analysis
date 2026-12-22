
import pandas as pd
import numpy as np
import re
from datetime import date, timedelta

from config.settings import CURRENCY
from scraper.quality import normalize_html_price


def create_dataframe(products: list[dict]) -> pd.DataFrame:
    """
    Convert extracted product records into a pandas DataFrame.

    Parameters
    ----------
    products : list[dict]
        Product records extracted from marketplace listings.

    Returns
    -------
    pd.DataFrame
        Structured product dataset.
    """
    return pd.DataFrame(products)


def classify_price_type(price_raw: str | None) -> str:
    """
    Classify the original marketplace price.
    """
    if pd.isna(price_raw):
        return "missing"

    if not isinstance(price_raw, str):
        return "invalid"

    text = " ".join(price_raw.split()).casefold()

    if not text:
        return "missing"

    if text == "обмін":
        return "exchange"

    if normalize_html_price(price_raw) is None:
        return "invalid"

    if text.endswith("договірна"):
        return "negotiable"

    return "fixed"


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize prices and create analytical price features
    while preserving the original dataset.
    """
    result = df.copy()

    result["price"] = (
        result["price_raw"]
        .map(normalize_html_price)
        .astype("Float64")
    )

    result["price_type"] = (
        result["price_raw"]
        .map(classify_price_type)
        .astype("string")
    )

    result["price_currency"] = pd.Series(
        CURRENCY,
        index=result.index,
        dtype="string",
    ).where(result["price"].notna())

    result["is_negotiable"] = (
        result["price_type"]
        .eq("negotiable")
        .astype("boolean")
    )

    result["is_exchange"] = (
        result["price_type"]
        .eq("exchange")
        .astype("boolean")
    )

    return result


MODEL_PATTERN = re.compile(
    r"\b(?:iphone|айфон)\s*"
    r"(?P<series>se|xs|xr|x|1[0-7]|[4-9])"
    r"(?![a-z0-9])"
    r"(?:\s*(?P<variant>"
    r"pro\s*max|pro|plus|mini|air|max|плюс"
    r")(?![a-z0-9]))?"
)

AIR_PATTERN = re.compile(
    r"\b(?:iphone|айфон)\s+air\b"
)

STORAGE_PATTERN = re.compile(
    r"\b(8|16|32|64|128|256|512|1024|2048)"
    r"\s*(?:gb|гб|гбт)\b"
)

TB_PATTERN = re.compile(
    r"\b([12])\s*(?:tb|тб)\b"
)

STORAGE_TYPO_PATTERN = re.compile(
    r"\b(8|16|32|64|128|256|512)"
    r"\s*gd\b"
)

STORAGE_INFERRED_PATTERN = re.compile(
    r"^[\s/,(]+(16|32|64|128|256|512)"
    r"(?![\w%])"
)


def normalize_title(title: str) -> str | None:
    """Normalize listing title for feature extraction."""
    if not isinstance(title, str):
        return None

    return " ".join(title.casefold().split()) or None


def extract_iphone_model(title: str) -> dict:
    """Extract iPhone model, series and variant."""
    empty_result = {
        "iphone_model": None,
        "iphone_series": None,
        "iphone_variant": None,
    }

    text = normalize_title(title)

    if not text:
        return empty_result

    match = MODEL_PATTERN.search(text)

    if not match:
        if AIR_PATTERN.search(text):
            return {
                "iphone_model": "iPhone Air",
                "iphone_series": "Air",
                "iphone_variant": "Air",
            }

        return empty_result

    series = match.group("series").upper()

    # Normalize the informal name iPhone 10.
    if series == "10":
        series = "X"

    variant_raw = match.group("variant")

    variant_map = {
        "promax": "Pro Max",
        "pro": "Pro",
        "plus": "Plus",
        "плюс": "Plus",
        "mini": "Mini",
        "air": "Air",
        "max": "Max",
    }

    variant = (
        variant_map.get(
            variant_raw.replace(" ", ""),
            "Standard",
        )
        if variant_raw
        else "Standard"
    )

    model = f"iPhone {series}"

    if series == "SE":
        year_match = re.match(
            r"\s+(2020|2022|2016)\b",
            text[match.end():],
        )

        if year_match:
            model += f" ({year_match.group(1)})"

    if variant == "Air":
        model = "iPhone Air"
        series = "Air"

    elif variant != "Standard":
        model += f" {variant}"

    return {
        "iphone_model": model,
        "iphone_series": series,
        "iphone_variant": variant,
    }


def extract_storage(title: str) -> dict:
    """Extract storage capacity and extraction method."""
    empty_result = {
        "storage_gb": None,
        "storage_source": None,
    }

    text = normalize_title(title)

    if not text:
        return empty_result

    capacities = {
        int(value)
        for value in STORAGE_PATTERN.findall(text)
    }

    capacities.update(
        int(value) * 1024
        for value in TB_PATTERN.findall(text)
    )

    if len(capacities) > 1:
        return empty_result

    if capacities:
        return {
            "storage_gb": capacities.pop(),
            "storage_source": "explicit",
        }

    typo_match = STORAGE_TYPO_PATTERN.search(text)

    if typo_match:
        return {
            "storage_gb": int(typo_match.group(1)),
            "storage_source": "typo",
        }

    model_match = MODEL_PATTERN.search(text)

    if model_match:
        remaining_text = text[model_match.end():]

        storage_match = STORAGE_INFERRED_PATTERN.match(
            remaining_text
        )

        if storage_match:
            return {
                "storage_gb": int(storage_match.group(1)),
                "storage_source": "inferred",
            }

    return empty_result


def clean_product_features(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Create normalized product characteristics."""
    result = df.copy()

    result["title_normalized"] = (
        result["title"]
        .map(normalize_title)
        .astype("string")
    )

    model_features = pd.DataFrame(
        result["title"]
        .map(extract_iphone_model)
        .tolist(),
        index=result.index,
        columns=[
            "iphone_model",
            "iphone_series",
            "iphone_variant",
        ],
    )

    storage_features = pd.DataFrame(
        result["title"]
        .map(extract_storage)
        .tolist(),
        index=result.index,
        columns=[
            "storage_gb",
            "storage_source",
        ],
    )

    for column in model_features.columns:
        result[column] = model_features[column].astype(
            "string"
        )

    result["storage_gb"] = (
        storage_features["storage_gb"]
        .astype("Int64")
    )

    result["storage_source"] = (
        storage_features["storage_source"]
        .astype("string")
    )

    return result


def extract_condition(
    raw_text: str | None,
    condition_raw: str | None,
) -> dict:
    """Extract product condition and detect source conflicts."""

    html_condition = None
    json_condition = None

    condition_map = {
        "нове": "New",
        "вживане": "Used",
    }

    if isinstance(raw_text, str):
        labels = {
            part.strip().casefold()
            for part in raw_text.split("|")
        }

        conditions = {
            condition_map[label]
            for label in labels
            if label in condition_map
        }

        if len(conditions) == 1:
            html_condition = conditions.pop()

    if isinstance(condition_raw, str):
        json_value = (
            condition_raw.strip()
            .rstrip("/")
            .rsplit("/", 1)[-1]
            .casefold()
        )

        json_condition = {
            "newcondition": "New",
            "usedcondition": "Used",
            "refurbishedcondition": "Refurbished",
            "damagedcondition": "Damaged",
        }.get(json_value)

    conflict = (
        html_condition is not None
        and json_condition is not None
        and html_condition != json_condition
    )

    if html_condition is not None:
        condition = html_condition
        source = "html"

    elif json_condition is not None:
        condition = json_condition
        source = "json_ld"

    else:
        condition = None
        source = None

    return {
        "condition": condition,
        "condition_source": source,
        "condition_conflict": conflict,
    }


BATTERY_PATTERN = re.compile(
    r"(?<!\d)(100|[1-9]?\d)\s*%"
)



def extract_battery_health(
    title: str | None,
) -> int | None:
    """Extract a probable battery health percentage."""

    text = normalize_title(title)

    if not text:
        return None

    # Exclude percentages describing network unlock status.
    text = re.sub(
        r"\b100\s*%\s*never[\s-]*lock\b",
        "",
        text,
    )

    matches = {
        int(value)
        for value in BATTERY_PATTERN.findall(text)
    }

    if len(matches) != 1:
        return None

    value = matches.pop()

    if not 1 <= value <= 100:
        return None

    return value



LOCKED_PATTERN = re.compile(
    r"\b(?:заблокован\w*|заблокирован\w*|"
    r"icloud\s+lock(?:ed)?|activation\s+lock)\b"
)

NEVERLOCK_PATTERN = re.compile(
    r"\bnever[\s-]*lock\b"
)

REPAIR_PATTERN = re.compile(
    r"\b(?:під\s+заміну|под\s+замену|"
    r"потребує\s+ремонту|на\s+запчастини|"
    r"на\s+запчасти|неробоч\w*|нерабоч\w*)\b"
)

PROBLEM_PATTERN = re.compile(
    r"\b(?:не\s*доступн\w*|не\s+працює|"
    r"не\s+работает|пошкоджен\w*|"
    r"розбит\w*|разбит\w*)\b"
)

STORE_PATTERN = re.compile(
    r"\b(?:магазин\w*|shop|store)\b"
)

WARRANTY_PATTERN = re.compile(
    r"\b(?:гаранті\w*|гаранти\w*|warranty)\b"
)


def extract_listing_indicators(title: str) -> dict:
    """Extract technical and commercial listing indicators."""

    text = normalize_title(title) or ""

    is_locked = bool(LOCKED_PATTERN.search(text))
    is_neverlock = bool(NEVERLOCK_PATTERN.search(text))
    needs_repair = bool(REPAIR_PATTERN.search(text))

    has_problem = (
        is_locked
        or needs_repair
        or bool(PROBLEM_PATTERN.search(text))
    )

    return {
        "is_locked": is_locked,
        "is_neverlock": is_neverlock,
        "needs_repair": needs_repair,
        "has_problem_indicator": has_problem,
        "is_store_listing": bool(
            STORE_PATTERN.search(text)
        ),
        "has_warranty": bool(
            WARRANTY_PATTERN.search(text)
        ),
    }


def clean_condition_features(
    df: pd.DataFrame,
) -> pd.DataFrame:
    """Create condition and technical listing features."""

    result = df.copy()

    condition_features = pd.DataFrame(
        [
            extract_condition(raw_text, condition_raw)
            for raw_text, condition_raw in zip(
                result["raw_text"],
                result["condition_raw"],
            )
        ],
        index=result.index,
        columns=[
            "condition",
            "condition_source",
            "condition_conflict",
        ],
    )

    for column in ["condition", "condition_source"]:
        result[column] = condition_features[column].astype(
            "string"
        )

    result["condition_conflict"] = (
        condition_features["condition_conflict"]
        .astype("boolean")
    )

    result["battery_health_pct"] = (
        result["title"]
        .map(extract_battery_health)
        .astype("Int64")
    )

    indicator_columns = [
        "is_locked",
        "is_neverlock",
        "needs_repair",
        "has_problem_indicator",
        "is_store_listing",
        "has_warranty",
    ]

    indicators = pd.DataFrame(
        result["title"]
        .map(extract_listing_indicators)
        .tolist(),
        index=result.index,
        columns=indicator_columns,
    )

    for column in indicator_columns:
        result[column] = indicators[column].astype(
            "boolean"
        )

    return result


def extract_location(location_date_raw: str | None) -> dict:
    """Extract settlement and district from listing metadata."""

    empty_result = {
        "city": None,
        "district": None,
        "location_normalized": None,
    }

    if not isinstance(location_date_raw, str):
        return empty_result

    parts = re.split(
        r"\s+-\s+",
        location_date_raw.strip(),
        maxsplit=1,
    )

    location = " ".join(parts[0].split())

    if not location:
        return empty_result

    city, separator, district = location.partition(",")

    city = city.strip() or None
    district = district.strip() or None

    if city is None:
        return empty_result

    normalized = (
        f"{city}, {district}"
        if district
        else city
    )

    return {
        "city": city,
        "district": district,
        "location_normalized": normalized,
    }


UKRAINIAN_MONTHS = {
    "січня": 1,
    "лютого": 2,
    "березня": 3,
    "квітня": 4,
    "травня": 5,
    "червня": 6,
    "липня": 7,
    "серпня": 8,
    "вересня": 9,
    "жовтня": 10,
    "листопада": 11,
    "грудня": 12,
}

RELATIVE_DATE_PATTERN = re.compile(
    r"(сьогодні|вчора)"
    r"(?:\s+о\s+([01]\d|2[0-3]):([0-5]\d))?"
)

ABSOLUTE_DATE_PATTERN = re.compile(
    r"(\d{1,2})\s+([а-яіїєґ]+)"
    r"\s+(\d{4})(?:\s*р\.?)?"
)


def extract_listing_date(
    location_date_raw: str | None,
    snapshot_date: date,
) -> dict:
    """Parse absolute and relative marketplace dates."""

    empty_result = {
        "listing_date": None,
        "listing_time": None,
        "listing_date_type": None,
        "listing_age_days": None,
    }

    if not isinstance(location_date_raw, str):
        return empty_result

    parts = re.split(
        r"\s+-\s+",
        location_date_raw.strip(),
        maxsplit=1,
    )

    if len(parts) != 2:
        return empty_result

    text = " ".join(parts[1].casefold().split())

    listing_time = None

    relative_match = RELATIVE_DATE_PATTERN.fullmatch(text)

    if relative_match:
        relative_day, hour, minute = relative_match.groups()

        days_ago = 0 if relative_day == "сьогодні" else 1

        listing_date = snapshot_date - timedelta(
            days=days_ago
        )

        if hour is not None:
            listing_time = f"{hour}:{minute}"

        date_type = "relative"

    else:
        absolute_match = ABSOLUTE_DATE_PATTERN.fullmatch(text)

        if not absolute_match:
            return empty_result

        day, month_name, year = absolute_match.groups()

        month = UKRAINIAN_MONTHS.get(month_name)

        if month is None:
            return empty_result

        try:
            listing_date = date(
                int(year),
                month,
                int(day),
            )
        except ValueError:
            return empty_result

        date_type = "absolute"

    age_days = (snapshot_date - listing_date).days

    if age_days < 0:
        return empty_result

    return {
        "listing_date": listing_date,
        "listing_time": listing_time,
        "listing_date_type": date_type,
        "listing_age_days": age_days,
    }


def clean_location_date_features(
    df: pd.DataFrame,
    snapshot_date: date,
) -> pd.DataFrame:
    """Create normalized geographic and temporal features."""

    result = df.copy()

    location_features = pd.DataFrame(
        result["location_date_raw"]
        .map(extract_location)
        .tolist(),
        index=result.index,
        columns=[
            "city",
            "district",
            "location_normalized",
        ],
    )

    date_features = pd.DataFrame(
        result["location_date_raw"]
        .map(
            lambda value: extract_listing_date(
                value,
                snapshot_date,
            )
        )
        .tolist(),
        index=result.index,
        columns=[
            "listing_date",
            "listing_time",
            "listing_date_type",
            "listing_age_days",
        ],
    )

    for column in location_features.columns:
        result[column] = location_features[column].astype(
            "string"
        )

    result["listing_date"] = pd.to_datetime(
        date_features["listing_date"]
    )

    for column in ["listing_time", "listing_date_type"]:
        result[column] = date_features[column].astype(
            "string"
        )

    result["listing_age_days"] = (
        date_features["listing_age_days"]
        .astype("Int64")
    )

    return result


IPHONE_RELEASE_YEARS = {
    "4": 2010,
    "5": 2012,
    "6": 2014,
    "7": 2016,
    "8": 2017,
    "X": 2017,
    "XS": 2018,
    "XR": 2018,
    "11": 2019,
    "12": 2020,
    "13": 2021,
    "14": 2022,
    "15": 2023,
    "16": 2024,
    "17": 2025,
    "Air": 2025,
}

IPHONE_MODEL_RELEASE_YEARS = {
    "iPhone SE (2016)": 2016,
    "iPhone SE (2020)": 2020,
    "iPhone SE (2022)": 2022,
    "iPhone 12 Mini": 2020,
    "iPhone 13 Mini": 2021,
}


def extract_release_year(
    model: str | None,
    series: str | None,
) -> int | None:
    """Determine the approximate model release year."""

    if isinstance(model, str):
        if model in IPHONE_MODEL_RELEASE_YEARS:
            return IPHONE_MODEL_RELEASE_YEARS[model]

    if isinstance(series, str):
        return IPHONE_RELEASE_YEARS.get(series)

    return None


def classify_price_segment(price: float) -> str | None:
    """Assign a listing to a predefined price segment."""

    if pd.isna(price):
        return None

    if not np.isfinite(price) or price <= 0:
        return None

    if price < 5000:
        return "Budget"

    if price < 10000:
        return "Lower Mid-range"

    if price < 20000:
        return "Upper Mid-range"

    if price < 35000:
        return "Premium"

    return "High-end"


def engineer_analytical_features(
    df: pd.DataFrame,
    snapshot_date: date,
) -> pd.DataFrame:
    """Create economic and econometric analysis features."""

    result = df.copy()

    # Model release year and approximate model age.
    result["release_year"] = pd.Series(
        [
            extract_release_year(model, series)
            for model, series in zip(
                result["iphone_model"],
                result["iphone_series"],
            )
        ],
        index=result.index,
        dtype="Int64",
    )

    model_age = (
        snapshot_date.year - result["release_year"]
    )

    result["model_age_years"] = (
        model_age.where(model_age.ge(0))
        .astype("Int64")
    )

    # Price segmentation.
    result["price_segment"] = (
        result["price"]
        .map(classify_price_segment)
        .astype("string")
    )

    # Validate positive and finite prices.
    valid_price = (
        result["price"].notna()
        & result["price"].gt(0)
        & np.isfinite(result["price"])
    ).fillna(False)

    valid_storage = (
        result["storage_gb"].notna()
        & result["storage_gb"].gt(0)
    ).fillna(False)

    # Logarithmic transformations.
    result["log_price"] = np.log(
        result["price"].where(valid_price)
    ).astype("Float64")

    result["log_storage"] = np.log(
        result["storage_gb"].where(valid_storage)
        .astype("Float64")
    ).astype("Float64")

    # Price per unit of storage capacity.
    result["price_per_gb"] = (
        result["price"].where(valid_price)
        / result["storage_gb"].where(valid_storage)
    ).astype("Float64")

    # Product and geographic indicators.
    result["is_premium_variant"] = (
        result["iphone_variant"]
        .isin(["Pro", "Pro Max"])
        .astype("boolean")
        .where(result["iphone_variant"].notna())
    )

    result["is_new"] = (
        result["condition"]
        .eq("New")
        .astype("boolean")
        .where(result["condition"].isin(["New", "Used"]))
    )

    result["is_kyiv"] = (
        result["city"]
        .eq("Київ")
        .astype("boolean")
    )

    result["is_valid_price"] = valid_price.astype(
        "boolean"
    )

    # Baseline market analysis eligibility.
    result["is_analysis_ready"] = (
        result["is_valid_price"]
        & result["iphone_model"].notna()
        & ~result["is_exchange"]
    ).fillna(False).astype("boolean")

    # Preliminary regression eligibility.
    result["is_regression_ready"] = (
        result["is_analysis_ready"]
        & valid_storage
        & result["model_age_years"].notna()
        & result["is_new"].notna()
        & result["is_premium_variant"].notna()
        & ~result["condition_conflict"]
        & ~result["has_problem_indicator"]
    ).fillna(False).astype("boolean")

    return result


def clean_dataset(
    products: list[dict],
    snapshot_date: date,
) -> pd.DataFrame:
    """Execute the complete analytical data cleaning pipeline."""

    df = create_dataframe(products)

    df = clean_prices(df)
    df = clean_product_features(df)
    df = clean_condition_features(df)

    df = clean_location_date_features(
        df,
        snapshot_date,
    )

    df = engineer_analytical_features(
        df,
        snapshot_date,
    )

    return df
