"""Copying a batch: every column is either taken over or stays empty."""

import json

import pytest

from app import db, export

from .test_brews import patch, post

# What a copy must have for each column. NEW: its own value, checked separately.
COPIED, EMPTY, NEW = "copied", "empty", "new"
RULES = {
    "brews": {
        "id": NEW, "name": NEW, "created_at": NEW, "updated_at": NEW,
        "planned_volume_l": COPIED, "yeast_id": COPIED, "yeast_g": COPIED, "main_water_l": COPIED, "sparge_water_l": COPIED,
        "mash_in_planned_c": COPIED, "boil_min": COPIED, "sugar_g_per_bottle": COPIED, "bottle_size_l": COPIED,
        "brew_date": EMPTY, "status": EMPTY, "archived": EMPTY, "notes": EMPTY, "mash_in_measured_c": EMPTY, "mash_in_at": EMPTY,
        "iodine_ok": EMPTY, "boil_started_at": EMPTY, "fermentation_start": EMPTY, "fermentation_temp_c": EMPTY,
        "actual_volume_l": EMPTY, "bottled_on": EMPTY,
        "description": COPIED, "label_name": COPIED, "label_malts": EMPTY, "label_hops": EMPTY, "label_yeast": EMPTY,
        "label_alcohol": EMPTY, "label_plato": EMPTY, "label_bitterness": EMPTY,
    },
    "brew_malts": {"id": NEW, "brew_id": NEW, "position": COPIED, "malt_id": COPIED, "amount_kg": COPIED},
    "brew_hops": {
        "id": NEW, "brew_id": NEW, "position": COPIED, "hop_id": COPIED, "amount_g": COPIED, "time_min": COPIED,
        "type": COPIED, "alpha_pct": COPIED,
    },
    "mash_steps": {
        "id": NEW, "brew_id": NEW, "position": COPIED, "planned_temp_c": COPIED, "planned_min": COPIED,
        "measured_temp_c": EMPTY, "measured_min": EMPTY, "started_at": EMPTY, "ended_at": EMPTY,
    },
}
# "empty" for columns that can't be NULL
EMPTY_VALUES = {"status": "open", "archived": 0, "iodine_ok": 0}


def tables(settings) -> dict:
    with db.read(settings.db_path) as conn:
        return json.loads(json.dumps(export.export_all(conn)))["tables"]


@pytest.fixture
def full(client, settings):
    """A batch in which every column has a value that isn't the default."""
    hop, malt, yeast = (post(client, kind, name="x")["id"] for kind in ("hops", "malts", "yeasts"))
    brew = post(client, "brews", name="Helles")
    path = f"brews/{brew['id']}"
    patch(
        client, path, brew_date="2027-01-09", status="done", notes="n", yeast_id=yeast, yeast_g=1, main_water_l=2, sparge_water_l=3,
        planned_volume_l=4, mash_in_planned_c=5, mash_in_measured_c=6, mash_in_at="2027-01-09T09:00", iodine_ok=True, boil_min=7,
        boil_started_at="2027-01-09T12:00", fermentation_start="2027-01-10", fermentation_temp_c=8, actual_volume_l=9,
        bottled_on="2027-01-30", sugar_g_per_bottle=10, bottle_size_l=11, description="d", label_name="ln", label_malts="lm", label_hops="lh",
        label_yeast="ly", label_alcohol="la", label_plato="lp", label_bitterness="lb",
    )
    with db.write(settings.db_path) as conn:
        conn.execute("UPDATE brews SET archived = 1")
    for amount in (1, 2):
        post(client, f"{path}/malts", malt_id=malt, amount_kg=amount)
        post(client, f"{path}/hops", hop_id=hop, amount_g=amount, time_min=60, type="whirlpool", alpha_pct=7.5)
        step = post(client, f"{path}/mash-steps", planned_temp_c=60 + amount, planned_min=45, measured_temp_c=64)
        patch(client, f"{path}/mash-steps/{step['id']}", started_at="2027-01-09T09:30", ended_at="2027-01-09T10:18")
    patch(client, f"{path}/measurements/pre_boil", plato=11)
    return brew["id"]


def test_every_column_follows_its_rule(client, settings, full):
    copy = post(client, f"brews/{full}/copy")
    data = tables(settings)
    for table, rules in RULES.items():
        key = "id" if table == "brews" else "brew_id"
        originals = [row for row in data[table] if row[key] == full]
        copies = [row for row in data[table] if row[key] == copy["id"]]
        assert len(copies) == len(originals) > 0
        for original, copied in zip(originals, copies, strict=True):
            assert original.keys() == rules.keys(), "decide whether a copy gets the new column"
            for column, rule in rules.items():
                empty = EMPTY_VALUES.get(column)
                assert rule == NEW or original[column] not in (None, empty), f"the test needs a value for {column}"
                if rule != NEW:
                    assert copied[column] == (original[column] if rule == COPIED else empty), column
            assert original["id"] != copied["id"]
    assert [row for row in data["measurements"] if row["brew_id"] == copy["id"]] == []
    assert copy["name"] == "Helles"
    # tables that belong to a batch
    assert {name for name, rows in data.items() if rows and "brew_id" in rows[0]} == {*RULES, "measurements"} - {"brews"}


def test_the_copy_is_independent(client, full):
    copy = post(client, f"brews/{full}/copy")
    before = client.get(f"/api/brews/{full}").json()
    path = f"brews/{copy['id']}"
    loaded = client.get(f"/api/{path}").json()
    patch(client, path, main_water_l=99, name="Neu")
    patch(client, f"{path}/malts/{loaded['malts'][0]['id']}", amount_kg=99)
    client.delete(f"/api/{path}/hops/{loaded['hops'][0]['id']}")
    patch(client, f"{path}/measurements/pre_boil", plato=1)
    assert client.get(f"/api/brews/{full}").json() == before


def test_names_of_copies(client):
    first = post(client, "brews", name="Helles")
    second = post(client, f"brews/{first['id']}/copy")
    assert second["name"] == "Helles (2)"
    assert post(client, f"brews/{second['id']}/copy")["name"] == "Helles (3)"
    # the name is free again as soon as the others have a brew date
    for brew in client.get("/api/brews").json():
        patch(client, f"brews/{brew['id']}", brew_date=f"2027-01-{brew['id']:02}")
    assert post(client, f"brews/{second['id']}/copy")["name"] == "Helles"


def test_copy_of_an_unknown_brew(client):
    assert client.post("/api/brews/9/copy").status_code == 404
