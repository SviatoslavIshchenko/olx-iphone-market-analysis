"""
Unit tests for the HTML loading functionality
of the OLX iPhone Market Analysis project.
"""

import pytest

from config.settings import ENCODING
from scraper.fetcher import load_local_html

# Test module classification
pytestmark = pytest.mark.unit

def test_load_local_html_valid_file(tmp_path):
    """Verify loading of a valid HTML file."""

    expected_html = (
        "<html>"
        "<body>"
        "<h1>iPhone Market</h1>"
        "</body>"
        "</html>"
    )

    html_file = tmp_path / "test_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    result = load_local_html(html_file)

    assert isinstance(result, str)

    assert result == expected_html

def test_load_local_html_ukrainian_text(tmp_path):
    """Verify correct loading of Ukrainian characters."""

    expected_html = (
        "<html>"
        "<body>"
        "<h1>Продаж мобільних телефонів</h1>"
        "<p>Чернівці — 12 500 грн.</p>"
        "<p>Її, Єє, Іі, Ґґ</p>"
        "</body>"
        "</html>"
    )

    html_file = tmp_path / "ukrainian_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    result = load_local_html(html_file)

    assert result == expected_html

    assert "Чернівці" in result

    assert "12 500 грн." in result

    assert "Її, Єє, Іі, Ґґ" in result

def test_load_local_html_unicode_characters(tmp_path):
    """Verify correct loading of Unicode characters."""

    expected_html = (
        "<html>"
        "<body>"
        "<p>iPhone 15 Pro — 25 000 ₴</p>"
        "<p>Price: €500 / $550</p>"
        "<p>Apple © 2026</p>"
        "<p>📱 Smartphone</p>"
        "</body>"
        "</html>"
    )

    html_file = tmp_path / "unicode_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    result = load_local_html(html_file)

    assert result == expected_html

    assert "₴" in result

    assert "€" in result

    assert "©" in result

    assert "📱" in result

def test_load_local_html_preserves_whitespace(tmp_path):
    """Verify preservation of original text formatting."""

    expected_html = (
        "  \n"
        "<html>\n"
        "    <body>\n"
        "        <h1>iPhone Market</h1>\n"
        "    </body>\n"
        "</html>\n"
        "\t  "
    )

    html_file = tmp_path / "formatted_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    result = load_local_html(html_file)

    assert result == expected_html

    assert result.startswith("  \n")

    assert result.endswith("\t  ")

    assert len(result) == len(expected_html)

def test_load_local_html_large_file(tmp_path):
    """Verify loading of a relatively large HTML file."""

    html_block = (
        "<div class='product'>"
        "<h2>iPhone 14 Pro</h2>"
        "<p>25 000 грн.</p>"
        "</div>\n"
    )

    expected_html = (
        "<html><body>"
        + html_block * 10000
        + "</body></html>"
    )

    html_file = tmp_path / "large_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    result = load_local_html(html_file)

    assert result == expected_html

    assert len(result) == len(expected_html)

    assert result.count("iPhone 14 Pro") == 10000

def test_load_local_html_complex_file_path(tmp_path):
    """Verify loading from a path containing spaces and Cyrillic."""

    directory = tmp_path / "Тестові HTML файли"

    directory.mkdir()

    html_file = directory / "Сторінка OLX iPhone.html"

    expected_html = "<html><body>iPhone</body></html>"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    result = load_local_html(html_file)

    assert html_file.is_file()

    assert result == expected_html

def test_load_local_html_empty_file(tmp_path):
    """Verify that an empty file raises ValueError."""

    html_file = tmp_path / "empty_page.html"

    html_file.write_text(
        "",
        encoding=ENCODING
    )

    with pytest.raises(ValueError) as exc_info:

        load_local_html(html_file)

    assert str(exc_info.value) == (
        f"HTML file is empty: {html_file}"
    )

@pytest.mark.parametrize(
    "content",
    [
        pytest.param(" ", id="single-space"),
        pytest.param("     ", id="multiple-spaces"),
        pytest.param("\n", id="newline"),
        pytest.param("\t", id="tab"),
        pytest.param("\n\n\n", id="multiple-newlines"),
        pytest.param(" \n\t  \n ", id="mixed-whitespace")
    ]
)
def test_load_local_html_whitespace_only(tmp_path, content):
    """Verify rejection of files containing only whitespace."""

    html_file = tmp_path / "whitespace_page.html"

    html_file.write_text(
        content,
        encoding=ENCODING
    )

    with pytest.raises(ValueError) as exc_info:

        load_local_html(html_file)

    assert str(exc_info.value) == (
        f"HTML file is empty: {html_file}"
    )

def test_load_local_html_missing_file(tmp_path):
    """Verify that a missing file raises FileNotFoundError."""

    html_file = tmp_path / "missing_page.html"

    assert not html_file.exists()

    with pytest.raises(FileNotFoundError) as exc_info:

        load_local_html(html_file)

    assert str(exc_info.value) == (
        f"HTML file not found: {html_file}"
    )

def test_load_local_html_directory_path(tmp_path):
    """Verify rejection of a directory instead of a file."""

    directory = tmp_path / "html_directory"

    directory.mkdir()

    assert directory.exists()

    assert directory.is_dir()

    assert not directory.is_file()

    with pytest.raises(FileNotFoundError) as exc_info:

        load_local_html(directory)

    assert str(exc_info.value) == (
        f"HTML file not found: {directory}"
    )

def test_load_local_html_preserves_source_file(tmp_path):
    """Verify that loading does not modify the source file."""

    expected_html = (
        "<html>"
        "<body>"
        "<h1>Original HTML</h1>"
        "</body>"
        "</html>"
    )

    html_file = tmp_path / "original_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    original_bytes = html_file.read_bytes()

    original_size = html_file.stat().st_size

    original_mtime = html_file.stat().st_mtime_ns

    result = load_local_html(html_file)

    assert result == expected_html

    assert html_file.read_bytes() == original_bytes

    assert html_file.stat().st_size == original_size

    assert html_file.stat().st_mtime_ns == original_mtime

def test_load_local_html_deterministic_results(tmp_path):
    """Verify identical results for repeated file loading."""

    expected_html = (
        "<html>"
        "<body>"
        "<h1>iPhone Market Analysis</h1>"
        "</body>"
        "</html>"
    )

    html_file = tmp_path / "deterministic_page.html"

    html_file.write_text(
        expected_html,
        encoding=ENCODING
    )

    first_result = load_local_html(html_file)

    second_result = load_local_html(html_file)

    third_result = load_local_html(html_file)

    assert first_result == expected_html

    assert second_result == expected_html

    assert third_result == expected_html

    assert first_result == second_result == third_result
