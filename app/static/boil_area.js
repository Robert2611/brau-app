// The area "Kochen" of a batch: measurements before and after, boil and hops.

import { brewParts } from "./brew_parts.js";
import { now, today } from "./fields.js";
import { html } from "./vendor/lit-html/lit-html.js";

// brew: the data of the batch; page: see brew_page.js
export function boilTemplate(brew, page) {
  const { path } = page;
  const { number, labelled, hops } = brewParts(brew, page);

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

  return html`
    <div class="area">
      <section aria-label="Vor dem Kochen"><h2>Vor dem Kochen</h2>${measurement("pre_boil")}</section>
      <h2>Kochen</h2>
      <div class="fields">
        ${labelled("Kochdauer", number("Kochdauer", "boil_min", "min", 100000))}
        ${labelled("Kochbeginn", brew.boil_started_at === null
          ? html`<button aria-label="Start Kochen" @click=${() => page.set(path, "boil_started_at", now())}>Start</button>`
          : html`<time-field label="Kochbeginn" field="boil_started_at" .path=${path} .day=${brew.brew_date ?? today()} .value=${brew.boil_started_at}></time-field>`)}
      </div>
      <h2>Hopfen</h2>
      ${hops()}
      <section aria-label="Nach dem Kochen"><h2>Nach dem Kochen</h2>${measurement("post_boil")}</section>
    </div>
  `;
}
