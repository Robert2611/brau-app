"""Migrations, transactions and the export."""

import json
import sqlite3

import pytest

from app import db, export
from app.db import migrations


def create_notes(conn):
    conn.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, text TEXT NOT NULL)")


def add_color(conn):
    conn.execute("ALTER TABLE notes ADD COLUMN color TEXT")


@pytest.fixture
def path(tmp_path):
    return tmp_path / "data" / "brau.sqlite3"


@pytest.fixture
def use_migrations(monkeypatch):
    return lambda *steps: monkeypatch.setattr(migrations, "MIGRATIONS", list(steps))


def version(path):
    with db.read(path) as conn:
        return db.schema_version(conn)


def test_init_creates_the_folder_and_a_wal_database(path):
    db.init(path)
    assert path.stat().st_size > 0
    with db.read(path) as conn:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert version(path) == len(db.MIGRATIONS)


def test_existing_database_gets_only_the_missing_migrations(path, use_migrations):
    use_migrations(create_notes)
    db.init(path)
    with db.write(path) as conn:
        conn.execute("INSERT INTO notes (text) VALUES ('Prost')")
    use_migrations(create_notes, add_color)
    db.init(path)
    db.init(path)
    assert version(path) == 2
    with db.read(path) as conn:
        assert [dict(row) for row in conn.execute("SELECT * FROM notes")] == [{"id": 1, "text": "Prost", "color": None}]


def test_failed_migration_changes_nothing(path, use_migrations):
    def broken(conn):
        add_color(conn)
        raise ValueError("broken")

    use_migrations(create_notes, broken)
    with pytest.raises(ValueError, match="broken"):
        db.init(path)
    assert version(path) == 1
    use_migrations(create_notes, add_color)
    db.init(path)
    assert version(path) == 2


def test_database_of_a_newer_version_is_refused(path, use_migrations):
    use_migrations(create_notes)
    db.init(path)
    use_migrations()
    with pytest.raises(db.DatabaseTooNew):
        db.init(path)
    assert version(path) == 1


def test_write_is_all_or_nothing(path, use_migrations):
    use_migrations(create_notes)
    db.init(path)
    with pytest.raises(ZeroDivisionError), db.write(path) as conn:
        conn.execute("INSERT INTO notes (text) VALUES ('x')")
        1 / 0
    with db.read(path) as conn:
        assert conn.execute("SELECT count(*) FROM notes").fetchone()[0] == 0


def test_read_cannot_write(path, use_migrations):
    use_migrations(create_notes)
    db.init(path)
    with db.read(path) as conn, pytest.raises(sqlite3.OperationalError):
        conn.execute("INSERT INTO notes (text) VALUES ('x')")


def test_export_holds_every_table(settings, use_migrations, capsys):
    use_migrations(create_notes)
    db.init(settings.db_path)
    with db.write(settings.db_path) as conn:
        conn.execute("INSERT INTO notes (text) VALUES ('Weißbier')")
    assert export.main(settings) == 0
    assert json.loads(capsys.readouterr().out) == {
        "schema_version": 1,
        "tables": {"notes": [{"id": 1, "text": "Weißbier"}]},
    }


def test_export_without_database_fails_and_creates_none(settings, capsys):
    assert export.main(settings) == 1
    assert "database not found" in capsys.readouterr().err
    assert not settings.db_path.exists()
