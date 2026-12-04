"""
database/db.py - SQLite connection management and database bootstrap.

Everything that touches SQLite goes through ``get_conn()``. It opens a
connection, enables foreign keys, yields it, commits on success and rolls back
on error, then closes it.

The database is created automatically from ``schema.sql`` + ``seed.sql`` the
first time the application (or any model module) is imported. Run this module
directly to reset it to a clean, freshly seeded state:

    uv run python -m database.db
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterator

from common.config import DB_PATH, PROJECT_ROOT

DATABASE_DIR = PROJECT_ROOT / "database"
SCHEMA_PATH = DATABASE_DIR / "schema.sql"
SEED_PATH = DATABASE_DIR / "seed.sql"

_TS_FORMAT = "%Y-%m-%d %H:%M:%S"


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    """Yield a configured SQLite connection with commit/rollback handling."""
    db_path = Path(DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _run_sql_file(conn: sqlite3.Connection, path: Path) -> None:
    """Execute a .sql file inside an existing connection."""
    if not path.exists():
        raise FileNotFoundError(f"SQL file not found: {path}")
    conn.executescript(path.read_text(encoding="utf-8"))


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)
    ).fetchone()
    return row is not None


def _column_exists(conn: sqlite3.Connection, table: str, column: str) -> bool:
    return any(row["name"] == column for row in conn.execute(f"PRAGMA table_info({table})"))


def reset_db() -> None:
    """Drop everything and rebuild the database from schema + seed."""
    with get_conn() as conn:
        _run_sql_file(conn, SCHEMA_PATH)
        _run_sql_file(conn, SEED_PATH)
    print(f"Database reset and seeded: {DB_PATH}")


def migrate() -> None:
    """Create a missing database and upgrade an older one in place.

    This is called when ``database.models`` is imported, so simply starting the
    backend is enough to get a working database. Existing data is preserved;
    the only historical migration was adding ``users.scopes``.
    """
    db_path = Path(DB_PATH)
    is_new = not db_path.exists() or db_path.stat().st_size == 0

    with get_conn() as conn:
        if is_new or not _table_exists(conn, "users"):
            _run_sql_file(conn, SCHEMA_PATH)
            _run_sql_file(conn, SEED_PATH)
            print(f"Database created and seeded: {DB_PATH}")
            return

        # Older databases predate per-user permissions.
        if not _column_exists(conn, "users", "scopes"):
            conn.execute("ALTER TABLE users ADD COLUMN scopes TEXT")
            print("Migrated database: added users.scopes")


def now_str(offset: timedelta | None = None) -> str:
    """Current local time (plus an optional offset) as 'YYYY-MM-DD HH:MM:SS'."""
    moment = datetime.now() + (offset or timedelta())
    return moment.strftime(_TS_FORMAT)


def parse_ts(value: str | datetime) -> datetime:
    """Parse a stored timestamp into a naive local datetime.

    Accepts the format used by the app, a few common variants, and ISO strings
    (including a trailing ``Z`` or an offset, which are converted to local
    time and made naive so comparisons with ``datetime.now()`` stay simple).
    """
    if isinstance(value, datetime):
        return value

    text = str(value).strip()
    for fmt in (_TS_FORMAT, "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass

    parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone().replace(tzinfo=None)
    return parsed


if __name__ == "__main__":
    reset_db()
