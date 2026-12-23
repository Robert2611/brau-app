"""The API of hops, malts and yeasts."""

import pytest

DETAILS = {"hops": "default_alpha_pct", "malts": "color_ebc", "yeasts": "type"}
VALUES = {"hops": 7.5, "malts": 3.5, "yeasts": "bottom"}


@pytest.fixture(params=DETAILS)
def kind(request):
    return request.param


def create(client, kind, name="Perle", **values):
    response = client.post(f"/api/{kind}", json={"name": name} | values)
    assert response.status_code == 201, response.text
    return response.json()


def test_create_with_the_name_only(client, kind):
    row = create(client, kind, "  Hallertauer Mittelfrüh ")
    assert row == {"id": row["id"], "name": "Hallertauer Mittelfrüh", DETAILS[kind]: None, "archived": False}
    assert client.get(f"/api/{kind}").json() == [row]


def test_create_with_everything(client, kind):
    assert create(client, kind, **{DETAILS[kind]: VALUES[kind]})[DETAILS[kind]] == VALUES[kind]


def test_change_only_the_sent_field(client, kind):
    row = create(client, kind, **{DETAILS[kind]: VALUES[kind]})
    path = f"/api/{kind}/{row['id']}"
    assert client.patch(path, json={"name": "Saphir"}).json() == row | {"name": "Saphir"}
    assert client.patch(path, json={DETAILS[kind]: None}).json() == row | {"name": "Saphir", DETAILS[kind]: None}
    assert client.patch(path, json={}).json() == row | {"name": "Saphir", DETAILS[kind]: None}


def test_archive_and_bring_back(client, kind):
    row = create(client, kind)
    path = f"/api/{kind}/{row['id']}"
    assert client.patch(path, json={"archived": True}).json()["archived"] is True
    assert client.get(f"/api/{kind}").json() == [row | {"archived": True}]
    assert client.patch(path, json={"archived": False}).json() == row


def test_entries_cannot_be_deleted(client, kind):
    row = create(client, kind)
    assert client.delete(f"/api/{kind}/{row['id']}").status_code == 405
    assert client.get(f"/api/{kind}").json() == [row]


def test_name_is_unique_also_against_archived_entries(client, kind):
    first = create(client, kind, "Perle")
    client.patch(f"/api/{kind}/{first['id']}", json={"archived": True})
    response = client.post(f"/api/{kind}", json={"name": "perle"})
    assert (response.status_code, response.json()) == (409, {"code": "name_taken", "params": {}})
    second = create(client, kind, "Saphir")
    assert client.patch(f"/api/{kind}/{second['id']}", json={"name": "Perle"}).status_code == 409
    assert client.patch(f"/api/{kind}/{first['id']}", json={"name": "PERLE"}).json()["name"] == "PERLE"


def test_the_kinds_are_separate(client):
    create(client, "hops", "Wiener")
    create(client, "malts", "Wiener")
    assert client.get("/api/yeasts").json() == []


@pytest.mark.parametrize("change", [
    {"name": ""}, {"name": "   "}, {"name": None}, {"name": "x" * 101},
    {"archived": None}, {"id": 7}, {"unknown": 1},
])
def test_invalid_changes(client, kind, change):
    row = create(client, kind)
    response = client.patch(f"/api/{kind}/{row['id']}", json=change)
    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"
    assert client.get(f"/api/{kind}").json() == [row]


@pytest.mark.parametrize(("kind_", "field", "value"), [
    ("hops", "default_alpha_pct", -1), ("hops", "default_alpha_pct", 101), ("hops", "default_alpha_pct", "viel"),
    ("malts", "color_ebc", -1), ("yeasts", "type", "wild"),
])
def test_invalid_details(client, kind_, field, value):
    response = client.post(f"/api/{kind_}", json={"name": "x", field: value})
    assert response.status_code == 422
    assert [error["field"] for error in response.json()["params"]["errors"]] == [field]


def test_name_is_required(client, kind):
    assert client.post(f"/api/{kind}", json={}).status_code == 422


@pytest.mark.parametrize(("row_id", "status"), [(99, 404), (0, 422), (2**63, 422), ("x", 422)])
def test_unknown_entries(client, kind, row_id, status):
    assert client.patch(f"/api/{kind}/{row_id}", json={"name": "x"}).status_code == status


def test_login_and_origin_are_checked(client, kind):
    assert client.post(f"/api/{kind}", json={"name": "x"}, headers={"Origin": "http://evil.example"}).status_code == 403
    del client.headers["Authorization"]
    assert client.get(f"/api/{kind}").status_code == 401
