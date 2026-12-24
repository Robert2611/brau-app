"""The area "Gärung/Abfüllung" and the status of a batch."""

from playwright.sync_api import expect

from .test_brew_day import area, at, button, planned, tap  # noqa: F401 (fixtures)
from .test_plan import leave, saved
from .test_start_page import fits


def test_from_fermentation_to_the_finished_batch(app_page, api, planned, tap):  # noqa: F811
    page = app_page
    api("PATCH", planned, planned_volume_l=20)
    at(page, "18:00", day="2027-01-10")
    page.goto("/")
    page.get_by_role("link", name="Helles").click()
    expect(area(page, "Gärung/Abfüllung")).to_have_attribute("aria-current", "page")

    def enter(field, text):
        tap(field)
        field.fill(text)

    tap(button(page, "Gärbeginn heute"))
    expect(page.get_by_label("Gärbeginn", exact=True)).to_have_value("2027-01-10")
    expect(button(page, "Gärbeginn heute")).to_have_count(0)
    enter(page.get_by_label("Gärtemperatur"), "12")
    at(page, "18:00", day="2027-01-31")
    tap(button(page, "Abgefüllt am heute"))
    leave(page.get_by_label("Abgefüllt am", exact=True), "2027-01-30")
    after = page.get_by_label("Nach der Gärung")
    enter(after.get_by_label("Würze", exact=True), "3,1")
    enter(after.get_by_label("Würze optisch"), "5,4")
    enter(after.get_by_label("Volumen"), "20,5")
    expect(page.get_by_text("Abgefüllt (geplant 20 l)")).to_be_visible()
    enter(page.get_by_label("Abgefüllte Menge"), "19,5")
    enter(page.get_by_label("Zucker pro Flasche"), "3,5")
    expect(page.get_by_label("Flaschengröße")).to_have_value("0,5")
    enter(page.get_by_label("Flaschengröße"), "0,33")
    enter(page.get_by_label("Hefemenge"), "11")
    leave(page.get_by_label("Notizen"), "Schmeckt gut")
    page.get_by_label("Status").select_option("abgeschlossen")
    saved(page)
    assert fits(page)

    brew = api("GET", planned)
    expected = {
        "status": "done", "fermentation_start": "2027-01-10", "fermentation_temp_c": 12, "bottled_on": "2027-01-30",
        "actual_volume_l": 19.5, "sugar_g_per_bottle": 3.5, "bottle_size_l": 0.33, "yeast_g": 11, "notes": "Schmeckt gut",
    }
    assert brew | expected == brew
    assert brew["measurements"]["post_fermentation"] == {"plato": 3.1, "plato_optical": 5.4, "volume_l": 20.5}


def test_finished_batch_is_listed_apart_and_stays_editable(app_page, api, planned):  # noqa: F811
    area(app_page, "Planen").click()
    app_page.get_by_label("Status").select_option("abgeschlossen")
    leave(app_page.get_by_label("Hauptguss"), "19")
    saved(app_page)
    app_page.get_by_role("link", name="‹ Sude").click()
    expect(app_page.get_by_role("list", name="Abgeschlossen")).to_contain_text("Helles")
    expect(app_page.get_by_role("list", name="Offen")).to_have_count(0)
    app_page.get_by_role("link", name="Helles").click()
    expect(app_page.get_by_label("Status")).to_have_value("done")
    app_page.get_by_label("Status").select_option("offen")
    saved(app_page)
    brew = api("GET", planned)
    assert (brew["status"], brew["main_water_l"]) == ("open", 19)


def test_the_save_state_moves_nothing(app_page, planned):  # noqa: F811
    """Otherwise the tabs would slip away from under the finger that leaves a field."""
    tab, volume = area(app_page, "Kochen"), app_page.get_by_label("Hauptguss")
    before = tab.bounding_box()
    leave(volume, "1o")
    expect(app_page.get_by_role("status")).to_contain_text("bitte Eingabe prüfen")
    assert tab.bounding_box() == before
    leave(volume, "19")
    saved(app_page)
    assert tab.bounding_box() == before


def test_everything_can_be_tapped(app_page, planned):  # noqa: F811
    area(app_page, "Gärung/Abfüllung").click()
    expect(app_page.get_by_label("Notizen")).to_be_visible()
    for target in app_page.locator("button:visible, a:visible, :is(input, select, textarea):visible").all():
        box = target.bounding_box()
        assert box["height"] >= 48 and box["width"] >= 48, target
