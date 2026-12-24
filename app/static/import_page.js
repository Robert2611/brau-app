// The page that makes a batch from a recipe on maischemalzundmehr.de.

import { request } from "./api.js";
import { formatNumber } from "./fields.js";
import { message } from "./messages.js";
import "./save_state.js";
import { saver } from "./saver.js";
import { html, nothing, render } from "./vendor/lit-html/lit-html.js";

const KINDS = [
  ["malts", "Malz", (recipe) => recipe.malts.map((row) => row.malt)],
  ["hops", "Hopfen", (recipe) => recipe.hops.map((row) => row.hop)],
  ["yeasts", "Hefe", (recipe) => [recipe.yeast]],
];
const NOTES_LENGTH = 20000;

// What a batch has no field for, as text for its notes.
function notesOf(details) {
  const line = (label, value, unit = "") => (value === null ? null : `${label}: ${typeof value === "number" ? formatNumber(value) : value}${unit}`);
  const amount = (item) => (item.amount === null ? "" : ` ${formatNumber(item.amount)} ${item.unit}`.trimEnd());
  const known = (value) => (value === null ? "?" : formatNumber(value));
  const lines = [
    line("Rezept", details.source),
    line("Autor", details.author),
    line("Biersorte", details.style),
    line("Ausschlagwürze", details.wort_volume_l, " l"),
    line("Stammwürze", details.original_plato, " °P"),
    line("Bittere", details.bitterness_ibu, " IBU"),
    details.mash_method === "decoction" ? "Maischverfahren: Dekoktion" : null,
    ...details.decoctions.map((step, index) =>
      `${index + 1}. Schritt: ${known(step.volume_l)} l mit ${known(step.temp_c)} °C, ergibt ${known(step.resulting_temp_c)} °C, ${known(step.rest_min)} min`),
    line("Abmaischen", details.mash_out_c, " °C"),
    ...details.ingredients.map((item) => `Weitere Zutat: ${item.name}${amount(item)}${item.boil_min === null ? "" : `, ${formatNumber(item.boil_min)} min kochen`}`),
    line("Gärtemperatur", details.fermentation_temp, " °C"),
    line("Endvergärungsgrad", details.attenuation_pct, " %"),
    line("Karbonisierung", details.carbonation_g_l, " g/l"),
  ].filter((text) => text !== null);
  return [lines.join("\n"), details.description, details.remarks].filter(Boolean).join("\n\n").slice(0, NOTES_LENGTH);
}

export function showImportPage(root) {
  let active = true;
  let busy = false;
  let error = null;
  let recipe = null; // null until loaded
  let varieties = null; // {malts, hops, yeasts}
  let chosen = {}; // {malts: {name in the recipe: id, or null for a new one}, ...}

  async function load(event) {
    event.preventDefault();
    const address = root.querySelector("#recipe-address").value.trim();
    if (address === "" || busy) return;
    busy = true;
    error = recipe = null;
    draw();
    try {
      const [loaded, malts, hops, yeasts] = await Promise.all([
        request("GET", `api/recipe?address=${encodeURIComponent(address)}`),
        ...KINDS.map(([kind]) => request("GET", `api/${kind}`)),
      ]);
      varieties = { malts, hops, yeasts };
      recipe = loaded;
      chosen = Object.fromEntries(KINDS.map(([kind, , namesOf]) => [kind, unknownOf(kind, namesOf(recipe))]));
    } catch (problem) {
      error = problem;
    }
    busy = false;
    draw();
  }

  // {name: null} for the names that aren't in the master data; the backend finds the others
  function unknownOf(kind, names) {
    const known = new Set(varieties[kind].map((row) => row.name.toLowerCase()));
    return Object.fromEntries(names.filter((name) => name !== null && !known.has(name.toLowerCase())).map((name) => [name, null]));
  }

  function create() {
    busy = true;
    error = null;
    draw();
    const { details, ...values } = recipe;
    const variety = (kind, name) => chosen[kind][name] ?? name;
    saver.save({
      key: `api/recipe#new-${saver.changes}`,
      method: "POST",
      path: "api/recipe",
      body: {
        ...values,
        malts: recipe.malts.map((row) => ({ ...row, malt: variety("malts", row.malt) })),
        hops: recipe.hops.map((row) => ({ ...row, hop: variety("hops", row.hop) })),
        yeast: variety("yeasts", recipe.yeast),
        notes: notesOf(details),
      },
      onDone: (brew) => {
        if (active) location.hash = `#/brews/${brew.id}/plan`;
      },
      onError: (problem) => {
        busy = false;
        error = problem;
        draw();
      },
    });
  }

  function unknownTemplate([kind, title]) {
    const names = Object.keys(chosen[kind]);
    if (names.length === 0) return nothing;
    const choices = varieties[kind].filter((row) => !row.archived);
    return html`
      <h3>${title}</h3>
      <ul class="unknown" aria-label=${title}>
        ${names.map((name) => html`
          <li>
            <span class="name">${name}</span>
            <select aria-label="Sorte für ${name}" @change=${(event) => { chosen[kind][name] = event.target.value === "" ? null : Number(event.target.value); }}>
              <option value="">Neu anlegen</option>
              ${choices.map((row) => html`<option value=${row.id}>${row.name}</option>`)}
            </select>
          </li>
        `)}
      </ul>
    `;
  }

  function recipeTemplate() {
    const anyUnknown = KINDS.some(([kind]) => Object.keys(chosen[kind]).length > 0);
    return html`
      <section aria-label="Rezept">
        <h2>${recipe.name}</h2>
        <p>${recipe.malts.length} × Malz, ${recipe.hops.length} × Hopfen, ${recipe.mash_steps.length} × Rast${
          recipe.details.wort_volume_l === null ? nothing : html`, für ${formatNumber(recipe.details.wort_volume_l)} l Ausschlagwürze`}</p>
        ${anyUnknown
          ? html`<p>Diese Sorten fehlen in den Stammdaten. Wähle eine vorhandene oder lass sie neu anlegen.</p>${KINDS.map(unknownTemplate)}`
          : html`<p>Alle Sorten sind in den Stammdaten vorhanden.</p>`}
        <button class="primary create" ?disabled=${busy} @click=${create}>Sud anlegen</button>
      </section>
    `;
  }

  function draw() {
    if (!active) return;
    render(
      html`
        <header>
          <a class="button" href="#/">‹ Sude</a>
          <h1>Rezept importieren</h1>
          <save-state class="problems-only"></save-state>
        </header>
        <form class="search" @submit=${load}>
          <input id="recipe-address" type="text" inputmode="url" autocomplete="off" autocapitalize="off" spellcheck="false"
            aria-label="Adresse des Rezepts" placeholder="Adresse des Rezepts auf maischemalzundmehr.de">
          <button ?disabled=${busy}>Laden</button>
        </form>
        ${error ? html`<p class="error" role="alert">${message(error)}</p>` : nothing}
        ${recipe ? recipeTemplate() : html`<p class="empty">${busy ? "Lädt …"
          : "Öffne das Rezept auf maischemalzundmehr.de, rechne es dort bei Bedarf auf deine Menge um und füge hier die Adresse der Seite ein."}</p>`}
      `,
      root,
    );
  }

  draw();
  return () => {
    active = false;
  };
}
