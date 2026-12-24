"""Batches and the rows that belong to them."""

import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Annotated, get_args

from fastapi import APIRouter, Depends, Path

from .. import db
from ..errors import ApiError
from ..settings import Settings, get_settings
from .copying import copy_brew
from .models import BrewChange, Change, HopRow, MaltRow, MashStepRow, MeasurementChange, MeasuringPoint, NewBrew
from .names import free_name

router = APIRouter()

Id = Annotated[int, Path(ge=1, le=2**63 - 1)]

# key in the JSON of a batch -> table
ROW_TABLES = {"malts": "brew_malts", "hops": "brew_hops", "mash_steps": "mash_steps"}


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


@contextmanager
def write(settings: Settings):
    """A write transaction in which an unknown malt, hop or yeast is an error of the API."""
    try:
        with db.write(settings.db_path) as conn:
            yield conn
    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_FOREIGNKEY:
            raise ApiError(409, "unknown_reference") from error
        raise


def fetch_brew(conn: sqlite3.Connection, brew_id: int) -> dict:
    """The fields of a batch without its rows."""
    row = conn.execute("SELECT * FROM brews WHERE id = ?", (brew_id,)).fetchone()
    if row is None:
        raise ApiError(404, "not_found")
    return dict(row) | {"archived": bool(row["archived"]), "iodine_ok": bool(row["iodine_ok"])}


def fetch_measurements(conn: sqlite3.Connection, brew_id: int) -> dict:
    """The values of every point, also of those without a row."""
    columns = tuple(MeasurementChange.model_fields)
    measurements = {point: dict.fromkeys(columns) for point in get_args(MeasuringPoint)}
    for row in conn.execute("SELECT * FROM measurements WHERE brew_id = ?", (brew_id,)):
        measurements[row["point"]] = {column: row[column] for column in columns}
    return measurements


def fetch_row(conn: sqlite3.Connection, table: str, brew_id: int, row_id: int) -> dict:
    row = conn.execute(f"SELECT * FROM {table} WHERE id = ? AND brew_id = ?", (row_id, brew_id)).fetchone()
    if row is None:
        raise ApiError(404, "not_found")
    return dict(row)


def update(conn: sqlite3.Connection, table: str, row_id: int, values: dict) -> None:
    """The column names come from the fields of a model, never from a request."""
    if values:
        assignments = ", ".join(f"{column} = ?" for column in values)
        conn.execute(f"UPDATE {table} SET {assignments} WHERE id = ?", (*values.values(), row_id))


def touch(conn: sqlite3.Connection, brew_id: int) -> None:
    update(conn, "brews", brew_id, {"updated_at": now()})


@router.get("/api/brews")
def list_brews(settings: Settings = Depends(get_settings)) -> list[dict]:
    """The newest first; before them the ones without a brew date."""
    with db.read(settings.db_path) as conn:
        rows = conn.execute(
            "SELECT id, name, brew_date, status, archived FROM brews ORDER BY brew_date IS NOT NULL, brew_date DESC, id DESC"
        )
        return [dict(row) | {"archived": bool(row["archived"])} for row in rows]


@router.get("/api/statistics")
def list_for_statistics(settings: Settings = Depends(get_settings)) -> list[dict]:
    """What the page needs to compare batches: those with a brew date that aren't archived, the newest first."""
    with db.read(settings.db_path) as conn:
        # one transaction, so nothing changes in between
        conn.execute("BEGIN")
        brews = conn.execute(
            """SELECT brews.id, brews.name, brew_date, yeasts.name AS yeast, boil_min, main_water_l, sparge_water_l, actual_volume_l
            FROM brews LEFT JOIN yeasts ON yeasts.id = yeast_id
            WHERE brew_date IS NOT NULL AND NOT brews.archived ORDER BY brew_date DESC, brews.id DESC"""
        ).fetchall()
        return [
            dict(brew)
            | {
                "malts": [dict(row) for row in conn.execute("SELECT amount_kg FROM brew_malts WHERE brew_id = ?", (brew["id"],))],
                "measurements": fetch_measurements(conn, brew["id"]),
            }
            for brew in brews
        ]


@router.post("/api/brews", status_code=201)
def create_brew(body: NewBrew, settings: Settings = Depends(get_settings)) -> dict:
    with write(settings) as conn:
        cursor = conn.execute(
            "INSERT INTO brews (name, created_at, updated_at) VALUES (?, ?, ?)", (free_name(conn, body.name, None), now(), now())
        )
        return fetch_brew(conn, cursor.lastrowid)


@router.post("/api/brews/{brew_id}/copy", status_code=201)
def create_copy(brew_id: Id, settings: Settings = Depends(get_settings)) -> dict:
    with write(settings) as conn:
        return fetch_brew(conn, copy_brew(conn, fetch_brew(conn, brew_id), now()))


@router.get("/api/brews/{brew_id}")
def get_brew(brew_id: Id, settings: Settings = Depends(get_settings)) -> dict:
    """The batch with all its rows."""
    with db.read(settings.db_path) as conn:
        # one transaction, so nothing changes in between
        conn.execute("BEGIN")
        brew = fetch_brew(conn, brew_id)
        for key, table in ROW_TABLES.items():
            rows = conn.execute(f"SELECT * FROM {table} WHERE brew_id = ? ORDER BY position, id", (brew_id,))
            brew[key] = [dict(row) for row in rows]
        brew["measurements"] = fetch_measurements(conn, brew_id)
        return brew


@router.patch("/api/brews/{brew_id}")
def change_brew(brew_id: Id, body: BrewChange, settings: Settings = Depends(get_settings)) -> dict:
    """Changes only the fields that were sent. The answer holds the final name."""
    values = body.model_dump(mode="json", exclude_unset=True)
    with write(settings) as conn:
        brew = fetch_brew(conn, brew_id)
        if "name" in values or "brew_date" in values:
            merged = brew | values
            values["name"] = free_name(conn, merged["name"], merged["brew_date"], brew_id)
        if values:
            update(conn, "brews", brew_id, values | {"updated_at": now()})
        return fetch_brew(conn, brew_id)


def suggest_alpha(conn: sqlite3.Connection, row: dict, values: dict) -> dict:
    """Another hop brings its default alpha acid along. Without a default the
    value of the hop before goes away, but one entered before choosing a hop stays."""
    hop_id = values.get("hop_id")
    if hop_id is None or hop_id == row.get("hop_id") or "alpha_pct" in values:
        return values
    hop = conn.execute("SELECT default_alpha_pct FROM hops WHERE id = ?", (hop_id,)).fetchone()
    default = hop["default_alpha_pct"] if hop else None
    if default is None and row.get("hop_id") is None:
        return values
    return values | {"alpha_pct": default}


def measure_duration(_conn: sqlite3.Connection, row: dict, values: dict) -> dict:
    """A changed start or end sets the measured duration. It is empty while the
    times don't make one; a duration without both times was entered by hand and stays."""
    times = ("started_at", "ended_at")
    before = [row.get(field) for field in times]
    after = [values.get(field, row.get(field)) for field in times]
    if after == before or "measured_min" in values:
        return values
    if all(after):
        start, end = map(datetime.fromisoformat, after)
        minutes = (end - start).total_seconds() / 60
        return values | {"measured_min": minutes if 0 <= minutes <= 100_000 else None}
    return values | {"measured_min": None} if all(before) else values


def add_row_routes(path: str, table: str, model: type[Change], complete=lambda _conn, _row, values: values) -> None:
    """Routes to add, change and remove the rows of a batch. complete() can
    add values that follow from the ones that were sent."""

    @router.post(f"/api/brews/{{brew_id}}/{path}", name=f"create_{table}", status_code=201)
    def create_row(brew_id: Id, body: model, settings: Settings = Depends(get_settings)) -> dict:
        with write(settings) as conn:
            fetch_brew(conn, brew_id)
            values = complete(conn, {}, body.model_dump(exclude_unset=True))
            position = conn.execute(f"SELECT ifnull(max(position), 0) + 1 FROM {table} WHERE brew_id = ?", (brew_id,)).fetchone()[0]
            values = {"brew_id": brew_id, "position": position} | values
            columns, marks = ", ".join(values), ", ".join("?" * len(values))
            cursor = conn.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks})", tuple(values.values()))
            touch(conn, brew_id)
            return fetch_row(conn, table, brew_id, cursor.lastrowid)

    @router.patch(f"/api/brews/{{brew_id}}/{path}/{{row_id}}", name=f"change_{table}")
    def change_row(brew_id: Id, row_id: Id, body: model, settings: Settings = Depends(get_settings)) -> dict:
        with write(settings) as conn:
            row = fetch_row(conn, table, brew_id, row_id)
            values = complete(conn, row, body.model_dump(exclude_unset=True))
            if values:
                update(conn, table, row_id, values)
                touch(conn, brew_id)
            return fetch_row(conn, table, brew_id, row_id)

    @router.delete(f"/api/brews/{{brew_id}}/{path}/{{row_id}}", name=f"delete_{table}")
    def delete_row(brew_id: Id, row_id: Id, settings: Settings = Depends(get_settings)) -> dict:
        """Returns the removed row."""
        with write(settings) as conn:
            row = fetch_row(conn, table, brew_id, row_id)
            conn.execute(f"DELETE FROM {table} WHERE id = ?", (row_id,))
            touch(conn, brew_id)
            return row


add_row_routes("malts", "brew_malts", MaltRow)
add_row_routes("hops", "brew_hops", HopRow, suggest_alpha)
add_row_routes("mash-steps", "mash_steps", MashStepRow, measure_duration)


@router.patch("/api/brews/{brew_id}/measurements/{point}")
def change_measurement(
    brew_id: Id, point: MeasuringPoint, body: MeasurementChange, settings: Settings = Depends(get_settings)
) -> dict:
    """Changes only the fields that were sent."""
    values = body.model_dump(exclude_unset=True)
    with write(settings) as conn:
        fetch_brew(conn, brew_id)
        if values:
            conn.execute("INSERT OR IGNORE INTO measurements (brew_id, point) VALUES (?, ?)", (brew_id, point))
            row = conn.execute("SELECT id FROM measurements WHERE brew_id = ? AND point = ?", (brew_id, point)).fetchone()
            update(conn, "measurements", row["id"], values)
            touch(conn, brew_id)
        return fetch_measurements(conn, brew_id)[point]
