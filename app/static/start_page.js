// The start page: the list of batches.

import { copyBrew } from "./copy_brew.js";
import { formatDate } from "./fields.js";
import { keepFresh } from "./fresh_data.js";
import { startLastBackup } from "./last_backup.js";
import { message } from "./messages.js";
import "./save_state.js";
import { saver } from "./saver.js";
import { repeat } from "./vendor/lit-html/directives/repeat.js";
import { html, nothing, render } from "./vendor/lit-html/lit-html.js";

export const NEW_BREW_NAME = "Neuer Sud";

const FILTERS = {
  current: "Offen und abgeschlossen",
  open: "Offen",
  done: "Abgeschlossen",
  archived: "Archiviert",
};

// They stay when the user looks at a batch and comes back.
let search = "";
let filter = "current";

// Every word has to be in the name or the brew date, like "helles 2026".
function matches(brew) {
  const text = `${brew.name} ${brew.brew_date === null ? "" : formatDate(brew.brew_date)}`.toLowerCase();
  return search.toLowerCase().split(/\s+/).every((word) => text.includes(word));
}

export function showStartPage(root) {
  let active = true;
  let brews = null; // null until loaded
  let error = null;
  let creating = false;

  const data = keepFresh(
    (get) => get("api/brews"),
    (loaded) => {
      brews = loaded;
      error = null;
      draw();
    },
    (problem) => {
      error = problem;
      draw();
    },
  );

  function create() {
    creating = true;
    draw();
    saver.save({
      key: `api/brews#new-${saver.changes}`,
      method: "POST",
      path: "api/brews",
      body: { name: NEW_BREW_NAME },
      onDone: (brew) => {
        if (active) location.hash = `#/brews/${brew.id}`;
      },
      onError: (problem) => {
        creating = false;
        error = problem;
        draw();
      },
    });
  }

  function copy(brew) {
    creating = true;
    draw();
    copyBrew(brew.id, {
      onDone: (created) => {
        if (active) location.hash = `#/brews/${created.id}`;
      },
      onError: (problem) => {
        creating = false;
        error = problem;
        draw();
      },
    });
  }

  function restore(brew) {
    const change = (archived) => {
      brews = brews.map((other) => (other.id === brew.id ? { ...other, archived } : other));
      draw();
    };
    change(false);
    saver.save({
      key: `api/brews/${brew.id}#archived`,
      method: "PATCH",
      path: `api/brews/${brew.id}`,
      body: { archived: false },
      onError: (problem) => {
        error = problem;
        change(true);
      },
    });
  }

  const brewTemplate = (brew) => html`
    <li>
      <a href="#/brews/${brew.id}">
        <span class="name">${brew.name}</span>
        <span class="day">${brew.brew_date === null ? "noch kein Brautag" : `Brautag ${formatDate(brew.brew_date)}`}</span>
      </a>
      ${brew.archived
        ? html`<button aria-label="${brew.name} zurückholen" @click=${() => restore(brew)}>Zurückholen</button>`
        : html`<button aria-label="${brew.name} kopieren" ?disabled=${creating} @click=${() => copy(brew)}>Kopieren</button>`}
    </li>
  `;

  function listTemplate(title, some) {
    if (some.length === 0) return nothing;
    return html`<h2>${title}</h2><ul class="brews" aria-label=${title}>${repeat(some, (brew) => brew.id, brewTemplate)}</ul>`;
  }

  function contentTemplate() {
    if (brews === null) return error ? html`<button class="toggle" @click=${data.load}>Erneut versuchen</button>` : html`<p class="empty">Lädt …</p>`;
    if (brews.length === 0) return html`<p class="empty">Noch keine Sude.</p>`;
    const found = brews.filter((brew) => brew.archived === (filter === "archived") && matches(brew));
    const withStatus = (status) => found.filter((brew) => brew.status === status);
    const lists = {
      current: [["Offen", withStatus("open")], ["Abgeschlossen", withStatus("done")]],
      open: [["Offen", withStatus("open")]],
      done: [["Abgeschlossen", withStatus("done")]],
      archived: [["Archiviert", found]],
    }[filter];
    return html`
      <div class="search">
        <input type="search" placeholder="Suche nach Name oder Brautag" aria-label="Suche" autocomplete="off" .value=${search}
          @input=${(event) => { search = event.target.value; draw(); }}>
        <select aria-label="Filter" @change=${(event) => { filter = event.target.value; draw(); }}>
          ${Object.entries(FILTERS).map(([value, text]) => html`<option value=${value} ?selected=${value === filter}>${text}</option>`)}
        </select>
      </div>
      ${lists.every(([, some]) => some.length === 0) ? html`<p class="empty">Keine Sude gefunden.</p>` : lists.map(([title, some]) => listTemplate(title, some))}
    `;
  }

  function draw() {
    if (!active) return;
    render(
      html`
        <header>
          <h1>Sude</h1>
          <save-state class="problems-only"></save-state>
          <nav>
            <a class="button" href="#/statistics">Statistik</a>
            <a class="button" href="#/master-data/hops">Stammdaten</a>
            <a class="button" href="#/import">Import</a>
            <button class="primary" ?disabled=${creating} @click=${create}>+ Neuer Sud</button>
          </nav>
        </header>
        ${error ? html`<p class="error" role="alert">${message(error)}</p>` : nothing}
        ${contentTemplate()}
        <footer id="last-backup" hidden></footer>
      `,
      root,
    );
  }

  draw();
  const endLastBackup = startLastBackup(root.querySelector("#last-backup"));
  return () => {
    active = false;
    data.end();
    endLastBackup();
  };
}
