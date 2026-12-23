"""Name and brew date together identify a batch. When the combination is
taken, the name gets " (2)", " (3)" …; no brew date counts like a date."""

import re
import sqlite3

from .models import NAME_LENGTH

SUFFIX = re.compile(r" \(\d+\)$")


def free_name(conn: sqlite3.Connection, name: str, brew_date: str | None, own_id: int | None = None) -> str:
    """The name itself, or with the first free number. own_id: the batch that
    is being changed, which doesn't stand in its own way."""

    def taken(candidate: str) -> bool:
        return conn.execute(
            "SELECT 1 FROM brews WHERE name = ? AND brew_date IS ? AND id IS NOT ?", (candidate, brew_date, own_id)
        ).fetchone() is not None

    if not taken(name):
        return name
    base = SUFFIX.sub("", name)
    number = 2
    while True:
        suffix = f" ({number})"
        candidate = base[: NAME_LENGTH - len(suffix)] + suffix
        if not taken(candidate):
            return candidate
        number += 1
