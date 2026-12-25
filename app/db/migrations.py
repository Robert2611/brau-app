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


def _brews(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE brews (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL COLLATE NOCASE,
            brew_date TEXT,
            status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'done')),
            archived INTEGER NOT NULL DEFAULT 0 CHECK (archived IN (0, 1)),
            notes TEXT,
            yeast_id INTEGER REFERENCES yeasts (id),
            yeast_g REAL,
            main_water_l REAL,
            sparge_water_l REAL,
            mash_in_planned_c REAL,
            mash_in_measured_c REAL,
            mash_in_at TEXT,
            iodine_ok INTEGER NOT NULL DEFAULT 0 CHECK (iodine_ok IN (0, 1)),
            boil_min REAL,
            boil_started_at TEXT,
            fermentation_start TEXT,
            fermentation_temp_c REAL,
            planned_volume_l REAL,
            actual_volume_l REAL,
            bottled_on TEXT,
            sugar_g_per_bottle REAL,
            bottle_size_l REAL DEFAULT 0.5,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )"""
    )
    # no brew date counts like a date: NULLs alone would never collide
    conn.execute("CREATE UNIQUE INDEX brews_name_date ON brews (name, ifnull(brew_date, ''))")
    for table, columns in (
        ("brew_malts", "malt_id INTEGER REFERENCES malts (id), amount_kg REAL"),
        (
            "brew_hops",
            """hop_id INTEGER REFERENCES hops (id), amount_g REAL, time_min REAL,
            type TEXT NOT NULL DEFAULT 'boil' CHECK (type IN ('first_wort', 'boil', 'whirlpool', 'dry_hop')),
            alpha_pct REAL""",
        ),
        (
            "mash_steps",
            """planned_temp_c REAL, planned_min REAL, measured_temp_c REAL, measured_min REAL,
            started_at TEXT, ended_at TEXT""",
        ),
    ):
        conn.execute(
            f"""CREATE TABLE {table} (
                id INTEGER PRIMARY KEY,
                brew_id INTEGER NOT NULL REFERENCES brews (id),
                position INTEGER NOT NULL,
                {columns}
            )"""
        )
        conn.execute(f"CREATE INDEX {table}_brew ON {table} (brew_id)")


def _measurements(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE measurements (
            id INTEGER PRIMARY KEY,
            brew_id INTEGER NOT NULL REFERENCES brews (id),
            point TEXT NOT NULL CHECK (point IN ('pre_boil', 'post_boil', 'post_fermentation')),
            plato REAL,
            plato_optical REAL,
            volume_l REAL,
            UNIQUE (brew_id, point)
        )"""
    )


def _labels(conn: sqlite3.Connection) -> None:
    # texts for the bottle labels; label_* replace what the app would print
    for column in (
        "description", "label_name", "label_malts", "label_hops", "label_yeast", "label_alcohol", "label_plato", "label_bitterness",
    ):
        conn.execute(f"ALTER TABLE brews ADD COLUMN {column} TEXT")


# Migration n is MIGRATIONS[n - 1]. Use conn.execute(), not executescript():
# that would commit in the middle.
MIGRATIONS: list[Callable[[sqlite3.Connection], None]] = [_master_data, _brews, _measurements, _labels]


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
