// The area "Gärung/Abfüllung" of a batch: fermentation, bottling and notes.

import { brewParts, result, rounded } from "./brew_parts.js";
import { alcohol } from "./calculations.js";
import { formatNumber, today } from "./fields.js";
import { html, nothing } from "./vendor/lit-html/lit-html.js";

function alcoholText(brew) {
  const value = alcohol(brew);
  return value && `${rounded(value.total, 1)} % vol${value.sugar ? `, davon ${rounded(value.sugar, 1)} aus dem Zucker` : ""}`;
}

// brew: the data of the batch; page: see brew_page.js
export function fermentationTemplate(brew, page) {
  const { path } = page;
  const { number, labelled, measurement, yeast, notes } = brewParts(brew, page);

  const enterToday = (event) => event.currentTarget.closest(".day-row").querySelector("date-field").enter(today());

  // A date with a button for today while it is empty
  const day = (label, field) =>
    labelled(label, html`
      <div class="day-row">
        <date-field label=${label} field=${field} .path=${path} .value=${brew[field]}></date-field>
        ${brew[field] === null
          ? html`<button aria-label="${label} heute" @click=${enterToday}>Heute</button>`
          : nothing}
      </div>
    `, "day");

  return html`
    <div class="area sides">
      <div>
        <h2>Hefe</h2>
        ${yeast()}
        <h2>Gärung</h2>
        <div class="fields">
          ${day("Gärbeginn", "fermentation_start")}
          ${labelled("Gärtemperatur", number("Gärtemperatur", "fermentation_temp_c", "°C", 110))}
        </div>
        <section aria-label="Nach der Gärung"><h2>Nach der Gärung</h2>${measurement("post_fermentation")}</section>
      </div>
      <div>
        <h2>Abfüllung</h2>
        <div class="fields">
          ${day("Abgefüllt am", "bottled_on")}
          ${labelled(
            brew.planned_volume_l === null ? "Abgefüllt" : `Abgefüllt (geplant ${formatNumber(brew.planned_volume_l)} l)`,
            number("Abgefüllte Menge", "actual_volume_l", "l", 10000),
          )}
          ${labelled("Zucker pro Flasche", number("Zucker pro Flasche", "sugar_g_per_bottle", "g", 100000))}
          ${labelled("Flaschengröße", number("Flaschengröße", "bottle_size_l", "l", 10000))}
        </div>
        ${result("Alkoholgehalt", alcoholText(brew))}
        <h2>Notizen</h2>
        ${notes()}
      </div>
    </div>
  `;
}
