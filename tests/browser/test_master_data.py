import re

import pytest
from playwright.sync_api import expect

from .test_start_page import fits


@pytest.fixture
def hops(app_page):
    app_page.goto("/#/master-data/hops")
    expect(app_page.get_by_text("Noch keine Einträge.")).to_be_visible()
    return app_page


def state(page):
    return page.get_by_role("status")


def add(page, name, label="Neue Hopfensorte"):
    page.get_by_label(label).fill(name)
    page.get_by_role("button", name="Anlegen").click()
    expect(page.get_by_label("Name", exact=True).first).to_have_value(name)


def names(page):
    return page.get_by_label("Name", exact=True)


def test_from_the_start_page_and_back(app_page, write_status):
    write_status()
    app_page.goto("/")
    app_page.get_by_role("link", name="Stammdaten").click()
    expect(app_page.get_by_role("heading", name="Stammdaten")).to_be_visible()
    app_page.get_by_role("link", name="Sude").click()
    expect(app_page.get_by_role("heading", name="Sude")).to_be_visible()


@pytest.mark.parametrize(("tab", "new", "field", "text", "archived_text"), [
    ("Hopfen", "Neue Hopfensorte", "Alphasäure", "7,5", "7,5 %"),
    ("Malz", "Neue Malzsorte", "Farbe", "3.5", "3,5 EBC"),
    ("Hefe", "Neuer Hefestamm", "Typ", "obergärig", "obergärig"),
])
def test_add_edit_archive_and_bring_back(app_page, tab, new, field, text, archived_text):
    app_page.goto("/#/master-data/hops")
    app_page.get_by_role("link", name=tab, exact=True).click()
    add(app_page, "Erste Sorte", new)
    detail = app_page.get_by_label(field)
    expect(detail).to_be_focused()
    if tab == "Hefe":
        detail.select_option(text)
    else:
        assert detail.get_attribute("inputmode") == "decimal"
        detail.fill(text)
    names(app_page).fill("Beste Sorte")
    names(app_page).blur()
    expect(state(app_page)).to_have_text("gespeichert")
    app_page.reload()
    expect(names(app_page)).to_have_value("Beste Sorte")
    if tab != "Hefe":
        expect(app_page.get_by_label(field)).to_have_value(text.replace(".", ","))

    app_page.get_by_role("button", name="Beste Sorte archivieren").click()
    expect(names(app_page)).to_have_count(0)
    app_page.get_by_role("button", name="Archivierte anzeigen (1)").click()
    archived = app_page.get_by_role("list", name="Archiviert")
    expect(archived).to_contain_text("Beste Sorte")
    expect(archived).to_contain_text(archived_text)
    assert fits(app_page)
    archived.get_by_role("button", name="zurückholen").click()
    expect(names(app_page)).to_have_value("Beste Sorte")


def test_with_the_keyboard_alone(hops):
    hops.get_by_label("Neue Hopfensorte").focus()
    hops.keyboard.type("Perle")
    hops.keyboard.press("Enter")
    expect(hops.get_by_label("Alphasäure")).to_be_focused()
    hops.keyboard.type("7,1")
    hops.keyboard.press("Tab")
    expect(state(hops)).to_have_text("gespeichert")
    hops.reload()
    expect(hops.get_by_label("Alphasäure")).to_have_value("7,1")


def test_everything_can_be_tapped(hops):
    add(hops, "Perle")
    for target in hops.locator("button, a, input, select").all():
        assert target.bounding_box()["height"] >= 48
    assert fits(hops)


def test_leaving_the_field_creates_the_entry_once(hops):
    hops.get_by_label("Neue Hopfensorte").fill("Perle")
    hops.get_by_label("Neue Hopfensorte").blur()
    expect(names(hops)).to_have_value("Perle")
    hops.reload()
    expect(names(hops)).to_have_count(1)


def test_invalid_input_is_shown_and_not_saved(hops):
    add(hops, "Perle")
    alpha = hops.get_by_label("Alphasäure")
    for text, message in [("viel", "Bitte eine Zahl eingeben."), ("101", "Höchstens 100.")]:
        alpha.fill(text)
        alpha.blur()
        expect(hops.get_by_text(message)).to_be_visible()
        expect(state(hops)).to_contain_text("nicht gespeichert")
        expect(alpha).to_have_value(text)
    alpha.fill("5")
    alpha.blur()
    expect(state(hops)).to_have_text("gespeichert")
    names(hops).fill(" ")
    names(hops).blur()
    expect(hops.get_by_text("Bitte etwas eingeben.")).to_be_visible()


def test_name_that_exists(hops, page_errors):
    add(hops, "Perle")
    add(hops, "Saphir")
    names(hops).first.fill("perle")
    names(hops).first.blur()
    expect(hops.get_by_text("Diesen Namen gibt es schon")).to_be_visible()
    expect(state(hops)).to_contain_text("nicht gespeichert")
    names(hops).first.fill("Saphir")
    names(hops).first.blur()
    expect(state(hops)).to_have_text("gespeichert")

    new = hops.get_by_label("Neue Hopfensorte")
    new.fill("Perle")
    new.blur()
    expect(hops.get_by_text("Diesen Namen gibt es schon")).to_be_visible()
    expect(new).to_have_value("Perle")
    assert len(page_errors) == 2 and all("409" in error for error in page_errors)
    page_errors.clear()


def test_without_connection_input_is_kept_and_sent_later(hops, page_errors):
    add(hops, "Perle")
    expect(state(hops)).to_have_text("gespeichert")
    hops.context.set_offline(True)
    alpha = hops.get_by_label("Alphasäure")
    alpha.fill("7")
    alpha.blur()
    expect(state(hops)).to_contain_text("nicht gespeichert")
    alpha.fill("8")
    alpha.blur()
    new = hops.get_by_label("Neue Hopfensorte")
    new.fill("Saphir")
    new.blur()
    # also on another page
    hops.get_by_role("link", name="Malz").click()
    expect(state(hops)).to_contain_text("nicht gespeichert")
    hops.context.set_offline(False)
    expect(state(hops)).to_have_text("gespeichert")
    hops.get_by_role("link", name="Hopfen").click()
    expect(names(hops)).to_have_count(2)
    expect(names(hops).nth(1)).to_have_value("Saphir")
    expect(hops.get_by_label("Alphasäure").first).to_have_value("8")
    page_errors.clear()


def test_browser_warns_before_losing_input(hops, page_errors):
    add(hops, "Perle")
    expect(state(hops)).to_have_text("gespeichert")
    hops.context.set_offline(True)
    hops.get_by_label("Alphasäure").fill("7")
    dialogs = []
    hops.on("dialog", lambda dialog: (dialogs.append(dialog.type), dialog.dismiss()))
    hops.close(run_before_unload=True)
    expect(state(hops)).to_contain_text("nicht gespeichert")
    assert dialogs == ["beforeunload"]
    page_errors.clear()


def test_changes_of_another_device_appear_without_overwriting_input(hops):
    add(hops, "Perle")
    expect(state(hops)).to_have_text("gespeichert")
    changed = "fetch('api/hops/1', {method: 'PATCH', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(%s)})"
    show = "document.dispatchEvent(new Event('visibilitychange'))"
    hops.evaluate(changed % "{default_alpha_pct: 9}")
    hops.evaluate(show)
    expect(hops.get_by_label("Alphasäure")).to_have_value("9")

    names(hops).fill("Perle (Ernte 2026)")
    hops.evaluate(changed % "{default_alpha_pct: 6}")
    with hops.expect_response(re.compile("/api/hops$")):
        hops.evaluate(show)
    names(hops).blur()
    expect(hops.get_by_label("Alphasäure")).to_have_value("6")
    expect(names(hops)).to_have_value("Perle (Ernte 2026)")


def test_names_are_shown_as_text(hops):
    name = "<img src=x onerror=alert(1)>"
    add(hops, name)
    hops.get_by_role("button", name="archivieren").click()
    hops.get_by_role("button", name="Archivierte anzeigen").click()
    expect(hops.get_by_text(name)).to_be_visible()
