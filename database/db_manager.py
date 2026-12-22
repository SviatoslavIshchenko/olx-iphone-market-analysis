
import sqlite3

from contextlib import contextmanager
from pathlib import Path

from config.settings import DATABASE_FILE, ENCODING


SCHEMA_FILE = Path(__file__).parent / "schema.sql"

VIEWS_FILE = Path(__file__).parent / "views.sql"


@contextmanager
def get_connection(
    database_path: Path = DATABASE_FILE,
):
    """Open and safely close a SQLite connection."""

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    connection = sqlite3.connect(database_path)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.row_factory = sqlite3.Row

        yield connection

        connection.commit()

    except BaseException:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database(
    database_path: Path = DATABASE_FILE,
) -> Path:
    """Initialize the SQLite database schema."""

    schema = SCHEMA_FILE.read_text(
        encoding=ENCODING
    )

    with get_connection(database_path) as connection:
        connection.executescript(schema)

    return database_path


def initialize_views(
    database_path: Path = DATABASE_FILE,
) -> None:
    """Create analytical SQL views and indexes."""

    sql = VIEWS_FILE.read_text(
        encoding=ENCODING
    )

    with get_connection(database_path) as connection:
        connection.executescript(sql)
