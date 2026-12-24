"""Importing a recipe: reading it from the site, then creating a batch from it."""

import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ..brews.names import free_name
from ..brews.routes import fetch_brew, now, write
from ..settings import Settings, get_settings
from . import mmum
from .models import NewRecipe, Recipe

router = APIRouter()


@router.get("/api/recipe")
def read_recipe(address: Annotated[str, Query(max_length=2000)]) -> Recipe:
    """The recipe behind the address of its page. Changes nothing."""
    return mmum.load(address)


def insert(conn: sqlite3.Connection, table: str, values: dict) -> int:
    """The names of the columns never come from a request."""
    columns, marks = ", ".join(values), ", ".join("?" * len(values))
    return conn.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks})", tuple(values.values())).lastrowid


def variety_id(conn: sqlite3.Connection, table: str, variety: int | str | None, **values) -> int | None:
    """The id of a variety. One that is given by a name nobody has yet is created with the values."""
    if not isinstance(variety, str):
        return variety
    row = conn.execute(f"SELECT id FROM {table} WHERE name = ?", (variety,)).fetchone()
    return row["id"] if row else insert(conn, table, {"name": variety} | values)


@router.post("/api/recipe", status_code=201)
def create_from_recipe(body: NewRecipe, settings: Settings = Depends(get_settings)) -> dict:
    """A new batch with everything of the recipe, in one transaction."""
    values = body.model_dump(exclude={"malts", "hops", "yeast", "mash_steps"})
    with write(settings) as conn:
        values |= {"name": free_name(conn, body.name, None), "yeast_id": variety_id(conn, "yeasts", body.yeast)}
        brew_id = insert(conn, "brews", values | {"created_at": now(), "updated_at": now()})
        rows = [("brew_malts", {"malt_id": variety_id(conn, "malts", malt.malt), "amount_kg": malt.amount_kg}) for malt in body.malts]
        for hop in body.hops:
            hop_id = variety_id(conn, "hops", hop.hop, default_alpha_pct=hop.alpha_pct)
            rows.append(("brew_hops", hop.model_dump(exclude={"hop", "hop_id"}) | {"hop_id": hop_id}))
        rows += [("mash_steps", step.model_dump()) for step in body.mash_steps]
        for position, (table, row) in enumerate(rows, start=1):
            insert(conn, table, {"brew_id": brew_id, "position": position} | row)
        return fetch_brew(conn, brew_id)
