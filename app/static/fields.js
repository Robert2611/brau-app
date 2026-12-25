// Input fields that save themselves when they are left.
//
//   <text-field label="Name" .path=${"api/hops/1"} field="name" .value=${row.name} required></text-field>
//   <number-field label="Alphasäure" unit="%" max="100" …></number-field>
//   <choice-field label="Typ" .choices=${[["top", "obergärig"]]} …></choice-field>
//   <variety-field label="Hopfensorte" kind="hops" .choices=${[[1, "Perle"]]} …></variety-field>
//   <date-field label="Brautag" …></date-field>
//   <time-field label="Ende" .day=${"2027-01-09"} .after=${"2027-01-09T09:30"} …></time-field>
//   <notes-field label="Notizen" …></notes-field>
//
// Texts can have a maxlength and a .placeholder.
//
// A saved field sends "saved" with the answer of the backend (event.detail).

import { request } from "./api.js";
import { message } from "./messages.js";
import { saver } from "./saver.js";

let count = 0;

class SavingField extends HTMLElement {
  path = "";
  #filled = false; // whether a value was ever set
  #value = null; // what the backend has or is about to get
  #saved = null; // what the backend has
  #error;
  #placeholder = "";
  input;

  connectedCallback() {
    if (this.input) return;
    this.input = this.createInput();
    this.input.setAttribute("aria-label", this.getAttribute("label"));
    this.input.addEventListener(this.saveOn, () => this.commit());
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
    this.placeholder = this.#placeholder;
  }

  get placeholder() {
    return this.#placeholder;
  }

  set placeholder(text) {
    this.#placeholder = text;
    if (this.input && text) this.input.placeholder = text;
    else this.input?.removeAttribute("placeholder");
  }

  // Enters a value like the user would, for a button next to the field.
  enter(value) {
    this.input.value = this.format(value);
    this.commit();
  }

  // The event that saves the field.
  get saveOn() {
    return "change";
  }

  get value() {
    return this.#value;
  }

  // Setting the value from outside never overwrites input that isn't saved.
  set value(value) {
    if (this.#filled) {
      // the backend is about to get a newer value
      if (saver.has(this.key)) return;
      if (this.unsaved) {
        this.#value = this.#saved = value;
        return;
      }
    }
    this.#filled = true;
    this.#value = this.#saved = value;
    if (this.input) this.#write(value);
  }

  // Only when it differs: writing moves the cursor and clears a half-typed date.
  #write(value) {
    const text = this.format(value);
    if (this.input.value === text) return;
    this.input.value = text;
    // The user is in the field but hasn't typed yet: typing replaces the new
    // value, like after Tab, instead of being added to it.
    if (document.activeElement === this.input) this.input.select?.();
  }

  get key() {
    return `${this.path}#${this.getAttribute("field")}`;
  }

  get unsaved() {
    return Boolean(this.input) && (this.input.value !== this.format(this.#value) || saver.has(this.key));
  }

  commit() {
    const key = this.key;
    const { value, error } = this.parse(this.input.value);
    this.showError(error);
    saver.setInvalid(key, Boolean(error));
    if (error) return;
    this.#write(value);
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
        if (!this.isConnected) {
          // the page is gone; a removed entry needs no value any more
          if (problem.code !== "not_found") alert(`Nicht gespeichert: ${this.getAttribute("label")}. ${message(problem)}`);
          return;
        }
        this.showError(message(problem));
        saver.setInvalid(key, true);
      },
    });
  }

  showError(text = "") {
    this.#error.textContent = text;
    this.input.setAttribute("aria-invalid", String(Boolean(text)));
    if (text) this.input.setAttribute("aria-describedby", this.#error.id);
    else this.input.removeAttribute("aria-describedby");
  }

  disconnectedCallback() {
    // the input is gone, so nobody can correct it any more
    if (!this.isConnected) saver.setInvalid(this.key, false);
  }
}

class TextField extends SavingField {
  createInput() {
    const input = document.createElement("input");
    input.type = "text";
    input.maxLength = this.getAttribute("maxlength") ?? 100;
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
  #choices = []; // [value, text]

  get choices() {
    return this.#choices;
  }

  set choices(choices) {
    if (JSON.stringify(choices) === JSON.stringify(this.#choices)) return;
    this.#choices = choices;
    if (!this.input) return;
    const chosen = this.input.value;
    this.#fill(this.input);
    this.input.value = chosen;
  }

  // Choices besides the values: nothing chosen, unless the field is required.
  get before() {
    return this.hasAttribute("required") ? [] : [["", "–"]];
  }

  get after() {
    return [];
  }

  #fill(select) {
    select.replaceChildren(...[...this.before, ...this.#choices, ...this.after].map(([value, text]) => new Option(text, value)));
  }

  createInput() {
    const select = document.createElement("select");
    this.#fill(select);
    return select;
  }

  format(value) {
    return String(value ?? "");
  }

  parse(text) {
    return { value: this.#choices.find(([value]) => String(value) === text)?.[0] ?? null };
  }
}

const NEW = "new";

// A choice from the master data (kind: hops, malts or yeasts). A missing entry is
// created here: the last choice turns the list into a field for its name.
// The saver sends "variety" with the new entry, for the page that keeps the lists.
class VarietyField extends ChoiceField {
  #newName;

  connectedCallback() {
    super.connectedCallback();
    if (this.#newName) return;
    this.#newName = document.createElement("input");
    this.#newName.type = "text";
    this.#newName.maxLength = 100;
    this.#newName.autocomplete = "off";
    this.#newName.placeholder = "Name der neuen Sorte";
    this.#newName.setAttribute("aria-label", `Neue ${this.getAttribute("label")}`);
    this.#newName.hidden = true;
    this.#newName.addEventListener("change", () => this.#create());
    this.#newName.addEventListener("blur", () => {
      if (this.#newName.value.trim() === "") this.#closeNew();
    });
    this.#newName.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || this.#newName.readOnly) return;
      this.#newName.value = "";
      this.input.hidden = false;
      this.input.focus(); // the blur closes the field
    });
    this.input.after(this.#newName);
  }

  get after() {
    return [[NEW, "+ Neue Sorte …"]];
  }

  get before() {
    return [["", `${this.getAttribute("label")} wählen`]];
  }

  get unsaved() {
    return super.unsaved || Boolean(this.#newName?.value.trim());
  }

  get #newKey() {
    return `${this.key}#new`;
  }

  commit() {
    if (this.input.value !== NEW) {
      super.commit();
      return;
    }
    this.input.value = this.format(this.value);
    this.#newName.hidden = false;
    this.#newName.focus();
    this.input.hidden = true;
  }

  #closeNew() {
    this.#newName.value = "";
    this.#newName.readOnly = false;
    this.#newName.hidden = true;
    this.input.hidden = false;
    this.#setNewError("");
  }

  #setNewError(text) {
    this.showError(text);
    this.#newName.setAttribute("aria-invalid", String(Boolean(text)));
    if (this.isConnected || !text) saver.setInvalid(this.#newKey, Boolean(text));
    else alert(`Nicht angelegt: ${this.#newName.value}. ${text}`);
  }

  #create() {
    const name = this.#newName.value.trim();
    if (name === "" || this.#newName.readOnly) return;
    this.#newName.readOnly = true; // keeps the name visible until it is saved
    this.#setNewError("");
    const path = `api/${this.getAttribute("kind")}`;
    saver.save({
      key: `${this.#newKey}-${saver.changes}`, // never replaces another new entry
      method: "POST",
      path,
      body: { name },
      onDone: (row) => this.#choose(row),
      onError: async (error) => {
        // perhaps it exists because only the answer to the first try got lost
        const rows = error.code === "name_taken" ? await request("GET", path).catch(() => []) : [];
        const same = rows.find((row) => !row.archived && row.name.toLowerCase() === name.toLowerCase());
        if (same) {
          this.#choose(same);
          return;
        }
        this.#newName.readOnly = false;
        this.#setNewError(message(error));
      },
    });
  }

  // Also when the page is gone by now: the entry was created to be used here.
  #choose(row) {
    saver.dispatchEvent(new CustomEvent("variety", { detail: { kind: this.getAttribute("kind"), row } }));
    if (!this.choices.some(([value]) => value === row.id)) this.choices = [...this.choices, [row.id, row.name]];
    const stayed = document.activeElement === this.#newName;
    this.input.hidden = false;
    if (stayed) this.input.focus();
    this.#closeNew();
    this.input.value = this.format(row.id);
    super.commit();
  }

  disconnectedCallback() {
    super.disconnectedCallback();
    if (!this.isConnected) saver.setInvalid(this.#newKey, false);
  }
}

// "2027-01-09" as "09.01.2027"
export function formatDate(day) {
  return day.split("-").reverse().join(".");
}

class DateField extends SavingField {
  createInput() {
    const input = document.createElement("input");
    input.type = "date";
    input.min = "2000-01-01";
    input.max = "2999-12-31";
    return input;
  }

  // While a date is typed, "change" comes with other valid dates on the way.
  get saveOn() {
    return "blur";
  }

  get unsaved() {
    return super.unsaved || Boolean(this.input?.validity.badInput);
  }

  format(value) {
    return value ?? "";
  }

  parse(text) {
    const { badInput, rangeUnderflow, rangeOverflow } = this.input.validity;
    if (badInput) return { error: "Bitte ein vollständiges Datum eingeben." };
    if (rangeUnderflow || rangeOverflow) return { error: "Bitte das Jahr prüfen." };
    return { value: text === "" ? null : text };
  }
}

const pad = (number) => String(number).padStart(2, "0");
const localDay = (date) => `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
const localTime = (date) => `${pad(date.getHours())}:${pad(date.getMinutes())}`;

export const today = () => localDay(new Date());
export const now = () => `${today()}T${localTime(new Date())}`;

// A time of day. Its value also has the date, so that a duration is right across
// midnight; the field finds it: next to the value before, else the first one after
// .after or the last one before .before, else .day.
class TimeField extends SavingField {
  day = "";
  after = null;
  before = null;

  createInput() {
    const input = document.createElement("input");
    input.type = "time";
    return input;
  }

  // like DateField: other valid times come up while typing
  get saveOn() {
    return "blur";
  }

  get unsaved() {
    return super.unsaved || Boolean(this.input?.validity.badInput);
  }

  format(value) {
    return value ? value.slice(11, 16) : "";
  }

  parse(text) {
    if (this.input.validity.badInput) return { error: "Bitte eine vollständige Uhrzeit eingeben." };
    if (text === "") return { value: null };
    if (text === this.format(this.value)) return { value: this.value };
    const near = this.value ?? this.after ?? this.before;
    if (!near) return { value: `${this.day}T${text}` };
    const moments = [-1, 0, 1].map((days) => {
      const date = new Date(`${near.slice(0, 10)}T12:00`);
      date.setDate(date.getDate() + days);
      return `${localDay(date)}T${text}`;
    });
    if (this.value) {
      const distance = (moment) => Math.abs(new Date(moment) - new Date(this.value));
      return { value: moments.reduce((best, moment) => (distance(moment) < distance(best) ? moment : best)) };
    }
    if (this.after) return { value: moments.find((moment) => moment >= this.after) };
    return { value: moments.findLast((moment) => moment <= this.before) };
  }
}

const NOTES_PAUSE_MS = 1000;

// A long text. It is also saved when typing pauses.
class NotesField extends SavingField {
  #timer;

  createInput() {
    const input = document.createElement("textarea");
    input.maxLength = this.getAttribute("maxlength") ?? 20000;
    input.rows = 4;
    input.addEventListener("input", () => {
      clearTimeout(this.#timer);
      this.#timer = setTimeout(() => this.commit(), NOTES_PAUSE_MS);
    });
    return input;
  }

  commit() {
    clearTimeout(this.#timer);
    super.commit();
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
customElements.define("variety-field", VarietyField);
customElements.define("date-field", DateField);
customElements.define("time-field", TimeField);
customElements.define("notes-field", NotesField);

// Before the page goes away: input that can't be saved is lost, so say it.
export function warnAboutInvalid() {
  const lost = [...document.querySelectorAll("main *")]
    .filter((element) => element instanceof SavingField && element.input.getAttribute("aria-invalid") === "true")
    .map((field) => `${field.getAttribute("label")} „${field.input.value}“`);
  if (lost.length > 0) alert(`Nicht gespeichert, weil ungültig: ${lost.join(", ")}`);
}

// Whether any field on the page holds input that isn't saved.
export function anyUnsaved() {
  return [...document.querySelectorAll("main *")].some((element) => element instanceof SavingField && element.unsaved);
}

// Keeps the field in use visible when the on-screen keyboard opens.
visualViewport?.addEventListener("resize", () => {
  const active = document.activeElement;
  if (active?.matches("input, select, textarea")) active.scrollIntoView({ block: "nearest" });
});
