from datetime import datetime

from playwright.sync_api import expect

from ..conftest import utc_now


def fits(page) -> bool:
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


def test_start_page_when_all_is_well(app_page, write_status):
    write_status()
    app_page.goto("/")
    expect(app_page.get_by_role("heading", name="Sude")).to_be_visible()
    expect(app_page.get_by_text("Noch keine Sude.")).to_be_visible()
    # 12:41 UTC in Berlin
    expect(app_page.get_by_text("Zuletzt gesichert: 20.12.2026 13:41")).to_be_visible()
    link = app_page.get_by_role("link", name="app-host öffnen")
    expect(link).to_have_attribute("href", "http://192.168.1.20:8090/apps/brau-app")
    assert link.bounding_box()["height"] >= 44
    expect(app_page.get_by_role("alert")).to_have_count(0)
    assert fits(app_page)


def test_backup_of_today(app_page, write_status):
    today = utc_now()
    write_status(backup={"last_success_at": today, "error": None, "nas_mounted": True})
    app_page.clock.set_fixed_time(datetime.fromisoformat(today))
    app_page.goto("/")
    expect(app_page.get_by_text("Zuletzt gesichert: heute")).to_be_visible()


def test_warning_when_app_host_is_not_reachable(app_page):
    app_page.goto("/")
    expect(app_page.get_by_role("alert")).to_contain_text("app-host ist nicht erreichbar")
    expect(app_page.get_by_text("Noch nicht gesichert")).to_be_visible()
    assert fits(app_page)


def test_warning_when_the_backup_failed(app_page, write_status):
    write_status(backup={"last_success_at": None, "error": "<b>disk full</b>", "nas_mounted": True})
    app_page.goto("/")
    expect(app_page.get_by_role("alert")).to_contain_text("<b>disk full</b>")
