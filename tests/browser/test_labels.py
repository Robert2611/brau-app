"""The area "Etiketten": texts, fitting and printing of the bottle labels."""

import re

import pytest
from playwright.sync_api import expect

from .test_plan import leave, saved
from .test_start_page import fits

MM = 96 / 25.4


@pytest.fixture
def batch(app_page, api):
    """Creates a batch and opens its labels."""
    def create(name="Export", malts=("Pilsner Malz",), hops=("Perle",), plato=13.8, after=3.4, **values):
        path = f"brews/{api('POST', 'brews', name=name)['id']}"
        known = {kind: {row["name"]: row["id"] for row in api("GET", kind)} for kind in ("malts", "hops", "yeasts")}

        def variety(kind, name):
            if name not in known[kind]:
                known[kind][name] = api("POST", kind, name=name)["id"]
            return known[kind][name]

        api("PATCH", path, **{"brew_date": "2017-12-09", "boil_min": 70, "yeast_id": variety("yeasts", "Saflager W-34/70"), "description": "Malzig."} | values)
        for amount, malt in enumerate(malts, 1):
            api("POST", f"{path}/malts", malt_id=variety("malts", malt), amount_kg=amount)
        for hop in hops:
            api("POST", f"{path}/hops", hop_id=variety("hops", hop), amount_g=20, time_min=60, type="boil", alpha_pct=6)
        api("PATCH", f"{path}/measurements/post_boil", plato=plato, volume_l=20)
        api("PATCH", f"{path}/measurements/post_fermentation", plato=after)
        app_page.goto(f"/#/{path}/labels")
        expect(front(app_page)).to_be_visible()
        return path
    return create


def front(page):
    return page.locator(".label-preview .label-front")


def back(page):
    return page.locator(".label-preview .label-back")


def print_button(page):
    return page.get_by_role("button", name="Bogen drucken")


def problems(page):
    return page.locator(".label-problems li")


def test_labels_of_a_complete_batch(app_page, batch):
    batch(malts=["Karamellmalz", "Münchner Malz", "Pilsner Malz", "Karamellmalz"], hops=["Perle", "Spalter Select", "Spalter Select"])
    expect(front(app_page)).to_contain_text("Bossel Bier")
    expect(front(app_page).locator(".label-name")).to_have_text("Export")
    expect(front(app_page)).to_contain_text("Dezember 2017")
    # each variety once, the largest amount first
    expect(back(app_page).locator(".varieties")).to_have_text(["Karamellmalz, Pilsner, Münchner", "Spalter Select, Perle", "Saflager W-34/70"])
    expect(back(app_page).locator(".values span")).to_have_text([re.compile(r"^5,\d % vol$"), "13,8 °P", re.compile(r"^\d+ IBU$")])
    expect(app_page.locator(".label-missing")).to_have_count(0)
    expect(print_button(app_page)).to_be_enabled()
    assert fits(app_page)


def test_missing_values_are_left_out_and_named(app_page, batch):
    batch(after=None, description=None, brew_date=None, name="Pils")
    expect(back(app_page).locator(".values span")).to_have_count(2)
    expect(app_page.locator(".label-missing li")).to_have_text([
        "Monat fehlt: Brautag nicht eingetragen", "Beschreibung fehlt", "Alkohol fehlt: °P nach der Gärung nicht eingetragen",
    ])
    # what is missing doesn't keep anybody from printing
    expect(print_button(app_page)).to_be_enabled()
    leave(app_page.get_by_label("Alkohol", exact=True), "ca. 5,7 % vol")
    expect(back(app_page).locator(".values span").first).to_have_text("ca. 5,7 % vol")
    expect(app_page.locator(".label-missing li")).to_have_count(2)


def test_planned_bitterness_is_not_printed(app_page, batch):
    batch(plato=None, planned_volume_l=20)
    expect(back(app_page).locator(".values")).to_have_count(0)
    expect(app_page.get_by_text("Bittere fehlt: °P nach dem Kochen nicht eingetragen")).to_be_visible()


def test_own_texts_only_change_the_label(app_page, api, batch):
    path = batch(name="Helles (2)")
    expect(front(app_page).locator(".label-name")).to_have_text("Helles")

    expect(app_page.get_by_label("Malz", exact=True)).to_have_attribute("placeholder", "Pilsner")
    leave(app_page.get_by_label("Malz", exact=True), "Pilsner aus Franken")
    leave(app_page.get_by_label("Etikettenname"), "Sommerbier")
    expect(back(app_page).locator(".varieties").first).to_have_text("Pilsner aus Franken")
    expect(front(app_page).locator(".label-name")).to_have_text("Sommerbier")
    saved(app_page)
    brew = api("GET", path)
    assert (brew["name"], brew["label_name"], brew["label_malts"]) == ("Helles (2)", "Sommerbier", "Pilsner aus Franken")


def test_long_names_get_smaller_and_never_cut(app_page, batch):
    size = lambda: front(app_page).locator(".label-name").evaluate("element => parseFloat(getComputedStyle(element).fontSize)") / MM  # noqa: E731
    batch()
    expect(print_button(app_page)).to_be_enabled()
    assert size() == pytest.approx(15.5, abs=0.1)
    batch(name="IPA Hallertau Blanc + Hüll Melon")
    expect(front(app_page).locator(".label-name")).to_have_text("IPA Hallertau Blanc + Hüll Melon")
    expect(print_button(app_page)).to_be_enabled()
    assert 8.1 < size() < 11.1

    batch(name="Donaudampfschifffahrtsgesellschaftsbier")
    expect(problems(app_page)).to_have_text(["Name zu lang: Trag einen kürzeren Etikettennamen ein."])
    expect(print_button(app_page)).to_be_disabled()
    leave(app_page.get_by_label("Etikettenname"), "Donaubier")
    expect(problems(app_page)).to_have_count(0)
    expect(print_button(app_page)).to_be_enabled()


def test_too_long_description_and_ingredients(app_page, batch):
    batch(malts=[f"Karamellmalz Nummer {number}" for number in range(12)])
    expect(problems(app_page)).to_have_text(["Zutaten zu lang: Kürze sie für das Etikett."])
    leave(app_page.get_by_label("Malz", exact=True), "Karamellmalz")
    expect(problems(app_page)).to_have_count(0)

    description = app_page.get_by_label("Beschreibung")
    description.fill("x " * 50)
    expect(app_page.get_by_text("noch 21 Zeichen")).to_be_visible()
    description.fill("Ein Bier " * 20)
    expect(app_page.get_by_text("59 Zeichen zu viel")).to_be_visible()
    description.blur()
    expect(problems(app_page)).to_have_text(["Beschreibung zu lang"])
    expect(print_button(app_page)).to_be_disabled()


def test_a_pause_while_typing_keeps_the_space(app_page, api, batch):
    path = batch(description=None)
    app_page.get_by_label("Beschreibung").press_sequentially("Ein ")
    expect(back(app_page).locator(".description")).to_have_text("Ein")
    saved(app_page)
    app_page.get_by_label("Beschreibung").press_sequentially("Bier")
    expect(back(app_page).locator(".description")).to_have_text("Ein Bier")
    app_page.get_by_label("Beschreibung").blur()
    saved(app_page)
    assert api("GET", path)["description"] == "Ein Bier"


def test_print_uses_what_was_just_entered(app_page, batch):
    batch()
    app_page.evaluate("window.print = () => { window.printed = document.querySelector('.label-sheet .label-name').textContent; }")
    app_page.get_by_label("Etikettenname").fill("Neu")
    print_button(app_page).click()
    assert app_page.evaluate("window.printed") == "Neu"


def test_the_printed_sheet(app_page, batch):
    path = batch()
    expect(print_button(app_page)).to_be_enabled()
    preview = back(app_page).locator(".label-inner").evaluate("element => element.offsetHeight")
    pages = lambda: len(re.findall(rb"/Type\s*/Page\b", app_page.pdf(prefer_css_page_size=True)))  # noqa: E731
    assert pages() == 1

    app_page.emulate_media(media="print")
    app_page.set_viewport_size({"width": round(210 * MM), "height": round(297 * MM)})
    expect(front(app_page)).to_be_hidden()
    assert app_page.locator(".label-sheet .label-back .label-inner").first.evaluate("element => element.offsetHeight") == preview
    for side, left in ((".label-front", 4.65), (".label-back", 106.25)):
        labels = app_page.locator(f".label-sheet {side}")
        expect(labels).to_have_count(4)
        for number in range(4):
            box = labels.nth(number).bounding_box()
            expected = {"x": left, "y": 13.1 + number * 67.7, "width": 99.1, "height": 67.7}
            assert {key: value / MM for key, value in box.items()} == pytest.approx(expected, abs=0.1)

    # other areas print like before
    app_page.goto(f"/#/{path}/plan")
    expect(app_page.locator(".label-sheet")).to_have_count(0)
    expect(app_page.get_by_role("heading", name="Export")).to_be_visible()


def test_without_a_connection(app_page, page_errors, batch):
    path = batch()
    app_page.goto(f"/#/{path}/plan")
    expect(app_page.get_by_label("Hauptguss")).to_be_visible()
    app_page.context.set_offline(True)
    app_page.get_by_role("link", name="Etiketten").click()
    leave(app_page.get_by_label("Etikettenname"), "Offline")
    expect(front(app_page).locator(".label-name")).to_have_text("Offline")
    expect(print_button(app_page)).to_be_enabled()
    app_page.context.set_offline(False)
    saved(app_page)
    page_errors.clear()
