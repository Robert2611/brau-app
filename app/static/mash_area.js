// The area "Maischen" of a batch: measured temperatures, durations and times.

import { brewParts } from "./brew_parts.js";
import { formatNumber, now, today } from "./fields.js";
import { repeat } from "./vendor/lit-html/directives/repeat.js";
import { html, nothing } from "./vendor/lit-html/lit-html.js";

const planned = (value, unit) => (value === null ? "–" : `${formatNumber(value)} ${unit}`);

// brew: the data of the batch; page: see brew_page.js
export function mashTemplate(brew, page) {
  const { path } = page;
  const { number, rowNumber, water } = brewParts(brew, page);
  const day = brew.brew_date ?? today();

  const time = (label, field, target, owner, near = {}) => html`
    <time-field label=${label} field=${field} .path=${target} .day=${day} .after=${near.after ?? null} .before=${near.before ?? null}
      .value=${owner[field]}></time-field>
  `;

  const stepTemplate = (step, index) => {
    const target = page.rowPath("mash_steps", step);
    const name = `${index + 1}. Rast`;
    return html`
      <li data-row="mash_steps-${step.id}">
        <span class="step">${name}</span>
        <span class="planned">${planned(step.planned_temp_c, "°C")}, ${planned(step.planned_min, "min")}</span>
        ${rowNumber("mash_steps", step, "Temperatur gemessen", "measured_temp_c", "°C", 110)}
        ${rowNumber("mash_steps", step, "Dauer gemessen", "measured_min", "min", 100000)}
        <span class="times">
          ${step.started_at === null
            ? html`<button aria-label="Start ${name}" @click=${() => page.set(target, "started_at", now())}>Start</button>`
            : time("Beginn", "started_at", target, step, { before: step.ended_at })}
          ${step.started_at === null && step.ended_at === null ? nothing : html`<span>bis</span>`}
          ${step.ended_at !== null
            ? time("Ende", "ended_at", target, step, { after: step.started_at })
            : step.started_at === null
              ? nothing
              : html`<button aria-label="Ende ${name}" @click=${() => page.set(target, "ended_at", now())}>Ende</button>`}
        </span>
      </li>
    `;
  };

  return html`
    <div class="area mash">
      <div class="heads" aria-hidden="true"><span class="step"></span><span class="planned">geplant</span><span>gemessen</span></div>
      <div class="mash-in">
        <span class="step">Einmaischen</span>
        <span class="planned">${planned(brew.mash_in_planned_c, "°C")}</span>
        ${number("Einmaischen gemessen", "mash_in_measured_c", "°C", 110)}
        <span class="no-duration"></span>
        <span class="times">
          ${brew.mash_in_at === null
            ? html`<button aria-label="Eingemaischt" @click=${() => page.set(path, "mash_in_at", now())}>Eingemaischt</button>`
            : time("Eingemaischt um", "mash_in_at", path, brew)}
        </span>
      </div>
      <ul class="steps" aria-label="Rasten">${repeat(brew.mash_steps, (step) => step.id, stepTemplate)}</ul>
      <button @click=${(event) => page.addRow("mash_steps", event.currentTarget)}>+ Rast</button>
      <label class="check">
        <input type="checkbox" .checked=${brew.iodine_ok} @change=${(event) => page.set(path, "iodine_ok", event.target.checked)}>
        Jodprobe in Ordnung
      </label>
      <h2>Wasser</h2>
      ${water()}
    </div>
  `;
}
