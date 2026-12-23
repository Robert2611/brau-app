"""Start page, head of a batch and the area "Planen"."""

import re

import pytest
from playwright.sync_api import expect

from .test_start_page import fits


@pytest.fixture
def api(app_page, base_url):
    """Sends a request like another device would, and returns the answer."""
    def send(method, path, **body):
        response = app_page.request.fetch(f"/api/{path}", method=method, data=None if method in ("GET", "DELETE") else body, headers={"Origin": base_url})
        assert response.ok, response.text()
        return response.json()
    return send


@pytest.fixture
def brew(app_page, api):
    """A new batch, opened."""
    brew = api("POST", "brews", name="Helles")
    app_page.goto(f"/#/brews/{brew['id']}")
    expect(app_page.get_by_role("heading", name="Helles")).to_be_visible()
    return brew


def saved(page):
    expect(page.get_by_role("status")).to_have_text("gespeichert")


def leave(field, text):
    field.fill(text)
    field.blur()


def row(page, name, index=0):
    return page.get_by_role("list", name=name).get_by_role("listitem").nth(index)


def test_new_brew_appears_on_the_start_page(app_page):
    app_page.goto("/")
    app_page.get_by_role("button", name="Neuer Sud").click()
    name = app_page.get_by_label("Name", exact=True)
    expect(name).to_have_value("Neuer Sud")
    expect(name).to_be_focused()
    expect(app_page.get_by_role("link", name="Planen")).to_have_attribute("aria-current", "page")
    app_page.keyboard.type("Helles")  # replaces the name, which is selected
    app_page.keyboard.press("Tab")
    expect(app_page.get_by_role("heading", name="Helles")).to_be_visible()
    app_page.get_by_role("link", name="‹ Sude").click()
    expect(app_page.get_by_role("list", name="Offen")).to_have_text(re.compile(r"^\s*Helles\s*noch kein Brautag\s*$"))
    app_page.get_by_role("link", name="Helles").click()
    leave(app_page.get_by_label("Brautag"), "2027-01-09")
    saved(app_page)
    app_page.get_by_role("link", name="‹ Sude").click()
    expect(app_page.get_by_role("list", name="Offen")).to_contain_text("Brautag 09.01.2027")
    assert fits(app_page)


def test_plan_a_brew_with_the_keyboard_alone(app_page, api):
    page, keys = app_page, app_page.keyboard
    api("POST", "malts", name="Pilsner")
    api("POST", "hops", name="Perle", default_alpha_pct=7.5)
    page.goto("/")
    page.get_by_role("button", name="Neuer Sud").focus()
    keys.press("Enter")
    expect(page.get_by_label("Name", exact=True)).to_be_focused()

    def fill(*texts):
        for text in texts:
            keys.type(text)
            keys.press("Tab")

    fill("Helles")
    keys.type("09092027")  # day and month alike: their order depends on the language of the browser
    while not page.get_by_label("Abfüllmenge").evaluate("field => field === document.activeElement"):
        keys.press("Tab")
    fill("20")
    keys.press("Enter")  # + Malz
    expect(page.get_by_label("Malzsorte", exact=True)).to_be_focused()
    fill("Pils", "4,5")
    keys.press("Tab")  # past the button to remove the row
    keys.press("Tab")
    keys.press("Enter")  # + Hopfen
    expect(page.get_by_label("Hopfensorte", exact=True)).to_be_focused()
    fill("Perle", "Whirl")
    keys.press("Tab")
    fill("20")
    expect(page.get_by_label("Alphasäure")).to_have_value("7,5")
    fill("6,8", "0")
    keys.press("Tab")
    keys.type("+")  # the only choice for a yeast: a new one
    expect(page.get_by_label("Neue Hefe")).to_be_focused()
    keys.type("W-34/70")
    keys.press("Enter")
    expect(page.get_by_label("Hefe", exact=True)).to_be_focused()
    keys.press("Tab")
    fill("11,5", "18", "14", "57")
    keys.press("Enter")  # + Rast
    expect(page.get_by_label("Temperatur")).to_be_focused()
    fill("63", "45")
    keys.press("Tab")
    keys.press("Tab")
    fill("70", "Zeile 1")
    saved(page)

    brew = api("GET", "brews/1")
    yeast = api("GET", "yeasts")[0]
    expected = {
        "name": "Helles", "brew_date": "2027-09-09", "planned_volume_l": 20, "yeast_id": yeast["id"], "yeast_g": 11.5,
        "main_water_l": 18, "sparge_water_l": 14, "mash_in_planned_c": 57, "boil_min": 70, "notes": "Zeile 1",
    }
    assert brew | expected == brew
    assert [(malt["malt_id"], malt["amount_kg"]) for malt in brew["malts"]] == [(1, 4.5)]
    assert [(hop["hop_id"], hop["type"], hop["amount_g"], hop["alpha_pct"], hop["time_min"]) for hop in brew["hops"]] == [(1, "whirlpool", 20, 6.8, 0)]
    assert [(step["planned_temp_c"], step["planned_min"]) for step in brew["mash_steps"]] == [(63, 45)]

    page.reload()
    for label, value in {
        "Name": "Helles", "Brautag": "2027-09-09", "Abfüllmenge": "20", "Hefemenge": "11,5", "Hauptguss": "18", "Nachguss": "14",
        "Einmaischen": "57", "Kochdauer": "70", "Notizen": "Zeile 1", "Alphasäure": "6,8", "Zeit": "0", "Temperatur": "63", "Dauer": "45",
    }.items():
        expect(page.get_by_label(label, exact=True)).to_have_value(value)
    expect(row(page, "Malz").locator("option:checked")).to_have_text("Pilsner")
    expect(row(page, "Hopfen").locator("option:checked").first).to_have_text("Perle")


def test_everything_can_be_tapped(app_page, brew):
    for name in ("+ Malz", "+ Hopfen", "+ Rast"):
        app_page.get_by_role("button", name=name).click()
    expect(app_page.get_by_label("Temperatur")).to_be_visible()
    for target in app_page.locator("button:visible, a:visible, :is(input, select, textarea):visible").all():
        box = target.bounding_box()
        assert box["height"] >= 48 and box["width"] >= 48, target
    assert fits(app_page)


@pytest.mark.parametrize(("add", "label", "kind", "key"), [
    ("+ Malz", "Malzsorte", "malts", "malt_id"), ("+ Hopfen", "Hopfensorte", "hops", "hop_id"),
])
def test_create_a_variety_from_the_list(app_page, api, brew, add, label, kind, key):
    app_page.get_by_role("button", name=add).click()
    select = app_page.get_by_label(label, exact=True)
    select.select_option("+ Neue Sorte …")
    new = app_page.get_by_label(f"Neue {label}")
    expect(new).to_be_focused()
    # nothing entered: back to the list
    new.blur()
    expect(select).to_be_visible()
    select.select_option("+ Neue Sorte …")
    leave(new, "Eigene Sorte")
    expect(select.locator("option:checked")).to_have_text("Eigene Sorte")
    saved(app_page)
    variety = api("GET", kind)[0]
    assert variety["name"] == "Eigene Sorte"
    rows = api("GET", f"brews/{brew['id']}")[kind]
    assert [entry[key] for entry in rows] == [variety["id"]]
    # the next row offers it too
    app_page.get_by_role("button", name=add).click()
    expect(select.nth(1).get_by_role("option", name="Eigene Sorte")).to_have_count(1)


def test_new_variety_that_exists(app_page, api, brew, page_errors):
    api("POST", "yeasts", name="W-34/70")
    archived = api("POST", "yeasts", name="S-04")
    api("PATCH", f"yeasts/{archived['id']}", archived=True)
    app_page.reload()
    select, new = app_page.get_by_label("Hefe", exact=True), app_page.get_by_label("Neue Hefe")
    expect(select.get_by_role("option", name="S-04")).to_have_count(0)
    select.select_option("+ Neue Sorte …")
    leave(new, "s-04")
    expect(app_page.get_by_text("Diesen Namen gibt es schon, vielleicht im Archiv.")).to_be_visible()
    expect(app_page.get_by_role("status")).to_contain_text("nicht gespeichert")
    leave(new, "w-34/70")
    expect(select.locator("option:checked")).to_have_text("W-34/70")
    saved(app_page)
    assert all("409" in error for error in page_errors)
    page_errors.clear()


def test_archived_variety_stays_visible_where_it_is_used(app_page, api, brew):
    malt = api("POST", "malts", name="Altes Malz")
    api("POST", f"brews/{brew['id']}/malts", malt_id=malt["id"])
    api("POST", f"brews/{brew['id']}/malts")
    api("PATCH", f"malts/{malt['id']}", archived=True)
    app_page.reload()
    expect(row(app_page, "Malz", 0).locator("option:checked")).to_have_text("Altes Malz")
    expect(row(app_page, "Malz", 1).get_by_role("option", name="Altes Malz")).to_have_count(0)


def test_remove_a_row_after_asking(app_page, api, brew):
    for temperature in (63, 72, 78):
        api("POST", f"brews/{brew['id']}/mash-steps", planned_temp_c=temperature)
    app_page.reload()
    questions = []
    app_page.once("dialog", lambda dialog: (questions.append(dialog.message), dialog.dismiss()))
    app_page.get_by_role("button", name="2. Rast entfernen").click()
    assert questions == ["2. Rast entfernen?"]
    expect(app_page.get_by_label("Temperatur")).to_have_count(3)
    app_page.once("dialog", lambda dialog: dialog.accept())
    app_page.get_by_role("button", name="2. Rast entfernen").click()
    expect(app_page.get_by_label("Temperatur")).to_have_count(2)
    expect(row(app_page, "Rasten", 1)).to_contain_text("2. Rast")
    expect(app_page.get_by_label("Temperatur").nth(1)).to_have_value("78")
    saved(app_page)
    assert [step["planned_temp_c"] for step in api("GET", f"brews/{brew['id']}")["mash_steps"]] == [63, 78]


def test_remove_a_row_that_is_gone_already(app_page, api, brew, page_errors):
    step = api("POST", f"brews/{brew['id']}/mash-steps")
    app_page.reload()
    expect(app_page.get_by_label("Temperatur")).to_be_visible()
    api("DELETE", f"brews/{brew['id']}/mash-steps/{step['id']}")
    app_page.once("dialog", lambda dialog: dialog.accept())
    app_page.get_by_role("button", name="1. Rast entfernen").click()
    expect(app_page.get_by_label("Temperatur")).to_have_count(0)
    saved(app_page)
    page_errors.clear()


def test_name_that_exists_gets_a_number(app_page, api, brew):
    other = api("POST", "brews", name="Pils")
    app_page.goto(f"/#/brews/{other['id']}")
    expect(app_page.get_by_role("heading", name="Pils")).to_be_visible()
    leave(app_page.get_by_label("Name", exact=True), "Helles")
    expect(app_page.get_by_label("Name", exact=True)).to_have_value("Helles (2)")
    expect(app_page.get_by_role("heading", name="Helles (2)")).to_be_visible()


def test_date_is_saved_when_it_is_left_and_can_be_cleared(app_page, api, brew):
    date = app_page.get_by_label("Brautag")
    date.focus()
    app_page.keyboard.type("0901")
    date.blur()
    expect(app_page.get_by_text("Bitte ein vollständiges Datum eingeben.")).to_be_visible()
    expect(app_page.get_by_role("status")).to_contain_text("nicht gespeichert")
    leave(date, "2027-01-09")
    expect(app_page.get_by_text("Brautag 09.01.2027")).to_be_visible()
    leave(date, "")
    expect(app_page.get_by_text("Brautag 09.01.2027")).to_have_count(0)
    saved(app_page)
    assert api("GET", f"brews/{brew['id']}")["brew_date"] is None


def test_notes_are_saved_while_typing(app_page, api, brew):
    notes = app_page.get_by_label("Notizen")
    notes.focus()
    with app_page.expect_response(re.compile(r"/api/brews/\d+$")):
        app_page.keyboard.type("Zeile 1\nZeile 2 ")
    app_page.keyboard.type("geht weiter")
    expect(notes).to_have_value("Zeile 1\nZeile 2 geht weiter")
    expect(notes).to_be_focused()
    notes.blur()
    saved(app_page)
    assert api("GET", f"brews/{brew['id']}")["notes"] == "Zeile 1\nZeile 2 geht weiter"


def test_input_survives_leaving_the_page_at_once(app_page, api, brew):
    app_page.get_by_label("Hauptguss").fill("18")
    app_page.get_by_label("Notizen").fill("schnell weg")
    app_page.get_by_role("link", name="‹ Sude").click()
    app_page.get_by_role("link", name="Helles").click()
    expect(app_page.get_by_label("Hauptguss")).to_have_value("18")
    expect(app_page.get_by_label("Notizen")).to_have_value("schnell weg")


def test_without_connection_everything_is_sent_later(app_page, api, brew, page_errors):
    page = app_page
    page.context.set_offline(True)
    page.get_by_role("button", name="+ Malz").click()
    leave(page.get_by_label("Hauptguss"), "18")
    page.get_by_label("Hefe", exact=True).select_option("+ Neue Sorte …")
    leave(page.get_by_label("Neue Hefe"), "W-34/70")
    expect(page.get_by_role("status")).to_contain_text("nicht gespeichert")
    page.context.set_offline(False)
    saved(page)
    expect(page.get_by_label("Malzsorte", exact=True)).to_be_visible()
    expect(page.get_by_label("Hefe", exact=True).locator("option:checked")).to_have_text("W-34/70")
    loaded = api("GET", f"brews/{brew['id']}")
    assert (loaded["main_water_l"], loaded["yeast_id"], len(loaded["malts"])) == (18, 1, 1)
    page_errors.clear()


def test_changes_of_another_device_appear(app_page, api, brew):
    api("POST", f"brews/{brew['id']}/mash-steps", planned_temp_c=63)
    api("PATCH", f"brews/{brew['id']}", main_water_l=18)
    app_page.get_by_label("Nachguss").fill("14")
    with app_page.expect_response(re.compile("/api/yeasts$")):
        app_page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    app_page.get_by_label("Nachguss").blur()
    expect(app_page.get_by_label("Hauptguss")).to_have_value("18")
    expect(app_page.get_by_label("Temperatur")).to_have_value("63")
    expect(app_page.get_by_label("Nachguss")).to_have_value("14")
    saved(app_page)
    assert api("GET", f"brews/{brew['id']}")["sparge_water_l"] == 14


def test_other_areas_and_unknown_brew(app_page, brew, page_errors):
    for area in ("Maischen", "Kochen", "Gärung/Abfüllung"):
        app_page.get_by_role("link", name=area).click()
        expect(app_page.get_by_role("link", name=area)).to_have_attribute("aria-current", "page")
        assert fits(app_page)
    app_page.goto("/#/brews/999")
    expect(app_page.get_by_role("alert").filter(has_text="Diesen Eintrag gibt es nicht mehr.")).to_be_visible()
    page_errors.clear()


def test_alpha_that_arrives_late_is_replaced_by_typing(app_page, api, brew):
    """The answer comes when the field already has the focus: typing replaces
    the suggested value, as if it had been there before."""
    api("POST", "hops", name="Perle", default_alpha_pct=7.5)
    api("POST", f"brews/{brew['id']}/hops")
    app_page.reload()
    held = []
    app_page.route("**/hops/1", lambda route: route.continue_() if held else held.append(route))
    app_page.get_by_label("Hopfensorte", exact=True).select_option("Perle")
    alpha = app_page.get_by_label("Alphasäure")
    alpha.focus()
    expect(app_page.get_by_role("status")).to_have_text("speichert …")
    held[0].continue_()
    expect(alpha).to_have_value("7,5")
    app_page.keyboard.type("6,8")
    app_page.keyboard.press("Tab")
    expect(alpha).to_have_value("6,8")
    saved(app_page)
    assert api("GET", f"brews/{brew['id']}")["hops"][0]["alpha_pct"] == 6.8
