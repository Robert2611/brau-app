// <save-state>: shows whether everything is saved.

import { saver } from "./saver.js";

const TEXTS = {
  saved: "gespeichert",
  saving: "speichert …",
  failed: "nicht gespeichert – neuer Versuch läuft",
  invalid: "nicht gespeichert – bitte Eingabe prüfen",
};

class SaveState extends HTMLElement {
  #show = () => {
    if (this.dataset.state === saver.state) return;
    this.dataset.state = saver.state;
    this.textContent = TEXTS[saver.state];
  };

  connectedCallback() {
    this.setAttribute("role", "status");
    saver.addEventListener("change", this.#show);
    this.#show();
  }

  disconnectedCallback() {
    saver.removeEventListener("change", this.#show);
  }
}

customElements.define("save-state", SaveState);
