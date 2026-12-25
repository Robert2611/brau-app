// The page of one batch: the head and the five areas.

import { boilTemplate } from "./boil_area.js";
import { copyBrew } from "./copy_brew.js";
import { fermentationTemplate } from "./fermentation_area.js";
import { formatDate, today } from "./fields.js";
import { keepFresh } from "./fresh_data.js";
import { labelsTemplate } from "./labels_area.js";
import { mashTemplate } from "./mash_area.js";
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
  labels: "Etiketten",
};

export const AREAS = Object.keys(TITLES);

// The rows of a batch: key in its data -> part of the address
const ROW_PATHS = { malts: "malts", hops: "hops", mash_steps: "mash-steps" };

// The area for today: planning before the brew day, the end after it.
function areaOfToday(brew) {
  if (brew.brew_date === null || brew.brew_date > today()) return "plan";
  return brew.brew_date === today() ? "mash" : "fermentation";
}

const STATUS = [["open", "offen"], ["done", "abgeschlossen"]];

// Shows the page. area: one of AREAS, or null for the one that fits today.
// Returns {id, show(area), end()}.
//
// The page keeps the batch in memory with everything that was entered, saved or
// not, so all areas show the same values, also without a connection.
export function showBrewPage(root, id, area) {
  const path = `api/brews/${id}`;
  let active = true;
  let brew = null; // null until loaded
  let varieties = null; // {hops, malts, yeasts}
  let error = null;
  let copying = false;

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
      area ??= areaOfToday(brew);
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

  // Puts values into the part of the batch that belongs to the address.
  function apply(target, values) {
    if (!active || brew === null) return;
    const [part, partId] = target.slice(path.length + 1).split("/");
    const key = Object.keys(ROW_PATHS).find((other) => ROW_PATHS[other] === part);
    if (target === path) brew = { ...brew, ...values };
    else if (part === "measurements") {
      brew = { ...brew, measurements: { ...brew.measurements, [partId]: { ...brew.measurements[partId], ...values } } };
    } else if (key) brew = { ...brew, [key]: brew[key].map((row) => (String(row.id) === partId ? { ...row, ...values } : row)) };
    error = null;
    draw();
  }

  const isPart = (change) => change.method === "PATCH" && (change.path === path || change.path.startsWith(`${path}/`));

  function onQueued({ detail: change }) {
    if (isPart(change)) apply(change.path, change.body);
  }

  function onAnswer({ detail: { change, answer } }) {
    if (!isPart(change)) return;
    // newer input for a field is still on its way
    apply(change.path, Object.fromEntries(Object.entries(answer).filter(([field]) => !saver.has(`${change.path}#${field}`))));
  }

  function onVariety({ detail: { kind, row } }) {
    if (varieties === null || varieties[kind].some((other) => other.id === row.id)) return;
    varieties = { ...varieties, [kind]: [...varieties[kind], row] };
    draw();
  }

  const page = {
    path,
    measurementPath: (point) => `${path}/measurements/${point}`,

    // Saves a value that doesn't come from one of the fields.
    set(target, field, value) {
      saver.save({
        key: `${target}#${field}`,
        method: "PATCH",
        path: target,
        body: { [field]: value },
        onError: (problem) => alert(`Nicht gespeichert: ${message(problem)}`),
      });
    },

    rowPath: (key, row) => `${path}/${ROW_PATHS[key]}/${row.id}`,

    // [id, name] of what can be chosen: archived entries only where they are in use.
    // Hops of this batch come first, the last one on top.
    choices(kind, chosen) {
      const used = kind === "hops" ? brew.hops.map((row) => row.hop_id) : [];
      return varieties[kind]
        .filter((row) => !row.archived || row.id === chosen)
        .sort((a, b) => used.lastIndexOf(b.id) - used.lastIndexOf(a.id) || a.name.localeCompare(b.name, "de"))
        .map((row) => [row.id, row.name]);
    },

    nameOf: (kind, chosen) => varieties[kind].find((row) => row.id === chosen)?.name,

    addRow(key, button) {
      saver.save({
        key: `${path}#new-${saver.changes}`, // never replaces another new row
        method: "POST",
        path: `${path}/${ROW_PATHS[key]}`,
        body: {},
        onDone: (row) => {
          const stayed = document.activeElement === button || document.activeElement === document.body;
          setRows(key, [...brew[key], row]);
          if (active && stayed) root.querySelector(`[data-row="${key}-${row.id}"] :is(input, select)`)?.focus();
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

  function copy() {
    copying = true;
    draw();
    copyBrew(id, {
      onDone: (created) => {
        if (active) location.hash = `#/brews/${created.id}`;
      },
      onError: (problem) => {
        copying = false;
        fail(problem);
      },
    });
  }

  function areaTemplate() {
    if (area === "plan") return planTemplate(brew, page);
    if (area === "mash") return mashTemplate(brew, page);
    if (area === "boil") return boilTemplate(brew, page);
    if (area === "labels") return labelsTemplate(brew, page);
    return fermentationTemplate(brew, page);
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
      ${areaTemplate()}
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
          ${brew?.archived ? html`<span class="archive-mark">archiviert</span>` : nothing}
          <save-state></save-state>
          ${brew ? html`<choice-field class="status" label="Status" field="status" required .choices=${STATUS} .path=${path} .value=${brew.status}></choice-field>
            <button ?disabled=${copying} @click=${copy}>Kopieren</button>
            <button @click=${() => page.set(path, "archived", !brew.archived)}>${brew.archived ? "Zurückholen" : "Archivieren"}</button>` : nothing}
        </header>
        ${error ? html`<p class="error" role="alert">${message(error)}</p>` : nothing}
        ${contentTemplate()}
      `,
      root,
    );
  }

  const listeners = { queued: onQueued, answer: onAnswer, variety: onVariety };
  for (const [name, listener] of Object.entries(listeners)) saver.addEventListener(name, listener);
  draw();
  return {
    id,
    show(other) {
      area = other ?? (brew && areaOfToday(brew));
      draw();
    },
    end() {
      active = false;
      data.end();
      for (const [name, listener] of Object.entries(listeners)) saver.removeEventListener(name, listener);
    },
  };
}
