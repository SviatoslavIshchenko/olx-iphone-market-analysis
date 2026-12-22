
# Testing Documentation


> **Current testing status**
>
> Following the implementation of data quality reporting,
> data cleaning, feature engineering, and SQLite integration,
> the project contains 1034 automated tests.
>
> All 1034 tests passed in the working development environment.
>
> The latest additions include 44 data cleaning tests
> and 15 database tests.
>
> The detailed results below document the historical
> 781-test implementation baseline.


## OLX iPhone Market Analysis

**Testing scope:** Web Scraping and Data Quality Pipeline\
**Python version:** 3.12.10\
**Testing framework:** pytest 9.2.0\
**Coverage tool:** coverage.py 7.18.0\
**Coverage plugin:** pytest-cov 7.1.0\
**Validation date:** December 21, 2026\
**Testing status:** PASSED

---

## 1. Testing Overview

The testing framework was developed to ensure the reliability,
consistency, correctness, and reproducibility of the web scraping
and data quality components of the OLX iPhone Market Analysis
project.

The primary testing objectives include:

- Validation of local HTML loading.
- Verification of HTML parsing and product extraction.
- Validation of JSON-LD structured data extraction.
- Verification of HTML and JSON-LD data integration.
- Validation of URL normalization.
- Assessment of data completeness and uniqueness.
- Verification of price normalization.
- Detection of title, price, and currency inconsistencies.
- Validation of data quality report generation.
- Verification of deterministic processing.
- Validation of JSON serialization.
- Verification of test reproducibility in an independent
  virtual environment.

The testing strategy combines unit testing, integration testing,
snapshot-based regression testing, and code coverage analysis.

---

## 2. Testing Architecture

The testing architecture consists of three complementary layers.

| Testing Layer | Test Cases | Purpose |
|---|---:|---|
| Unit Testing | 575 | Validation of individual functions |
| Synthetic Integration Testing | 191 | Validation of the complete processing pipeline |
| Snapshot Regression Testing | 15 | Validation against the original HTML snapshot |
| **Total** | **781** | **Comprehensive pipeline validation** |

The synthetic integration tests are independent of the original
OLX HTML snapshot.

Snapshot regression tests are optional and are automatically
skipped when the original HTML file is unavailable.

### 2.1. Test Directory Structure

```text
tests/
├── fixtures/
│   └── olx_sample.html
├── test_fetcher.py
├── test_parser.py
├── test_quality.py
├── test_pipeline.py
└── test_integration.py
```

### 2.2. Testing Workflow

```mermaid
flowchart TD
    A[HTML Input] --> B[HTML Loading]
    B --> C[HTML Parsing]
    C --> D[JSON-LD Extraction]
    D --> E[Product Data Integration]
    E --> F[Data Quality Validation]
    F --> G[Quality Report Generation]
    G --> H[JSON Serialization]
    H --> I[Test Result Validation]
```

---

## 3. Testing Environment

The project was tested in two separate Python environments.

### 3.1. Environment Specifications

| Component | Version |
|---|---|
| Operating System | Windows |
| Python | 3.12.10 |
| pytest | 9.2.0 |
| pytest-cov | 7.1.0 |
| coverage.py | 7.18.0 |

### 3.2. Environment Types

**Working Environment**

The primary development environment containing the original
HTML snapshot, project source code, and all test modules.

**Clean Environment**

An independently created virtual environment containing
a temporary copy of the source code, test modules,
configuration files, and synthetic HTML fixture.

The original HTML snapshot was intentionally excluded
from the clean environment.

### 3.3. Dependency Management

Project dependencies are defined in:

- `requirements.txt`
- `requirements-dev.txt`

The development requirements include the libraries required
for automated testing and coverage analysis.

---

## 4. Unit Testing

Unit tests validate individual functions independently
of the complete data processing pipeline.

A total of 575 unit tests were implemented.

| Test Module | Test Cases | Status |
|---|---:|---|
| test_fetcher.py | 17 | PASSED |
| test_parser.py | 354 | PASSED |
| test_quality.py | 204 | PASSED |
| **Total** | **575** | **PASSED** |

### 4.1. HTML Loading Tests

The fetcher tests validate:

- Successful loading of local HTML files.
- UTF-8 encoding and Unicode content.
- Preservation of text content.
- Empty and whitespace-only files.
- Missing files.
- Invalid file paths.
- Large HTML files.
- Deterministic loading.
- Preservation of source file contents.

### 4.2. Parser Tests

The parser tests validate the following functions:

| Function | Test Cases |
|---|---:|
| create_soup | 14 |
| extract_json_ld | 30 |
| extract_offers | 46 |
| extract_cards | 22 |
| extract_text | 36 |
| normalize_url | 39 |
| parse_card | 41 |
| build_offer_index | 37 |
| parse_offer | 59 |
| extract_products | 30 |
| **Total** | **354** |

The tests cover valid inputs, missing fields, malformed
structures, boundary conditions, duplicate offers,
URL normalization, and product data integration.

### 4.3. Data Quality Tests

The data quality tests validate the following functions:

| Function | Test Cases |
|---|---:|
| calculate_completeness | 6 |
| check_uniqueness | 8 |
| calculate_json_ld_coverage | 7 |
| check_title_consistency | 10 |
| normalize_html_price | 47 |
| normalize_json_price | 69 |
| check_price_consistency | 41 |
| generate_quality_report | 16 |
| **Total** | **204** |

The tests include:

- Valid and invalid input scenarios.
- Missing and empty values.
- Duplicate identifiers.
- Numerical boundary conditions.
- Currency validation.
- Price normalization.
- Consistency calculations.
- Empty datasets.
- Report structure validation.
- Exception handling through fault injection.

---

## 5. Integration Testing

Integration tests verify the interaction between the
HTML loading, parsing, and data quality modules.

A total of 206 integration tests were implemented.

### 5.1. Synthetic Pipeline Tests

The synthetic pipeline tests validate the complete
processing workflow using a controlled HTML fixture.

| Validation Area | Test Cases |
|---|---:|
| HTML Loading and Product Structure | 17 |
| JSON-LD Extraction and Data Integration | 35 |
| Completeness and Uniqueness | 21 |
| Price Normalization | 25 |
| Title, Price, and Currency Consistency | 24 |
| Comprehensive Quality Report | 49 |
| Serialization and Reproducibility | 20 |
| **Total** | **191** |

### 5.2. Snapshot Regression Tests

An additional 15 integration tests validate the processing
pipeline against the original OLX HTML snapshot.

These tests verify:

- Product extraction results.
- Product schema consistency.
- HTML field completeness.
- Advertisement identifier uniqueness.
- URL uniqueness and normalization.
- JSON-LD availability.
- Price normalization.
- Title and price consistency.
- Expected data quality metrics.
- JSON serialization.
- Deterministic processing.

The snapshot tests are automatically skipped when the
original HTML file is unavailable.

---

## 6. Synthetic Test Fixture

The synthetic HTML fixture is located at:

`tests/fixtures/olx_sample.html`

The fixture contains eight artificial product listings
designed to represent controlled data quality scenarios.

It does not contain actual seller information.

### 6.1. Fixture Characteristics

| Metric | Value |
|---|---:|
| Product Listings | 8 |
| Product Fields | 17 |
| Total Data Values | 136 |
| Non-missing Values | 108 |
| Missing Values | 28 |
| Listings with JSON-LD | 5 |
| Listings without JSON-LD | 3 |
| Duplicate Advertisement IDs | 0 |
| Duplicate URLs | 0 |

### 6.2. Controlled Data Quality Scenarios

The fixture includes:

- Fixed-price listings.
- Negotiable-price listings.
- Exchange-only listings.
- Listings without JSON-LD data.
- Missing location information.
- Title inconsistencies.
- Price inconsistencies.
- Currency inconsistencies.
- URLs containing query parameters and fragments.

These scenarios enable deterministic validation of both
successful processing and inconsistency detection.

### 6.3. Expected Quality Metrics

| Metric | Expected Value |
|---|---:|
| Overall Completeness | 79.41% |
| Advertisement ID Uniqueness | 100.00% |
| URL Uniqueness | 100.00% |
| JSON-LD Coverage | 62.50% |
| HTML Price Coverage | 87.50% |
| JSON Price Coverage | 62.50% |
| JSON Price Validity | 100.00% |
| Title Consistency | 80.00% |
| Price Consistency | 60.00% |
| Title Mismatches | 1 |
| Price Mismatches | 1 |
| Currency Mismatches | 1 |

The deliberately introduced inconsistencies are expected
fixture characteristics rather than software defects.

---

## 7. Data Quality Validation

The data quality framework evaluates several dimensions
of the extracted product dataset.

### 7.1. Completeness

Completeness measures the proportion of non-missing
values relative to the total number of expected values.

```text
Completeness = Non-missing Values / Total Values × 100%
```

Missing values include None and whitespace-only strings.

Numerical zero and Boolean False are treated as valid values.

### 7.2. Uniqueness

Uniqueness measures the proportion of distinct non-missing
values for a selected field.

```text
Uniqueness = Unique Values / Non-missing Values × 100%
```

Advertisement identifiers and normalized URLs are evaluated
independently.

### 7.3. JSON-LD Coverage

```text
JSON-LD Coverage = Listings with JSON-LD / Total Listings × 100%
```

This metric measures structured data availability.

### 7.4. Price Normalization

HTML and JSON-LD prices are normalized using Decimal-based
processing.

Exchange-only listings are not interpreted as numerical
prices.

Price normalization coverage and consistency are evaluated
as separate quality dimensions.

### 7.5. Data Consistency

```text
Consistency = Matched Records / Compared Records × 100%
```

Title and price consistency are calculated independently.

Price validation distinguishes numerical price mismatches
from currency mismatches.

Comparison coverage is reported separately to prevent
consistency metrics from overstating the available evidence.

Undefined percentages are represented as None in Python
and null in serialized JSON reports.

### 7.6. Original Snapshot Quality Metrics

The original HTML snapshot contains 51 product listings.

| Metric | Observed Value |
|---|---:|
| Product Listings | 51 |
| Product Fields | 17 |
| Total Data Values | 867 |
| Non-missing Values | 588 |
| Missing Values | 279 |
| Overall Completeness | 67.82% |
| Advertisement ID Uniqueness | 100.00% |
| URL Uniqueness | 100.00% |
| JSON-LD Coverage | 39.22% |
| HTML Price Coverage | 98.04% |
| JSON Price Coverage | 39.22% |
| JSON Price Validity | 100.00% |
| Title Consistency | 100.00% |
| Price Consistency | 100.00% |

Title and price consistency were evaluated for 20 comparable
records, representing 39.22% of the original dataset.

These results describe the available snapshot and should not
be generalized to the entire OLX marketplace.

---

## 8. Code Coverage

Code coverage was measured using both statement coverage
and branch coverage.

### 8.1. Coverage Results

| Module | Statements | Missing | Branches | Partial Branches | Coverage |
|---|---:|---:|---:|---:|---:|
| scraper/__init__.py | 0 | 0 | 0 | 0 | 100% |
| scraper/fetcher.py | 9 | 0 | 4 | 0 | 100% |
| scraper/parser.py | 103 | 0 | 40 | 0 | 100% |
| scraper/quality.py | 155 | 0 | 52 | 0 | 100% |
| **Total** | **267** | **0** | **96** | **0** | **100%** |

### 8.2. Coverage Summary

- Statement Coverage: 100%
- Branch Coverage: 100%
- Covered Statements: 267 of 267
- Covered Branches: 96 of 96
- Missing Statements: 0
- Partial Branches: 0

The coverage results were reproduced in both the working
environment and the independently created clean environment.

### 8.3. HTML Coverage Report

The interactive HTML coverage report can be generated
locally using pytest-cov.

An archived clean-environment coverage report was also
retained in the project reports directory.

### 8.4. Working Environment Coverage Evidence

The following screenshot presents the actual HTML coverage
report generated in the working development environment
on December 21, 2026, at 00:11 (UTC+02:00).

<p align="center">
  <img src="../images/test_coverage_report.png"
       alt="Working Environment Coverage Report"
       width="1000">
</p>

<p align="center">
  <em>Figure 1. Statement and branch coverage in the working development environment.</em>
</p>

The report confirms:

- Statement coverage: 100%.
- Branch coverage: 100%.
- Covered statements: 267 of 267.
- Covered branches: 96 of 96.
- Missing statements: 0.
- Partial branches: 0.

The corresponding pytest execution completed with
781 passed tests and no failures.

For independent environment verification, see the
[Reproducibility Documentation](REPRODUCIBILITY.md).

---

## 9. Test Execution

All commands should be executed from the project root
directory using the configured Python virtual environment.

### 9.1. Install Development Dependencies

```bash
python -m pip install -r requirements-dev.txt
```

### 9.2. Validate Dependencies

```bash
python -m pip check
```

### 9.3. Run All Tests

```bash
python -m pytest
```

### 9.4. Run Unit Tests

```bash
python -m pytest -m unit
```

### 9.5. Run Integration Tests

```bash
python -m pytest -m integration
```

### 9.6. Run Synthetic Integration Tests

```bash
python -m pytest -m "integration and not snapshot"
```

### 9.7. Run Snapshot Regression Tests

```bash
python -m pytest -m snapshot
```

### 9.8. Run Tests Without the Original Snapshot

```bash
python -m pytest -m "not snapshot"
```

### 9.9. Generate Statement and Branch Coverage

```bash
python -m pytest --cov=scraper --cov-branch --cov-report=term-missing
```

### 9.10. Generate HTML Coverage Report

```bash
python -m pytest --cov=scraper --cov-branch --cov-report=html
```

The generated report is located at:

`htmlcov/index.html`

### 9.11. Enforce the Coverage Threshold

```bash
python -m pytest --cov=scraper --cov-branch --cov-report=term-missing --cov-fail-under=100
```

### 9.12. Pytest Markers

| Marker | Description |
|---|---|
| unit | Tests of individual functions and modules |
| integration | Tests of interacting project components |
| snapshot | Regression tests requiring the original HTML snapshot |

Test discovery and marker definitions are configured
in `pytest.ini`.

---

## 10. Testing Results

### 10.1. Working Environment

| Metric | Result |
|---|---:|
| Total Test Cases | 781 |
| Passed Tests | 781 |
| Failed Tests | 0 |
| Skipped Tests | 0 |
| Statement Coverage | 100% |
| Branch Coverage | 100% |

### 10.2. Clean Environment

| Metric | Result |
|---|---:|
| Total Test Cases | 781 |
| Passed Tests | 766 |
| Failed Tests | 0 |
| Skipped Tests | 15 |
| Statement Coverage | 100% |
| Branch Coverage | 100% |

The skipped tests were optional snapshot regression tests.

Their exclusion did not reduce statement or branch coverage.

### 10.3. Test Success Rate

```text
Working Environment: 781 / 781 = 100%
Clean Environment:   766 / 766 = 100%
```

Skipped tests are excluded from the success rate denominator.

### 10.4. Snapshot-independent Test Ratio

```text
Snapshot-independent Test Ratio = 766 / 781 × 100%
                                = 98.08%
```

A total of 766 test cases can be executed independently
of the original OLX HTML snapshot.

---

## 11. Testing Limitations

The testing results should be interpreted within the
following limitations:

- Testing was performed on Windows using Python 3.12.10.
- Cross-platform compatibility has not yet been verified.
- The tests do not validate live HTTP requests to OLX.
- The original HTML snapshot represents a limited dataset.
- Synthetic fixtures cannot represent every possible
  marketplace HTML structure.
- Changes to the OLX website may require parser updates.
- Complete code coverage does not guarantee the absence
  of software defects.
- Direct dependency versions are pinned, but transitive
  dependency versions may vary.
- Coverage measurements apply to the current scraper
  package rather than the entire future project.
- Data cleaning, database storage, statistical modeling,
  and market analytics are outside the current testing scope.

---

## 12. Conclusion

The current web scraping and data quality pipeline was
validated through 781 automated test cases, including
575 unit tests, 191 synthetic integration tests, and
15 optional snapshot regression tests.

All 781 tests passed in the working environment.

An independent clean-environment verification confirmed
that 766 snapshot-independent tests passed successfully,
while the remaining 15 snapshot tests were correctly skipped.

Both environments achieved 100% statement coverage and
100% branch coverage for the current scraper package.

The results demonstrate reproducible execution of the
implemented testing scenarios, reliable processing of the
validated input structures, and consistent generation of
data quality metrics.

The validated pipeline provides a tested foundation for
the subsequent data cleaning, database integration,
exploratory data analysis, statistical modeling,
and market analytics stages.

---

**Project:** OLX iPhone Market Analysis

**Testing status:** PASSED

**Documentation version:** 1.0
