// What stands on the bottle labels of a batch, before it is fitted to their size.

import { rounded } from "./brew_parts.js";
import { alcohol, apparentExtract, bitterness, wort } from "./calculations.js";

const MONTHS = [
  "Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember",
];

// The names of the varieties, each once, the largest amount first.
// "Pilsner Malz" is just "Pilsner" there.
function varietyNames(rows, amountOf, nameOf) {
  const amounts = new Map();
  for (const row of rows) {
    const name = nameOf(row)?.replace(/\s+Malz$/i, "");
    if (name) amounts.set(name, (amounts.get(name) ?? 0) + (amountOf(row) ?? 0));
  }
  return [...amounts].sort(([, a], [, b]) => b - a).map(([name]) => name).join(", ");
}

function alcoholProblem(brew) {
  if (wort(brew) === null) return "°P nach dem Kochen nicht eingetragen";
  if (apparentExtract(brew) === null) return "°P nach der Gärung nicht eingetragen";
  if (apparentExtract(brew) > wort(brew)) return "°P nach der Gärung höher als nach dem Kochen";
  return "Flaschengröße nicht eingetragen";
}

function bitternessProblem(brew) {
  if (wort(brew) === null) return "°P nach dem Kochen nicht eingetragen";
  if (brew.measurements.post_boil.volume_l === null) return "Volumen nach dem Kochen nicht eingetragen";
  return "Hopfen oder Kochdauer unvollständig";
}

// What the app would print by itself, "" for what is missing: {name, malts, hops, yeast, alcohol, plato, bitterness}
export function automaticTexts(brew, nameOf) {
  const strength = alcohol(brew);
  const plato = wort(brew);
  const bitter = bitterness(brew);
  return {
    name: brew.name.replace(/ \(\d+\)$/, ""),
    malts: varietyNames(brew.malts, (row) => row.amount_kg, (row) => nameOf("malts", row.malt_id)),
    hops: varietyNames(brew.hops, (row) => row.amount_g, (row) => nameOf("hops", row.hop_id)),
    yeast: nameOf("yeasts", brew.yeast_id) ?? "",
    alcohol: strength ? `${rounded(strength.total, 1)} % vol` : "",
    plato: plato === null ? "" : `${rounded(plato, 1)} °P`,
    bitterness: bitter && !bitter.planned ? `${rounded(bitter.ibu, 0)} IBU` : "",
  };
}

// {name, month, description, ingredients: [[label, text]], values: [text], missing: [text]}
export function labelContent(brew, nameOf) {
  const automatic = automaticTexts(brew, nameOf);
  const description = (brew.description ?? "").trim();
  const text = (key) => brew[`label_${key}`] ?? automatic[key];
  const month = brew.brew_date && `${MONTHS[Number(brew.brew_date.slice(5, 7)) - 1]} ${brew.brew_date.slice(0, 4)}`;
  const ingredients = [["Malz", text("malts")], ["Hopfen", text("hops")], ["Hefe", text("yeast")]];
  const missing = [
    [month, "Monat fehlt: Brautag nicht eingetragen"],
    [description, "Beschreibung fehlt"],
    ...ingredients.map(([label, value]) => [value, `${label} fehlt: keine Sorte eingetragen`]),
    [text("alcohol"), `Alkohol fehlt: ${alcoholProblem(brew)}`],
    [text("plato"), "Stammwürze fehlt: °P nach dem Kochen nicht eingetragen"],
    [text("bitterness"), `Bittere fehlt: ${bitternessProblem(brew)}`],
  ];
  return {
    name: text("name"),
    month: month ?? "",
    description,
    ingredients: ingredients.filter(([, value]) => value),
    values: [text("alcohol"), text("plato"), text("bitterness")].filter(Boolean),
    missing: missing.filter(([value]) => !value).map(([, problem]) => problem),
  };
}
