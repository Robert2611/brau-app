"""Recipes from maischemalzundmehr.de, read from the JSON export of the site."""

import http.client
import json
import math
import re
import urllib.request
from urllib.parse import parse_qs, urlencode, urlsplit

from pydantic import ValidationError

from ..brews.models import NAME_LENGTH
from ..errors import ApiError
from .models import Recipe

HOST = "www.maischemalzundmehr.de"
TIMEOUT_S = 8  # the page gives up after 10
MAX_BYTES = 1_000_000

HOP_TYPES = {"Standard": "boil", "Vorderwuerze": "first_wort", "Whirlpool": "whirlpool"}
KILOGRAMS = {"kg": 1, "g": 0.001}


def recipe_query(address: str) -> dict[str, str]:
    """The id of the recipe and, if the user scaled it on the site, the factors.
    Nothing else of the address is used, so requests only ever go to the site."""
    address = address.strip()
    try:
        parts = urlsplit(address if "://" in address else f"https://{address}")
        host = parts.hostname
        query = {key: values[0] for key, values in parse_qs(parts.query).items()}
    except ValueError:
        raise ApiError(422, "recipe_address") from None
    if host not in (HOST, HOST.removeprefix("www.")) or not re.fullmatch(r"[0-9]{1,9}", query.get("id", "")):
        raise ApiError(422, "recipe_address")
    factors = {
        key: value
        for key, value in query.items()
        if re.fullmatch(r"factor[a-z]{1,5}[0-9]{0,2}", key) and re.fullmatch(r"[0-9]{1,6}([.,][0-9]{1,6})?", value)
    }
    return {"id": query["id"]} | factors


def download(query: dict[str, str]) -> bytes:
    request = urllib.request.Request(f"https://{HOST}/export_json.php?{urlencode(query)}", headers={"User-Agent": "Mozilla/5.0 (Brau-App)"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            return response.read(MAX_BYTES)
    except (OSError, http.client.HTTPException) as error:
        raise ApiError(424, "recipe_site_unavailable") from error


def number(value) -> float | None:
    """The site writes numbers, now and then as text."""
    if value is None or value == "":
        return None
    result = float(value.replace(",", ".")) if isinstance(value, str) else float(value)
    if not math.isfinite(result):
        raise ValueError("not a number")
    return result


def positive(value) -> float | None:
    """0 stands for a value that wasn't given."""
    return number(value) or None


def text(value) -> str | None:
    return str(value or "").replace("\r\n", "\n").strip() or None


def name(value) -> str | None:
    return " ".join(str(value or "").split())[:NAME_LENGTH].strip() or None


def parse(content: bytes, source: str) -> Recipe:
    if content.lstrip().startswith(b"<"):  # a page that says the recipe doesn't exist
        raise ApiError(404, "recipe_not_found")
    try:
        return _parse(json.loads(content.decode("utf-8-sig")), source)
    except (ValueError, TypeError, KeyError, AttributeError, ValidationError) as error:
        raise ApiError(422, "recipe_format") from error


def _parse(data: dict, source: str) -> Recipe:
    decoction = data["Maischform"] == "dekoktion"
    if not decoction and data["Maischform"] != "infusion":
        raise ValueError("unknown kind of mash")
    hops = [
        {
            "hop": name(hop["Sorte"]),
            "amount_g": number(hop["Menge"]),
            "alpha_pct": number(hop.get("Alpha")),
            "time_min": number(hop.get("Zeit")),
            "type": HOP_TYPES[hop["Typ"]],
        }
        for hop in data.get("Hopfenkochen") or []
    ]
    hops += [
        {"hop": name(hop["Sorte"]), "amount_g": number(hop["Menge"]), "type": "dry_hop"} for hop in data.get("Stopfhopfen") or []
    ]
    ingredients = [
        {"name": text(item["Name"]) or "", "amount": positive(item.get("Menge")), "unit": text(item.get("Einheit")) or "",
         "boil_min": number(item.get("Kochzeit"))}
        for key in ("Gewuerze_etc", "WeitereZutatGaerung")
        for item in data.get(key) or []
    ]
    return Recipe.model_validate(
        {
            "name": name(data["Name"]),
            "malts": [
                # rounded: 210 g are 0.21 kg, not 0.21000000000000002
                {"malt": name(malt["Name"]), "amount_kg": round(number(malt["Menge"]) * KILOGRAMS[malt["Einheit"]], 6)}
                for malt in data.get("Malze") or []
            ],
            "hops": hops,
            "yeast": name(data.get("Hefe")),
            "main_water_l": positive(data.get("Einmaisch_Zubruehwasser_gesamt" if decoction else "Hauptguss")),
            "sparge_water_l": positive(data.get("Nachguss")),
            "mash_in_planned_c": positive(data.get("Einmaischtemperatur")),
            "mash_steps": [
                {"planned_temp_c": number(step["Temperatur"]), "planned_min": number(step["Zeit"])} for step in data.get("Rasten") or []
            ],
            "boil_min": positive(data.get("Kochzeit_Wuerze")),
            "details": {
                "source": source,
                "author": text(data.get("Autor")),
                "style": text(data.get("Sorte")),
                "wort_volume_l": positive(data.get("Ausschlagwuerze")),
                "original_plato": positive(data.get("Stammwuerze")),
                "bitterness_ibu": positive(data.get("Bittere")),
                "mash_out_c": positive(data.get("Abmaischtemperatur")),
                "fermentation_temp": text(data.get("Gaertemperatur")),
                "attenuation_pct": positive(data.get("Endvergaerungsgrad")),
                "carbonation_g_l": positive(data.get("Karbonisierung")),
                "mash_method": "decoction" if decoction else "infusion",
                "decoctions": [
                    {
                        "volume_l": number(step.get("Volumen")),
                        "temp_c": number(step.get("Temperatur_ist")),
                        "resulting_temp_c": number(step.get("Temperatur_resultierend")),
                        "rest_min": number(step.get("Rastzeit")),
                    }
                    for step in data.get("Dekoktionen") or []
                ],
                "ingredients": ingredients,
                "description": text(data.get("Kurzbeschreibung")),
                "remarks": text(data.get("Anmerkung_Autor")),
            },
        }
    )


def load(address: str) -> Recipe:
    query = recipe_query(address)
    source = f"https://{HOST}/index.php?{urlencode({'inhaltmitte': 'rezept'} | query)}"
    return parse(download(query), source)
