# OLX iPhone Market Analysis

### Web Scraping | Data Engineering | Econometrics | Business Intelligence

![Python](https://img.shields.io/badge/Python-3.12.10-3776AB)
![Tests](https://img.shields.io/badge/tests-1041%20passed-brightgreen)
![Coverage](https://img.shields.io/badge/combined%20coverage-93%25-brightgreen)
![Scraper](https://img.shields.io/badge/scraper%20coverage-100%25-brightgreen)
![Status](https://img.shields.io/badge/status-Portfolio%20Project-blue)

## 1. Project Overview

### Executive Summary

[Download the Executive Summary (PDF)](reports/OLX_iPhone_Market_Analysis_Executive_Summary.pdf)

A seven-page business-oriented report covering data quality,
market segmentation, econometric modeling, predictive
validation and actionable business recommendations.

An end-to-end market analytics portfolio project transforming a local OLX Ukraine HTML snapshot into structured datasets, SQL analytics, econometric models and actionable pricing research.

The project demonstrates web data extraction, data quality engineering, automated testing, feature engineering, relational storage, statistical modeling and business-oriented reporting.

![Market Intelligence Dashboard](images/business_market_intelligence.png)

## 2. Key Results

| Metric | Result |
|---|---:|
| Extracted listings | 51 |
| Raw fields / analytical fields | 17 / 57 |
| Valid market observations | 50 |
| Regression-ready observations | 38 |
| Unique models / locations | 24 / 31 |
| Mean asking price | UAH 12,634.08 |
| Median asking price | UAH 8,200 |
| Listings below UAH 10,000 | 56% |
| Automated tests passed | 1,041 |
| Portable tests passed in clean environment | 1,026 |
| Combined code coverage | 93% |
| Scraper statement and branch coverage | 100% |

Results describe one small, non-random snapshot, not the entire Ukrainian market.

## 3. Business Objectives

- Assess market structure and price segmentation.
- Compare asking prices across device characteristics.
- Quantify conditional associations using hedonic pricing models.
- Evaluate predictive performance and model robustness.
- Screen listings for further pricing investigation.

## 4. Architecture

```mermaid
flowchart TD
    A[Local HTML snapshot] --> B[HTML and JSON-LD extraction]
    B --> C[Structured records]
    C --> D[Data quality assessment]
    D --> E[Validated JSON report]
    C --> F[Cleaning and feature engineering]
    F --> G[CSV and Excel exports]
    F --> H[SQLite database]
    H --> I[Exploratory analysis]
    I --> J[Econometric modeling]
    J --> K[Business intelligence]
    L[Automated tests] --> B
    L --> D
    L --> F
    L --> H
```

`main.py` orchestrates the data processing pipeline. The analytical notebooks are executed separately.

## 5. Data Extraction and Quality

HTML listing cards are integrated with optional JSON-LD metadata using normalized product URLs. Original fields are retained, and missing metadata is represented explicitly.

| Quality metric | Result |
|---|---:|
| Overall completeness | 67.82% |
| Unique advertisement IDs and URLs | 100% |
| JSON-LD coverage | 39.22% |
| HTML price normalization coverage | 98.04% |
| Title and price consistency among comparable records | 100% |
| Cross-source comparison coverage | 39.22% |

All 20 comparable records matched on title and price. The remaining records were not independently validated against JSON-LD. The exchange-only listing is retained but excluded from numerical price analysis.

The quality reporting module supports versioned JSON documents, SHA-256 source fingerprints, timezone-aware metadata, structural validation, atomic writing and strict loading.

## 6. Data Engineering and SQL

The cleaning pipeline expands 17 raw fields into 57 analytical fields, including normalized prices, model generation, storage, condition, battery indicators, location, listing date, model age, price segments and analytical eligibility flags.

Outputs include CSV and multi-sheet Excel workbooks with full, market-analysis and regression-ready datasets.

SQLite implements three relational tables, six views, four explicit indexes and seven reusable analytical SQL queries. Transactional loading and duplicate prevention support repeated processing and historical snapshots. Only one actual market snapshot is available.

## 7. Exploratory Data Analysis

[Open notebook 01](notebooks/01_exploratory_data_analysis.ipynb)

![Price distribution](images/eda_price_distribution.png)

The market sample contains 90% used devices and exhibits substantial price dispersion (coefficient of variation: 95.13%). Model age, storage and premium variants show significant bivariate associations with log prices after Holm correction.

![Market segmentation](images/eda_market_segmentation.png)

Additional visualizations: [price variability](images/eda_price_variability.png), [correlation matrix](images/eda_correlation_matrix.png), [price determinants](images/eda_price_determinants.png).

## 8. Statistical and Econometric Modeling

[Open notebook 02](notebooks/02_statistical_econometric_modeling.ipynb)

Five hedonic OLS specifications are compared on a common sample of 38 observations. The analysis includes logarithmic transformations, HC3 robust inference, Holm correction, multicollinearity tests, residual diagnostics, influential-observation sensitivity analysis and leave-one-out cross-validation (LOOCV).

| Full explanatory model | Result |
|---|---:|
| R-squared (log price) | 0.8549 |
| Adjusted R-squared | 0.8373 |
| Conditional price difference per additional model-age year | -26.36% |
| Conditional premium-variant price difference | +57.58% |

These are cross-sectional conditional associations, not causal effects or longitudinal depreciation rates. Age and premium variant remain significant under HC3 inference with Holm correction. Residual normality is rejected.

![Economic price effects](images/econometric_price_effects.png)

The age-and-storage specification achieved the lowest LOOCV MAE and RMSE among the evaluated models. Predictions use training-fold-specific smearing corrections.

| Predictive model metric | Result |
|---|---:|
| LOOCV MAE | UAH 3,154.61 |
| LOOCV RMSE | UAH 4,304.63 |
| LOOCV MAPE | 38.55% |
| LOOCV R-squared (original price scale) | 0.8762 |

![Model comparison](images/econometric_model_comparison.png)

Additional evidence: [diagnostics](images/econometric_model_diagnostics.png), [coefficient stability](images/econometric_coefficient_stability.png), [price prediction](images/econometric_price_prediction.png).

Model selection and evaluation use the same cross-validation sample; no independent holdout validation is available.

## 9. Business Intelligence and Pricing Research

[Open notebook 03](notebooks/03_business_insights.ipynb)

Comparable-listing analysis uses leave-one-out peer medians for matching model, storage and condition. Seven iPhone 13 128 GB used listings form the eligible peer group.

![Peer benchmarking](images/business_price_benchmarking.png)

Model-based screening identifies seven of 38 listings (18.42%) with asking prices more than 25% below their cross-validated model estimates. Three also fall below their peer benchmarks.

![Pricing opportunities](images/business_model_pricing_opportunities.png)

The threshold is a screening heuristic, not a validated investment or purchasing rule. Candidates require inspection of device condition, battery health, authenticity and seller information. Estimated price differences do not establish actual undervaluation or resale profit.

## 10. Automated Testing and Reproducibility

| Test module | Cases |
|---|---:|
| test_fetcher.py | 17 |
| test_parser.py | 354 |
| test_quality.py | 204 |
| test_reporting.py | 194 |
| test_pipeline.py | 191 |
| test_integration.py | 15 |
| test_cleaning.py | 44 |
| test_database.py | 15 |
| test_main.py | 7 |
| **Total** | **1,041** |

| Validation | Working environment | Independent clean environment |
|---|---:|---:|
| Python | 3.12.10 | 3.12.10 |
| Passed tests | 1,041 | 1,026 |
| Failed tests | 0 | 0 |
| Snapshot tests excluded | 0 | 15 |
| Combined coverage | 93% | 93% |
| Scraper coverage | 100% | 100% |

The clean environment was validated on Windows without the original marketplace HTML. Coverage applies to the measured software modules, not notebook cells or every possible input.

See [Testing documentation](docs/TESTING.md) and [Reproducibility documentation](docs/REPRODUCIBILITY.md). Earlier validation screenshots document historical baselines.

## 11. Technology Stack

Python, BeautifulSoup4, lxml, Decimal, pandas, NumPy, SQLite, SciPy, statsmodels, scikit-learn, Matplotlib, Seaborn, Jupyter, OpenPyXL, pytest, pytest-cov, Git and GitHub.

## 12. Repository Structure

```text
olx-iphone-market-analysis/
├── config/          # Configuration
├── scraper/         # Extraction, quality and reporting
├── processing/      # Cleaning and exports
├── database/        # SQLite schema, loading, views and queries
├── data/            # Local raw and processed data
├── notebooks/       # Three analytical notebooks
├── images/          # Analytical figures and validation evidence
├── docs/            # Technical documentation
├── tests/           # Automated tests and synthetic fixture
├── logs/            # Local execution logs
├── main.py          # Pipeline entry point
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## 13. Installation and Usage

Validated on Windows with Python 3.12.10. Run from the project root in PowerShell.

```powershell
git clone https://github.com/SviatoslavIshchenko/olx-iphone-market-analysis.git
cd olx-iphone-market-analysis
py -3.12 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
& ".\.venv\Scripts\python.exe" -m pip check
```

Run portable tests without the original snapshot:

```powershell
& ".\.venv\Scripts\python.exe" -m pytest -m "not snapshot" -q
```

Expected: 1,026 passed, 15 deselected.

Run the automated data processing pipeline:

```powershell
& ".\.venv\Scripts\python.exe" main.py
```

The pipeline uses input paths, output paths, and snapshot
settings defined in `config/settings.py`.

The original HTML snapshot must be available locally
before running the pipeline.

The repository includes `tests/fixtures/olx_sample.html`, an artificial eight-listing fixture for software validation. It is not market data and is insufficient for reproducing the econometric analysis.

The original HTML, generated datasets, SQLite database and local reports are not distributed. Re-executing the analytical notebooks requires a suitable locally prepared database; reproducing the exact published findings requires the reference snapshot. Some notebook checks are specific to that snapshot.

## 14. Scope and Limitations

- The implemented pipeline processes local HTML; live HTTP acquisition is outside the validated scope.
- The reference snapshot date, October 2, 2026, is inferred from file modification time rather than independently verified collection metadata.
- Asking prices are not transaction prices or measures of realized demand.
- Small, non-random samples and incomplete product characteristics limit generalization and predictive accuracy.
- Historical storage is implemented, but longitudinal market analysis requires additional snapshots.
- Cross-platform compatibility and other Python versions have not been validated.
- Direct dependencies are pinned; transitive dependencies are not fully locked.
- Any future live acquisition must respect applicable website terms and access restrictions.

## 15. Author

**Sviatoslav Ishchenko**\
PhD-equivalent degree in Economics\
Data Analyst | Economist | Quantitative Researcher

Expertise: statistical and econometric modeling, financial analysis, forecasting, data quality, Python automation, SQL and business analytics.

[GitHub profile](https://github.com/SviatoslavIshchenko)

*Completed analytical portfolio project within the defined local-snapshot scope.*
