"""Search, filter and archive."""

import pytest
from playwright.sync_api import expect

from .test_brew_day import tap  # noqa: F401 (fixture)
from .test_plan import saved
from .test_start_page import fits


@pytest.fixture
def brews(app_page, api):
    for name, day, status, archived in [
        ("Helles", "2026-10-03", "done", False), ("Weizen", "2026-11-14", "done", False), ("Helles", "2027-01-09", "open", False),
        ("Pale Ale", None, "open", False), ("Altes Helles", "2025-01-05", "done", True),
    ]:
        brew = api("POST", "brews", name=name)
        api("PATCH", f"brews/{brew['id']}", brew_date=day, status=status, archived=archived)
    app_page.goto("/")
    expect(app_page.get_by_role("list", name="Offen")).to_be_visible()


def shown(page):
    return page.locator(".brews .name")


def test_search_and_filter(app_page, brews):
    search, filter_ = app_page.get_by_label("Suche"), app_page.get_by_label("Filter")
    expect(shown(app_page)).to_have_text(["Pale Ale", "Helles", "Weizen", "Helles"])
    assert fits(app_page)
    for text, expected in [
        ("hell", ["Helles", "Helles"]), ("helles 2026", ["Helles"]), ("14.11.", ["Weizen"]), (" ALE ", ["Pale Ale"]),
    ]:
        search.fill(text)
        expect(shown(app_page)).to_have_text(expected)
    search.fill("Bock")
    expect(app_page.get_by_text("Keine Sude gefunden.")).to_be_visible()
    search.fill("")
    for choice, expected in [
        ("Offen", ["Pale Ale", "Helles"]), ("Abgeschlossen", ["Weizen", "Helles"]), ("Archiviert", ["Altes Helles"]),
    ]:
        filter_.select_option(choice)
        expect(shown(app_page)).to_have_text(expected)
    for target in (search, filter_, app_page.get_by_role("button", name="Altes Helles zurückholen")):
        assert target.bounding_box()["height"] >= 48


def test_search_stays_when_coming_back(app_page, brews):
    app_page.get_by_label("Suche").fill("weiz")
    app_page.get_by_label("Filter").select_option("Abgeschlossen")
    app_page.get_by_role("link", name="Weizen").click()
    app_page.get_by_role("link", name="‹ Sude").click()
    expect(app_page.get_by_label("Suche")).to_have_value("weiz")
    expect(app_page.get_by_label("Filter")).to_have_value("done")
    expect(shown(app_page)).to_have_text(["Weizen"])


def test_archive_and_bring_back(app_page, api, brews, tap):  # noqa: F811
    page = app_page
    tap(page.get_by_role("link", name="Pale Ale"))
    tap(page.get_by_role("button", name="Archivieren"))
    expect(page.get_by_text("archiviert", exact=True)).to_be_visible()
    saved(page)
    assert fits(page)
    # the same button takes it back
    tap(page.get_by_role("button", name="Zurückholen"))
    expect(page.get_by_text("archiviert", exact=True)).to_have_count(0)
    tap(page.get_by_role("button", name="Archivieren"))
    saved(page)
    tap(page.get_by_role("link", name="‹ Sude"))
    expect(shown(page)).to_have_text(["Helles", "Weizen", "Helles"])
    page.get_by_label("Filter").select_option("Archiviert")
    expect(shown(page)).to_have_text(["Pale Ale", "Altes Helles"])
    tap(page.get_by_role("button", name="Pale Ale zurückholen"))
    expect(shown(page)).to_have_text(["Altes Helles"])
    page.get_by_label("Filter").select_option("Offen und abgeschlossen")
    expect(shown(page)).to_have_text(["Pale Ale", "Helles", "Weizen", "Helles"])
    page.reload()
    expect(shown(page)).to_have_count(4)
    assert [brew["name"] for brew in api("GET", "brews") if brew["archived"]] == ["Altes Helles"]
