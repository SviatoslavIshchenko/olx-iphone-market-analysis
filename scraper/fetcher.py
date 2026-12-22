from pathlib import Path

from config.settings import HTML_FILE, ENCODING


def load_local_html(file_path: Path = HTML_FILE) -> str:
    """
    Load HTML content from a local file.

    Args:
        file_path: Path to the local HTML file.

    Returns:
        HTML content as a string.

    Raises:
        FileNotFoundError: If the HTML file does not exist.
        ValueError: If the HTML file is empty.
    """

    if not file_path.is_file():
        raise FileNotFoundError(
            f"HTML file not found: {file_path}"
        )

    html = file_path.read_text(encoding=ENCODING)

    if not html.strip():
        raise ValueError(
            f"HTML file is empty: {file_path}"
        )

    return html
