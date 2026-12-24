"""An export of maischemalzundmehr.de, made up in the format of the site."""

import json


def export(**changes) -> bytes:
    return json.dumps({
        "Rezeptquelle": "www.maischemalzundmehr.de", "ExportVersion": "2.0", "Name": "Test Pils", "Datum": "03.07.2021",
        "Sorte": "Deutsches Pilsner", "Autor": "Brauer", "Ausschlagwuerze": 40, "Sudhausausbeute": 0, "Stammwuerze": 12.3,
        "Bittere": 37, "Farbe": 6, "Alkohol": 5.4, "Kurzbeschreibung": "Ein <b>herbes</b> Bier.",
        "Malze": [{"Name": "Pilsner Malz", "Menge": 8, "Einheit": "kg"}, {"Name": "CaraPils ", "Menge": 210, "Einheit": "g"}],
        "Maischform": "infusion", "Hauptguss": 30, "Einmaischtemperatur": 57,
        "Rasten": [{"Temperatur": 63, "Zeit": 45}, {"Temperatur": 72, "Zeit": 20}], "Abmaischtemperatur": 76,
        "Nachguss": 26.5, "Kochzeit_Wuerze": 90,
        "Hopfenkochen": [
            {"Sorte": "Perle", "Menge": 28, "Alpha": 7.5, "Zeit": 90, "Typ": "Vorderwuerze"},
            {"Sorte": "Perle", "Menge": "10,6", "Alpha": 7.5, "Zeit": 10, "Typ": "Standard"},
            {"Sorte": "Mosaic", "Menge": 20, "Alpha": 13.2, "Zeit": 0, "Typ": "Whirlpool"},
        ],
        "Stopfhopfen": [{"Sorte": "Mosaic", "Menge": 50}],
        "Gewuerze_etc": [{"Name": "Irish Moss", "Menge": 5, "Einheit": "g", "Kochzeit": 10}],
        "Hefe": "W34/70", "Gaertemperatur": "10-12 ", "Endvergaerungsgrad": 77, "Karbonisierung": 5,
        "Anmerkung_Autor": "Kalt anstellen.\r\nLange reifen lassen.",
    } | changes).encode()
