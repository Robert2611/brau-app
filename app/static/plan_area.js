// The area "Planen" of a batch: ingredients, water and mash steps.

import { repeat } from "./vendor/lit-html/directives/repeat.js";
import { html } from "./vendor/lit-html/lit-html.js";

const HOP_TYPES = [
  ["first_wort", "Vorderwürze"],
  ["boil", "Kochhopfen"],
  ["whirlpool", "Whirlpool"],
  ["dry_hop", "Dry Hop"],
];

// brew: the data of the batch; page: see brew_page.js
export function planTemplate(brew, page) {
  const { path } = page;

  const number = (label, field, unit, max) => html`
    <number-field label=${label} unit=${unit} max=${max} field=${field} .path=${path} .value=${brew[field]}></number-field>
  `;

  const labelled = (label, content, extra = "") => html`
    <div class="labelled ${extra}"><span aria-hidden="true">${label}</span>${content}</div>
  `;

  const variety = (kind, label, field, owner, ownerPath) => html`
    <variety-field label=${label} kind=${kind} field=${field} .path=${ownerPath}
      .choices=${page.choices(kind, owner[field])} .value=${owner[field]}></variety-field>
  `;

  const rowNumber = (key, row, label, field, unit, max) => html`
    <number-field label=${label} unit=${unit} max=${max} field=${field} .path=${page.rowPath(key, row)} .value=${row[field]}></number-field>
  `;

  // A list of rows with buttons to add and remove one. name(row, index) is the
  // text for the row in the question before it is removed.
  const rows = (key, title, add, name, template) => html`
    <ul class="parts" aria-label=${title}>
      ${repeat(brew[key], (row) => row.id, (row, index) => html`
        <li class=${key === "hops" ? "hop" : ""} data-row="${key}-${row.id}" @saved=${(event) => page.onRowSaved(key, event)}>
          ${template(row, index, html`
            <button class="remove" aria-label="${name(row, index)} entfernen" @click=${() => page.removeRow(key, row, name(row, index))}>×</button>
          `)}
        </li>
      `)}
    </ul>
    <button @click=${(event) => page.addRow(key, event.currentTarget)}>${add}</button>
  `;

  return html`
    <div class="plan">
      <div class="basics">
        ${labelled("Name", html`<text-field label="Name" field="name" required .path=${path} .value=${brew.name}></text-field>`, "wide")}
        ${labelled("Brautag", html`<date-field label="Brautag" field="brew_date" .path=${path} .value=${brew.brew_date}></date-field>`)}
        ${labelled("Abfüllmenge", number("Abfüllmenge", "planned_volume_l", "l", 10000))}
      </div>
      <div class="sides">
        <div>
          <h2>Malz</h2>
          ${rows("malts", "Malz", "+ Malz", (row) => page.nameOf("malts", row.malt_id) ?? "Malz", (row, _index, remove) => html`
            ${variety("malts", "Malzsorte", "malt_id", row, page.rowPath("malts", row))}
            ${rowNumber("malts", row, "Menge", "amount_kg", "kg", 10000)}
            ${remove}
          `)}
          <h2>Hopfen</h2>
          ${rows("hops", "Hopfen", "+ Hopfen", (row) => page.nameOf("hops", row.hop_id) ?? "Hopfen", (row, _index, remove) => html`
            ${variety("hops", "Hopfensorte", "hop_id", row, page.rowPath("hops", row))}
            <choice-field label="Art" field="type" required .choices=${HOP_TYPES} .path=${page.rowPath("hops", row)} .value=${row.type}></choice-field>
            ${remove}
            <span class="break"></span>
            ${rowNumber("hops", row, "Menge", "amount_g", "g", 100000)}
            ${rowNumber("hops", row, "Alphasäure", "alpha_pct", "% α", 100)}
            ${rowNumber("hops", row, "Zeit", "time_min", "min", 100000)}
          `)}
          <h2>Hefe</h2>
          <div class="single">
            ${variety("yeasts", "Hefe", "yeast_id", brew, path)}
            ${number("Hefemenge", "yeast_g", "g", 100000)}
            <span class="gap"></span>
          </div>
        </div>
        <div>
          <h2>Wasser</h2>
          <div class="fields">
            ${labelled("Hauptguss", number("Hauptguss", "main_water_l", "l", 10000))}
            ${labelled("Nachguss", number("Nachguss", "sparge_water_l", "l", 10000))}
          </div>
          <h2>Maischen</h2>
          <div class="single">
            <span class="number">Einmaischen</span>
            ${number("Einmaischen", "mash_in_planned_c", "°C", 110)}
            <span class="no-duration"></span><span class="gap"></span>
          </div>
          ${rows("mash_steps", "Rasten", "+ Rast", (_row, index) => `${index + 1}. Rast`, (row, index, remove) => html`
            <span class="number">${index + 1}. Rast</span>
            ${rowNumber("mash_steps", row, "Temperatur", "planned_temp_c", "°C", 110)}
            ${rowNumber("mash_steps", row, "Dauer", "planned_min", "min", 100000)}
            ${remove}
          `)}
          <h2>Kochen</h2>
          <div class="fields">${labelled("Kochdauer", number("Kochdauer", "boil_min", "min", 100000))}</div>
          <h2>Notizen</h2>
          <notes-field label="Notizen" field="notes" .path=${path} .value=${brew.notes}></notes-field>
        </div>
      </div>
    </div>
  `;
}
