// <bottle-labels .content=${labelContent(…)}>: the preview of both labels, what is
// missing or doesn't fit, and the button that prints a sheet for four bottles.
//
// The preview has the real size. The font sizes are found by measuring it, and the
// sheet uses the same ones, so it breaks the lines like the preview.

import { html, nothing, render } from "./vendor/lit-html/lit-html.js";

export const DESCRIPTION_LENGTH = 120;
const DESCRIPTION_LINES = 4;
const BOTTLES = 4; // rows of the sheet

// Loaded with the app, so that the labels also work when the connection is down later.
const emblem = new Image();
emblem.src = "emblem.svg";
const loading = Promise.all([document.fonts.load("700 20px Vollkorn"), emblem.decode()]).then(([fonts]) => fonts.length > 0, () => false);

const steps = (from, to, step) => Array.from({ length: Math.round((from - to) / step) + 1 }, (_, index) => Number((from - index * step).toFixed(2)));

// Sizes in mm, the best first: short names in one line, longer ones in up to three.
const NAME_SIZES = [
  ...steps(15.5, 10, 0.25).map((size) => ({ size, lines: 1 })),
  ...steps(11, 8.2, 0.2).map((size) => ({ size, lines: 3 })),
];
const INGREDIENT_SIZES = steps(3.8, 3.2, 0.1);

const frontTemplate = ({ name, month }, { size, lines }) => html`
  <div class="label-front" style="--name-size: ${size}mm; --emblem: ${lines === 1 ? 50 : 46}mm">
    <div class="label-inner">
      <img src="emblem.svg" alt="">
      <div class="brand">Bossel Bier</div>
      <div class="label-name">${name}</div>
      ${month ? html`<div class="month">${month}</div>` : nothing}
    </div>
  </div>
`;

// Lines break between the varieties, not within one.
const partsOf = (text) => text.split(",").map((part) => part.trim()).filter(Boolean);
const partsTemplate = (parts) => parts.map((part, index) => html`<span class="keep">${part}${index < parts.length - 1 ? "," : ""}</span> `);

const backTemplate = ({ description, ingredients, values }, size) => html`
  <div class="label-back" style="--ingredient-size: ${size}mm">
    <div class="label-inner">
      ${description ? html`<div class="description">${description}</div>` : nothing}
      ${ingredients.length ? html`<div class="ingredients">${ingredients.map(([label, text]) => html`<b>${label}</b><div class="varieties">${partsTemplate(partsOf(text))}</div>`)}</div>` : nothing}
      ${values.length ? html`<div class="values">${values.map((value) => html`<span>${value}</span>`)}</div>` : nothing}
    </div>
  </div>
`;

const tooWide = (element) => element.scrollWidth > element.clientWidth;
const linesOf = (element) => Math.round(element.offsetHeight / parseFloat(getComputedStyle(element).lineHeight));

function tooHigh(label) {
  const { paddingTop, paddingBottom } = getComputedStyle(label);
  return label.querySelector(".label-inner").offsetHeight > label.clientHeight - parseFloat(paddingTop) - parseFloat(paddingBottom);
}

class BottleLabels extends HTMLElement {
  #content = null;
  #loaded = null; // whether font and emblem are there, null while they load
  #sheet = document.createElement("div");
  #pageStyle = document.createElement("style");

  constructor() {
    super();
    this.#sheet.className = "label-sheet";
    this.#pageStyle.textContent = "@page { size: A4 portrait; margin: 0; }";
  }

  set content(content) {
    if (JSON.stringify(content) === JSON.stringify(this.#content)) return;
    this.#content = content;
    this.#update();
  }

  // The sheet is only there while this area is open, so other pages print as usual.
  async connectedCallback() {
    document.head.append(this.#pageStyle);
    document.body.append(this.#sheet);
    this.#update();
    this.#loaded = await loading;
    this.#update();
  }

  disconnectedCallback() {
    this.#pageStyle.remove();
    this.#sheet.remove();
  }

  #update() {
    if (!this.isConnected || this.#content === null) return;
    let name = NAME_SIZES[0];
    let size = INGREDIENT_SIZES[0];
    const problems = [];
    const draw = () => render(this.#template(name, size, problems), this);
    draw();
    if (this.#loaded === false) problems.push("Schrift oder Emblem konnte nicht geladen werden. Bitte die Seite neu laden.");
    if (this.#loaded) {
      const front = this.querySelector(".label-front");
      const back = this.querySelector(".label-back");
      const nameFits = NAME_SIZES.some((candidate) => {
        name = candidate;
        draw();
        const text = front.querySelector(".label-name");
        return linesOf(text) <= name.lines && !tooWide(text) && !tooHigh(front);
      });
      if (!nameFits) problems.push("Name zu lang: Trag einen kürzeren Etikettennamen ein.");

      const description = back.querySelector(".description");
      const varieties = [...back.querySelectorAll(".varieties")];
      if (description && (this.#content.description.length > DESCRIPTION_LENGTH || linesOf(description) > DESCRIPTION_LINES || tooWide(description))) {
        problems.push("Beschreibung zu lang");
      }
      const ingredientsFit = INGREDIENT_SIZES.some((candidate) => {
        size = candidate;
        draw();
        return !tooHigh(back) && !varieties.some(tooWide);
      });
      // a description that is too long is the reason itself
      if (!ingredientsFit && (problems.at(-1) !== "Beschreibung zu lang" || varieties.some(tooWide))) problems.push("Zutaten zu lang: Kürze sie für das Etikett.");
      const values = back.querySelector(".values");
      if (values && tooWide(values)) problems.push("Alkohol, Stammwürze und Bittere zu lang");
    }
    draw();
    render(
      this.#loaded && problems.length === 0
        ? Array.from({ length: BOTTLES }, (_, row) => html`
            <div class="label-row" style="--row: ${row}">${frontTemplate(this.#content, name)}${backTemplate(this.#content, size)}</div>
          `)
        : html`<p>Die Etiketten passen noch nicht.</p>`,
      this.#sheet,
    );
  }

  #template(name, size, problems) {
    const { missing } = this.#content;
    return html`
      <button class="primary" ?disabled=${!this.#loaded || problems.length > 0} @click=${() => print()}>Bogen drucken</button>
      <p class="hint">Ein Bogen reicht für vier Flaschen. Im Druckdialog: Skalierung 100 %, mehrere Bögen über „Exemplare“.</p>
      ${problems.length ? html`<ul class="label-problems" role="alert">${problems.map((text) => html`<li>${text}</li>`)}</ul>` : nothing}
      <div class="label-preview">${frontTemplate(this.#content, name)}${backTemplate(this.#content, size)}</div>
      ${missing.length ? html`<ul class="label-missing" aria-label="Fehlt auf dem Etikett">${missing.map((text) => html`<li>${text}</li>`)}</ul>` : nothing}
    `;
  }
}

customElements.define("bottle-labels", BottleLabels);
