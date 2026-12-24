// The area "Kochen" of a batch: measurements before and after, boil and hops.

import { brewParts, result, rounded } from "./brew_parts.js";
import { efficiency } from "./calculations.js";
import { now, today } from "./fields.js";
import { html } from "./vendor/lit-html/lit-html.js";

// brew: the data of the batch; page: see brew_page.js
export function boilTemplate(brew, page) {
  const { path } = page;
  const { number, labelled, hops, measurement } = brewParts(brew, page);

  const share = efficiency(brew);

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
      <section aria-label="Nach dem Kochen"><h2>Nach dem Kochen</h2>${measurement("post_boil")}
        ${result("Sudhausausbeute", share === null ? null : `${rounded(share, 1)} %`)}
      </section>
    </div>
  `;
}
