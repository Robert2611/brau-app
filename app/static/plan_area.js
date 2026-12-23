// The area "Planen" of a batch: ingredients, water and mash steps.

import { brewParts } from "./brew_parts.js";
import { html } from "./vendor/lit-html/lit-html.js";

// brew: the data of the batch; page: see brew_page.js
export function planTemplate(brew, page) {
  const { path } = page;

  const { number, labelled, variety, rowNumber, rows, hops, water } = brewParts(brew, page);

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
          ${hops()}
          <h2>Hefe</h2>
          <div class="single">
            ${variety("yeasts", "Hefe", "yeast_id", brew, path)}
            ${number("Hefemenge", "yeast_g", "g", 100000)}
            <span class="gap"></span>
          </div>
        </div>
        <div>
          <h2>Wasser</h2>
          ${water()}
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
