"""The same three routes for each kind of master data. There is no DELETE:
entries are archived (`PATCH` with `archived`)."""

import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Path

from .. import db
from ..errors import ApiError
from ..settings import Settings, get_settings
from .models import Hop, HopChange, Malt, MaltChange, MasterData, Yeast, YeastChange

router = APIRouter()

RowId = Annotated[int, Path(ge=1, le=2**63 - 1)]


def fetch(conn: sqlite3.Connection, table: str, row_id: int) -> dict:
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone()
    if row is None:
        raise ApiError(404, "not_found")
    return as_dict(row)


def as_dict(row: sqlite3.Row) -> dict:
    return dict(row) | {"archived": bool(row["archived"])}


def add_routes(table: str, model: type[MasterData], change_model: type[MasterData]) -> None:
    """`table` and the field names of the models are the only parts of the SQL
    that aren't parameters; neither comes from a request."""

    @router.get(f"/api/{table}", name=f"list_{table}")
    def list_rows(settings: Settings = Depends(get_settings)) -> list[dict]:
        """All entries, the archived ones too."""
        with db.read(settings.db_path) as conn:
            return [as_dict(row) for row in conn.execute(f"SELECT * FROM {table} ORDER BY name COLLATE NOCASE, id")]

    @router.post(f"/api/{table}", name=f"create_{table}", status_code=201)
    def create_row(body: model, settings: Settings = Depends(get_settings)) -> dict:
        values = body.model_dump()
        columns, marks = ", ".join(values), ", ".join("?" * len(values))
        with name_taken_error(), db.write(settings.db_path) as conn:
            cursor = conn.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks})", tuple(values.values()))
            return fetch(conn, table, cursor.lastrowid)

    @router.patch(f"/api/{table}/{{row_id}}", name=f"change_{table}")
    def change_row(row_id: RowId, body: change_model, settings: Settings = Depends(get_settings)) -> dict:
        """Changes only the fields that were sent."""
        values = body.model_dump(exclude_unset=True)
        with name_taken_error(), db.write(settings.db_path) as conn:
            if values:
                assignments = ", ".join(f"{column} = ?" for column in values)
                conn.execute(f"UPDATE {table} SET {assignments} WHERE id = ?", (*values.values(), row_id))
            return fetch(conn, table, row_id)


class name_taken_error:
    """Turns the violated UNIQUE of `name` into an error of the API."""

    def __enter__(self) -> None:
        pass

    def __exit__(self, _type, error, _traceback) -> None:
        if isinstance(error, sqlite3.IntegrityError) and error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise ApiError(409, "name_taken") from error


add_routes("hops", Hop, HopChange)
add_routes("malts", Malt, MaltChange)
add_routes("yeasts", Yeast, YeastChange)
