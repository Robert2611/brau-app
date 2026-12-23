"""Connections and transactions. The path is always passed in, so tests can use
several databases in one process."""

import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

# Writers take turns within the process. This is why uvicorn runs with one worker.
_write_lock = threading.Lock()


def connect(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    # every committed change is on the disk, also after a power cut
    conn.execute("PRAGMA synchronous = FULL")
    return conn


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[None]:
    """All or nothing."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise


@contextmanager
def write(path: Path) -> Iterator[sqlite3.Connection]:
    with _write_lock:
        conn = connect(path)
        try:
            with transaction(conn):
                yield conn
        finally:
            conn.close()


@contextmanager
def read(path: Path) -> Iterator[sqlite3.Connection]:
    conn = connect(path)
    try:
        conn.execute("PRAGMA query_only = ON")
        yield conn
    finally:
        conn.close()
