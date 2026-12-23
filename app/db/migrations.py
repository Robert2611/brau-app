"""The schema as an ordered list of migrations.

A new database runs all of them, an existing one those it doesn't have yet.
`PRAGMA user_version` holds the number of the last one. Released migrations are
never changed, and no migration deletes data.
"""

import sqlite3
from collections.abc import Callable
from pathlib import Path

from .connection import connect, transaction


def _master_data(conn: sqlite3.Connection) -> None:
    for table, detail in (
        ("hops", "default_alpha_pct REAL"),
        ("malts", "color_ebc REAL"),
        ("yeasts", "type TEXT CHECK (type IN ('top', 'bottom'))"),
    ):
        conn.execute(
            f"""CREATE TABLE {table} (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE COLLATE NOCASE,
                {detail},
                archived INTEGER NOT NULL DEFAULT 0 CHECK (archived IN (0, 1))
            )"""
        )


# Migration n is MIGRATIONS[n - 1]. Use conn.execute(), not executescript():
# that would commit in the middle.
MIGRATIONS: list[Callable[[sqlite3.Connection], None]] = [_master_data]


class DatabaseTooNew(RuntimeError):
    """The database comes from a newer version of the app."""


def schema_version(conn: sqlite3.Connection) -> int:
    return conn.execute("PRAGMA user_version").fetchone()[0]


def init(path: Path) -> None:
    """Create the database or bring it up to date."""
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = connect(path)
    try:
        current = schema_version(conn)
        if current > len(MIGRATIONS):
            raise DatabaseTooNew(
                f"{path} has schema version {current}, this version of the app knows only {len(MIGRATIONS)}. "
                "Install a newer version of the app."
            )
        # app-host can copy the database while the app writes
        conn.execute("PRAGMA journal_mode = WAL")
        for number, migrate in enumerate(MIGRATIONS[current:], start=current + 1):
            with transaction(conn):
                migrate(conn)
                conn.execute(f"PRAGMA user_version = {number}")
    finally:
        conn.close()
