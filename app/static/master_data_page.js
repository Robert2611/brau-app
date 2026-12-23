// The page "Stammdaten": one list each for hops, malts and yeasts.

import { request } from "./api.js";
import { anyUnsaved, formatNumber } from "./fields.js";
import { message } from "./messages.js";
import "./save_state.js";
import { saver } from "./saver.js";
import { repeat } from "./vendor/lit-html/directives/repeat.js";
import { html, nothing, render } from "./vendor/lit-html/lit-html.js";

const YEAST_TYPES = [["top", "obergärig"], ["bottom", "untergärig"]];

// Everything that differs between the lists.
const KINDS = {
  hops: {
    title: "Hopfen",
    add: "Neue Hopfensorte",
    column: "Alphasäure",
    detail: (path, row) => html`<number-field label="Alphasäure" unit="%" max="100" field="default_alpha_pct" .path=${path} .value=${row.default_alpha_pct}></number-field>`,
    text: (row) => (row.default_alpha_pct === null ? "" : `${formatNumber(row.default_alpha_pct)} %`),
  },
  malts: {
    title: "Malz",
    add: "Neue Malzsorte",
    column: "Farbe",
    detail: (path, row) => html`<number-field label="Farbe" unit="EBC" max="5000" field="color_ebc" .path=${path} .value=${row.color_ebc}></number-field>`,
    text: (row) => (row.color_ebc === null ? "" : `${formatNumber(row.color_ebc)} EBC`),
  },
  yeasts: {
    title: "Hefe",
    add: "Neuer Hefestamm",
    column: "Typ",
    detail: (path, row) => html`<choice-field label="Typ" field="type" .choices=${YEAST_TYPES} .path=${path} .value=${row.type}></choice-field>`,
    text: (row) => YEAST_TYPES.find(([value]) => value === row.type)?.[1] ?? "",
  },
};

export const MASTER_DATA_KINDS = Object.keys(KINDS);

// Shows the page and returns a function that ends it.
export function showMasterDataPage(root, name) {
  const kind = KINDS[name];
  const key = `api/${name}#new`;
  let stale = false; // loaded while changes were on their way
  let rows = null; // null until loaded
  let loadError = null;
  let addError = null;
  let showArchived = false;
  let active = true;

  const newInput = () => root.querySelector("#new-name");
  const pathOf = (row) => `api/${name}/${row.id}`;
  const replaceRow = (row) => {
    rows = rows?.map((other) => (other.id === row.id ? row : other)) ?? null;
    draw();
  };

  async function load() {
    const changes = saver.changes;
    let loaded;
    try {
      loaded = await request("GET", `api/${name}`);
    } catch (error) {
      loadError = error;
      draw();
      return;
    }
    // changes since then are newer than what was loaded
    stale = changes !== saver.changes || saver.state !== "saved" || anyUnsaved();
    if (stale && rows !== null) return;
    rows = loaded.sort((a, b) => a.name.localeCompare(b.name, "de"));
    loadError = null;
    draw();
  }

  // Leaving the field for the new name creates the entry, like leaving any
  // other field saves it. The button and Enter only do it sooner.
  function create(event) {
    event.preventDefault();
    const input = newInput();
    const text = input.value.trim();
    if (text === "" || input.readOnly) return;
    input.readOnly = true; // keeps the name visible until it is saved
    setAddError(null);
    saver.save({
      key: `${key}-${saver.changes}`, // never replaces another new entry
      method: "POST",
      path: `api/${name}`,
      body: { name: text },
      onDone: (row) => {
        if (!active) return;
        const focused = document.activeElement;
        const stayed = focused === input || focused === document.body || focused?.closest("#new-form");
        input.value = "";
        input.readOnly = false;
        // on top, next to where it was entered; sorted when the page is loaded again
        rows = [row, ...(rows ?? [])];
        draw();
        if (stayed) root.querySelector(`[data-id="${row.id}"] .detail :is(input, select)`)?.focus();
      },
      onError: (error) => {
        if (!active) return;
        input.readOnly = false;
        setAddError(message(error));
        // perhaps it was created, and only the answer got lost
        load();
      },
    });
  }

  function setAddError(text) {
    addError = text;
    saver.setInvalid(key, Boolean(text));
    draw();
  }

  function setArchived(row, archived) {
    const path = pathOf(row);
    saver.save({
      key: `${path}#archived`,
      method: "PATCH",
      path,
      body: { archived },
      onDone: (saved) => active && replaceRow(saved),
      onError: () => active && load(),
    });
  }

  const rowTemplate = (row) => html`
    <li data-id=${row.id} @saved=${(event) => replaceRow(event.detail)}>
      <text-field class="name" label="Name" field="name" required .path=${pathOf(row)} .value=${row.name}></text-field>
      <div class="detail">${kind.detail(pathOf(row), row)}</div>
      <button @click=${() => setArchived(row, true)} aria-label="${row.name} archivieren">Archivieren</button>
    </li>
  `;

  const archivedTemplate = (row) => html`
    <li data-id=${row.id}>
      <span class="name">${row.name}</span>
      <span class="detail">${kind.text(row)}</span>
      <button @click=${() => setArchived(row, false)} aria-label="${row.name} zurückholen">Zurückholen</button>
    </li>
  `;

  function listTemplate() {
    if (loadError && rows === null) {
      return html`<p class="error" role="alert">${message(loadError)}</p><button @click=${load}>Erneut versuchen</button>`;
    }
    if (rows === null) return html`<p class="empty">Lädt …</p>`;
    const current = rows.filter((row) => !row.archived);
    const archived = rows.filter((row) => row.archived);
    return html`
      ${current.length > 0
        ? html`<div class="columns" aria-hidden="true"><span class="name">Name</span><span class="detail">${kind.column}</span></div>`
        : html`<p class="empty">Noch keine Einträge.</p>`}
      <ul class="rows" aria-label=${kind.title}>${repeat(current, (row) => row.id, rowTemplate)}</ul>
      ${archived.length > 0
        ? html`<button class="toggle" aria-expanded=${showArchived} @click=${() => { showArchived = !showArchived; draw(); }}>
            ${showArchived ? "Archivierte ausblenden" : `Archivierte anzeigen (${archived.length})`}
          </button>`
        : nothing}
      ${archived.length > 0 && showArchived
        ? html`<ul class="rows archived" aria-label="Archiviert">${repeat(archived, (row) => row.id, archivedTemplate)}</ul>`
        : nothing}
    `;
  }

  function draw() {
    if (!active) return;
    render(
      html`
        <header>
          <a class="button" href="#/">‹ Sude</a>
          <h1>Stammdaten</h1>
          <save-state></save-state>
        </header>
        <nav class="tabs" aria-label="Stammdaten">
          ${Object.entries(KINDS).map(([other, { title }]) => html`<a href="#/master-data/${other}" aria-current=${other === name ? "page" : nothing}>${title}</a>`)}
        </nav>
        <form id="new-form" @submit=${create}>
          <input id="new-name" type="text" maxlength="100" autocomplete="off" placeholder=${kind.add} aria-label=${kind.add}
            aria-invalid=${Boolean(addError)} aria-describedby="new-error" @change=${create}>
          <button>+ Anlegen</button>
          <span id="new-error" class="error">${addError ?? ""}</span>
        </form>
        ${listTemplate()}
      `,
      root,
    );
  }

  function onVisible() {
    if (document.visibilityState === "visible") load();
  }

  function onSaved() {
    if (stale && saver.state === "saved" && !anyUnsaved()) load();
  }

  document.addEventListener("visibilitychange", onVisible);
  saver.addEventListener("change", onSaved);
  draw();
  load();
  return () => {
    active = false;
    saver.setInvalid(key, false);
    document.removeEventListener("visibilitychange", onVisible);
    saver.removeEventListener("change", onSaved);
  };
}
