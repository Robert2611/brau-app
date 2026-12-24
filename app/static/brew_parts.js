// Building blocks that several areas of a batch use.

import { bitterness } from "./calculations.js";
import { formatNumber } from "./fields.js";
import { repeat } from "./vendor/lit-html/directives/repeat.js";
import { html } from "./vendor/lit-html/lit-html.js";

const HOP_TYPES = [
  ["first_wort", "Vorderwürze"],
  ["boil", "Kochhopfen"],
  ["whirlpool", "Whirlpool"],
  ["dry_hop", "Dry Hop"],
];

// A calculated value. Its line is always there, so nothing moves when the value appears.
export const result = (label, text) => html`<p class="result" aria-label=${label}>${label}: <strong>${text ?? "–"}</strong></p>`;

export const rounded = (value, digits) => formatNumber(value.toFixed(digits));

function bitternessText(brew) {
  const value = bitterness(brew);
  return value && `${rounded(value.ibu, 0)} IBU${value.planned ? " (geplant)" : ""}`;
}

// brew: the data of the batch; page: see brew_page.js
export function brewParts(brew, page) {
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
        <li class=${key === "hops" ? "hop" : ""} data-row="${key}-${row.id}">
          ${template(row, index, html`
            <button class="remove" aria-label="${name(row, index)} entfernen" @click=${() => page.removeRow(key, row, name(row, index))}>×</button>
          `)}
        </li>
      `)}
    </ul>
    <button @click=${(event) => page.addRow(key, event.currentTarget)}>${add}</button>
  `;

  const hops = () => html`${rows("hops", "Hopfen", "+ Hopfen", (row) => page.nameOf("hops", row.hop_id) ?? "Hopfen", (row, _index, remove) => html`
    ${variety("hops", "Hopfensorte", "hop_id", row, page.rowPath("hops", row))}
    <choice-field label="Art" field="type" required .choices=${HOP_TYPES} .path=${page.rowPath("hops", row)} .value=${row.type}></choice-field>
    ${remove}
    <span class="break"></span>
    ${rowNumber("hops", row, "Menge", "amount_g", "g", 100000)}
    ${rowNumber("hops", row, "Alphasäure", "alpha_pct", "% α", 100)}
    ${rowNumber("hops", row, "Zeit", "time_min", "min", 100000)}
  `)}
  ${result("Bittere", bitternessText(brew))}`;

  const water = () => html`
    <div class="fields">
      ${labelled("Hauptguss", number("Hauptguss", "main_water_l", "l", 10000))}
      ${labelled("Nachguss", number("Nachguss", "sparge_water_l", "l", 10000))}
    </div>
  `;

  // The values of a measuring point
  const measurement = (point) => {
    const value = (label, field, unit, max) =>
      labelled(label, html`
        <number-field label=${label} unit=${unit} max=${max} field=${field} .path=${page.measurementPath(point)}
          .value=${brew.measurements[point][field]}></number-field>
      `);
    return html`
      <div class="fields">
        ${value("Würze", "plato", "°P", 100)}
        ${value("Würze optisch", "plato_optical", "°P", 100)}
        ${value("Volumen", "volume_l", "l", 10000)}
      </div>
    `;
  };

  const yeast = () => html`
    <div class="single">
      ${variety("yeasts", "Hefe", "yeast_id", brew, path)}
      ${number("Hefemenge", "yeast_g", "g", 100000)}
      <span class="gap"></span>
    </div>
  `;

  const notes = () => html`<notes-field label="Notizen" field="notes" .path=${path} .value=${brew.notes}></notes-field>`;

  return { number, labelled, variety, rowNumber, rows, hops, water, measurement, yeast, notes };
}
