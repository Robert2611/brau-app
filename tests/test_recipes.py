"""Reading recipes of maischemalzundmehr.de and creating batches from them."""

import io
import urllib.error

import pytest

from app.recipes import mmum

from .recipe_data import export
from .test_brews import post

ADDRESS = "https://www.maischemalzundmehr.de/index.php?id=1529&inhaltmitte=rezept"


@pytest.fixture
def site(monkeypatch):
    """The site: `answer` is what it sends (or raises), `requests` what it was asked."""

    class Site:
        answer = export()
        requests = []

        def urlopen(self, request, timeout):
            self.requests.append(request.full_url)
            if isinstance(self.answer, Exception):
                raise self.answer
            return io.BytesIO(self.answer)

    site = Site()
    site.requests = []
    monkeypatch.setattr(mmum.urllib.request, "urlopen", site.urlopen)
    return site


def read(client, address=ADDRESS):
    return client.get("/api/recipe", params={"address": address})


def test_read_a_recipe(client, site):
    recipe = read(client).json()
    details = recipe.pop("details")
    hop = {"hop_id": None}
    assert recipe == {
        "name": "Test Pils",
        "malts": [{"malt": "Pilsner Malz", "amount_kg": 8}, {"malt": "CaraPils", "amount_kg": 0.21}],
        "hops": [
            hop | {"hop": "Perle", "amount_g": 28, "alpha_pct": 7.5, "time_min": 90, "type": "first_wort"},
            hop | {"hop": "Perle", "amount_g": 10.6, "alpha_pct": 7.5, "time_min": 10, "type": "boil"},
            hop | {"hop": "Mosaic", "amount_g": 20, "alpha_pct": 13.2, "time_min": 0, "type": "whirlpool"},
            hop | {"hop": "Mosaic", "amount_g": 50, "alpha_pct": None, "time_min": None, "type": "dry_hop"},
        ],
        "yeast": "W34/70", "main_water_l": 30, "sparge_water_l": 26.5, "mash_in_planned_c": 57, "boil_min": 90, "notes": None,
        "mash_steps": [{"planned_temp_c": 63, "planned_min": 45}, {"planned_temp_c": 72, "planned_min": 20}],
    }
    assert details["wort_volume_l"] == 40
    assert details["fermentation_temp"] == "10-12"
    assert details["ingredients"] == [{"name": "Irish Moss", "amount": 5, "unit": "g", "boil_min": 10}]
    assert details["remarks"] == "Kalt anstellen.\nLange reifen lassen."
    assert client.get("/api/brews").json() == client.get("/api/malts").json() == []


def test_read_a_decoction_and_a_recipe_with_gaps(client, site):
    step = {"Volumen": 22.5, "Temperatur_ist": 70, "Temperatur_resultierend": 68, "Rastzeit": 60}
    site.answer = export(
        Maischform="dekoktion", Einmaisch_Zubruehwasser_gesamt=22.5, Dekoktionen=[step], Rasten=None, Hauptguss=None,
        Einmaischtemperatur=None, Ausschlagwuerze=0, Hefe="", Stopfhopfen=None, Gewuerze_etc=None,
    )
    recipe = read(client).json()
    assert (recipe["main_water_l"], recipe["mash_in_planned_c"], recipe["mash_steps"], recipe["yeast"]) == (22.5, None, [], None)
    assert recipe["details"]["wort_volume_l"] is None
    assert recipe["details"]["decoctions"] == [{"volume_l": 22.5, "temp_c": 70, "resulting_temp_c": 68, "rest_min": 60}]


@pytest.mark.parametrize(("address", "query"), [
    (ADDRESS, "id=1529"),
    (" maischemalzundmehr.de/index.php?inhaltmitte=rezept&id=7 ", "id=7"),
    (f"{ADDRESS}&factoraw=40&factorha1=13.2&factorsha=x&other=1", "id=1529&factoraw=40&factorha1=13.2"),
])
def test_only_the_id_and_the_factors_reach_the_site(client, site, address, query):
    assert read(client, address).status_code == 200
    assert site.requests == [f"https://www.maischemalzundmehr.de/export_json.php?{query}"]


@pytest.mark.parametrize("address", [
    "", "hello", "https://example.com/index.php?id=1", "https://www.maischemalzundmehr.de/", "https://www.maischemalzundmehr.de/?id=1x",
    "https://www.maischemalzundmehr.de@example.com/?id=1", "https://[/?id=1",
])
def test_other_addresses_are_refused(client, site, address):
    response = read(client, address)
    assert (response.status_code, response.json()["code"]) == (422, "recipe_address")
    assert site.requests == []


@pytest.mark.parametrize(("answer", "status", "code"), [
    ("<h2>Das Rezept existiert nicht oder wurde gelöscht.</h2>".encode(), 404, "recipe_not_found"),
    (urllib.error.URLError("no route"), 424, "recipe_site_unavailable"),
    (TimeoutError(), 424, "recipe_site_unavailable"),
    (b"", 422, "recipe_format"),
    (b"[]", 422, "recipe_format"),
    (export(Name=""), 422, "recipe_format"),
    (export(Hauptguss="viel"), 422, "recipe_format"),
    (export(Hauptguss=float("inf")), 422, "recipe_format"),
    (export(Maischform="unbekannt"), 422, "recipe_format"),
    (export(Malze=[{"Name": "Pilsner", "Menge": 1, "Einheit": "Sack"}]), 422, "recipe_format"),
    (export(Hopfenkochen=[{"Sorte": "Perle", "Menge": 1, "Alpha": 1, "Zeit": 1, "Typ": "Neu"}]), 422, "recipe_format"),
])
def test_problems_of_the_site(client, site, answer, status, code):
    site.answer = answer
    response = read(client)
    assert (response.status_code, response.json()["code"]) == (status, code)


def imported(client, site, **changes):
    recipe = read(client).json()
    del recipe["details"]
    return client.post("/api/recipe", json=recipe | changes)


def test_create_a_batch(client, site):
    pilsner = post(client, "malts", name="pilsner malz")  # the case doesn't matter
    chosen = post(client, "yeasts", name="Fermentis W-34/70")
    response = imported(client, site, yeast=chosen["id"], notes="Vom Import")
    assert response.status_code == 201
    brew = client.get(f"/api/brews/{response.json()['id']}").json()
    assert brew | {
        "name": "Test Pils", "status": "open", "brew_date": None, "yeast_id": chosen["id"], "main_water_l": 30, "sparge_water_l": 26.5,
        "mash_in_planned_c": 57, "boil_min": 90, "bottle_size_l": 0.5, "notes": "Vom Import",
    } == brew
    malts, hops = client.get("/api/malts").json(), client.get("/api/hops").json()
    assert [malt["name"] for malt in malts] == ["CaraPils", "pilsner malz"]
    assert [(hop["name"], hop["default_alpha_pct"]) for hop in hops] == [("Mosaic", 13.2), ("Perle", 7.5)]
    assert [(row["malt_id"], row["amount_kg"]) for row in brew["malts"]] == [(pilsner["id"], 8), (malts[0]["id"], 0.21)]
    mosaic, perle = hops[0]["id"], hops[1]["id"]
    assert [(row["hop_id"], row["type"], row["amount_g"]) for row in brew["hops"]] == [
        (perle, "first_wort", 28), (perle, "boil", 10.6), (mosaic, "whirlpool", 20), (mosaic, "dry_hop", 50),
    ]
    assert [(row["planned_temp_c"], row["planned_min"], row["measured_min"]) for row in brew["mash_steps"]] == [(63, 45, None), (72, 20, None)]
    assert len(client.get("/api/yeasts").json()) == 1
    # once more: another name, no new varieties
    assert imported(client, site, yeast=None).json()["name"] == "Test Pils (2)"
    assert len(client.get("/api/hops").json()) == 2


def test_nothing_is_created_when_a_variety_is_unknown(client, site):
    response = imported(client, site, yeast=99)
    assert (response.status_code, response.json()["code"]) == (409, "unknown_reference")
    assert client.get("/api/brews").json() == client.get("/api/malts").json() == []
