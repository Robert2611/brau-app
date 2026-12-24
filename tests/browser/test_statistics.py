"""The page "Statistik"."""

import pytest
from playwright.sync_api import expect

from .test_brew_day import button, tap  # noqa: F401 (fixture)
from .test_start_page import fits


@pytest.fixture
def brews(app_page, api):
    lager = api("POST", "yeasts", name="W-34/70")["id"]
    ale = api("POST", "yeasts", name="US-05")["id"]
    for name, day, yeast, post_boil, after, archived in [
        ("Helles", "2026-10-03", lager, 22, 2.4, False), ("Weizen", "2026-11-14", ale, 21, 3, False),
        ("Pils", "2027-01-09", lager, 20, 3.6, False), ("Archiviert", "2027-02-01", lager, 10, 3, True),
    ]:
        path = f"brews/{api('POST', 'brews', name=name)['id']}"
        api("PATCH", path, brew_date=day, yeast_id=yeast, boil_min=60, main_water_l=18, sparge_water_l=14, archived=archived)
        api("POST", f"{path}/malts", amount_kg=4.5)
        api("PATCH", f"{path}/measurements/pre_boil", volume_l=25)
        api("PATCH", f"{path}/measurements/post_boil", volume_l=post_boil, plato=12)
        api("PATCH", f"{path}/measurements/post_fermentation", plato=after)
    api("PATCH", "brews/1", actual_volume_l=19)
    planned = api("POST", "brews", name="Geplant")
    api("PATCH", f"brews/{planned['id']}", brew_date="2027-03-01")


def test_compare_batches(app_page, brews, tap):  # noqa: F811
    page = app_page
    page.goto("/")
    assert fits(page)
    tap(page.get_by_role("link", name="Statistik"))
    metrics = page.get_by_role("group", name="Kennzahl").get_by_role("button")
    expect(metrics.locator(".value")).to_have_text(["56,4 %", "4,0 l/h", "1,78 l/kg", "2,1 l", "75 %"])
    expect(metrics.locator(".count")).to_have_text(["Ø aus 3 Suden"] * 3 + ["Ø aus 1 Sud", "Ø aus 3 Suden"])
    rows = page.get_by_role("table", name="Sude", exact=True).locator("tbody tr")
    expect(rows).to_have_count(3)  # neither the archived nor the planned one
    expect(rows.nth(0).locator("td")).to_have_text(["53,7", "5,0", "1,78", "–", "70"])
    yeasts = page.get_by_role("table", name="Vergärungsgrad je Hefe").locator("tbody tr")
    expect(yeasts).to_have_text(["US-0575 %1", "W-34/7075 %2"])

    # the newest batch is chosen first, tapping the chart chooses another one
    chosen, chart = page.locator(".chosen"), page.locator(".chart")
    expect(chosen).to_have_text("53,7 % Pils, 09.01.2027")
    expect(chart.locator("circle")).to_have_count(3)
    chart.scroll_into_view_if_needed()
    box = chart.bounding_box()
    tap_at = {"x": 70, "y": 20}
    chart.tap(position=tap_at) if page.evaluate("'ontouchstart' in window") else chart.click(position=tap_at)
    expect(chosen).to_have_text("59,0 % Helles, 03.10.2026")
    tap(metrics.filter(has_text="Verdampfung"))
    expect(chosen).to_have_text("3,0 l/h Helles, 03.10.2026")
    assert chart.bounding_box()["width"] == box["width"]
    # a value only one batch has
    tap(metrics.filter(has_text="Verlust"))
    expect(chosen).to_have_text("2,1 l Helles, 03.10.2026")
    expect(chart.locator("circle")).to_have_count(1)

    assert fits(page)
    for target in page.locator("button:visible, a:visible").all():
        assert target.bounding_box()["height"] >= 48
    tap(rows.nth(1).locator("td").first)
    expect(page.get_by_role("heading", name="Weizen")).to_be_visible()


def test_without_values(app_page, api):
    api("POST", "brews", name="Helles")
    app_page.goto("/#/statistics")
    expect(app_page.get_by_text("Noch keine Werte.")).to_be_visible()


def test_ticks(app_page):
    app_page.goto("/")
    ticks = lambda *values: app_page.evaluate("async (values) => (await import('/line_chart.js')).ticks(values)", list(values))  # noqa: E731
    assert ticks(53.7, 59) == [52, 54, 56, 58, 60]
    assert ticks(0.1, 0.3) == [0.1, 0.2, 0.3]
    for value in (0, 2.1, 75):
        marks = ticks(value)
        assert marks[0] <= value <= marks[-1] and len(marks) >= 2
