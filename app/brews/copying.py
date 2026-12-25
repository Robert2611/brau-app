"""Copying a batch. Only the listed fields are taken over: a new column stays
empty in copies until it is added here. The rules are in specification.md."""

import sqlite3

from .names import SUFFIX, free_name

BREW_FIELDS = (
    "planned_volume_l",
    "yeast_id",
    "yeast_g",
    "main_water_l",
    "sparge_water_l",
    "mash_in_planned_c",
    "boil_min",
    "sugar_g_per_bottle",
    "bottle_size_l",
    "description",
    "label_name",
)
ROW_FIELDS = {
    "brew_malts": ("position", "malt_id", "amount_kg"),
    "brew_hops": ("position", "hop_id", "amount_g", "time_min", "type", "alpha_pct"),
    "mash_steps": ("position", "planned_temp_c", "planned_min"),
}


def copy_brew(conn: sqlite3.Connection, brew: dict, now: str) -> int:
    """Creates an independent copy without a brew date and returns its id."""
    # a copy of "Helles (2)" starts from "Helles"
    name = free_name(conn, SUFFIX.sub("", brew["name"]), None)
    values = {"name": name, "created_at": now, "updated_at": now} | {field: brew[field] for field in BREW_FIELDS}
    columns, marks = ", ".join(values), ", ".join("?" * len(values))
    copy_id = conn.execute(f"INSERT INTO brews ({columns}) VALUES ({marks})", tuple(values.values())).lastrowid
    for table, fields in ROW_FIELDS.items():
        columns = ", ".join(fields)
        conn.execute(
            f"INSERT INTO {table} (brew_id, {columns}) SELECT ?, {columns} FROM {table} WHERE brew_id = ? ORDER BY position, id",
            (copy_id, brew["id"]),
        )
    return copy_id
