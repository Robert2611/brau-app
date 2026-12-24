// The page that compares the batches: averages, their course and a table.

import { rounded } from "./brew_parts.js";
import { attenuation, efficiency, evaporation, lossToBottle, waterInMalt } from "./calculations.js";
import { formatDate } from "./fields.js";
import { keepFresh } from "./fresh_data.js";
import { lineChart } from "./line_chart.js";
import { message } from "./messages.js";
import "./save_state.js";
import { html, nothing, render } from "./vendor/lit-html/lit-html.js";

const METRICS = [
  { key: "efficiency", title: "Sudhausausbeute", unit: "%", digits: 1, calculate: efficiency },
  { key: "evaporation", title: "Verdampfung", unit: "l/h", digits: 1, calculate: evaporation },
  { key: "waterInMalt", title: "Wasser im Malz", unit: "l/kg", digits: 2, calculate: waterInMalt },
  { key: "lossToBottle", title: "Verlust bis zur Flasche", unit: "l", digits: 1, calculate: lossToBottle },
  { key: "attenuation", title: "Vergärungsgrad", unit: "%", digits: 0, calculate: attenuation },
];

const averageOf = (values) => values.reduce((sum, value) => sum + value, 0) / values.length;
const countText = (count) => (count === 1 ? "1 Sud" : `${count} Suden`);

export function showStatisticsPage(root) {
  let active = true;
  let brews = null; // null until loaded; {id, name, brew_date, yeast, values: {key: number or null}}, the newest first
  let error = null;
  let metric = METRICS[0];
  let chosenId = null; // the batch chosen in the chart, null for the newest

  const data = keepFresh(
    (get) => get("api/statistics"),
    (loaded) => {
      brews = loaded
        .map((brew) => ({ ...brew, values: Object.fromEntries(METRICS.map(({ key, calculate }) => [key, calculate(brew)])) }))
        .filter((brew) => Object.values(brew.values).some((value) => value !== null));
      error = null;
      draw();
    },
    (problem) => {
      error = problem;
      draw();
    },
  );

  const withValue = ({ key }) => brews.filter((brew) => brew.values[key] !== null);

  function metricTemplate(other) {
    const values = withValue(other).map((brew) => brew.values[other.key]);
    return html`
      <button aria-pressed=${other === metric} @click=${() => { metric = other; draw(); }}>
        <span class="label">${other.title}</span>
        <span class="value">${values.length === 0 ? "–" : `${rounded(averageOf(values), other.digits)} ${other.unit}`}</span>
        <span class="count">${values.length === 0 ? "keine Werte" : `Ø aus ${countText(values.length)}`}</span>
      </button>
    `;
  }

  function chartTemplate() {
    const { key, title, unit, digits } = metric;
    const shown = withValue(metric).reverse();
    if (shown.length === 0) return html`<p class="empty">Für „${title}“ fehlen noch Messwerte.</p>`;
    const found = shown.findIndex((brew) => brew.id === chosenId);
    const chosen = found === -1 ? shown.length - 1 : found;
    const brew = shown[chosen];
    return html`
      <p class="chosen" aria-live="polite"><strong>${rounded(brew.values[key], digits)} ${unit}</strong> ${brew.name}, ${formatDate(brew.brew_date)}</p>
      ${lineChart({
        label: `Verlauf: ${title} in ${unit}, gestrichelt der Durchschnitt`,
        points: shown.map((other) => ({ value: other.values[key], day: formatDate(other.brew_date) })),
        average: averageOf(shown.map((other) => other.values[key])),
        chosen,
        choose: (index) => { chosenId = shown[index].id; draw(); },
        width: root.clientWidth,
      })}
    `;
  }

  function yeastTemplate() {
    const byYeast = new Map();
    for (const { yeast, values } of brews) {
      if (yeast !== null && values.attenuation !== null) byYeast.set(yeast, [...(byYeast.get(yeast) ?? []), values.attenuation]);
    }
    if (byYeast.size === 0) return nothing;
    const rows = [...byYeast].sort(([a], [b]) => a.localeCompare(b, "de"));
    return html`
      <h2 id="per-yeast">Vergärungsgrad je Hefe</h2>
      <table aria-labelledby="per-yeast">
        <thead><tr><th scope="col">Hefe</th><th scope="col">Durchschnitt</th><th scope="col">Sude</th></tr></thead>
        <tbody>${rows.map(([yeast, values]) => html`<tr><th scope="row">${yeast}</th><td>${rounded(averageOf(values), 0)} %</td><td>${values.length}</td></tr>`)}</tbody>
      </table>
    `;
  }

  function contentTemplate() {
    if (brews === null) return error ? html`<button class="toggle" @click=${data.load}>Erneut versuchen</button>` : html`<p class="empty">Lädt …</p>`;
    if (brews.length === 0) return html`<p class="empty">Noch keine Werte. Hier erscheinen Sude mit Brautag, sobald ihre Messwerte eingetragen sind.</p>`;
    return html`
      <div class="metrics" role="group" aria-label="Kennzahl">${METRICS.map(metricTemplate)}</div>
      <h2>${metric.title}</h2>
      ${chartTemplate()}
      <h2 id="per-brew">Sude</h2>
      <table class="per-brew" aria-labelledby="per-brew">
        <thead><tr><th scope="col">Sud</th>${METRICS.map(({ title, unit }) => html`<th scope="col">${title} (${unit})</th>`)}</tr></thead>
        <tbody>
          ${brews.map((brew) => html`
            <tr @click=${() => { location.hash = `#/brews/${brew.id}`; }}>
              <th scope="row"><a href="#/brews/${brew.id}">${brew.name}<span class="day">${formatDate(brew.brew_date)}</span></a></th>
              ${METRICS.map(({ key, digits }) => html`<td>${brew.values[key] === null ? "–" : rounded(brew.values[key], digits)}</td>`)}
            </tr>
          `)}
        </tbody>
      </table>
      ${yeastTemplate()}
    `;
  }

  function draw() {
    if (!active) return;
    render(
      html`
        <header>
          <a class="button" href="#/">‹ Sude</a>
          <h1>Statistik</h1>
          <save-state class="problems-only"></save-state>
        </header>
        ${error ? html`<p class="error" role="alert">${message(error)}</p>` : nothing}
        ${contentTemplate()}
      `,
      root,
    );
  }

  addEventListener("resize", draw);
  draw();
  return () => {
    active = false;
    data.end();
    removeEventListener("resize", draw);
  };
}
