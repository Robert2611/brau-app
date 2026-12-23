// The start page: the list of batches.

import { startLastBackup } from "./last_backup.js";
import "./save_state.js";
import { html, render } from "./vendor/lit-html/lit-html.js";

export function showStartPage(root) {
  render(
    html`
      <header>
        <h1>Sude</h1>
        <save-state class="problems-only"></save-state>
        <nav><a class="button" href="#/master-data/hops">Stammdaten</a></nav>
      </header>
      <p class="empty">Noch keine Sude.</p>
      <footer id="last-backup" hidden></footer>
    `,
    root,
  );
  return startLastBackup(root.querySelector("#last-backup"));
}
