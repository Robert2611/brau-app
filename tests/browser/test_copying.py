from playwright.sync_api import expect

from .test_brew_day import area, planned, tap  # noqa: F401 (fixtures)
from .test_plan import row, saved
from .test_start_page import fits


def test_copy_from_the_start_page(app_page, api, planned, tap):  # noqa: F811
    app_page.get_by_role("link", name="‹ Sude").click()
    button = app_page.get_by_role("button", name="Helles kopieren")
    assert button.bounding_box()["height"] >= 48
    assert fits(app_page)
    tap(button)
    expect(area(app_page, "Planen")).to_have_attribute("aria-current", "page")
    expect(app_page.get_by_label("Name", exact=True)).to_have_value("Helles")
    expect(app_page.get_by_label("Brautag")).to_have_value("")
    expect(row(app_page, "Rasten", 1).get_by_label("Temperatur")).to_have_value("72")
    assert [brew["brew_date"] for brew in api("GET", "brews")] == [None, "2027-01-09"]


def test_copy_an_open_batch_with_the_last_input(app_page, api, planned, tap):  # noqa: F811
    app_page.get_by_label("Hauptguss").fill("19")
    tap(app_page.get_by_role("button", name="Kopieren", exact=True))
    expect(area(app_page, "Planen")).to_have_attribute("aria-current", "page")
    expect(app_page.get_by_label("Hauptguss")).to_have_value("19")
    saved(app_page)
    assert app_page.url.endswith("#/brews/2")
    assert len(api("GET", "brews")) == 2
    # going on in the copy leaves the original alone
    app_page.get_by_label("Hauptguss").fill("25")
    app_page.get_by_label("Hauptguss").blur()
    saved(app_page)
    assert (api("GET", "brews/1")["main_water_l"], api("GET", "brews/2")["main_water_l"]) == (19, 25)
