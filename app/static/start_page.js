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

  const brewTemplate = (brew) => html`
    <li>
      <a href="#/brews/${brew.id}">
        <span class="name">${brew.name}</span>
        <span class="day">${brew.brew_date === null ? "noch kein Brautag" : `Brautag ${formatDate(brew.brew_date)}`}</span>
      </a>
      <button aria-label="${brew.name} kopieren" ?disabled=${creating} @click=${() => copy(brew)}>Kopieren</button>
    </li>
  `;

  function listTemplate(title, status) {
    const some = brews.filter((brew) => brew.status === status && !brew.archived);
    if (some.length === 0) return nothing;
    return html`<h2>${title}</h2><ul class="brews" aria-label=${title}>${repeat(some, (brew) => brew.id, brewTemplate)}</ul>`;
  }

  function contentTemplate() {
    if (brews === null) return error ? html`<button class="toggle" @click=${data.load}>Erneut versuchen</button>` : html`<p class="empty">Lädt …</p>`;
    if (brews.length === 0) return html`<p class="empty">Noch keine Sude.</p>`;
    return html`${listTemplate("Offen", "open")}${listTemplate("Abgeschlossen", "done")}`;
  }

  function draw() {
    if (!active) return;
    render(
      html`
        <header>
          <h1>Sude</h1>
          <save-state class="problems-only"></save-state>
          <nav><a class="button" href="#/master-data/hops">Stammdaten</a></nav>
          <button class="primary" ?disabled=${creating} @click=${create}>+ Neuer Sud</button>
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
