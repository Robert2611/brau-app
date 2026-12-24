"""Alcohol, bitterness and brewhouse efficiency."""

import pytest
from playwright.sync_api import expect

from .test_brew_day import area, planned  # noqa: F401 (fixture)
from .test_plan import leave, row, saved
from .test_start_page import fits

NOTHING = {"plato": None, "plato_optical": None, "volume_l": None}


def calculate(page, name, **values):
    """Calls a function of calculations.js with a batch that has these values."""
    measurements = {point: NOTHING | values.pop(point, {}) for point in ("pre_boil", "post_boil", "post_fermentation")}
    brew = {
        "planned_volume_l": None, "boil_min": None, "sugar_g_per_bottle": None, "bottle_size_l": 0.5, "main_water_l": None, "sparge_water_l": None,
        "actual_volume_l": None, "malts": [], "hops": [],
    } | values | {"measurements": measurements}
    return page.evaluate("async ([name, brew]) => (await import('/calculations.js'))[name](brew)", [name, brew])


def hop(type="boil", amount_g=20, alpha_pct=7.5, time_min=60):
    return {"type": type, "amount_g": amount_g, "alpha_pct": alpha_pct, "time_min": time_min}


@pytest.fixture
def calc(app_page):
    app_page.goto("/")
    return lambda name, **values: calculate(app_page, name, **values)


def test_alcohol(calc):
    def alcohol(before, after, **values):
        return calc("alcohol", post_boil={"plato": before}, post_fermentation={"plato": after}, **values)

    assert alcohol(12, 2.5) == {"total": pytest.approx(5.1, abs=0.05), "sugar": 0}
    assert alcohol(12, 12)["total"] == pytest.approx(0)
    # 7 g of sugar per liter
    with_sugar = alcohol(12, 2.5, sugar_g_per_bottle=3.5)
    assert with_sugar == {"total": pytest.approx(5.56, abs=0.05), "sugar": pytest.approx(0.45, abs=0.01)}
    assert alcohol(12, 2.5, sugar_g_per_bottle=3.5, bottle_size_l=1)["sugar"] == pytest.approx(0.226, abs=0.01)
    for missing in [alcohol(None, 2.5), alcohol(12, None), alcohol(2.5, 12), alcohol(12, 2.5, sugar_g_per_bottle=3.5, bottle_size_l=None)]:
        assert missing is None


def test_density_comes_before_the_optical_value(calc):
    def alcohol(before, after):
        value = calc("alcohol", post_boil=before, post_fermentation=after)
        return value and value["total"]

    by_density = alcohol({"plato": 12}, {"plato": 2.5})
    assert alcohol({"plato": 12, "plato_optical": 13}, {"plato": 2.5, "plato_optical": 7}) == by_density
    assert alcohol({"plato_optical": 12}, {"plato": 2.5}) == by_density
    # the alcohol raises the optical value: 5.8 °P are about 2.56 °P by density
    assert alcohol({"plato": 12}, {"plato_optical": 5.8}) == pytest.approx(alcohol({"plato": 12}, {"plato": 2.56}), abs=0.02)
    assert alcohol({"plato_optical": 12}, {"plato_optical": 5.8}) == alcohol({"plato": 12}, {"plato_optical": 5.8})
    # the correction compares two optical values if there are two
    assert alcohol({"plato": 12, "plato_optical": 12.5}, {"plato_optical": 5.8}) > alcohol({"plato": 12}, {"plato_optical": 5.8})
    assert alcohol({}, {"plato_optical": 5.8}) is None

    wort = {"plato": 12, "volume_l": 22}
    optical = {"plato_optical": 12, "volume_l": 22}
    for name, values in [("efficiency", {"malts": [{"amount_kg": 4.5}]}), ("bitterness", {"hops": [hop()]})]:
        expected = calc(name, post_boil=wort, **values)
        assert expected is not None
        assert calc(name, post_boil=optical, **values) == expected
        assert calc(name, post_boil=wort | {"plato_optical": 15}, **values) == expected


def test_bitterness(calc):
    def ibu(*hops, **values):
        return calc("bitterness", hops=list(hops), **{"planned_volume_l": 20, "boil_min": 60} | values)

    # Tinseth's table: 23.1 % utilization for 60 min at 1.050 (12.4 °P)
    measured = {"plato": 12.39, "volume_l": 20 / 0.96}
    assert ibu(hop(), post_boil=measured) == {"ibu": pytest.approx(75 * 0.231, abs=0.1), "planned": False}
    planned_value = ibu(hop())
    assert planned_value == {"ibu": pytest.approx(17.6, abs=0.2), "planned": True}
    assert ibu(hop(), post_boil={"volume_l": 20})["planned"] is True
    # first wort hops boil all the time, the others don't count
    assert ibu(hop("first_wort", time_min=None)) == planned_value
    assert ibu(hop(), hop("whirlpool"), hop("dry_hop", alpha_pct=None, time_min=None)) == planned_value
    assert ibu(hop(), hop())["ibu"] == pytest.approx(2 * planned_value["ibu"])
    assert ibu(hop("dry_hop"))["ibu"] == 0
    for missing in [
        ibu(), ibu(hop(), planned_volume_l=None), ibu(hop(), planned_volume_l=0), ibu(hop(), hop(alpha_pct=None)), ibu(hop(amount_g=None)),
        ibu(hop(time_min=None)), ibu(hop("first_wort"), boil_min=None),
    ]:
        assert missing is None


def test_efficiency(calc):
    def efficiency(*amounts, plato=12, volume_l=22):
        return calc("efficiency", malts=[{"amount_kg": amount} for amount in amounts], post_boil={"plato": plato, "volume_l": volume_l})

    # 22 l hot are 21.12 l cold, at 1.0484 kg/l and 12 % extract 2.657 kg
    assert efficiency(4, 0.5) == pytest.approx(59.0, abs=0.1)
    for missing in [efficiency(), efficiency(0), efficiency(4, None), efficiency(4, plato=None), efficiency(4, volume_l=None)]:
        assert missing is None


def test_values_of_the_equipment(calc):
    brew = {
        "malts": [{"amount_kg": 4.5}], "boil_min": 90, "main_water_l": 18, "sparge_water_l": 14, "actual_volume_l": 19,
        "pre_boil": {"volume_l": 26}, "post_boil": {"volume_l": 22, "plato": 12}, "post_fermentation": {"plato": 2.5},
    }
    # 26 l hot are 24.96 l cold, 22 l hot are 21.12 l cold
    for name, expected, needed in [
        ("evaporation", 4 / 1.5, ["boil_min", "pre_boil", "post_boil"]),
        ("waterInMalt", (32 - 24.96) / 4.5, ["malts", "main_water_l", "sparge_water_l", "pre_boil"]),
        ("lossToBottle", 2.12, ["actual_volume_l", "post_boil"]),
        ("attenuation", 9.5 / 12 * 100, ["post_boil", "post_fermentation"]),
    ]:
        assert calc(name, **brew) == pytest.approx(expected)
        for key in needed:
            assert calc(name, **{other: value for other, value in brew.items() if other != key}) is None
    # impossible values
    assert calc("evaporation", **brew | {"boil_min": 0}) is None
    assert calc("evaporation", **brew | {"pre_boil": {"volume_l": 20}}) is None
    assert calc("waterInMalt", **brew | {"main_water_l": 1}) is None
    assert calc("lossToBottle", **brew | {"actual_volume_l": 30}) is None
    assert calc("attenuation", **brew | {"post_fermentation": {"plato": 13}}) is None


def test_values_follow_the_input(app_page, api, planned, page_errors):  # noqa: F811
    page = app_page
    api("POST", f"{planned}/malts", amount_kg=4.5)
    api("PATCH", f"{planned}/hops/{api('GET', planned)['hops'][0]['id']}", alpha_pct=7.5)
    page.reload()

    def value(label):
        return page.get_by_label(label, exact=True).locator("strong")

    area(page, "Planen").click()
    expect(value("Bittere")).to_have_text("–")
    leave(page.get_by_label("Abfüllmenge"), "20")
    expect(value("Bittere")).to_have_text("18 IBU (geplant)")
    leave(row(page, "Hopfen").get_by_label("Menge"), "40")
    expect(value("Bittere")).to_have_text("35 IBU (geplant)")
    saved(page)

    # also without a connection
    page.context.set_offline(True)
    area(page, "Kochen").click()
    expect(value("Sudhausausbeute")).to_have_text("–")
    after = page.get_by_label("Nach dem Kochen", exact=True)
    # its place on the page, however far that is scrolled
    place = lambda: after.evaluate("part => [part.getBoundingClientRect().top + scrollY, part.offsetHeight]")  # noqa: E731
    before = place()
    leave(after.get_by_label("Würze", exact=True), "12")
    leave(after.get_by_label("Volumen"), "22")
    expect(value("Sudhausausbeute")).to_have_text("59,0 %")
    expect(value("Bittere")).to_have_text("33 IBU")
    assert place() == before
    assert fits(page)

    area(page, "Gärung/Abfüllung").click()
    expect(value("Alkoholgehalt")).to_have_text("–")
    leave(page.get_by_label("Nach der Gärung").get_by_label("Würze", exact=True), "2,5")
    expect(value("Alkoholgehalt")).to_have_text("5,1 % vol")
    leave(page.get_by_label("Zucker pro Flasche"), "3,5")
    expect(value("Alkoholgehalt")).to_have_text("5,6 % vol, davon 0,5 aus dem Zucker")
    assert fits(page)
    page.context.set_offline(False)
    saved(page)
    page_errors.clear()  # the failed requests
