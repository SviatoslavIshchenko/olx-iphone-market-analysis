from pathlib import Path


# ==============================
# Project Paths
# ==============================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

DATABASE_DIR = BASE_DIR / "database"
LOGS_DIR = BASE_DIR / "logs"
REPORTS_DIR = BASE_DIR / "reports"
IMAGES_DIR = BASE_DIR / "images"
QUALITY_REPORT_FILE = REPORTS_DIR / "data_quality_report.json"


# ==============================
# File Paths
# ==============================

HTML_FILE = RAW_DATA_DIR / "olx_iphone.html"

DATABASE_FILE = DATABASE_DIR / "olx_products.db"

CSV_FILE = PROCESSED_DATA_DIR / "olx_products.csv"
EXCEL_FILE = PROCESSED_DATA_DIR / "olx_products.xlsx"

LOG_FILE = LOGS_DIR / "scraper.log"


# ==============================
# Website Configuration
# ==============================

BASE_URL = "https://www.olx.ua"


# ==============================
# Project Configuration
# ==============================

PROJECT_NAME = "OLX iPhone Market Analysis"

ENCODING = "utf-8"
CURRENCY = "UAH"
TIMEZONE = "Europe/Kyiv"
REPORT_SCHEMA_VERSION = "1.0.0"
REPORT_TYPE = "data_quality"

# Assumed snapshot date based on source file metadata.
# This date has not been independently verified.
SNAPSHOT_DATE = "2026-10-02"
SNAPSHOT_DATE_SOURCE = "assumed_from_file_mtime"
