"""The API of batches and their rows."""

import pytest

ROWS = {
    "malts": ("malts", {"amount_kg": 4.5}),
    "hops": ("hops", {"amount_g": 20, "time_min": 60, "type": "dry_hop", "alpha_pct": 7.5}),
    "mash-steps": ("mash_steps", {"planned_temp_c": 63, "planned_min": 45, "measured_temp_c": 64, "measured_min": 48}),
}


def post(client, path, **body):
    response = client.post(f"/api/{path}", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def patch(client, path, **body):
    response = client.patch(f"/api/{path}", json=body)
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
def brew(client):
    return post(client, "brews", name="Helles")


@pytest.fixture
def path(brew):
    return f"brews/{brew['id']}"


@pytest.fixture(params=ROWS)
def rows(request):
    """The path of the rows, their key in the batch and example values."""
    return (request.param, *ROWS[request.param])


def test_new_brew_is_empty(client, path):
    brew = client.get(f"/api/{path}").json()
    assert (brew["name"], brew["brew_date"], brew["status"], brew["archived"]) == ("Helles", None, "open", False)
    assert (brew["malts"], brew["hops"], brew["mash_steps"]) == ([], [], [])
    assert brew["bottle_size_l"] == 0.5


def test_plan_a_brew(client, path):
    yeast = post(client, "yeasts", name="W-34/70")
    values = {
        "brew_date": "2027-01-09", "planned_volume_l": 20, "yeast_id": yeast["id"], "yeast_g": 11.5,
        "main_water_l": 18, "sparge_water_l": 14, "mash_in_planned_c": 57, "boil_min": 70,
        "mash_in_measured_c": 58, "mash_in_at": "2027-01-09T09:12", "boil_started_at": "2027-01-09T12:30",
        "fermentation_start": "2027-01-10", "fermentation_temp_c": 12.5, "actual_volume_l": 19.5, "bottled_on": "2027-01-30",
        "sugar_g_per_bottle": 3.5, "bottle_size_l": 0.33, "notes": "Zeile 1\nZeile 2 ",
    }
    for field, value in values.items():
        assert patch(client, path, **{field: value})[field] == value
    brew = client.get(f"/api/{path}").json()
    assert brew | values == brew
    for field in values:
        assert patch(client, path, **{field: None})[field] is None


@pytest.mark.parametrize("change", [
    {"name": None}, {"name": " "}, {"brew_date": "gestern"}, {"brew_date": "0202-01-09"}, {"planned_volume_l": -1},
    {"mash_in_at": "09:12"}, {"mash_in_at": "2027-02-30T09:12"}, {"mash_in_at": "2027-01-09T09:12:30"},
    {"mash_in_at": "0002-01-09T09:12"}, {"iodine_ok": None}, {"status": None}, {"archived": None}, {"status": "finished"}, {"bottled_on": "2027-13-01"}, {"mash_in_planned_c": 200}, {"yeast_id": "x"}, {"created_at": "2026-01-01"}, {"id": 5}, {"unknown": 1},
])
def test_invalid_changes(client, path, change):
    before = client.get(f"/api/{path}").json()
    assert client.patch(f"/api/{path}", json=change).status_code == 422
    assert client.get(f"/api/{path}").json() == before


def test_same_name_gets_a_number(client):
    names = [post(client, "brews", name=name)["name"] for name in ("Helles", "Helles", "helles", "Helles (2)", "Pils")]
    assert names == ["Helles", "Helles (2)", "helles (3)", "Helles (4)", "Pils"]


def test_same_name_on_another_day_is_free(client):
    first, second = post(client, "brews", name="Helles"), post(client, "brews", name="Pils")
    patch(client, f"brews/{first['id']}", brew_date="2027-01-09")
    assert patch(client, f"brews/{second['id']}", name="Helles")["name"] == "Helles"
    # now on the same day
    assert patch(client, f"brews/{second['id']}", brew_date="2027-01-09")["name"] == "Helles (2)"
    # a batch isn't in its own way
    assert patch(client, f"brews/{second['id']}", name="Helles (2)", brew_date="2027-01-09")["name"] == "Helles (2)"


def test_long_name_with_number_stays_within_the_limit(client):
    post(client, "brews", name="x" * 100)
    assert post(client, "brews", name="x" * 100)["name"] == "x" * 96 + " (2)"


def test_list_order(client):
    ids = [post(client, "brews", name=name)["id"] for name in "abc"]
    patch(client, f"brews/{ids[0]}", brew_date="2027-01-09")
    patch(client, f"brews/{ids[1]}", brew_date="2026-01-09")
    assert client.get("/api/brews").json() == [
        {"id": ids[2], "name": "c", "brew_date": None, "status": "open", "archived": False},
        {"id": ids[0], "name": "a", "brew_date": "2027-01-09", "status": "open", "archived": False},
        {"id": ids[1], "name": "b", "brew_date": "2026-01-09", "status": "open", "archived": False},
    ]


def test_add_change_and_remove_rows(client, path, rows):
    sub, key, values = rows
    first, second = post(client, f"{path}/{sub}"), post(client, f"{path}/{sub}", **values)
    assert second | values == second
    for field, value in values.items():
        assert patch(client, f"{path}/{sub}/{first['id']}", **{field: value})[field] == value
    assert [row["id"] for row in client.get(f"/api/{path}").json()[key]] == [first["id"], second["id"]]
    assert client.delete(f"/api/{path}/{sub}/{first['id']}").json()["id"] == first["id"]
    assert client.delete(f"/api/{path}/{sub}/{first['id']}").status_code == 404
    assert [row["id"] for row in client.get(f"/api/{path}").json()[key]] == [second["id"]]


def test_rows_belong_to_one_brew(client, path, rows):
    sub, _, values = rows
    row = post(client, f"{path}/{sub}")
    other = post(client, "brews", name="Pils")
    assert client.patch(f"/api/brews/{other['id']}/{sub}/{row['id']}", json=values).status_code == 404
    assert client.delete(f"/api/brews/{other['id']}/{sub}/{row['id']}").status_code == 404
    assert client.post(f"/api/brews/999/{sub}", json={}).status_code == 404
    assert client.patch(f"/api/{path}/{sub}/{row['id']}", json={"brew_id": other["id"]}).status_code == 422


@pytest.mark.parametrize(("sub", "change"), [
    ("malts", {"amount_kg": -1}), ("hops", {"type": "late"}), ("hops", {"type": None}), ("hops", {"alpha_pct": 101}),
    ("mash-steps", {"planned_temp_c": 111}),
])
def test_invalid_rows(client, path, sub, change):
    row = post(client, f"{path}/{sub}")
    assert client.patch(f"/api/{path}/{sub}/{row['id']}", json=change).status_code == 422


def test_unknown_varieties(client, path):
    unknown = {"code": "unknown_reference", "params": {}}
    assert client.patch(f"/api/{path}", json={"yeast_id": 9}).json() == unknown
    assert client.post(f"/api/{path}/malts", json={"malt_id": 9}).json() == unknown
    assert client.post(f"/api/{path}/hops", json={"hop_id": 9}).json() == unknown
    assert client.get(f"/api/{path}").json()["malts"] == []


def test_hop_brings_its_default_alpha(client, path):
    perle = post(client, "hops", name="Perle", default_alpha_pct=7.5)
    citra = post(client, "hops", name="Citra", default_alpha_pct=12)
    unknown = post(client, "hops", name="Wildhopfen")
    assert post(client, f"{path}/hops", hop_id=perle["id"])["alpha_pct"] == 7.5
    row = post(client, f"{path}/hops")
    row_path = f"{path}/hops/{row['id']}"
    # entered before a hop was chosen
    patch(client, row_path, alpha_pct=5)
    assert patch(client, row_path, hop_id=unknown["id"])["alpha_pct"] == 5
    assert patch(client, row_path, hop_id=perle["id"])["alpha_pct"] == 7.5
    # a changed value stays with the same hop, also when the default changes
    patch(client, row_path, alpha_pct=6.8)
    patch(client, f"hops/{perle['id']}", default_alpha_pct=9)
    assert patch(client, row_path, hop_id=perle["id"])["alpha_pct"] == 6.8
    assert patch(client, row_path, hop_id=citra["id"])["alpha_pct"] == 12
    assert patch(client, row_path, hop_id=perle["id"], alpha_pct=3)["alpha_pct"] == 3
    assert patch(client, row_path, hop_id=unknown["id"])["alpha_pct"] is None


def test_changing_a_row_updates_the_brew(client, path, monkeypatch):
    monkeypatch.setattr("app.brews.routes.now", lambda: "2030-01-01T00:00:00+00:00")
    post(client, f"{path}/malts")
    assert client.get(f"/api/{path}").json()["updated_at"].startswith("2030")


def test_brews_cannot_be_deleted(client, path):
    assert client.delete(f"/api/{path}").status_code == 405
    assert client.get("/api/brews/999").status_code == 404


def test_iodine_test(client, path):
    assert client.get(f"/api/{path}").json()["iodine_ok"] is False
    assert patch(client, path, iodine_ok=True)["iodine_ok"] is True
    assert client.get(f"/api/{path}").json()["iodine_ok"] is True
    assert patch(client, path, iodine_ok=False)["iodine_ok"] is False


def test_measurements(client, path):
    empty = {"plato": None, "plato_optical": None, "volume_l": None}
    assert client.get(f"/api/{path}").json()["measurements"] == {
        "pre_boil": empty, "post_boil": empty, "post_fermentation": empty,
    }
    assert patch(client, f"{path}/measurements/pre_boil", plato=11.5) == empty | {"plato": 11.5}
    assert patch(client, f"{path}/measurements/pre_boil", volume_l=24) == empty | {"plato": 11.5, "volume_l": 24}
    assert patch(client, f"{path}/measurements/pre_boil", plato=None, plato_optical=11.8) == {
        "plato": None, "plato_optical": 11.8, "volume_l": 24,
    }
    patch(client, f"{path}/measurements/post_boil", plato=13)
    other = post(client, "brews", name="Pils")
    assert client.get(f"/api/brews/{other['id']}").json()["measurements"]["post_boil"] == empty
    measurements = client.get(f"/api/{path}").json()["measurements"]
    assert (measurements["pre_boil"]["volume_l"], measurements["post_boil"]["plato"]) == (24, 13)


def test_invalid_measurements(client, path):
    assert client.patch(f"/api/{path}/measurements/later", json={"plato": 1}).status_code == 422
    assert client.patch(f"/api/{path}/measurements/pre_boil", json={"plato": -1}).status_code == 422
    assert client.patch(f"/api/{path}/measurements/pre_boil", json={"density": 1}).status_code == 422
    assert client.patch("/api/brews/999/measurements/pre_boil", json={"plato": 1}).status_code == 404


def test_duration_from_start_and_end(client, path):
    step = post(client, f"{path}/mash-steps")
    step_path = f"{path}/mash-steps/{step['id']}"
    assert patch(client, step_path, started_at="2027-01-09T23:50")["measured_min"] is None
    assert patch(client, step_path, ended_at="2027-01-10T00:38")["measured_min"] == 48
    # corrected by hand: stays until one of the times changes
    assert patch(client, step_path, measured_min=50)["measured_min"] == 50
    assert patch(client, step_path, measured_temp_c=64)["measured_min"] == 50
    assert patch(client, step_path, ended_at="2027-01-10T00:38")["measured_min"] == 50
    assert patch(client, step_path, started_at="2027-01-09T23:40")["measured_min"] == 58
    # an end before the start makes no duration, nor does a missing time
    assert patch(client, step_path, started_at="2027-01-10T01:00")["measured_min"] is None
    assert patch(client, step_path, ended_at="2027-01-10T01:30")["measured_min"] == 30
    assert patch(client, step_path, ended_at=None)["measured_min"] is None


def test_duration_without_times_stays(client, path):
    step = post(client, f"{path}/mash-steps", measured_min=45)
    step_path = f"{path}/mash-steps/{step['id']}"
    assert patch(client, step_path, started_at="2027-01-09T09:30")["measured_min"] == 45
    assert patch(client, step_path, started_at=None)["measured_min"] == 45


def test_finished_brew_stays_editable(client, path):
    assert patch(client, path, status="done")["status"] == "done"
    assert client.get("/api/brews").json()[0]["status"] == "done"
    assert patch(client, path, notes="Schmeckt")["status"] == "done"
    assert patch(client, path, status="open")["status"] == "open"


def test_archive_and_bring_back(client, path):
    assert patch(client, path, archived=True)["archived"] is True
    assert client.get("/api/brews").json()[0]["archived"] is True
    # its name is still taken
    assert post(client, "brews", name="Helles")["name"] == "Helles (2)"
    assert patch(client, path, archived=False)["archived"] is False


def test_statistics(client, path):
    yeast = post(client, "yeasts", name="W-34/70")
    patch(client, path, brew_date="2027-01-09", yeast_id=yeast["id"], boil_min=60, main_water_l=18, sparge_water_l=14, actual_volume_l=19)
    client.post(f"/api/{path}/malts", json={"amount_kg": 4.5})
    client.patch(f"/api/{path}/measurements/post_boil", json={"plato": 12})
    other = post(client, "brews", name="Weizen")
    patch(client, f"brews/{other['id']}", brew_date="2027-02-01")
    archived = post(client, "brews", name="Alt")
    patch(client, f"brews/{archived['id']}", brew_date="2027-03-01", archived=True)
    post(client, "brews", name="Ohne Brautag")
    first, second = client.get("/api/statistics").json()
    assert (first["name"], first["yeast"], first["malts"]) == ("Weizen", None, [])
    empty = {"plato": None, "plato_optical": None, "volume_l": None}
    assert second == {
        "id": 1, "name": "Helles", "brew_date": "2027-01-09", "yeast": "W-34/70", "boil_min": 60, "main_water_l": 18, "sparge_water_l": 14,
        "actual_volume_l": 19, "malts": [{"amount_kg": 4.5}],
        "measurements": {"pre_boil": empty, "post_boil": empty | {"plato": 12}, "post_fermentation": empty},
    }
