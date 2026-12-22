
# OLX iPhone Market Analysis

### Web Scraping | Data Quality Engineering | Statistical & Economic Analysis

![Python](https://img.shields.io/badge/Python-3.12.10-3776AB)
![Tests](https://img.shields.io/badge/tests-1034%20passed-brightgreen)
![Combined Code Coverage](https://img.shields.io/badge/combined%20coverage-92%25-brightgreen)
![Scraper Statement Coverage](https://img.shields.io/badge/scraper%20statement%20coverage-100%25-brightgreen)
![Scraper Branch Coverage](https://img.shields.io/badge/scraper%20branch%20coverage-100%25-brightgreen)
![Reproducibility](https://img.shields.io/badge/Reproducibility-Validated-brightgreen)
![Status](https://img.shields.io/badge/Status-In_Development-blue)

---

## 1. Project Overview

OLX iPhone Market Analysis is an end-to-end data analytics
project designed to investigate the Ukrainian secondary
smartphone market using publicly available product listings.

The project combines web data extraction, data quality
assessment, automated testing, statistical analysis,
econometric modeling, and business-oriented market research.

The primary objective is to transform unstructured marketplace
information into reliable analytical datasets that can support
economic research, pricing analysis, and data-driven
decision-making.

The project follows a modular architecture with particular
attention to:

- Data reliability and consistency.
- Reproducible analytical workflows.
- Automated software testing.
- Transparent data quality assessment.
- Statistical and economic interpretation.
- Maintainable and extensible Python code.

---

## 2. Business Objectives

The project is designed to address practical questions
related to smartphone market structure and pricing.

The planned analytical objectives include:

- Analyze the structure of iPhone listings.
- Investigate price distributions across iPhone models.
- Compare prices between new and used devices.
- Evaluate regional differences in asking prices.
- Identify unusual prices and potential outliers.
- Analyze the relationship between product characteristics
  and asking prices.
- Analyze cross-sectional price differences by model age.
- Develop statistical and econometric pricing models.
- Identify potential market segments.
- Generate business-oriented analytical recommendations.

The analysis focuses on advertised asking prices rather
than confirmed transaction prices.

---

## 3. Project Status

The project is currently under active development.

| Component | Status |
|---|---|
| Project architecture | Completed |
| Environment configuration | Completed |
| Local HTML loading | Completed |
| HTML listing extraction | Completed |
| JSON-LD extraction | Completed |
| HTML and JSON-LD integration | Completed |
| Data quality assessment | Completed |
| Unit testing | Completed |
| Integration testing | Completed |
| Scraper statement and branch coverage | Completed (100%) |
| Clean environment verification | Completed (pre-reporting baseline) |
| Testing documentation | Completed |
| Quality report persistence | Completed |
| Live data acquisition | Planned |
| Data cleaning and transformation | Completed |
| Database integration | Completed |
| Exploratory data analysis | Completed |
| Statistical and econometric modeling | Planned |
| Market analytics and visualization | Planned |
| Final analytical report | Planned |

The current implementation provides a tested and reproducible
foundation for the subsequent analytical stages.

---

## 4. Key Achievements

| Metric | Result |
|---|---:|
| Extracted product listings | 51 |
| Fields per listing | 17 |
| Total data values | 867 |
| Automated tests | 1034 |
| Original scraper unit tests | 769 |
| Original scraper integration tests | 206 |
| Data cleaning tests | 44 |
| Database tests | 15 |
| Portable automated tests | 1019 |
| Statement coverage | 100% |
| Branch coverage | 100% |
| Covered statements | 420 / 420 |
| Covered branches | 178 / 178 |
| Direct dependency version pins | 18 |
| Clean environment verification | Passed (pre-reporting baseline) |
| JSON quality report generation | Completed |
| Report schema version | 1.0.0 |

All reported extraction metrics are based on the current
local HTML snapshot.

Testing and coverage results refer to the implemented
scraper package.

---

## 5. Technology Stack

### Core Technologies

| Technology | Purpose |
|---|---|
| Python 3.12.10 | Core programming language |
| BeautifulSoup4 | HTML parsing |
| lxml | HTML and XML processing |
| Requests | Planned HTTP data acquisition |
| JSON | Structured data processing |
| Decimal | Precise price normalization |
| pathlib | Cross-platform path management |

### Data Analytics Technologies

The following libraries are configured for the subsequent
analytical stages.

| Technology | Purpose |
|---|---|
| pandas | Data manipulation and transformation |
| NumPy | Numerical computation |
| SciPy | Statistical analysis |
| statsmodels | Econometric modeling |
| scikit-learn | Predictive modeling |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Jupyter | Interactive analytical research |
| OpenPyXL | Excel data export |

### Testing and Development

| Technology | Purpose |
|---|---|
| pytest | Automated testing |
| pytest-cov | Test coverage integration |
| coverage.py | Statement and branch coverage |
| Git | Version control |
| GitHub | Repository management |
| PyCharm | Development environment |

---

## 6. Project Architecture

The project follows a modular data processing architecture.

```mermaid
flowchart TD
    A[Local HTML Snapshot] --> B[HTML Loader]
    B --> C[HTML Parser]
    C --> D[HTML Product Cards]
    C --> E[JSON-LD Metadata]
    D --> F[Product Integration]
    E --> F
    F --> G[Structured Product Records]
    G --> H[Data Quality Assessment]
    H --> I[Data Quality Report]
    I --> Q[Report Metadata and Validation]
    Q --> R[JSON Report Persistence]
    R --> S[Report Loading and Verification]

    G --> J[Data Cleaning and Feature Engineering]
    J --> K[SQLite Database and SQL Analytics]
    K --> L[Exploratory Data Analysis]
    L -.-> M[Statistical and Econometric Modeling]
    M -.-> N[Market Analytics]
    N -.-> O[Business Recommendations]

    P[Automated Testing] --> B
    P --> C
    P --> F
    P --> H
    P --> Q
    P --> R
    P --> S
    P --> J
    P --> K
```

Solid connections represent the implemented processing
workflow.

Dashed connections represent planned analytical stages.

---

## 7. Repository Structure

```text
olx-iphone-market-analysis/
│
├── config/
│   ├── __init__.py
│   └── settings.py
│
├── scraper/
│   ├── __init__.py
│   ├── fetcher.py
│   ├── parser.py
│   ├── quality.py
│   └── reporting.py
│
├── processing/
│   ├── cleaning.py
│   └── exporting.py
│
├── database/
│   ├── db_manager.py
│   ├── loading.py
│   ├── queries.py
│   ├── schema.sql
│   └── views.sql
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   └── 01_exploratory_data_analysis.ipynb
│
├── docs/
│   ├── TESTING.md
│   └── REPRODUCIBILITY.md
│
├── images/
│   ├── test_coverage_report.png
│   ├── clean_environment_coverage.png
│   ├── eda_price_distribution.png
│   ├── eda_market_segmentation.png
│   ├── eda_price_variability.png
│   ├── eda_correlation_matrix.png
│   └── eda_price_determinants.png
│
├── logs/
├── reports/
│
├── tests/
│   ├── fixtures/
│   │   └── olx_sample.html
│   ├── test_fetcher.py
│   ├── test_parser.py
│   ├── test_quality.py
│   ├── test_reporting.py
│   ├── test_integration.py
│   ├── test_pipeline.py
│   ├── test_cleaning.py
│   └── test_database.py
│
├── .gitignore
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

The repository follows a modular architecture separating
data extraction, quality engineering, data processing,
relational storage, and statistical analysis.

Local datasets, generated databases, virtual environments,
temporary files, and coverage artifacts are excluded
from version control where configured in `.gitignore`.

The public repository includes the analytical source code,
synthetic test fixtures, documentation, and selected
analytical visualizations.

---

## 8. Data Collection and Extraction

### 8.1. Data Source

The project uses publicly accessible iPhone product listing
information from the OLX Ukraine marketplace.

Source:

https://www.olx.ua/

The current implementation processes a locally stored HTML
snapshot.

Live HTTP acquisition is not yet implemented as part of the
validated processing pipeline.

### 8.2. HTML Data Extraction

The HTML parser extracts product information directly
from marketplace listing cards.

| Field | Description |
|---|---|
| ad_id | Unique advertisement identifier |
| title | Product listing title |
| price_raw | Original advertised price |
| location_date_raw | Original location and date information |
| url | Normalized product URL |
| delivery_available | Delivery availability indicator |
| raw_text | Original listing card text |

### 8.3. JSON-LD Data Extraction

Structured JSON-LD metadata provides additional information
when available.

| Field | Description |
|---|---|
| json_title | Structured product title |
| json_price | Structured product price |
| currency | Currency code |
| condition_raw | Product condition metadata |
| availability_raw | Product availability metadata |
| area_raw | Geographic area metadata |
| image_count | Number of available images |
| image_url | First available image URL |
| price_valid_until | Price validity date |
| has_json_ld | JSON-LD availability indicator |

### 8.4. Data Integration

HTML product cards and JSON-LD metadata are integrated
using normalized product URLs.

The integration process:

- Removes URL query parameters and fragments.
- Converts relative URLs into absolute URLs.
- Preserves the HTML listing as the primary record.
- Adds structured metadata when available.
- Retains missing metadata as null values.
- Preserves the original product listing information.

The resulting dataset contains 17 fields per product record.

---

## 9. Data Quality Assessment

Data quality assessment is implemented as an independent
component of the processing pipeline.

The quality module evaluates:

- Dataset completeness.
- Advertisement identifier uniqueness.
- Product URL uniqueness.
- JSON-LD coverage.
- HTML price normalization.
- JSON-LD price normalization.
- Title consistency.
- Price consistency.
- Currency consistency.

### 9.1. Data Completeness

| Metric | Result |
|---|---:|
| Total records | 51 |
| Total fields | 17 |
| Total values | 867 |
| Non-missing values | 588 |
| Missing values | 279 |
| Overall completeness | 67.82% |

All primary HTML fields and the JSON-LD availability
indicator are complete.

The lower overall completeness is primarily associated
with optional JSON-LD metadata.

### 9.2. Data Uniqueness

| Metric | Result |
|---|---:|
| Unique advertisement identifiers | 51 |
| Duplicate advertisement identifiers | 0 |
| Advertisement identifier uniqueness | 100% |
| Unique product URLs | 51 |
| Duplicate product URLs | 0 |
| Product URL uniqueness | 100% |

### 9.3. JSON-LD Coverage

| Metric | Result |
|---|---:|
| Listings with JSON-LD | 20 |
| Listings without JSON-LD | 31 |
| JSON-LD coverage | 39.22% |

The absence of JSON-LD metadata does not prevent HTML
product records from being extracted.

### 9.4. Price Normalization

| Metric | Result |
|---|---:|
| Total HTML prices | 51 |
| Successfully normalized HTML prices | 50 |
| Non-normalized HTML prices | 1 |
| HTML price normalization coverage | 98.04% |
| Available JSON-LD prices | 20 |
| Valid JSON-LD prices | 20 |
| JSON-LD price validity | 100% |

The non-normalized HTML price corresponds to an exchange
listing rather than a numerical asking price.

Exchange listings are retained in the extracted dataset.

### 9.5. Cross-Source Consistency

| Metric | Title Consistency | Price Consistency |
|---|---:|---:|
| Compared records | 20 | 20 |
| Matched records | 20 | 20 |
| Mismatched records | 0 | 0 |
| Consistency | 100% | 100% |
| Comparison coverage | 39.22% | 39.22% |

The consistency percentages apply only to comparable
records containing the required information from both
data sources.

They do not imply that all 51 records were independently
validated against JSON-LD metadata.


### 9.6. Data Quality Reporting

The reporting module provides structured JSON persistence
for data quality assessment results.

Implemented capabilities:

- Report metadata generation.
- SHA-256 source file fingerprinting.
- Timezone-aware timestamps.
- Versioned report schema.
- Structural and numerical validation.
- UTF-8 JSON serialization.
- Atomic file writing.
- Strict JSON loading.
- Exception handling and recovery.

| Report Metric | Result |
|---|---|
| Report schema version | 1.0.0 |
| Metadata fields | 8 |
| Quality report sections | 7 |
| Source records | 51 |
| Generated report size | 6,885 bytes |
| JSON round-trip validation | Passed |
| Source integrity validation | Passed |

The reporting module is implemented in:

`scraper/reporting.py`

The generated report is stored locally at:

`reports/data_quality_report.json`

The generated JSON report is excluded from version control
and can be reproduced using the processing pipeline.


### 9.7. Data Cleaning and Feature Engineering

The data processing module transforms extracted
marketplace records into structured analytical datasets.

The implemented functionality includes:

- Price normalization and currency standardization.
- iPhone model and generation identification.
- Storage capacity extraction and normalization.
- Product condition classification.
- Battery health extraction.
- Product problem and warranty indicators.
- Geographic information extraction.
- Listing date normalization.
- Model age calculation.
- Price segmentation.
- Logarithmic transformations.
- Analytical and regression eligibility indicators.
- CSV and multi-sheet Excel export.

#### Analytical Dataset Summary

| Metric | Result |
|---|---:|
| Original records | 51 |
| Original fields | 17 |
| Engineered fields | 40 |
| Total analytical fields | 57 |
| Unique listing IDs | 51 |
| Market analysis records | 50 |
| Market analysis coverage | 98.04% |
| Regression-ready records | 38 |
| Regression coverage | 74.51% |
| Data cleaning tests | 44 |

---

### 9.8. Relational Database and SQL Analytics

The project implements a relational SQLite database
for structured data storage and analytical querying.

The database architecture supports:

- Relational data organization.
- Historical market snapshots.
- Primary and foreign key constraints.
- Transactional data loading.
- Duplicate prevention.
- SQL views and indexes.
- Parameterized analytical queries.
- Integration with Pandas and Jupyter Notebook.

| Database Component | Result |
|---|---:|
| Relational tables | 3 |
| SQL views | 6 |
| Explicit indexes | 4 |
| Analytical SQL queries | 7 |
| Database tests | 15 |

Historical storage is supported by the database
architecture. The current dataset contains only one
market snapshot and does not support longitudinal
price analysis.

---

### 9.9. Exploratory Data Analysis

The exploratory analysis is implemented in a dedicated
Jupyter Notebook using data retrieved from SQLite.

[View the Exploratory Data Analysis Notebook](notebooks/01_exploratory_data_analysis.ipynb)

#### Key Market Indicators

| Indicator | Result |
|---|---:|
| Valid price observations | 50 |
| Unique iPhone models | 24 |
| Unique locations | 31 |
| Mean asking price | UAH 12,634.08 |
| Median asking price | UAH 8,200.00 |
| Minimum asking price | UAH 200.00 |
| Maximum asking price | UAH 53,200.00 |
| Coefficient of variation | 95.13% |
| Used smartphone share | 90% |
| Listings below UAH 10,000 | 56% |
| IQR outliers | 2 |

#### Price Distribution

![Price Distribution](images/eda_price_distribution.png)

The original price distribution demonstrates positive
skewness. Logarithmic transformation improves its
distributional characteristics and provides a basis
for considering a logarithmic regression specification.

#### Market Segmentation

![Market Segmentation](images/eda_market_segmentation.png)

The sample is concentrated in the lower price segments,
with 56% of listings priced below UAH 10,000.

#### Price Variability

![Price Variability](images/eda_price_variability.png)

Within-generation coefficients of variation range from
12.87% to 55.01% for groups containing at least three
observations, compared with 95.13% for the full
market analysis sample.

#### Correlation Analysis

![Correlation Analysis](images/eda_correlation_matrix.png)

| Price Determinant | Pearson r | Spearman rho |
|---|---:|---:|
| Model age | -0.8819 | -0.8926 |
| Log storage capacity | 0.7252 | 0.7253 |
| Premium variant | 0.4853 | 0.4958 |
| New condition | 0.2116 | 0.2268 |

Model age, storage capacity, and premium variants
demonstrate statistically significant bivariate
associations with log prices after Holm correction.

#### Potential Price Determinants

![Price Determinants](images/eda_price_determinants.png)

The exploratory results support further investigation
using a multivariate hedonic pricing model.

All findings describe a small, non-random market
snapshot and should not be interpreted as causal
or nationally representative estimates.

The source HTML, processed datasets, and SQLite
database are excluded from the public repository.
Re-executing the analytical notebook requires a
locally prepared database.

---

## 10. Testing and Code Coverage

The project includes a comprehensive automated testing
framework covering data extraction, quality assessment,
data processing, and database integration.

### 10.1. Testing Architecture

| Test Module | Test Type | Tests |
|---|---|---:|
| test_fetcher.py | Unit | 17 |
| test_parser.py | Unit | 354 |
| test_quality.py | Unit | 204 |
| test_reporting.py | Unit | 194 |
| test_pipeline.py | Integration | 191 |
| test_integration.py | Snapshot integration | 15 |
| test_cleaning.py | Data processing | 44 |
| test_database.py | Database testing | 15 |
| **Total** | | **1034** |


The testing framework covers:

- Expected functional behavior.
- Boundary conditions.
- Missing and invalid input.
- Exception handling.
- Data consistency.
- Data normalization.
- Cross-component integration.
- JSON serialization.
- Deterministic processing.
- Snapshot regression testing.

### 10.2. Code Coverage

| Module | Statements | Branches | Coverage |
|---|---:|---:|---:|
| scraper/fetcher.py | 9 | 4 | 100% |
| scraper/parser.py | 103 | 40 | 100% |
| scraper/quality.py | 155 | 52 | 100% |
| scraper/reporting.py | 153 | 82 | 100% |
| **Total** | **420** | **178** | **100%** |


All measured statements and branches in the implemented
scraper package were covered.

<p align="center">
  <img src="images/test_coverage_report.png"
       alt="Working Environment Test Coverage Report"
       width="1000">
</p>

<p align="center">
  <em>Figure 1. Statement and branch coverage in the working development environment.</em>
</p>

### 10.3. Testing Results

The full test suite executed in the working development
environment produced:

```text
1034 passed
Combined statement and branch coverage: 92%
Scraper statement and branch coverage: 100%
```

Coverage measures execution of the implemented code.
It does not guarantee the absence of defects or establish
coverage of future analytical modules.

Detailed testing information is available in the
[Testing Documentation](docs/TESTING.md).

---

## 11. Reproducibility

> **Reproducibility baseline:** The results presented in
> this section refer to the pre-reporting implementation,
> which included 781 automated tests, 267 statements,
> and 96 branches.
>
> The subsequent scraper implementation included 975 tests,
> 420 statements, and 178 branches, with 100% statement
> and branch coverage in the working development environment.
>
> The extended project now includes 1034 passing tests.
> Combined coverage across scraper, processing, and
> database modules is 92%.
> Independent clean environment verification of the
> latest implementation remains pending.
> Independent clean environment verification of the extended
> implementation has not yet been repeated.

The project was independently validated in a newly created
Python virtual environment.

The clean environment verification included:

- Python environment isolation.
- Dependency installation from requirements files.
- Direct dependency version validation.
- Dependency conflict detection.
- Package import validation.
- Functional dependency smoke testing.
- Independent unit testing.
- Independent integration testing.
- Full statement and branch coverage measurement.

### 11.1. Environment Comparison

| Metric | Working Environment | Clean Environment |
|---|---:|---:|
| Python version | 3.12.10 | 3.12.10 |
| Installed packages | 126 | 126 |
| Validated direct dependency pins | 17 | 17 |
| Dependency conflicts | 0 | 0 |
| Passed tests | 781 | 766 |
| Skipped tests | 0 | 15 |
| Failed tests | 0 | 0 |
| Statement coverage | 100% | 100% |
| Branch coverage | 100% | 100% |

The 15 skipped tests depend on the original local HTML
snapshot, which was intentionally excluded from the
clean environment.

All portable tests passed successfully.

<p align="center">
  <img src="images/clean_environment_coverage.png"
       alt="Clean Environment Test Coverage Report"
       width="1000">
</p>

<p align="center">
  <em>Figure 2. Statement and branch coverage reproduced in an independent clean environment.</em>
</p>

### 11.2. Portable Testing

A synthetic HTML fixture is included in the repository.

The fixture supports independent validation without access
to the original marketplace HTML snapshot.

| Metric | Result |
|---|---:|
| Portable tests | 766 |
| Snapshot-dependent tests | 15 |
| Portable test proportion | 98.08% |
| Clean environment statement coverage | 100% |
| Clean environment branch coverage | 100% |

The environment verification was conducted on Windows
using Python 3.12.10.

Detailed information is available in the
[Reproducibility Documentation](docs/REPRODUCIBILITY.md).

---

## 12. Installation and Usage

### 12.1. Requirements

- Python 3.12.10 is the validated Python version.
- Git.
- Internet access for dependency installation.

### 12.2. Clone the Repository

```bash
git clone https://github.com/SviatoslavIshchenko/olx-iphone-market-analysis.git
cd olx-iphone-market-analysis
```

### 12.3. Create a Virtual Environment

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
```

### 12.4. Install Dependencies

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
```

The development requirements include both the main project
dependencies and the testing tools.

### 12.5. Validate Dependencies

```powershell
& ".\.venv\Scripts\python.exe" -m pip check
```

### 12.6. Run the Automated Tests

```powershell
& ".\.venv\Scripts\python.exe" -m pytest tests/ -q
```

Expected results without the original HTML snapshot:

```text
1019 passed, 15 skipped (expected without the source snapshot)
```

### 12.7. Run Unit Tests

```powershell
& ".\.venv\Scripts\python.exe" -m pytest tests/ -m unit -q
```

### 12.8. Run Portable Integration Tests

```powershell
& ".\.venv\Scripts\python.exe" -m pytest tests/ -m "integration and not snapshot" -q
```

### 12.9. Generate a Coverage Report

```powershell
& ".\.venv\Scripts\python.exe" -m pytest tests/ --cov=scraper --cov-branch --cov-report=term-missing --cov-report=html --cov-fail-under=100
```

Open the generated HTML coverage report:

```powershell
Start-Process ".\htmlcov\index.html"
```

### 12.10. Run the Processing Pipeline

The following example demonstrates the implemented
pipeline using the portable synthetic HTML fixture.

Run Python from the project root directory.

```python
import json
from pathlib import Path

from scraper.fetcher import load_local_html
from scraper.parser import extract_products
from scraper.quality import generate_quality_report
from scraper.reporting import (
    generate_report_metadata,
    build_report_document,
    save_quality_report,
    load_quality_report,
)

fixture_path = Path("tests/fixtures/olx_sample.html")

# Load and extract product data
html = load_local_html(fixture_path)
products = extract_products(html)

# Assess data quality
quality_report = generate_quality_report(products)

# Generate report metadata
metadata = generate_report_metadata(fixture_path)

# Build and save the report
document = build_report_document(
    quality_report,
    metadata,
)

output_path = save_quality_report(
    document,
    Path("reports/sample_quality_report.json"),
)

# Load and verify the report
loaded_document = load_quality_report(output_path)

assert loaded_document == document

print(f"Extracted products: {len(products)}")
print(f"Report saved to: {output_path}")

print(
    json.dumps(
        loaded_document["quality_report"]["summary"],
        ensure_ascii=False,
        indent=4,
        allow_nan=False,
    )
)
```

The synthetic fixture contains eight artificial product
records designed to validate the processing workflow.

It is not intended to represent actual market conditions.

To process the original local HTML snapshot, use the
configured `HTML_FILE` path from `config.settings`,
provided that the snapshot is available.

---

## 13. Documentation

| Document | Description |
|---|---|
| [TESTING.md](docs/TESTING.md) | Testing architecture, test scenarios, quality validation, and code coverage |
| [REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) | Independent environment verification, dependency validation, and reproducibility assessment |

The documentation provides technical details supporting
the reported implementation and testing results.

---

## 14. Project Roadmap

### Phase 1. Project Foundation

- [x] Project architecture.
- [x] Environment configuration.
- [x] Dependency management.
- [x] Repository organization.

### Phase 2. Data Extraction and Quality Engineering

- [x] Local HTML loading.
- [x] HTML product card extraction.
- [x] JSON-LD metadata extraction.
- [x] Product record integration.
- [x] Data completeness assessment.
- [x] Uniqueness validation.
- [x] Price normalization.
- [x] Cross-source consistency validation.
- [x] Automated unit testing.
- [x] Automated integration testing.
- [x] Statement and branch coverage.
- [x] Independent environment verification.
- [x] Testing documentation.
- [x] Data quality report persistence.
- [ ] Live data acquisition.

### Phase 3. Data Cleaning and Transformation

- [x] Product model identification.
- [x] Price type classification.
- [x] Numerical price standardization.
- [x] Storage capacity extraction.
- [x] Product condition classification.
- [x] Geographic data normalization.
- [x] Listing date transformation.
- [x] Missing value assessment.
- [x] Outlier identification.
- [x] Analytical dataset preparation.

### Phase 4. Database and Data Storage

- [x] Database schema design.
- [x] SQLite integration.
- [x] Data persistence.
- [x] Data integrity validation.
- [x] CSV export.
- [x] Excel export.

### Phase 5. Exploratory Data Analysis

- [x] Descriptive statistics.
- [x] Price distribution analysis.
- [x] Product model analysis.
- [x] Regional price analysis.
- [x] Product condition analysis.
- [x] Market segmentation.
- [x] Statistical visualization.

### Phase 6. Statistical and Econometric Analysis

- [x] Correlation analysis.
- [ ] Statistical hypothesis testing.
- [ ] Regression modeling.
- [ ] Hedonic pricing analysis.
- [ ] Model diagnostics.
- [ ] Model robustness assessment.
- [ ] Predictive model evaluation.

### Phase 7. Market Analytics and Business Reporting

- [x] Market structure assessment.
- [ ] Price benchmarking.
- [ ] Cross-sectional model age and price analysis.
- [ ] Business-oriented visualizations.
- [ ] Analytical dashboards.
- [ ] Executive summary.
- [ ] Business implications and recommendations.

---

## 15. Limitations

The current project has several important limitations.

- The original dataset is based on a single local HTML
  snapshot containing 51 listings.
- The dataset is not a representative sample of the entire
  Ukrainian smartphone market.
- JSON-LD metadata is available for only a subset of listings.
- Advertised asking prices may differ from actual transaction
  prices.
- Marketplace listings do not directly measure realized
  demand or sales volume.
- The parser depends on the current supported HTML and
  JSON-LD structures.
- Live network behavior has not yet been validated.
- The reproducibility assessment is limited to the tested
  Windows and Python environment.
- Direct dependencies are version-pinned, but transitive
  dependencies are not fully locked.
- Full test coverage does not guarantee defect-free software.

Any future live data acquisition should respect applicable
website terms, access restrictions, and responsible
data collection practices.

The project is intended for educational, research,
and analytical portfolio purposes.

---

## 16. Author

**Sviatoslav Ishchenko**

PhD-equivalent degree in Economics\
Data Analyst | Economist | Quantitative Researcher

Professional interests and expertise:

- Data analysis and visualization.
- Statistical and econometric modeling.
- Financial and economic analysis.
- Business performance assessment.
- Forecasting and predictive analytics.
- Data quality engineering.
- Python-based analytical automation.
- Web scraping and market research.

GitHub:

https://github.com/SviatoslavIshchenko

---

*This project is under active development. The documentation
will be updated as additional data processing, statistical,
econometric, and market analytics components are implemented.*
