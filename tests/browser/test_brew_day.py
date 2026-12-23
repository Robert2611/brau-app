"""The areas "Maischen" and "Kochen", and working without a connection."""

from datetime import datetime

import pytest
from playwright.sync_api import expect

from .test_plan import leave, row, saved
from .test_start_page import fits


def at(page, time, day="2027-01-09"):
    """Sets the clock of the device, in local time."""
    page.clock.set_fixed_time(datetime.fromisoformat(f"{day}T{time}:00+01:00"))


@pytest.fixture
def tap(screen):
    """Taps on the screens with touch, clicks on the others."""
    return lambda target: target.tap() if screen.get("has_touch") else target.click()


@pytest.fixture
def planned(app_page, api):
    """A planned batch on its brew day, opened from the start page."""
    at(app_page, "09:00")
    hop = api("POST", "hops", name="Perle", default_alpha_pct=7.5)
    brew = api("POST", "brews", name="Helles")
    path = f"brews/{brew['id']}"
    api("PATCH", path, brew_date="2027-01-09", mash_in_planned_c=57, main_water_l=18, boil_min=70)
    api("POST", f"{path}/mash-steps", planned_temp_c=63, planned_min=45)
    api("POST", f"{path}/mash-steps", planned_temp_c=72, planned_min=20)
    api("POST", f"{path}/hops", hop_id=hop["id"], amount_g=20, time_min=60)
    app_page.goto("/")
    app_page.get_by_role("link", name="Helles").click()
    expect(app_page.get_by_role("link", name="Maischen")).to_have_attribute("aria-current", "page")
    return path


def area(page, name):
    return page.get_by_role("link", name=name, exact=True)


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def test_a_whole_brew_day_by_touch(app_page, api, planned, tap):
    page = app_page

    def enter(field, text):
        tap(field)
        field.fill(text)

    # mashing
    first, second = row(page, "Rasten", 0), row(page, "Rasten", 1)
    expect(first).to_contain_text("63 °C, 45 min")
    enter(page.get_by_label("Einmaischen gemessen"), "58,5")
    at(page, "09:12")
    tap(button(page, "Eingemaischt"))
    expect(page.get_by_label("Eingemaischt um")).to_have_value("09:12")
    at(page, "09:30")
    tap(button(page, "Start 1. Rast"))
    expect(first.get_by_label("Beginn")).to_have_value("09:30")
    enter(first.get_by_label("Temperatur gemessen"), "64")
    at(page, "10:18")
    tap(button(page, "Ende 1. Rast"))
    expect(first.get_by_label("Dauer gemessen")).to_have_value("48")
    # without the buttons
    enter(second.get_by_label("Temperatur gemessen"), "72")
    enter(second.get_by_label("Dauer gemessen"), "20")
    tap(button(page, "+ Rast"))
    enter(row(page, "Rasten", 2).get_by_label("Temperatur gemessen"), "78")
    tap(page.get_by_label("Jodprobe in Ordnung"))
    enter(page.get_by_label("Hauptguss"), "19")
    assert fits(page)

    # boiling
    tap(area(page, "Kochen"))
    before, after = page.get_by_label("Vor dem Kochen"), page.get_by_label("Nach dem Kochen")
    enter(before.get_by_label("Würze", exact=True), "11,2")
    enter(before.get_by_label("Würze optisch"), "11,5")
    enter(before.get_by_label("Volumen"), "25")
    at(page, "12:05")
    tap(button(page, "Start Kochen"))
    expect(page.get_by_label("Kochbeginn")).to_have_value("12:05")
    enter(page.get_by_label("Menge"), "22")
    tap(button(page, "+ Hopfen"))
    expect(page.get_by_label("Hopfensorte", exact=True)).to_have_count(2)
    enter(after.get_by_label("Würze", exact=True), "12,8")
    enter(after.get_by_label("Volumen"), "21")
    assert fits(page)
    tap(area(page, "Maischen"))
    saved(page)

    brew = api("GET", planned)
    expected = {
        "mash_in_measured_c": 58.5, "mash_in_at": "2027-01-09T09:12", "iodine_ok": True, "main_water_l": 19,
        "boil_started_at": "2027-01-09T12:05",
    }
    assert brew | expected == brew
    assert [(step["measured_temp_c"], step["measured_min"], step["started_at"], step["ended_at"]) for step in brew["mash_steps"]] == [
        (64, 48, "2027-01-09T09:30", "2027-01-09T10:18"), (72, 20, None, None), (78, None, None, None),
    ]
    assert brew["measurements"]["pre_boil"] == {"plato": 11.2, "plato_optical": 11.5, "volume_l": 25}
    assert brew["measurements"]["post_boil"] == {"plato": 12.8, "plato_optical": None, "volume_l": 21}
    assert [hop["amount_g"] for hop in brew["hops"]] == [22, None]

    page.reload()
    expect(page.get_by_label("Jodprobe in Ordnung")).to_be_checked()
    expect(first.get_by_label("Dauer gemessen")).to_have_value("48")
    area(page, "Kochen").click()
    expect(after.get_by_label("Volumen")).to_have_value("21")


def test_everything_can_be_tapped(app_page, planned):
    button(app_page, "Start 1. Rast").click()
    expect(button(app_page, "Ende 1. Rast")).to_be_visible()
    for name in ("Maischen", "Kochen"):
        area(app_page, name).click()
        expect(area(app_page, name)).to_have_attribute("aria-current", "page")
        for target in app_page.locator("button:visible, a:visible, label:visible, :is(input, select):not([type=checkbox]):visible").all():
            box = target.bounding_box()
            assert box["height"] >= 48 and box["width"] >= 48, target


def test_correct_the_times(app_page, api, planned):
    step = row(app_page, "Rasten")
    at(app_page, "23:50")
    button(app_page, "Start 1. Rast").click()
    at(app_page, "00:20", day="2027-01-10")
    button(app_page, "Ende 1. Rast").click()
    duration = step.get_by_label("Dauer gemessen")
    expect(duration).to_have_value("30")
    # across midnight in both directions
    leave(step.get_by_label("Beginn"), "00:05")
    expect(duration).to_have_value("15")
    leave(step.get_by_label("Beginn"), "23:40")
    expect(duration).to_have_value("40")
    leave(duration, "35")
    saved(app_page)
    loaded = api("GET", planned)["mash_steps"][0]
    assert (loaded["started_at"], loaded["ended_at"], loaded["measured_min"]) == ("2027-01-09T23:40", "2027-01-10T00:20", 35)
    # cleared: the button is back
    leave(step.get_by_label("Ende"), "")
    expect(button(app_page, "Ende 1. Rast")).to_be_visible()
    expect(duration).to_have_value("")


@pytest.mark.parametrize(("brew_date", "expected"), [
    (None, "Planen"), ("2027-01-10", "Planen"), ("2027-01-09", "Maischen"), ("2027-01-08", "Gärung/Abfüllung"),
])
def test_opens_the_area_of_today(app_page, api, brew_date, expected):
    at(app_page, "00:30")  # still the day before in UTC
    brew = api("POST", "brews", name="Helles")
    api("PATCH", f"brews/{brew['id']}", brew_date=brew_date)
    app_page.goto(f"/#/brews/{brew['id']}")
    expect(area(app_page, expected)).to_have_attribute("aria-current", "page")


def test_without_connection_all_areas_go_on(app_page, api, planned, page_errors):
    page = app_page
    page.context.set_offline(True)
    at(page, "09:30")
    button(page, "Start 1. Rast").click()
    at(page, "10:18")
    button(page, "Ende 1. Rast").click()
    leave(page.get_by_label("Hauptguss"), "19")
    page.get_by_label("Jodprobe in Ordnung").check()
    expect(page.get_by_role("status")).to_contain_text("nicht gespeichert")

    area(page, "Kochen").click()
    leave(page.get_by_label("Vor dem Kochen").get_by_label("Volumen"), "25")
    leave(page.get_by_label("Menge"), "22")
    leave(page.get_by_label("Alphasäure"), "6,8")
    button(page, "+ Hopfen").click()

    # what was entered is shown in the other areas
    area(page, "Planen").click()
    expect(page.get_by_label("Hauptguss")).to_have_value("19")
    expect(row(page, "Hopfen").get_by_label("Menge")).to_have_value("22")
    leave(page.get_by_label("Hauptguss"), "20")
    area(page, "Maischen").click()
    expect(page.get_by_label("Hauptguss")).to_have_value("20")
    expect(row(page, "Rasten").get_by_label("Ende")).to_have_value("10:18")
    expect(page.get_by_label("Jodprobe in Ordnung")).to_be_checked()

    at(page, "11:00")
    page.context.set_offline(False)
    saved(page)
    expect(row(page, "Rasten").get_by_label("Dauer gemessen")).to_have_value("48")
    brew = api("GET", planned)
    assert (brew["main_water_l"], brew["iodine_ok"], brew["measurements"]["pre_boil"]["volume_l"]) == (20, True, 25)
    assert (brew["mash_steps"][0]["started_at"], brew["mash_steps"][0]["measured_min"]) == ("2027-01-09T09:30", 48)
    assert [(hop["amount_g"], hop["alpha_pct"]) for hop in brew["hops"]] == [(22, 6.8), (None, None)]
    area(page, "Kochen").click()
    expect(page.get_by_label("Hopfensorte", exact=True)).to_have_count(2)
    page_errors.clear()


def test_the_last_input_wins_when_it_is_sent_later(app_page, api, planned, page_errors):
    api("POST", "hops", name="Citra", default_alpha_pct=12)
    app_page.reload()
    area(app_page, "Kochen").click()
    alpha = app_page.get_by_label("Alphasäure")
    expect(alpha).to_have_value("7,5")
    app_page.context.set_offline(True)
    leave(alpha, "6")
    app_page.get_by_label("Hopfensorte", exact=True).select_option("Citra")
    leave(alpha, "11")
    app_page.context.set_offline(False)
    saved(app_page)
    expect(alpha).to_have_value("11")
    assert api("GET", planned)["hops"][0]["alpha_pct"] == 11
    page_errors.clear()


def test_refused_after_changing_the_area(app_page, api, planned, page_errors):
    """The page is honest again: it says so and shows what the backend has."""
    messages = []
    app_page.on("dialog", lambda dialog: (messages.append(dialog.message), dialog.accept()))
    refuse = lambda route: route.fulfill(status=422, json={"code": "validation_error", "params": {}}) if route.request.method == "PATCH" else route.continue_()
    app_page.route(f"**/api/{planned}", refuse)
    app_page.get_by_label("Hauptguss").fill("19")
    area(app_page, "Planen").click()
    expect(app_page.get_by_label("Hauptguss")).to_have_value("18")
    saved(app_page)
    assert messages == ["Nicht gespeichert: Hauptguss. Diese Eingabe ist nicht gültig."]
    page_errors.clear()


def test_invalid_input_is_mentioned_when_the_area_changes(app_page, planned):
    messages = []
    app_page.on("dialog", lambda dialog: (messages.append(dialog.message), dialog.accept()))
    app_page.get_by_label("Hauptguss").fill("1o")
    area(app_page, "Kochen").click()
    expect(area(app_page, "Kochen")).to_have_attribute("aria-current", "page")
    assert messages == ["Nicht gespeichert, weil ungültig: Hauptguss „1o“"]
    saved(app_page)


def test_hops_of_the_batch_come_first(app_page, api, planned):
    for name in ("Citra", "Zeus"):
        hop = api("POST", "hops", name=name)
    api("POST", f"{planned}/hops", hop_id=hop["id"])
    app_page.reload()
    area(app_page, "Kochen").click()
    options = app_page.get_by_label("Hopfensorte", exact=True).first.locator("option")
    expect(options).to_have_text(["Hopfensorte wählen", "Zeus", "Perle", "Citra", "+ Neue Sorte …"])
