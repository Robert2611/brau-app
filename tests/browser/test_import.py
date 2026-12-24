"""Importing a recipe from maischemalzundmehr.de."""

import pytest
from playwright.sync_api import expect

from app.errors import ApiError
from app.recipes import mmum

from ..recipe_data import export
from .test_brew_day import button, tap  # noqa: F401 (fixture)
from .test_start_page import fits

ADDRESS = "https://www.maischemalzundmehr.de/index.php?id=1529&inhaltmitte=rezept&factoraw=40"


@pytest.fixture
def site(monkeypatch):
    """What the site sends; the last request is in `site["query"]`."""
    site = {"answer": export()}

    def download(query):
        site["query"] = query
        if isinstance(site["answer"], Exception):
            raise site["answer"]
        return site["answer"]

    monkeypatch.setattr(mmum, "download", download)
    return site


def load(page, tap, address=ADDRESS):  # noqa: F811
    page.get_by_label("Adresse des Rezepts").fill(address)
    tap(button(page, "Laden"))


def test_import_a_recipe(app_page, api, site, tap):  # noqa: F811
    page = app_page
    api("POST", "malts", name="Pilsner Malz")
    yeast = api("POST", "yeasts", name="Fermentis W-34/70")
    page.goto("/")
    tap(page.get_by_role("link", name="Import"))
    load(page, tap)
    recipe = page.get_by_role("region", name="Rezept")
    expect(recipe).to_contain_text("2 × Malz, 4 × Hopfen, 2 × Rast, für 40 l Ausschlagwürze")
    assert site["query"] == {"id": "1529", "factoraw": "40"}
    # only what is missing is asked for, each name once
    expect(recipe.locator(".unknown .name")).to_have_text(["CaraPils", "Perle", "Mosaic", "W34/70"])
    page.get_by_label("Sorte für W34/70").select_option("Fermentis W-34/70")
    assert fits(page)
    for target in page.locator("button:visible, a:visible, :is(input, select):visible").all():
        assert target.bounding_box()["height"] >= 48
    tap(button(page, "Sud anlegen"))
    expect(page.get_by_role("heading", name="Test Pils")).to_be_visible()
    expect(page.get_by_role("link", name="Planen")).to_have_attribute("aria-current", "page")
    expect(page.get_by_label("Hauptguss")).to_have_value("30")
    expect(page.get_by_label("Hefe", exact=True)).to_have_value(str(yeast["id"]))
    notes = page.get_by_label("Notizen").input_value()
    for line in [
        "&factoraw=40", "Autor: Brauer", "Ausschlagwürze: 40 l", "Stammwürze: 12,3 °P", "Abmaischen: 76 °C",
        "Weitere Zutat: Irish Moss 5 g, 10 min kochen", "Gärtemperatur: 10-12 °C", "Karbonisierung: 5 g/l",
        "Ein <b>herbes</b> Bier.", "Lange reifen lassen.",
    ]:
        assert line in notes
    assert [malt["name"] for malt in api("GET", "malts")] == ["CaraPils", "Pilsner Malz"]
    assert len(api("GET", "yeasts")) == 1


def test_problems_can_be_corrected(app_page, site, tap, page_errors):  # noqa: F811
    page = app_page
    page.goto("/#/import")
    alert = page.locator("main").get_by_role("alert")
    load(page, tap, "https://example.com/?id=1")
    expect(alert).to_have_text("Das ist nicht die Adresse eines Rezepts auf maischemalzundmehr.de.")
    site["answer"] = ApiError(424, "recipe_site_unavailable")
    load(page, tap)
    expect(alert).to_have_text("maischemalzundmehr.de ist gerade nicht erreichbar.")
    assert fits(page)
    site["answer"] = export(Malze=[], Hopfenkochen=[], Stopfhopfen=[], Hefe="")
    tap(button(page, "Laden"))  # the address is still there
    expect(page.get_by_text("Alle Sorten sind in den Stammdaten vorhanden.")).to_be_visible()
    expect(alert).to_have_count(0)
    page_errors.clear()  # the refused requests
