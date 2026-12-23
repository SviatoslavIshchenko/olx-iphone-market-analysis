# Testing Documentation

**Project:** OLX iPhone Market Analysis\
**Validation date:** December 23, 2026\
**Environment:** Windows, Python 3.12.10, pytest 9.2.0, pytest-cov 7.1.0, coverage.py 7.18.0

## 1. Final validation results

| Metric | Working environment | Clean environment |
|---|---:|---:|
| Passed tests | 1,041 | 1,026 |
| Failed tests | 0 | 0 |
| Deselected snapshot tests | 0 | 15 |
| Combined coverage | 93% | 93% |
| Scraper statement and branch coverage | 100% | 100% |

The full suite with coverage completed in 8.58 seconds in the working environment. The portable suite without coverage completed in 3.99 seconds. The portable proportion is 98.56% (1,026 of 1,041 tests).

## 2. Test architecture

| Module | Cases | Scope |
|---|---:|---|
| test_fetcher.py | 17 | Local HTML loading |
| test_parser.py | 354 | HTML and JSON-LD extraction, URL normalization |
| test_quality.py | 204 | Completeness, uniqueness, prices and consistency |
| test_reporting.py | 194 | Metadata, validation and JSON persistence |
| test_pipeline.py | 191 | Synthetic extraction and quality integration |
| test_integration.py | 15 | Reference snapshot regression checks |
| test_cleaning.py | 44 | Cleaning and feature engineering |
| test_database.py | 15 | SQLite loading, integrity and queries |
| test_main.py | 7 | End-to-end processing integration |
| **Total** | **1,041** | |

The seven main pipeline tests cover execution, output generation, CSV/Excel consistency, quality reporting, database integrity, idempotency and missing input handling. They use temporary output paths and a synthetic fixture.

## 3. Code coverage

| Module | Statements | Missing | Branches | Partial branches | Combined coverage |
|---|---:|---:|---:|---:|---:|
| database/db_manager.py | 28 | 0 | 0 | 0 | 100% |
| database/loading.py | 56 | 7 | 26 | 7 | 83% |
| database/queries.py | 10 | 1 | 2 | 1 | 83% |
| main.py | 114 | 21 | 26 | 12 | 76% |
| processing/cleaning.py | 270 | 19 | 106 | 20 | 89% |
| processing/exporting.py | 21 | 1 | 8 | 1 | 93% |
| scraper/fetcher.py | 9 | 0 | 4 | 0 | 100% |
| scraper/parser.py | 103 | 0 | 40 | 0 | 100% |
| scraper/quality.py | 155 | 0 | 52 | 0 | 100% |
| scraper/reporting.py | 153 | 0 | 82 | 0 | 100% |
| **Total** | **919** | **49** | **346** | **41** | **93%** |

Empty package initialization modules contribute no executable statements. Overall statement coverage is 94.67% (870/919), displayed as 95% in the HTML report. Branch coverage is displayed as 88%. The scraper package covers all 420 statements and 178 branches.

![Final working environment coverage](../images/final_test_coverage.png)

*Figure 1. Final coverage report, December 23, 2026.*

## 4. Synthetic fixture and quality validation

`tests/fixtures/olx_sample.html` contains eight artificial listings, including missing metadata, exchange-only prices and deliberately inconsistent titles, prices and currencies.

| Metric | Synthetic fixture | Reference snapshot |
|---|---:|---:|
| Listings | 8 | 51 |
| Raw fields | 17 | 17 |
| Completeness | 79.41% | 67.82% |
| JSON-LD coverage | 62.50% | 39.22% |
| HTML price normalization coverage | 87.50% | 98.04% |
| Title consistency | 80% | 100% |
| Price consistency | 60% | 100% |
| Unique IDs and URLs | 100% | 100% |

Consistency is calculated over comparable records, not the entire dataset. In the reference snapshot, 20 of 51 records were comparable. Missing values are distinct from valid zero and False values. Price normalization uses Decimal; currency mismatches are distinguished from numerical mismatches.

## 5. Running tests

From the project root, with the configured virtual environment active:

```powershell
python -m pip install -r requirements-dev.txt
python -m pip check
python -m pytest tests/ -m "not snapshot" -q
```

Expected portable result: `1026 passed, 15 deselected`.

With the original reference snapshot available:

```powershell
python -m pytest tests/ --cov=scraper --cov=processing --cov=database --cov=main --cov-branch --cov-report=term-missing --cov-report=html -q
```

Expected reference result: `1041 passed`, combined coverage approximately 93%. Open `htmlcov/index.html` for the detailed report. For portable coverage, add `-m "not snapshot"`.

Markers defined in `pytest.ini`: `unit`, `integration`, `snapshot`.

## 6. Scope and limitations

Coverage measures execution, not proof of correctness. Some exception paths and branches remain uncovered, especially in main.py and database loading. Notebook cells, live HTTP acquisition, alternative website layouts and cross-platform compatibility are not covered by these measurements. Snapshot-dependent assertions require the reference data. Synthetic tests validate software behavior rather than market representativeness.

See [Reproducibility Documentation](REPRODUCIBILITY.md) for independent validation and historical baselines.
