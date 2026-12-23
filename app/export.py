"""`python -m app.export` prints all data as JSON. app-host runs it after each
backup and stores the output next to the copy of the database."""

import json
import sys

from . import db
from .settings import Settings


def export_all(conn) -> dict:
    """Every table with all rows, so a new table can't be forgotten here."""
    names = [
        row["name"]
        for row in conn.execute(
            "SELECT name FROM sqlite_schema WHERE type = 'table' AND name NOT LIKE 'sqlite\\_%' ESCAPE '\\' ORDER BY name"
        )
    ]
    tables = {name: [dict(row) for row in conn.execute(f'SELECT * FROM "{name}"')] for name in names}
    return {"schema_version": db.schema_version(conn), "tables": tables}


def main(settings: Settings | None = None) -> int:
    settings = settings or Settings.from_env()
    if not settings.db_path.is_file():
        # connecting would create an empty database
        print(f"database not found: {settings.db_path}", file=sys.stderr)
        return 1
    with db.read(settings.db_path) as conn:
        data = export_all(conn)
    json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
