
"""Unit tests for the data quality reporting module."""

import hashlib
import inspect
import json

from copy import deepcopy
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path, PurePath
from unittest.mock import patch
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pytest

import scraper.reporting as reporting

from config.settings import (
    ENCODING,
    PROJECT_NAME,
    QUALITY_REPORT_FILE,
    REPORT_SCHEMA_VERSION,
    REPORT_TYPE,
    TIMEZONE,
)

from scraper.quality import generate_quality_report

from scraper.reporting import (
    generate_report_metadata,
    build_report_document,
    validate_report_document,
    save_quality_report,
    load_quality_report,
)


pytestmark = pytest.mark.unit


# ==========================================
# SHARED TEST FIXTURES
# ==========================================


@pytest.fixture
def source_file(tmp_path):
    """Create a temporary HTML source file."""

    file_path = tmp_path / "source.html"

    file_path.write_text(
        "<html><body>OLX iPhone Test</body></html>",
        encoding=ENCODING
    )

    return file_path


@pytest.fixture
def sample_metadata(source_file):
    """Generate metadata for a temporary source file."""

    return generate_report_metadata(source_file)


@pytest.fixture
def sample_products():
    """Create a small synthetic product dataset."""

    return [
        {
            "ad_id": "1001",
            "title": "iPhone 13",
            "price_raw": "12 500 грн.",
            "url": "https://www.olx.ua/test-1001.html",
            "has_json_ld": True,
            "json_title": "iPhone 13",
            "json_price": 12500,
            "currency": "UAH",
        },
        {
            "ad_id": "1002",
            "title": "iPhone 14",
            "price_raw": "18 000 грн.",
            "url": "https://www.olx.ua/test-1002.html",
            "has_json_ld": False,
            "json_title": None,
            "json_price": None,
            "currency": None,
        },
    ]


@pytest.fixture
def sample_quality_report(sample_products):
    """Generate a valid synthetic quality report."""

    return generate_quality_report(sample_products)


@pytest.fixture
def sample_report_document(
    sample_quality_report,
    sample_metadata
):
    """Build a complete valid report document."""

    return build_report_document(
        sample_quality_report,
        sample_metadata
    )


@pytest.fixture
def empty_report_document(sample_metadata):
    """Build a report document for an empty dataset."""

    return build_report_document(
        generate_quality_report([]),
        sample_metadata
    )


@pytest.fixture
def report_file(tmp_path, sample_report_document):
    """Save a valid report to a temporary JSON file."""

    file_path = tmp_path / "report.json"

    return save_quality_report(
        sample_report_document,
        file_path
    )


# ==========================================
# TEST FIXTURE VALIDATION
# ==========================================


class TestReportingFixtures:
    """Validate the shared reporting test fixtures."""

    def test_source_file_exists(self, source_file):

        assert isinstance(source_file, Path)
        assert source_file.is_file()
        assert source_file.stat().st_size > 0

    def test_sample_metadata(self, sample_metadata):

        assert isinstance(sample_metadata, dict)
        assert len(sample_metadata) == 8

        assert sample_metadata["project_name"] == PROJECT_NAME
        assert sample_metadata["report_type"] == REPORT_TYPE

        assert (
            sample_metadata["schema_version"]
            == REPORT_SCHEMA_VERSION
        )

    def test_sample_products(self, sample_products):

        assert len(sample_products) == 2

        assert sample_products[0]["ad_id"] == "1001"
        assert sample_products[1]["ad_id"] == "1002"

        assert sample_products[0]["has_json_ld"] is True
        assert sample_products[1]["has_json_ld"] is False

    def test_sample_quality_report(
        self,
        sample_quality_report
    ):

        assert len(sample_quality_report) == 7

        summary = sample_quality_report["summary"]

        assert summary["total_records"] == 2
        assert summary["total_fields"] == 8
        assert summary["total_values"] == 16
        assert summary["missing_values"] == 3
        assert summary["completeness_pct"] == 81.25
        assert summary["json_ld_coverage_pct"] == 50.0

    def test_sample_report_document(
        self,
        sample_report_document
    ):

        assert set(sample_report_document) == {
            "metadata",
            "quality_report",
        }

        assert (
            validate_report_document(
                sample_report_document
            )
            is None
        )

    def test_empty_report_document(
        self,
        empty_report_document
    ):

        summary = empty_report_document[
            "quality_report"
        ]["summary"]

        assert summary["total_records"] == 0
        assert summary["total_values"] == 0
        assert summary["completeness_pct"] is None

        assert (
            validate_report_document(
                empty_report_document
            )
            is None
        )

    def test_report_file(
        self,
        report_file,
        sample_report_document
    ):

        assert isinstance(report_file, Path)
        assert report_file.is_file()

        assert (
            load_quality_report(report_file)
            == sample_report_document
        )


# ==========================================
# METADATA GENERATION TESTS
# ==========================================


class TestGenerateReportMetadata:
    """Test source metadata generation."""

    # ======================================
    # GROUP 1. STRUCTURE AND CONSTANTS
    # ======================================

    def test_returns_dictionary(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert isinstance(metadata, dict)

    def test_exact_metadata_fields(self, source_file):

        metadata = generate_report_metadata(source_file)

        expected_fields = {
            "project_name",
            "report_type",
            "schema_version",
            "generated_at",
            "source_file",
            "source_size_bytes",
            "source_sha256",
            "source_modified_at",
        }

        assert set(metadata) == expected_fields

    def test_project_name(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert metadata["project_name"] == PROJECT_NAME

    def test_report_type(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert metadata["report_type"] == REPORT_TYPE

    def test_schema_version(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert (
            metadata["schema_version"]
            == REPORT_SCHEMA_VERSION
        )


    # ======================================
    # GROUP 2. SOURCE FILE PROPERTIES
    # ======================================

    def test_source_filename(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert metadata["source_file"] == source_file.name

    def test_source_size(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert (
            metadata["source_size_bytes"]
            == source_file.stat().st_size
        )

        assert type(metadata["source_size_bytes"]) is int

    def test_source_sha256(self, source_file):

        expected_hash = hashlib.sha256(
            source_file.read_bytes()
        ).hexdigest()

        metadata = generate_report_metadata(source_file)

        assert metadata["source_sha256"] == expected_hash

        assert len(metadata["source_sha256"]) == 64

    def test_empty_source_file(self, tmp_path):

        file_path = tmp_path / "empty.html"

        file_path.write_bytes(b"")

        metadata = generate_report_metadata(file_path)

        assert metadata["source_size_bytes"] == 0

        assert (
            metadata["source_sha256"]
            == hashlib.sha256(b"").hexdigest()
        )


    # ======================================
    # GROUP 3. TIMESTAMP AND TIMEZONE
    # ======================================

    def test_generated_at_is_timezone_aware(
        self,
        source_file
    ):

        metadata = generate_report_metadata(source_file)

        generated_at = datetime.fromisoformat(
            metadata["generated_at"]
        )

        assert generated_at.tzinfo is not None
        assert generated_at.utcoffset() is not None

    def test_generated_at_within_execution_interval(
        self,
        source_file
    ):

        timezone = ZoneInfo(TIMEZONE)

        before = datetime.now(timezone)

        metadata = generate_report_metadata(source_file)

        after = datetime.now(timezone)

        generated_at = datetime.fromisoformat(
            metadata["generated_at"]
        )

        assert before <= generated_at <= after

    def test_source_modified_at(self, source_file):

        expected_timestamp = datetime.fromtimestamp(
            source_file.stat().st_mtime,
            tz=ZoneInfo(TIMEZONE)
        )

        metadata = generate_report_metadata(source_file)

        actual_timestamp = datetime.fromisoformat(
            metadata["source_modified_at"]
        )

        assert actual_timestamp == expected_timestamp

    def test_timezone_offset(self, source_file):

        metadata = generate_report_metadata(source_file)

        timezone = ZoneInfo(TIMEZONE)

        for field in (
            "generated_at",
            "source_modified_at",
        ):

            timestamp = datetime.fromisoformat(
                metadata[field]
            )

            expected_offset = timestamp.astimezone(
                timezone
            ).utcoffset()

            assert timestamp.utcoffset() == expected_offset


    # ======================================
    # GROUP 4. FILE PATH COMPATIBILITY
    # ======================================

    def test_path_object(self, source_file):

        metadata = generate_report_metadata(source_file)

        assert metadata["source_file"] == source_file.name

    def test_string_path(self, source_file):

        metadata = generate_report_metadata(
            str(source_file)
        )

        assert metadata["source_file"] == source_file.name

    def test_unicode_filename(self, tmp_path):

        file_path = tmp_path / "Оголошення OLX.html"

        file_path.write_text(
            "<html>Test</html>",
            encoding=ENCODING
        )

        metadata = generate_report_metadata(file_path)

        assert (
            metadata["source_file"]
            == "Оголошення OLX.html"
        )

    def test_unicode_file_content(self, tmp_path):

        file_path = tmp_path / "unicode.html"

        content = "<html>Український текст. Ціна: 12 500 грн.</html>"

        file_path.write_text(
            content,
            encoding=ENCODING
        )

        expected_bytes = content.encode(ENCODING)

        metadata = generate_report_metadata(file_path)

        assert (
            metadata["source_size_bytes"]
            == len(expected_bytes)
        )

        assert (
            metadata["source_sha256"]
            == hashlib.sha256(expected_bytes).hexdigest()
        )


    # ======================================
    # GROUP 5. INTEGRITY AND REPRODUCIBILITY
    # ======================================

    def test_source_file_unchanged(self, source_file):

        original_bytes = source_file.read_bytes()
        original_stat = source_file.stat()

        generate_report_metadata(source_file)

        final_stat = source_file.stat()

        assert source_file.read_bytes() == original_bytes

        assert (
            final_stat.st_size
            == original_stat.st_size
        )

        assert (
            final_stat.st_mtime_ns
            == original_stat.st_mtime_ns
        )

    def test_identical_content_same_hash(
        self,
        tmp_path
    ):

        first_file = tmp_path / "first.html"
        second_file = tmp_path / "second.html"

        content = b"<html>Identical content</html>"

        first_file.write_bytes(content)
        second_file.write_bytes(content)

        first_metadata = generate_report_metadata(
            first_file
        )

        second_metadata = generate_report_metadata(
            second_file
        )

        assert (
            first_metadata["source_sha256"]
            == second_metadata["source_sha256"]
        )

        assert (
            first_metadata["source_file"]
            != second_metadata["source_file"]
        )

    def test_modified_content_different_hash(
        self,
        tmp_path
    ):

        file_path = tmp_path / "source.html"

        file_path.write_bytes(b"iPhone 13")

        first_metadata = generate_report_metadata(
            file_path
        )

        file_path.write_bytes(b"iPhone 14")

        second_metadata = generate_report_metadata(
            file_path
        )

        assert (
            first_metadata["source_size_bytes"]
            == second_metadata["source_size_bytes"]
        )

        assert (
            first_metadata["source_sha256"]
            != second_metadata["source_sha256"]
        )

    def test_repeated_metadata_generation(
        self,
        source_file
    ):

        first_metadata = generate_report_metadata(
            source_file
        )

        second_metadata = generate_report_metadata(
            source_file
        )

        assert first_metadata is not second_metadata

        for field in first_metadata:

            if field != "generated_at":

                assert (
                    first_metadata[field]
                    == second_metadata[field]
                )


    # ======================================
    # GROUP 6. ERROR HANDLING
    # ======================================

    def test_missing_source_file(self, tmp_path):

        missing_path = tmp_path / "missing.html"

        with pytest.raises(
            FileNotFoundError,
            match="Source file not found:"
        ):

            generate_report_metadata(missing_path)

    def test_directory_instead_of_file(self, tmp_path):

        with pytest.raises(
            FileNotFoundError,
            match="Source file not found:"
        ):

            generate_report_metadata(tmp_path)

    def test_source_changed_during_hashing(
        self,
        source_file,
        monkeypatch
    ):

        original_file_digest = (
            reporting.hashlib.file_digest
        )

        def modified_file_digest(file_object, algorithm):

            digest = original_file_digest(
                file_object,
                algorithm
            )

            with source_file.open("ab") as file:

                file.write(b"modified")

            return digest

        monkeypatch.setattr(
            reporting.hashlib,
            "file_digest",
            modified_file_digest
        )

        with pytest.raises(
            RuntimeError,
            match="Source file changed during metadata generation:"
        ):

            generate_report_metadata(source_file)

    def test_timezone_not_available(
        self,
        source_file
    ):

        with patch(
            "scraper.reporting.ZoneInfo",
            side_effect=ZoneInfoNotFoundError(
                "Simulated missing timezone"
            )
        ):

            with pytest.raises(ZoneInfoNotFoundError):

                generate_report_metadata(source_file)

    def test_source_permission_error(
        self,
        source_file
    ):

        with patch(
            "scraper.reporting.Path.open",
            side_effect=PermissionError(
                "Simulated permission error"
            )
        ):

            with pytest.raises(
                PermissionError,
                match="Simulated permission error"
            ):

                generate_report_metadata(source_file)


# ==========================================
# REPORT DOCUMENT CONSTRUCTION TESTS
# ==========================================


class TestBuildReportDocument:
    """Test report document construction."""

    # ======================================
    # GROUP 1. STRUCTURE AND CONTENT
    # ======================================

    def test_valid_document(
        self,
        sample_quality_report,
        sample_metadata
    ):

        document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        assert isinstance(document, dict)

        assert set(document) == {
            "metadata",
            "quality_report",
        }

        assert document["metadata"] == sample_metadata

        assert (
            document["quality_report"]
            == sample_quality_report
        )

        assert validate_report_document(document) is None

    def test_empty_quality_report(
        self,
        sample_metadata
    ):

        document = build_report_document(
            {},
            sample_metadata
        )

        assert document == {
            "metadata": sample_metadata,
            "quality_report": {},
        }

    def test_empty_metadata(
        self,
        sample_quality_report
    ):

        document = build_report_document(
            sample_quality_report,
            {}
        )

        assert document == {
            "metadata": {},
            "quality_report": sample_quality_report,
        }

    def test_both_arguments_empty(self):

        document = build_report_document({}, {})

        assert document == {
            "metadata": {},
            "quality_report": {},
        }

    def test_unicode_content(self):

        quality_report = {
            "description": "Оцінювання якості даних",
            "city": "Чернівці",
        }

        metadata = {
            "source_file": "Оголошення OLX.html",
        }

        document = build_report_document(
            quality_report,
            metadata
        )

        assert document["metadata"] == metadata

        assert (
            document["quality_report"]
            == quality_report
        )

    def test_special_values_and_dict_subclass(self):

        class CustomDict(dict):
            pass

        quality_report = CustomDict({
            "missing": None,
            "count": 0,
            "available": False,
            "items": [],
        })

        metadata = CustomDict({
            "source_file": "source.html",
        })

        document = build_report_document(
            quality_report,
            metadata
        )

        assert document["metadata"] == metadata

        result = document["quality_report"]

        assert result["missing"] is None
        assert type(result["count"]) is int
        assert result["count"] == 0
        assert result["available"] is False
        assert result["items"] == []


    # ======================================
    # GROUP 2. DEEP COPY AND DATA ISOLATION
    # ======================================

    def test_top_level_dictionary_independence(
        self,
        sample_quality_report,
        sample_metadata
    ):

        document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        assert (
            document["metadata"]
            is not sample_metadata
        )

        assert (
            document["quality_report"]
            is not sample_quality_report
        )

    def test_nested_dictionary_independence(
        self,
        sample_quality_report,
        sample_metadata
    ):

        document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        for section in sample_quality_report:

            assert (
                document["quality_report"][section]
                is not sample_quality_report[section]
            )

    def test_nested_list_independence(self):

        quality_report = {
            "details": {
                "items": [
                    {"ad_id": "1001"},
                    {"ad_id": "1002"},
                ]
            }
        }

        metadata = {
            "source_file": "source.html"
        }

        document = build_report_document(
            quality_report,
            metadata
        )

        original_items = quality_report[
            "details"
        ]["items"]

        copied_items = document[
            "quality_report"
        ]["details"]["items"]

        assert copied_items == original_items

        assert copied_items is not original_items

        assert copied_items[0] is not original_items[0]

        assert copied_items[1] is not original_items[1]

    def test_input_mutation_does_not_affect_document(
        self,
        sample_quality_report,
        sample_metadata
    ):

        document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        document_before = deepcopy(document)

        sample_metadata["source_file"] = "modified.html"

        sample_quality_report["summary"][
            "total_records"
        ] = 999

        assert document == document_before

    def test_document_mutation_does_not_affect_inputs(
        self,
        sample_quality_report,
        sample_metadata
    ):

        quality_before = deepcopy(
            sample_quality_report
        )

        metadata_before = deepcopy(
            sample_metadata
        )

        document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        document["metadata"][
            "source_file"
        ] = "modified.html"

        document["quality_report"]["summary"][
            "total_records"
        ] = 999

        assert sample_quality_report == quality_before

        assert sample_metadata == metadata_before

    def test_repeated_documents_are_independent(
        self,
        sample_quality_report,
        sample_metadata
    ):

        first_document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        second_document = build_report_document(
            sample_quality_report,
            sample_metadata
        )

        assert first_document == second_document

        assert first_document is not second_document

        assert (
            first_document["metadata"]
            is not second_document["metadata"]
        )

        assert (
            first_document["quality_report"]["summary"]
            is not second_document["quality_report"]["summary"]
        )

        first_document["quality_report"]["summary"][
            "total_records"
        ] = 999

        assert (
            second_document["quality_report"]["summary"][
                "total_records"
            ] == 2
        )

    def test_input_documents_remain_unchanged(
        self,
        sample_quality_report,
        sample_metadata
    ):

        quality_before = deepcopy(
            sample_quality_report
        )

        metadata_before = deepcopy(
            sample_metadata
        )

        build_report_document(
            sample_quality_report,
            sample_metadata
        )

        assert sample_quality_report == quality_before

        assert sample_metadata == metadata_before


    # ======================================
    # GROUP 3. INVALID QUALITY REPORT TYPES
    # ======================================

    @pytest.mark.parametrize(
        "invalid_value",
        [
            None,
            [],
            (),
            "invalid report",
            100,
            12.5,
            True,
            {"invalid"},
            Decimal("12.5"),
        ],
        ids=[
            "none",
            "list",
            "tuple",
            "string",
            "integer",
            "float",
            "boolean",
            "set",
            "decimal",
        ]
    )
    def test_invalid_quality_report_type(
        self,
        invalid_value,
        sample_metadata
    ):

        with pytest.raises(
            TypeError,
            match=r"^quality_report must be a dictionary\.$"
        ):

            build_report_document(
                invalid_value,
                sample_metadata
            )


    # ======================================
    # GROUP 4. INVALID METADATA TYPES
    # ======================================

    @pytest.mark.parametrize(
        "invalid_value",
        [
            None,
            [],
            (),
            "invalid metadata",
            100,
            12.5,
            True,
            {"invalid"},
            Decimal("12.5"),
        ],
        ids=[
            "none",
            "list",
            "tuple",
            "string",
            "integer",
            "float",
            "boolean",
            "set",
            "decimal",
        ]
    )
    def test_invalid_metadata_type(
        self,
        invalid_value,
        sample_quality_report
    ):

        with pytest.raises(
            TypeError,
            match=r"^metadata must be a dictionary\.$"
        ):

            build_report_document(
                sample_quality_report,
                invalid_value
            )


# ==========================================
# REPORT STRUCTURE VALIDATION TESTS
# ==========================================


class TestValidateReportDocument:
    """Test report document structure and values."""

    # ======================================
    # GROUP 1. ROOT DOCUMENT STRUCTURE
    # ======================================

    @pytest.mark.parametrize(
        "invalid_document",
        [
            None,
            [],
            (),
            "invalid document",
            100,
            12.5,
            True,
            {"invalid"},
            Decimal("12.5"),
        ],
        ids=[
            "none",
            "list",
            "tuple",
            "string",
            "integer",
            "float",
            "boolean",
            "set",
            "decimal",
        ]
    )
    def test_invalid_document_type(
        self,
        invalid_document
    ):

        with pytest.raises(
            TypeError,
            match=r"^report_document must be a dictionary\.$"
        ):

            validate_report_document(
                invalid_document
            )

    @pytest.mark.parametrize(
        "invalid_document",
        [
            {},
            {"metadata": {}},
            {"quality_report": {}},
            {"unexpected": {}},
        ],
        ids=[
            "empty_document",
            "missing_quality_report",
            "missing_metadata",
            "unexpected_root_key",
        ]
    )
    def test_invalid_root_keys(
        self,
        invalid_document
    ):

        with pytest.raises(
            ValueError,
            match=r"^Invalid report document root keys\.$"
        ):

            validate_report_document(
                invalid_document
            )

    def test_additional_root_key(
        self,
        sample_report_document
    ):

        sample_report_document["extra"] = {}

        with pytest.raises(
            ValueError,
            match=r"^Invalid report document root keys\.$"
        ):

            validate_report_document(
                sample_report_document
            )

    def test_valid_root_structure(
        self,
        sample_report_document
    ):

        assert (
            validate_report_document(
                sample_report_document
            )
            is None
        )


    # ======================================
    # GROUP 2. METADATA STRUCTURE
    # ======================================

    @pytest.mark.parametrize(
        "invalid_metadata",
        [
            None,
            [],
            (),
            "invalid metadata",
            100,
            12.5,
            True,
        ],
        ids=[
            "none",
            "list",
            "tuple",
            "string",
            "integer",
            "float",
            "boolean",
        ]
    )
    def test_invalid_metadata_type(
        self,
        sample_report_document,
        invalid_metadata
    ):

        sample_report_document[
            "metadata"
        ] = invalid_metadata

        with pytest.raises(
            TypeError,
            match=r"^metadata must be a dictionary\.$"
        ):

            validate_report_document(
                sample_report_document
            )

    def test_missing_metadata_field(
        self,
        sample_report_document
    ):

        del sample_report_document[
            "metadata"
        ]["source_sha256"]

        with pytest.raises(
            ValueError,
            match=r"^Invalid metadata fields\.$"
        ):

            validate_report_document(
                sample_report_document
            )

    def test_additional_metadata_field(
        self,
        sample_report_document
    ):

        sample_report_document[
            "metadata"
        ]["unexpected_field"] = "unexpected value"

        with pytest.raises(
            ValueError,
            match=r"^Invalid metadata fields\.$"
        ):

            validate_report_document(
                sample_report_document
            )


    # ======================================
    # GROUP 3. METADATA VALUES
    # ======================================

    @pytest.mark.parametrize(
        "field",
        [
            "project_name",
            "report_type",
            "schema_version",
            "generated_at",
            "source_file",
            "source_sha256",
            "source_modified_at",
        ]
    )
    def test_metadata_string_field_invalid_type(
        self,
        sample_report_document,
        field
    ):

        sample_report_document[
            "metadata"
        ][field] = 123

        with pytest.raises(
            TypeError,
            match=rf"^metadata\.{field} must be a string\.$"
        ):

            validate_report_document(
                sample_report_document
            )

    @pytest.mark.parametrize(
        "field",
        [
            "project_name",
            "report_type",
            "schema_version",
            "generated_at",
            "source_file",
            "source_sha256",
            "source_modified_at",
        ]
    )
    @pytest.mark.parametrize(
        "invalid_value",
        [
            "",
            " \t\n ",
        ],
        ids=[
            "empty_string",
            "whitespace_only",
        ]
    )
    def test_metadata_string_field_empty(
        self,
        sample_report_document,
        field,
        invalid_value
    ):

        sample_report_document[
            "metadata"
        ][field] = invalid_value

        with pytest.raises(
            ValueError,
            match=rf"^metadata\.{field} must not be empty\.$"
        ):

            validate_report_document(
                sample_report_document
            )


    @pytest.mark.parametrize(
        "field, invalid_value",
        [
            ("project_name", "Unknown Project"),
            ("report_type", "unknown_report"),
            ("schema_version", "99.0.0"),
        ],
        ids=[
            "invalid_project_name",
            "invalid_report_type",
            "unsupported_schema_version",
        ]
    )
    def test_invalid_metadata_constant(
        self,
        sample_report_document,
        field,
        invalid_value
    ):

        sample_report_document[
            "metadata"
        ][field] = invalid_value

        with pytest.raises(
            ValueError,
            match=rf"^Invalid metadata\.{field}:"
        ):

            validate_report_document(
                sample_report_document
            )


    @pytest.mark.parametrize(
        "invalid_size",
        [
            None,
            12.5,
            "100",
            True,
        ],
        ids=[
            "none",
            "float",
            "string",
            "boolean",
        ]
    )
    def test_invalid_source_size_type(
        self,
        sample_report_document,
        invalid_size
    ):

        sample_report_document[
            "metadata"
        ]["source_size_bytes"] = invalid_size

        with pytest.raises(
            TypeError,
            match=r"^metadata\.source_size_bytes must be an integer\.$"
        ):

            validate_report_document(
                sample_report_document
            )

    def test_negative_source_size(
        self,
        sample_report_document
    ):

        sample_report_document[
            "metadata"
        ]["source_size_bytes"] = -1

        with pytest.raises(
            ValueError,
            match=r"^metadata\.source_size_bytes must be non-negative\.$"
        ):

            validate_report_document(
                sample_report_document
            )


    def test_invalid_source_sha256(
        self,
        sample_report_document
    ):

        sample_report_document[
            "metadata"
        ]["source_sha256"] = "g" * 64

        with pytest.raises(
            ValueError,
            match=r"^Invalid metadata\.source_sha256\.$"
        ):

            validate_report_document(
                sample_report_document
            )


    @pytest.mark.parametrize(
        "field",
        [
            "generated_at",
            "source_modified_at",
        ]
    )
    def test_invalid_metadata_timestamp(
        self,
        sample_report_document,
        field
    ):

        sample_report_document[
            "metadata"
        ][field] = "invalid timestamp"

        with pytest.raises(
            ValueError,
            match=rf"^Invalid ISO 8601 timestamp: metadata\.{field}\.$"
        ):

            validate_report_document(
                sample_report_document
            )

    @pytest.mark.parametrize(
        "field",
        [
            "generated_at",
            "source_modified_at",
        ]
    )
    def test_timezone_naive_metadata_timestamp(
        self,
        sample_report_document,
        field
    ):

        sample_report_document[
            "metadata"
        ][field] = "2026-12-22T12:30:00"

        with pytest.raises(
            ValueError,
            match=rf"^metadata\.{field} must be timezone-aware\.$"
        ):

            validate_report_document(
                sample_report_document
            )


    # ======================================
    # GROUP 4. QUALITY REPORT STRUCTURE
    # ======================================

    @pytest.mark.parametrize(
        "invalid_value",
        [None, [], "invalid"]
    )
    def test_invalid_quality_report_type(
        self,
        sample_report_document,
        invalid_value
    ):

        sample_report_document["quality_report"] = invalid_value

        with pytest.raises(
            TypeError,
            match=r"^quality_report must be a dictionary\.$"
        ):
            validate_report_document(sample_report_document)

    def test_missing_quality_report_section(
        self,
        sample_report_document
    ):

        del sample_report_document[
            "quality_report"
        ]["completeness"]

        with pytest.raises(
            ValueError,
            match=r"^Invalid quality report sections\.$"
        ):
            validate_report_document(sample_report_document)

    @pytest.mark.parametrize(
        "section",
        [
            "summary",
            "completeness",
            "uniqueness",
            "json_ld_coverage",
            "price_normalization",
            "title_consistency",
            "price_consistency",
        ]
    )
    def test_invalid_quality_report_section_type(
        self,
        sample_report_document,
        section
    ):

        sample_report_document[
            "quality_report"
        ][section] = []

        with pytest.raises(
            TypeError,
            match=rf"^quality_report\.{section} must be a dictionary\.$"
        ):
            validate_report_document(sample_report_document)

    # ======================================
    # GROUP 5. SUMMARY STRUCTURE
    # ======================================

    def test_missing_summary_field(
        self,
        sample_report_document
    ):

        del sample_report_document[
            "quality_report"
        ]["summary"]["total_records"]

        with pytest.raises(
            ValueError,
            match=r"^Invalid quality report summary fields\.$"
        ):
            validate_report_document(sample_report_document)

    def test_additional_summary_field(
        self,
        sample_report_document
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["unexpected"] = 100

        with pytest.raises(
            ValueError,
            match=r"^Invalid quality report summary fields\.$"
        ):
            validate_report_document(sample_report_document)


    # ======================================
    # GROUP 6. COUNT INDICATORS
    # ======================================

    @pytest.mark.parametrize(
        "invalid_value",
        [None, True, 1.5, "10"]
    )
    def test_invalid_count_type(
        self,
        sample_report_document,
        invalid_value
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["total_records"] = invalid_value

        with pytest.raises(
            TypeError,
            match=r"^summary\.total_records must be an integer\.$"
        ):
            validate_report_document(sample_report_document)

    def test_negative_count(
        self,
        sample_report_document
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["missing_values"] = -1

        with pytest.raises(
            ValueError,
            match=r"^summary\.missing_values must be non-negative\.$"
        ):
            validate_report_document(sample_report_document)

    # ======================================
    # GROUP 7. PERCENTAGE INDICATORS
    # ======================================

    @pytest.mark.parametrize(
        "invalid_value",
        [True, "50", [], Decimal("50")]
    )
    def test_invalid_percentage_type(
        self,
        sample_report_document,
        invalid_value
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["title_consistency_pct"] = invalid_value

        with pytest.raises(
            TypeError,
            match=r"^summary\.title_consistency_pct must be numeric or None\.$"
        ):
            validate_report_document(sample_report_document)

    @pytest.mark.parametrize(
        "invalid_value",
        [
            -0.01,
            100.01,
            float("nan"),
            float("inf"),
            float("-inf"),
        ],
        ids=[
            "negative",
            "above_100",
            "nan",
            "positive_infinity",
            "negative_infinity",
        ]
    )
    def test_percentage_out_of_range(
        self,
        sample_report_document,
        invalid_value
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["title_consistency_pct"] = invalid_value

        with pytest.raises(
            ValueError,
            match=r"^summary\.title_consistency_pct must be between 0 and 100\.$"
        ):
            validate_report_document(sample_report_document)


    # ======================================
    # GROUP 8. NUMERICAL CONSISTENCY
    # ======================================

    def test_inconsistent_total_values(
        self,
        sample_report_document
    ):

        summary = sample_report_document[
            "quality_report"
        ]["summary"]

        summary["total_values"] += 1

        with pytest.raises(
            ValueError,
            match=r"^Inconsistent summary\.total_values\.$"
        ):
            validate_report_document(sample_report_document)

    def test_missing_values_exceed_total(
        self,
        sample_report_document
    ):

        summary = sample_report_document[
            "quality_report"
        ]["summary"]

        summary["missing_values"] = (
            summary["total_values"] + 1
        )

        with pytest.raises(
            ValueError,
            match=r"^summary\.missing_values exceeds total_values\.$"
        ):
            validate_report_document(sample_report_document)

    def test_inconsistent_completeness(
        self,
        sample_report_document
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["completeness_pct"] = 50.0

        with pytest.raises(
            ValueError,
            match=r"^Inconsistent summary\.completeness_pct\.$"
        ):
            validate_report_document(sample_report_document)


    # ======================================
    # GROUP 9. VALID DOCUMENTS AND BOUNDARIES
    # ======================================

    @pytest.mark.parametrize(
        "valid_value",
        [0, 100, None],
        ids=[
            "minimum",
            "maximum",
            "undefined",
        ]
    )
    def test_valid_percentage_boundary(
        self,
        sample_report_document,
        valid_value
    ):

        sample_report_document[
            "quality_report"
        ]["summary"]["title_consistency_pct"] = valid_value

        assert (
            validate_report_document(sample_report_document)
            is None
        )

    def test_valid_empty_report(
        self,
        empty_report_document
    ):

        assert (
            validate_report_document(empty_report_document)
            is None
        )

    def test_validation_does_not_modify_document(
        self,
        sample_report_document
    ):

        original_document = deepcopy(sample_report_document)

        validate_report_document(sample_report_document)

        assert sample_report_document == original_document


# ==========================================
# JSON REPORT EXPORT TESTS
# ==========================================


class TestSaveQualityReport:
    """Test JSON report persistence."""

    def test_save_valid_report(
        self, tmp_path, sample_report_document
    ):
        output_path = tmp_path / "report.json"

        result = save_quality_report(
            sample_report_document, output_path
        )

        assert result == output_path
        assert output_path.is_file()
        assert output_path.stat().st_size > 0

    def test_json_content(
        self, report_file, sample_report_document
    ):
        content = json.loads(
            report_file.read_text(encoding=ENCODING)
        )

        assert content == sample_report_document

    def test_create_parent_directories(
        self, tmp_path, sample_report_document
    ):
        output_path = (
            tmp_path / "nested" / "reports" / "report.json"
        )

        save_quality_report(
            sample_report_document, output_path
        )

        assert output_path.is_file()

    def test_replace_existing_report(
        self, report_file, empty_report_document
    ):
        save_quality_report(
            empty_report_document, report_file
        )

        assert (
            load_quality_report(report_file)
            == empty_report_document
        )

    def test_unicode_content(
        self, tmp_path, sample_report_document
    ):
        sample_report_document["metadata"][
            "source_file"
        ] = "Оголошення OLX.html"

        output_path = tmp_path / "Звіт.json"

        save_quality_report(
            sample_report_document, output_path
        )

        content = output_path.read_text(
            encoding=ENCODING
        )

        assert "Оголошення OLX.html" in content
        assert load_quality_report(output_path) == (
            sample_report_document
        )

    def test_document_remains_unchanged(
        self, tmp_path, sample_report_document
    ):
        original = deepcopy(sample_report_document)

        save_quality_report(
            sample_report_document,
            tmp_path / "report.json"
        )

        assert sample_report_document == original

    def test_deterministic_serialization(
        self, tmp_path, sample_report_document
    ):
        first = tmp_path / "first.json"
        second = tmp_path / "second.json"

        save_quality_report(sample_report_document, first)
        save_quality_report(sample_report_document, second)

        assert first.read_bytes() == second.read_bytes()

    def test_no_temporary_files_after_success(
        self, tmp_path, sample_report_document
    ):
        output_path = tmp_path / "report.json"

        save_quality_report(
            sample_report_document, output_path
        )

        assert list(tmp_path.glob("*.tmp")) == []

    @pytest.mark.parametrize(
        "invalid_path",
        [None, "report.json", PurePath("report.json")]
    )
    def test_invalid_output_path_type(
        self, sample_report_document, invalid_path
    ):
        with pytest.raises(
            TypeError,
            match="output_path must be a Path object"
        ):
            save_quality_report(
                sample_report_document, invalid_path
            )

    def test_invalid_document(self, tmp_path):
        output_path = tmp_path / "report.json"

        with pytest.raises(ValueError):
            save_quality_report({}, output_path)

        assert not output_path.exists()


# ==========================================
# JSON REPORT LOADING TESTS
# ==========================================


class TestLoadQualityReport:
    """Test JSON report loading and validation."""

    def test_load_valid_report(
        self, report_file, sample_report_document
    ):
        assert (
            load_quality_report(report_file)
            == sample_report_document
        )

    def test_load_empty_report(
        self, tmp_path, empty_report_document
    ):
        output_path = tmp_path / "empty_report.json"

        save_quality_report(
            empty_report_document, output_path
        )

        assert (
            load_quality_report(output_path)
            == empty_report_document
        )

    def test_repeated_loads_are_independent(
        self, report_file
    ):
        first = load_quality_report(report_file)
        second = load_quality_report(report_file)

        assert first == second
        assert first is not second

        first["quality_report"]["summary"][
            "total_records"
        ] = 999

        assert second["quality_report"]["summary"][
            "total_records"
        ] == 2

    def test_loading_does_not_modify_file(
        self, report_file
    ):
        original_bytes = report_file.read_bytes()
        original_stat = report_file.stat()

        load_quality_report(report_file)

        assert report_file.read_bytes() == original_bytes
        assert (
            report_file.stat().st_mtime_ns
            == original_stat.st_mtime_ns
        )

    @pytest.mark.parametrize(
        "invalid_path",
        [None, "report.json", PurePath("report.json")]
    )
    def test_invalid_file_path_type(self, invalid_path):
        with pytest.raises(
            TypeError,
            match="file_path must be a Path object"
        ):
            load_quality_report(invalid_path)

    def test_missing_file(self, tmp_path):
        with pytest.raises(
            FileNotFoundError,
            match="Report file not found:"
        ):
            load_quality_report(
                tmp_path / "missing.json"
            )

    @pytest.mark.parametrize(
        "invalid_content",
        [
            "",
            '{"metadata":',
            '{"value": 100,}',
        ]
    )
    def test_malformed_json(
        self, tmp_path, invalid_content
    ):
        file_path = tmp_path / "invalid.json"

        file_path.write_text(
            invalid_content, encoding=ENCODING
        )

        with pytest.raises(json.JSONDecodeError):
            load_quality_report(file_path)

    @pytest.mark.parametrize(
        "invalid_constant",
        ["NaN", "Infinity", "-Infinity"]
    )
    def test_nonstandard_json_constant(
        self, tmp_path, invalid_constant
    ):
        file_path = tmp_path / "invalid.json"

        file_path.write_text(
            '{"value": ' + invalid_constant + '}',
            encoding=ENCODING
        )

        with pytest.raises(
            ValueError,
            match="Invalid JSON constant:"
        ):
            load_quality_report(file_path)

    def test_nonfinite_json_number(self, tmp_path):
        file_path = tmp_path / "invalid.json"

        file_path.write_text(
            '{"value": 1e999}',
            encoding=ENCODING
        )

        with pytest.raises(
            ValueError,
            match="Non-finite JSON number:"
        ):
            load_quality_report(file_path)

    def test_duplicate_json_keys(self, tmp_path):
        file_path = tmp_path / "duplicate.json"

        file_path.write_text(
            '{"value": 1, "value": 2}',
            encoding=ENCODING
        )

        with pytest.raises(
            ValueError,
            match="Duplicate JSON key:"
        ):
            load_quality_report(file_path)


# ==========================================
# REPORTING ERROR HANDLING TESTS
# ==========================================


class TestReportingErrorHandling:
    """Test reporting failure and recovery scenarios."""

    @pytest.mark.parametrize(
        "invalid_value, expected_error",
        [
            (Decimal("12.5"), TypeError),
            (float("nan"), ValueError),
            (float("inf"), ValueError),
        ]
    )
    def test_serialization_failure(
        self,
        report_file,
        sample_report_document,
        invalid_value,
        expected_error
    ):
        original_bytes = report_file.read_bytes()

        sample_report_document["quality_report"][
            "completeness"
        ]["invalid_value"] = invalid_value

        with pytest.raises(expected_error):
            save_quality_report(
                sample_report_document, report_file
            )

        assert report_file.read_bytes() == original_bytes

    def test_directory_creation_failure(
        self, tmp_path, sample_report_document
    ):
        output_path = (
            tmp_path / "reports" / "report.json"
        )

        with patch(
            "scraper.reporting.Path.mkdir",
            side_effect=PermissionError("Access denied")
        ):
            with pytest.raises(PermissionError):
                save_quality_report(
                    sample_report_document, output_path
                )

        assert not output_path.exists()

    def test_temporary_file_creation_failure(
        self, tmp_path, sample_report_document
    ):
        output_path = tmp_path / "report.json"

        with patch(
            "scraper.reporting.NamedTemporaryFile",
            side_effect=OSError("Temporary file failure")
        ):
            with pytest.raises(OSError):
                save_quality_report(
                    sample_report_document, output_path
                )

        assert not output_path.exists()

    def test_atomic_replace_failure(
        self, report_file, empty_report_document
    ):
        original_bytes = report_file.read_bytes()

        with patch(
            "scraper.reporting.os.replace",
            side_effect=PermissionError("Replace failed")
        ):
            with pytest.raises(PermissionError):
                save_quality_report(
                    empty_report_document, report_file
                )

        assert report_file.read_bytes() == original_bytes
        assert list(
            report_file.parent.glob("*.tmp")
        ) == []

    def test_read_permission_error(self, report_file):
        with patch(
            "scraper.reporting.Path.open",
            side_effect=PermissionError("Access denied")
        ):
            with pytest.raises(PermissionError):
                load_quality_report(report_file)

    def test_recovery_after_failed_save(
        self, report_file, empty_report_document
    ):
        original_bytes = report_file.read_bytes()

        with patch(
            "scraper.reporting.os.replace",
            side_effect=OSError("Simulated failure")
        ):
            with pytest.raises(OSError):
                save_quality_report(
                    empty_report_document, report_file
                )

        assert report_file.read_bytes() == original_bytes

        save_quality_report(
            empty_report_document, report_file
        )

        assert (
            load_quality_report(report_file)
            == empty_report_document
        )


    def test_cleanup_failure_preserves_original_error(
        self, report_file, empty_report_document
    ):
        original_bytes = report_file.read_bytes()

        original_error = OSError("Replace failed")

        with patch(
            "scraper.reporting.os.replace",
            side_effect=original_error
        ):
            with patch(
                "scraper.reporting.Path.unlink",
                side_effect=PermissionError("Cleanup failed")
            ):
                with pytest.raises(OSError) as exc_info:
                    save_quality_report(
                        empty_report_document,
                        report_file
                    )

        assert exc_info.value is original_error

        assert any(
            "Failed to remove temporary file" in note
            and "Cleanup failed" in note
            for note in exc_info.value.__notes__
        )

        assert report_file.read_bytes() == original_bytes

        temporary_files = list(
            report_file.parent.glob("*.tmp")
        )

        assert len(temporary_files) == 1

        temporary_files[0].unlink()

        assert not temporary_files[0].exists()
