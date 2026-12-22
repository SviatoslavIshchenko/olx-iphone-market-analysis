
# Reproducibility Documentation


> **Reproducibility scope**
>
> This document describes the independent clean environment
> verification of the historical 781-test baseline.
>
> The extended project currently contains 1034 passing tests
> in the working development environment.
>
> The previously measured 100% statement and branch coverage
> applies to the scraper package, not the complete extended
> project.
>
> Independent clean environment verification of the latest
> implementation remains pending.


## OLX iPhone Market Analysis

**Validation scope:** Web Scraping and Data Quality Pipeline\
**Validation method:** Independent Clean Environment Verification\
**Operating system:** Windows\
**Python version:** 3.12.10\
**Validation date:** December 21, 2026\
**Validation status:** PASSED\
**Documentation version:** 1.0

---

## 1. Reproducibility Objectives

Reproducibility is an essential component of reliable
data analytics and software development.

The objective of this verification was to determine
whether the implemented web scraping and data quality
pipeline could be tested successfully in an independently
created Python environment without relying on the
original development environment.

The verification focused on:

- Independent virtual environment creation.
- Environment isolation.
- Dependency installation from requirements files.
- Dependency compatibility.
- Direct dependency version validation.
- Library import validation.
- Functional dependency validation.
- Environment composition comparison.
- Independent unit and integration testing.
- Independence from the original HTML snapshot.
- Statement and branch coverage reproducibility.
- Preservation of the original development environment.

The validation was performed using a temporary project
copy and a newly created Python virtual environment.

---

## 2. Environment Specifications

### 2.1. Technical Environment

| Component | Specification |
|---|---|
| Operating System | Windows |
| Command Shell | Windows PowerShell 5.1 |
| Python | 3.12.10 |
| Virtual Environment | Python venv |
| Testing Framework | pytest 9.2.0 |
| Coverage Plugin | pytest-cov 7.1.0 |
| Coverage Tool | coverage.py 7.18.0 |

### 2.2. Environment Comparison

Two separate environments were used during validation.

**Working Environment**

The original development environment containing
the project source code, installed dependencies,
test modules, and original OLX HTML snapshot.

**Clean Environment**

A newly created virtual environment containing
only the dependencies installed from the project
requirements files.

The clean environment was created within a temporary
copy of the project.

### 2.3. Environment Isolation

The following isolation properties were verified:

- Independent Python executable.
- Independent virtual environment directory.
- Independent site-packages directory.
- Disabled access to system site-packages.
- Disabled user site-packages.
- Absence of the working virtual environment
  from the clean environment import paths.
- Absence of the original HTML snapshot.
- Absence of inherited PYTHON environment variables.

The clean environment did not reuse installed packages
from the working virtual environment.

---

## 3. Dependency Management

Project dependencies are defined in two files:

- `requirements.txt`
- `requirements-dev.txt`

The main requirements file defines the libraries
required for data acquisition, processing,
visualization, statistical analysis, and data export.

The development requirements file includes the main
requirements and additional development tools.

### 3.1. Main Dependencies

| Package | Pinned Version | Purpose |
|---|---|---|
| requests | 2.34.2 | HTTP requests |
| beautifulsoup4 | 4.15.0 | HTML parsing |
| lxml | 6.2.1 | HTML and XML processing |
| pandas | 3.1.2 | Data processing |
| numpy | 2.5.5 | Numerical computation |
| matplotlib | 3.11.2 | Data visualization |
| seaborn | 0.13.2 | Statistical visualization |
| scipy | 1.18.1 | Scientific computing |
| statsmodels | 0.15.0 | Statistical modeling |
| scikit-learn | 1.10.0 | Machine learning |
| openpyxl | 3.1.5 | Excel file processing |
| python-dotenv | 1.2.4 | Environment configuration |

### 3.2. Development Dependencies

| Package | Pinned Version | Purpose |
|---|---|---|
| jupyter | 1.1.1 | Interactive notebooks |
| ipykernel | 7.4.0 | Python notebook kernel |
| pytest | 9.2.0 | Automated testing |
| pytest-cov | 7.1.0 | Coverage integration |
| coverage | 7.18.0 | Code coverage measurement |

### 3.3. Dependency Structure

| Dependency Category | Package Count |
|---|---:|
| Main Dependencies | 12 |
| Development Dependencies | 5 |
| Other Installed Dependencies | 108 |
| Environment Management Tool (pip) | 1 |
| **Total** | **126** |

The project explicitly pins 17 direct dependencies.

Other installed dependencies are resolved automatically
during installation.

The requirements files are not a complete dependency
lockfile. Therefore, versions of indirectly installed
packages may differ between installation dates.

---

## 4. Clean Environment Creation

### 4.1. Temporary Project Copy

A temporary project directory was created containing
the files required for independent testing.

```text
temporary-project/
├── config/
├── scraper/
├── tests/
│   └── fixtures/
│       └── olx_sample.html
├── .gitignore
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

A total of 16 project files were copied before
creating the clean virtual environment.

SHA-256 checksums confirmed that all 16 copied files
matched their original counterparts.

The following components were intentionally excluded:

- Original OLX HTML snapshot.
- Working virtual environment.
- Git repository metadata.
- Existing coverage reports.
- Existing coverage measurement files.
- Pytest cache files.
- Python bytecode cache directories.

### 4.2. Virtual Environment Creation

A new virtual environment was created using Python
3.12.10 and the standard Python venv module.

The environment initially contained pip but none
of the 17 explicitly declared project dependencies.

### 4.3. Dependency Installation

All dependencies were installed using the development
requirements file.

The installation was performed without using the pip
package cache.

The initial installation completed successfully
in approximately 104.84 seconds.

A subsequent installation command confirmed that
the declared requirements were already satisfied.

### 4.4. Reproduction Instructions

The following PowerShell commands can be executed
from a fresh project checkout on Windows.

Python 3.12.10 must be available before creating
the virtual environment.

```powershell
py -3.12 -m venv .venv
```

Verify the Python version:

```powershell
& ".\.venv\Scripts\python.exe" --version
```

Install project and development dependencies:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install --no-cache-dir -r requirements-dev.txt
```

Validate dependency compatibility:

```powershell
& ".\.venv\Scripts\python.exe" -m pip check
```

Run the automated test suite:

```powershell
& ".\.venv\Scripts\python.exe" -I -m pytest tests/ -q
```

Generate statement and branch coverage:

```powershell
& ".\.venv\Scripts\python.exe" -I -m pytest tests/ -q --cov=scraper --cov-branch --cov-report=term-missing --cov-report=html --cov-fail-under=100
```

Using the explicit virtual environment executable
avoids dependence on shell activation settings.

The original HTML snapshot is not required for
snapshot-independent testing.

---

## 5. Dependency Validation

Dependency validation was performed before executing
the project test suite.

### 5.1. Package Inventory

| Metric | Result |
|---|---:|
| Installed Packages | 126 |
| Main Dependencies | 12 |
| Development Dependencies | 5 |
| Other Installed Dependencies | 108 |
| pip | 1 |
| Unclassified Packages | 0 |

### 5.2. Dependency Compatibility

The following command was executed:

```bash
python -m pip check
```

The result was:

```text
No broken requirements found.
```

No declared dependency conflicts were detected.

### 5.3. Direct Dependency Version Validation

Installed package versions were compared against
the exact versions specified in the requirements files.

| Metric | Result |
|---|---:|
| Declared Dependencies | 17 |
| Matching Versions | 17 |
| Version Mismatches | 0 |
| Missing Dependencies | 0 |
| Version Agreement | 100.00% |

### 5.4. Import Validation

All 17 directly declared dependencies were
successfully imported.

| Package | Import Name | Status |
|---|---|---|
| requests | requests | PASSED |
| beautifulsoup4 | bs4 | PASSED |
| lxml | lxml | PASSED |
| pandas | pandas | PASSED |
| numpy | numpy | PASSED |
| matplotlib | matplotlib | PASSED |
| seaborn | seaborn | PASSED |
| scipy | scipy | PASSED |
| statsmodels | statsmodels | PASSED |
| scikit-learn | sklearn | PASSED |
| openpyxl | openpyxl | PASSED |
| python-dotenv | dotenv | PASSED |
| jupyter | jupyter | PASSED |
| ipykernel | ipykernel | PASSED |
| pytest | pytest | PASSED |
| pytest-cov | pytest_cov | PASSED |
| coverage | coverage | PASSED |

Imported module paths were also validated to confirm
that the libraries originated from the clean
virtual environment.

| Metric | Result |
|---|---:|
| Import Checks | 17 |
| Successful Imports | 17 |
| Failed Imports | 0 |
| Invalid Module Paths | 0 |
| Import Success Rate | 100.00% |

---

## 6. Functional Smoke Testing

Successful package installation and import do not
necessarily guarantee functional compatibility.

Therefore, additional smoke tests were performed
to validate representative library operations.

### 6.1. Functional Validation Scenarios

| Package | Validation Scenario | Final Status |
|---|---|---|
| requests | HTTP request preparation | PASSED |
| beautifulsoup4 | HTML parsing and CSS selection | PASSED |
| lxml | XML parsing | PASSED |
| pandas | DataFrame aggregation | PASSED |
| numpy | Matrix multiplication | PASSED |
| matplotlib | PNG chart generation | PASSED |
| seaborn | Statistical chart generation | PASSED |
| scipy | Pearson correlation calculation | PASSED |
| statsmodels | Ordinary least squares regression | PASSED |
| scikit-learn | Linear regression prediction | PASSED |
| openpyxl | Excel workbook serialization | PASSED |
| python-dotenv | Environment variable parsing | PASSED |
| jupyter | Notebook creation and serialization | PASSED |
| ipykernel | Kernel initialization and metadata | PASSED |
| pytest | Temporary test execution | PASSED |
| pytest-cov | Coverage plugin option validation | PASSED |
| coverage | Source execution measurement | PASSED |

### 6.2. Diagnostic Test Correction

The initial smoke test execution produced
16 successful checks and one failed check.

The failed check involved an invalid attribute
reference in the ipykernel diagnostic test.

The diagnostic was corrected to use the kernel
language_info property.

A subsequent validation confirmed:

- Successful kernel object initialization.
- Availability of language metadata.
- Correct Python language identification.
- Correct Python file extension.
- Correct environment isolation.

All five targeted checks passed.

No package reinstallation or dependency version
changes were required.

### 6.3. Final Functional Validation Results

| Metric | Result |
|---|---:|
| Dependencies Evaluated | 17 |
| Successfully Validated Dependencies | 17 |
| Unresolved Functional Failures | 0 |
| Functional Success Rate | 100.00% |

The final result combines the successful checks
from the initial execution and the corrected
ipykernel diagnostic.

These smoke tests validate representative library
operations rather than complete library functionality.

No live HTTP requests were sent to OLX, and no
complete Jupyter server or notebook execution
session was launched.

---

## 7. Environment Comparison

The installed package inventories of the working
and clean environments were compared.

### 7.1. Package Composition

| Metric | Result |
|---|---:|
| Working Environment Packages | 126 |
| Clean Environment Packages | 126 |
| Common Packages | 126 |
| Working-only Packages | 0 |
| Clean-only Packages | 0 |
| Identical Package Versions | 120 |
| Different Package Versions | 6 |

### 7.2. Version Differences

| Package | Working Environment | Clean Environment |
|---|---|---|
| debugpy | 1.8.22 | 1.8.23 |
| jupyter-server | 2.21.2 | 2.21.3 |
| pip | 26.3.1 | 25.0.1 |
| platformdirs | 4.15.1 | 4.16.0 |
| soupsieve | 4.1.5 | 4.1.6 |
| turbohtml | 1.17.3 | 1.17.5 |

None of the 17 directly pinned dependencies
exhibited version differences.

### 7.3. Package Composition Similarity

Package composition similarity was calculated
using the intersection and union of installed
package names.

```text
Package Similarity = Common Packages / Union of Packages × 100%

                   = 126 / 126 × 100%

                   = 100.00%
```

### 7.4. Package Version Agreement

```text
Version Agreement = Identical Package Versions / Common Packages × 100%

                  = 120 / 126 × 100%

                  = 95.24%
```

### 7.5. Direct Dependency Agreement

```text
Direct Dependency Agreement = 17 / 17 × 100%

                            = 100.00%
```

### 7.6. Interpretation

The working and clean environments contained
identical sets of installed package names.

Six package versions differed, including pip
and five indirectly installed dependencies.

Despite these differences, all directly declared
dependencies matched their pinned versions.

The observed version differences did not prevent
successful execution of the implemented test suite.

This demonstrates compatibility with the particular
dependency versions resolved during this experiment,
rather than compatibility with all possible future
dependency versions.

---

## 8. Independent Test Execution

The automated test suite was executed using
the independently created Python environment.

### 8.1. Unit Testing

| Test Module | Passed Tests |
|---|---:|
| test_fetcher.py | 17 |
| test_parser.py | 354 |
| test_quality.py | 204 |
| **Total** | **575** |

All 575 unit tests passed.

The unit test execution reported 206 deselected
integration tests.

### 8.2. Synthetic Integration Testing

| Metric | Result |
|---|---:|
| Selected Tests | 191 |
| Passed Tests | 191 |
| Failed Tests | 0 |
| Deselected Tests | 590 |
| Pytest Execution Time | 0.47 seconds |
| Process Execution Time | 0.8657 seconds |

All synthetic integration tests passed without
the original HTML snapshot.

### 8.3. Full Test Execution

| Metric | Result |
|---|---:|
| Collected Tests | 781 |
| Passed Tests | 766 |
| Skipped Tests | 15 |
| Failed Tests | 0 |
| Exit Code | 0 |
| Pytest Execution Time | 2.09 seconds |
| Process Execution Time | 2.6983 seconds |

The 15 skipped tests were optional snapshot
regression tests.

Their required HTML snapshot was intentionally
excluded from the temporary project copy.

### 8.4. Test Success Rate

```text
Test Success Rate = Passed Tests / Executed Tests × 100%

                  = 766 / 766 × 100%

                  = 100.00%
```

Skipped tests are excluded from the denominator.

### 8.5. Snapshot-independent Test Ratio

```text
Snapshot-independent Test Ratio = 766 / 781 × 100%

                                = 98.08%
```

A total of 766 tests can be executed without
access to the original OLX HTML snapshot.

---

## 9. Coverage Reproducibility

Statement and branch coverage were measured
in both Python environments.

### 9.1. Clean Environment Coverage

| Module | Statements | Missing | Branches | Partial Branches | Coverage |
|---|---:|---:|---:|---:|---:|
| scraper/__init__.py | 0 | 0 | 0 | 0 | 100% |
| scraper/fetcher.py | 9 | 0 | 4 | 0 | 100% |
| scraper/parser.py | 103 | 0 | 40 | 0 | 100% |
| scraper/quality.py | 155 | 0 | 52 | 0 | 100% |
| **Total** | **267** | **0** | **96** | **0** | **100%** |

### 9.2. Coverage Comparison

| Metric | Working Environment | Clean Environment |
|---|---:|---:|
| Statements | 267 | 267 |
| Covered Statements | 267 | 267 |
| Missing Statements | 0 | 0 |
| Branches | 96 | 96 |
| Covered Branches | 96 | 96 |
| Partial Branches | 0 | 0 |
| Statement Coverage | 100% | 100% |
| Branch Coverage | 100% | 100% |

### 9.3. Coverage Threshold Validation

The final clean environment test execution
enforced a minimum coverage threshold of 100%.

```text
Required test coverage of 100% reached.
Total coverage: 100.00%
```

The test process completed with exit code 0.

### 9.4. Coverage Report Preservation

An interactive HTML coverage report was generated
in the clean environment.

The report was archived before the temporary
environment was removed.

The archived report was retained locally at:

`reports/clean_environment_coverage.zip`

| Archive Metric | Result |
|---|---:|
| Archive Entries | 13 |
| Archive Size | 50,686 bytes |
| Main HTML Report Present | Yes |
| Archive Validation | PASSED |

Archive validation confirmed that the ZIP file
could be opened and contained index.html.

A complete byte-level comparison of every
archived file was not performed.

The coverage report can also be regenerated
using the documented pytest-cov commands.

### 9.5. Clean Environment Coverage Evidence

The following screenshot presents the actual HTML coverage
report generated in the independent clean environment
on December 21, 2026, at 21:20 (UTC+02:00).

<p align="center">
  <img src="../images/clean_environment_coverage.png"
       alt="Clean Environment Coverage Report"
       width="1000">
</p>

<p align="center">
  <em>Figure 1. Statement and branch coverage reproduced in an independently created Python environment.</em>
</p>

The report confirms:

- Statement coverage: 100%.
- Branch coverage: 100%.
- Covered statements: 267 of 267.
- Covered branches: 96 of 96.
- Missing statements: 0.
- Partial branches: 0.

The corresponding pytest execution completed with
766 passed tests, 15 expected snapshot skips,
and no failures.

The absence of the original HTML snapshot did not
reduce statement or branch coverage.

These results provide visual evidence of coverage
reproducibility under the validated environment
conditions.

---

## 10. Environment Cleanup

After successful verification, the temporary
project directory and its virtual environment
were removed.

The original development environment was retained.

### 10.1. Cleanup Safety Measures

The cleanup procedure included:

- Exact temporary directory path validation.
- Verification that working and temporary
  project paths were different.
- Temporary directory reparse point validation.
- Working project file validation.
- Coverage archive validation.
- Explicit manual deletion confirmation.
- Post-cleanup directory validation.
- Post-cleanup working project file validation.

### 10.2. Cleanup Results

| Metric | Result |
|---|---|
| Temporary Project Removed | Yes |
| Working Environment Preserved | Yes |
| Original HTML Snapshot Preserved | Yes |
| Required Source Files Present | Yes |
| Coverage Archive Preserved | Yes |
| Removed File Size | 703,481,151 bytes |
| Removed File Size (MiB) | 670.89 |
| Cleanup Status | PASSED |

The reported removed file size represents the
sum of file lengths rather than a direct
measurement of reclaimed disk space.

Seven required working project files were
verified after cleanup.

The post-cleanup verification confirmed file
presence rather than byte-level identity.

---

## 11. Reproducibility Limitations

The results should be interpreted within the
following limitations:

1. Verification was performed on Windows using
   Python 3.12.10.

2. Cross-platform compatibility with Linux and
   macOS has not yet been validated.

3. Compatibility with other Python versions
   has not yet been established.

4. Direct dependencies are pinned, but the
   project does not currently use a complete
   dependency lockfile.

5. Future dependency installations may resolve
   different indirect dependency versions.

6. The original HTML snapshot is not required
   for the 766 snapshot-independent tests.

7. The remaining 15 regression tests require
   the original HTML snapshot.

8. Live OLX website availability, HTTP requests,
   and future HTML structure changes were not
   validated by this experiment.

9. Functional smoke tests cover representative
   library operations rather than every
   possible library feature.

10. Complete statement and branch coverage does
    not guarantee the absence of software defects.

11. Coverage results apply only to the current
    scraper package.

12. Data cleaning, database integration,
    statistical modeling, and market analytics
    are outside the current verification scope.

13. Execution times are specific to the tested
    hardware and environment.

---

## 12. Final Assessment

### 12.1. Verification Summary

| Verification Stage | Status |
|---|---|
| Environment Diagnostics | PASSED |
| Temporary Project Copy | PASSED |
| Clean Virtual Environment | PASSED |
| Dependency Installation | PASSED |
| Dependency Validation | PASSED |
| Unit Testing | PASSED |
| Integration Testing | PASSED |
| Full Testing and Coverage | PASSED |
| Final Assessment | PASSED |
| Environment Cleanup | PASSED |

All ten verification stages were completed successfully.

### 12.2. Key Reproducibility Indicators

| Indicator | Result |
|---|---:|
| Direct Dependency Agreement | 100.00% |
| Import Success Rate | 100.00% |
| Functional Dependency Validation | 100.00% |
| Package Composition Similarity | 100.00% |
| Package Version Agreement | 95.24% |
| Executed Test Success Rate | 100.00% |
| Snapshot-independent Test Ratio | 98.08% |
| Statement Coverage | 100.00% |
| Branch Coverage | 100.00% |
| Unresolved Test Failures | 0 |

### 12.3. Conclusion

The independent clean-environment verification
confirmed that the implemented web scraping
and data quality pipeline can be tested
successfully in a newly created Python
environment on Windows.

All 17 directly declared dependencies were
installed, imported, and functionally validated.

A total of 766 snapshot-independent tests
passed successfully.

The remaining 15 optional regression tests
were correctly skipped because the original
HTML snapshot was unavailable.

Both statement and branch coverage remained
at 100%, matching the results obtained in
the original development environment.

The results provide evidence of reproducible
test execution under the validated environment
conditions.

The verified pipeline provides a tested
foundation for subsequent data cleaning,
database integration, exploratory analysis,
statistical modeling, and market analytics.

---

## Related Documentation

- [Testing Documentation](TESTING.md)

---

**Project:** OLX iPhone Market Analysis

**Verification status:** PASSED

**Documentation version:** 1.0
