// Input fields that save themselves when they are left.
//
//   <text-field label="Name" .path=${"api/hops/1"} field="name" .value=${row.name} required></text-field>
//   <number-field label="Alphasäure" unit="%" max="100" …></number-field>
//   <choice-field label="Typ" .choices=${[["top", "obergärig"]]} …></choice-field>
//
// A saved field sends "saved" with the answer of the backend (event.detail).

import { message } from "./messages.js";
import { saver } from "./saver.js";

let count = 0;

class SavingField extends HTMLElement {
  path = "";
  #value = null; // what the backend has or is about to get
  #saved = null; // what the backend has
  #error;
  input;

  connectedCallback() {
    if (this.input) return;
    this.input = this.createInput();
    this.input.setAttribute("aria-label", this.getAttribute("label"));
    this.input.addEventListener("change", () => this.#commit());
    this.#error = document.createElement("span");
    this.#error.className = "error";
    this.#error.id = `field-error-${(count += 1)}`;
    this.append(this.input);
    if (this.hasAttribute("unit")) {
      const unit = document.createElement("span");
      unit.className = "unit";
      unit.textContent = this.getAttribute("unit");
      this.append(unit);
    }
    this.append(this.#error);
    this.input.value = this.format(this.#value);
  }

  get value() {
    return this.#value;
  }

  // Setting the value from outside never overwrites input that isn't saved.
  set value(value) {
    if (this.unsaved) return;
    this.#value = this.#saved = value;
    if (this.input) this.input.value = this.format(value);
  }

  get #key() {
    return `${this.path}#${this.getAttribute("field")}`;
  }

  get unsaved() {
    return Boolean(this.input) && (this.input.value !== this.format(this.#value) || saver.has(this.#key));
  }

  #commit() {
    const key = this.#key;
    const { value, error } = this.parse(this.input.value);
    this.#showError(error);
    saver.setInvalid(key, Boolean(error));
    if (error) return;
    this.input.value = this.format(value);
    if (value === this.#value) return;
    this.#value = value;
    saver.save({
      key,
      method: "PATCH",
      path: this.path,
      body: { [this.getAttribute("field")]: value },
      onDone: (row) => {
        this.#saved = row[this.getAttribute("field")];
        this.value = this.#saved;
        this.dispatchEvent(new CustomEvent("saved", { detail: row, bubbles: true }));
      },
      onError: (problem) => {
        // a newer value is on its way
        if (this.#value !== value) return;
        // the input stays, but entering it again sends it again
        this.#value = this.#saved;
        this.#showError(message(problem));
        saver.setInvalid(key, true);
      },
    });
  }

  #showError(text = "") {
    this.#error.textContent = text;
    this.input.setAttribute("aria-invalid", String(Boolean(text)));
    if (text) this.input.setAttribute("aria-describedby", this.#error.id);
    else this.input.removeAttribute("aria-describedby");
  }

  disconnectedCallback() {
    // the input is gone, so nobody can correct it any more
    if (!this.isConnected) saver.setInvalid(this.#key, false);
  }
}

class TextField extends SavingField {
  createInput() {
    const input = document.createElement("input");
    input.type = "text";
    input.maxLength = 100;
    input.autocomplete = "off";
    return input;
  }

  format(value) {
    return value ?? "";
  }

  parse(text) {
    const value = text.trim();
    if (value === "" && this.hasAttribute("required")) return { error: "Bitte etwas eingeben." };
    return { value: value === "" ? null : value };
  }
}

export function formatNumber(value) {
  return value === null || value === undefined ? "" : String(value).replace(".", ",");
}

// A number with comma or point, null for an empty text, undefined for anything else.
export function parseNumber(text) {
  const trimmed = text.trim();
  if (trimmed === "") return null;
  return /^(\d+([.,]\d*)?|[.,]\d+)$/.test(trimmed) ? Number(trimmed.replace(",", ".")) : undefined;
}

class NumberField extends SavingField {
  createInput() {
    const input = document.createElement("input");
    // not type=number: it refuses the comma or the point, depending on the browser
    input.type = "text";
    input.inputMode = "decimal";
    input.autocomplete = "off";
    return input;
  }

  format(value) {
    return formatNumber(value);
  }

  parse(text) {
    const value = parseNumber(text);
    if (value === undefined) return { error: "Bitte eine Zahl eingeben." };
    const max = Number(this.getAttribute("max") ?? Infinity);
    if (value > max) return { error: `Höchstens ${formatNumber(max)}.` };
    return { value };
  }
}

class ChoiceField extends SavingField {
  choices = []; // [value, text]

  createInput() {
    const select = document.createElement("select");
    for (const [value, text] of [["", "–"], ...this.choices]) select.add(new Option(text, value));
    return select;
  }

  format(value) {
    return value ?? "";
  }

  parse(text) {
    return { value: text === "" ? null : text };
  }
}

customElements.define("text-field", TextField);
customElements.define("number-field", NumberField);
customElements.define("choice-field", ChoiceField);

// Whether any field on the page holds input that isn't saved.
export function anyUnsaved() {
  return [...document.querySelectorAll("text-field, number-field, choice-field")].some((field) => field.unsaved);
}

// Keeps the field in use visible when the on-screen keyboard opens.
visualViewport?.addEventListener("resize", () => {
  const active = document.activeElement;
  if (active?.matches("input, select, textarea")) active.scrollIntoView({ block: "nearest" });
});
