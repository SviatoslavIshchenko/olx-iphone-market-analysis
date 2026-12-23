# Reproducibility Documentation

**Project:** OLX iPhone Market Analysis\
**Final validation:** December 23, 2026\
**Platform:** Windows, PowerShell 5.1, Python 3.12.10

## 1. Validation scope

The final software implementation was validated in a separate temporary project copy and a newly created virtual environment. Dependencies were installed from requirements-dev.txt, which includes requirements.txt. The original marketplace HTML and generated databases were excluded. This validates portable software tests, not exact reproduction of the published economic findings without the reference data.

## 2. Final results

| Metric | Working environment | Clean environment |
|---|---:|---:|
| Python | 3.12.10 | 3.12.10 |
| Passed tests | 1,041 | 1,026 |
| Failed tests | 0 | 0 |
| Deselected snapshot tests | 0 | 15 |
| Combined coverage | 93% | 93% |
| Scraper coverage | 100% | 100% |
| Dependency conflicts reported by pip check | 0 | 0 |
| Reference HTML available | Yes | No |

## 3. Reproduce portable validation

Clone the repository and run the following commands from its root in PowerShell:

```powershell
git clone https://github.com/SviatoslavIshchenko/olx-iphone-market-analysis.git
cd olx-iphone-market-analysis
py -3.12 -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
& ".\.venv\Scripts\python.exe" -m pip check
& ".\.venv\Scripts\python.exe" -m pytest tests/ -m "not snapshot" --cov=scraper --cov=processing --cov=database --cov=main --cov-branch --cov-report=term-missing -q
```

Expected: 1,026 passed, 15 deselected, approximately 93% combined coverage. Internet access is required for dependency installation. Direct dependencies are pinned; transitive dependencies are not fully locked. Results apply to the tested Windows/Python configuration.

## 4. Reproduce the processing pipeline

The original HTML is not distributed. Supply a suitable local HTML snapshot and configure the paths, snapshot date and date source in `config/settings.py`. The reference date of October 2, 2026 was inferred from file modification time.

```powershell
& ".\.venv\Scripts\python.exe" main.py
```

The entry point uses configuration settings, not command-line options. It produces CSV, Excel, a versioned JSON quality report, SQLite storage and execution logs. Reprocessing the same reference snapshot skips duplicate database loading. Source fingerprint checks and database integrity checks provide additional validation.

The synthetic fixture supports automated integration tests with temporary output paths. It is not a replacement for the reference market dataset.

## 5. Analytical notebooks

Execute notebooks separately after preparing the local SQLite database:

1. `notebooks/01_exploratory_data_analysis.ipynb`
2. `notebooks/02_statistical_econometric_modeling.ipynb`
3. `notebooks/03_business_insights.ipynb`

The published reference analysis uses 51 listings, 50 valid market observations and 38 regression-ready observations. The synthetic fixture has no regression-ready observations and cannot reproduce these models. Some notebook assertions are specific to the reference snapshot. Exact numerical reproduction requires that snapshot and compatible dependencies. Clean-environment software testing does not establish independent notebook execution.

## 6. Historical validation evidence

| Development milestone | Full tests | Portable tests | Coverage scope |
|---|---:|---:|---|
| Pre-reporting baseline | 781 | 766 | 100% of measured scraper statements and branches |
| Extended scraper | 975 | — | 100% of measured scraper statements and branches |
| Data processing and database | 1,034 | 1,019 | 92% combined coverage in working environment |
| Final software pipeline | 1,041 | 1,026 | 93% combined coverage in both environments |

![Historical clean environment evidence](../images/clean_environment_coverage.png)

*Historical screenshot: pre-reporting baseline, not the final 1,026-test validation.*

![Final working environment evidence](../images/final_test_coverage.png)

*Final working-environment coverage report. This screenshot is not a clean-environment screenshot.*

## 7. Limitations

No claim is made of byte-identical outputs, fully locked dependency resolution, cross-platform support, live network reproducibility or representative market sampling. Timestamps and execution times may vary. Raw marketplace data and generated local artifacts are excluded from the public repository. The portable test suite is the public software verification path.

See [Testing Documentation](TESTING.md) for detailed coverage and test counts.
