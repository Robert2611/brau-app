// The page of one batch: the head and the four areas.

import { formatDate } from "./fields.js";
import { keepFresh } from "./fresh_data.js";
import { message } from "./messages.js";
import { planTemplate } from "./plan_area.js";
import "./save_state.js";
import { saver } from "./saver.js";
import { NEW_BREW_NAME } from "./start_page.js";
import { html, nothing, render } from "./vendor/lit-html/lit-html.js";

const TITLES = {
  plan: "Planen",
  mash: "Maischen",
  boil: "Kochen",
  fermentation: "Gärung/Abfüllung",
};

export const AREAS = Object.keys(TITLES);

// The rows of a batch: key in its data -> part of the address
const ROW_PATHS = { malts: "malts", hops: "hops", mash_steps: "mash-steps" };

// Shows the page and returns a function that ends it.
export function showBrewPage(root, id, area) {
  const path = `api/brews/${id}`;
  let active = true;
  let brew = null; // null until loaded
  let varieties = null; // {hops, malts, yeasts}
  let error = null;

  const data = keepFresh(
    async (get) => {
      // the batch first, so that the lists hold everything it uses
      const loaded = await get(path);
      const [hops, malts, yeasts] = await Promise.all([get("api/hops"), get("api/malts"), get("api/yeasts")]);
      return { loaded, lists: { hops, malts, yeasts } };
    },
    ({ loaded, lists }) => {
      const first = brew === null;
      brew = loaded;
      varieties = lists;
      error = null;
      draw();
      // a new batch gets its name first
      if (first && area === "plan" && brew.name.replace(/ \(\d+\)$/, "") === NEW_BREW_NAME) {
        root.querySelector('[field="name"] input').select();
      }
    },
    (problem) => {
      error = problem;
      draw();
    },
  );

  const setRows = (key, rows) => {
    if (!active) return;
    brew = { ...brew, [key]: rows };
    error = null;
    draw();
  };

  const page = {
    path,
    rowPath: (key, row) => `${path}/${ROW_PATHS[key]}/${row.id}`,

    // [id, name] of what can be chosen: archived entries only where they are in use
    choices: (kind, chosen) =>
      varieties[kind]
        .filter((row) => !row.archived || row.id === chosen)
        .sort((a, b) => a.name.localeCompare(b.name, "de"))
        .map((row) => [row.id, row.name]),

    nameOf: (kind, chosen) => varieties[kind].find((row) => row.id === chosen)?.name,

    onRowSaved(key, event) {
      event.stopPropagation(); // it isn't a field of the batch
      setRows(key, brew[key].map((row) => (row.id === event.detail.id ? event.detail : row)));
    },

    addRow(key, button) {
      saver.save({
        key: `${path}#new-${saver.changes}`, // never replaces another new row
        method: "POST",
        path: `${path}/${ROW_PATHS[key]}`,
        body: {},
        onDone: (row) => {
          const stayed = document.activeElement === button || document.activeElement === document.body;
          setRows(key, [...brew[key], row]);
          if (active && stayed) root.querySelector(`[data-row="${key}-${row.id}"] :is(input, select)`).focus();
        },
        onError: fail,
      });
    },

    removeRow(key, row, text) {
      if (!confirm(`${text} entfernen?`)) return;
      const rowPath = page.rowPath(key, row);
      saver.save({
        key: `${rowPath}#removed`,
        method: "DELETE",
        path: rowPath,
        onDone: () => setRows(key, brew[key].filter((other) => other.id !== row.id)),
        onError: (problem) => {
          // removed already, perhaps by a first try whose answer got lost
          if (problem.code === "not_found") setRows(key, brew[key].filter((other) => other.id !== row.id));
          else fail(problem);
        },
      });
    },
  };

  function fail(problem) {
    error = problem;
    draw();
  }

  function onSaved(event) {
    brew = { ...brew, ...event.detail };
    error = null;
    draw();
  }

  function onCreated({ detail: { kind, row } }) {
    if (!varieties[kind].some((other) => other.id === row.id)) varieties[kind] = [...varieties[kind], row];
    draw();
  }

  function contentTemplate() {
    if (brew === null) {
      if (error === null) return html`<p class="empty">Lädt …</p>`;
      return error.code === "not_found" ? nothing : html`<button class="toggle" @click=${data.load}>Erneut versuchen</button>`;
    }
    return html`
      <nav class="tabs" aria-label="Bereiche">
        ${AREAS.map((other) => html`<a href="#/brews/${id}/${other}" aria-current=${other === area ? "page" : nothing}>${TITLES[other]}</a>`)}
      </nav>
      <div @saved=${onSaved} @created=${onCreated}>
        ${area === "plan" ? planTemplate(brew, page) : html`<p class="empty">Dieser Bereich kommt mit einer der nächsten Versionen.</p>`}
      </div>
    `;
  }

  function draw() {
    if (!active) return;
    render(
      html`
        <header>
          <a class="button" href="#/">‹ Sude</a>
          <h1>${brew?.name ?? "Sud"}</h1>
          ${brew?.brew_date ? html`<span class="brew-day">Brautag ${formatDate(brew.brew_date)}</span>` : nothing}
          <save-state></save-state>
        </header>
        ${error ? html`<p class="error" role="alert">${message(error)}</p>` : nothing}
        ${contentTemplate()}
      `,
      root,
    );
  }

  draw();
  return () => {
    active = false;
    data.end();
  };
}
