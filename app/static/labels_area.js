// The area "Etiketten" of a batch: the texts for the bottle labels, their preview and printing.

import { DESCRIPTION_LENGTH } from "./bottle_labels.js";
import { brewParts } from "./brew_parts.js";
import { automaticTexts, labelContent } from "./label_content.js";
import { html } from "./vendor/lit-html/lit-html.js";

function lengthText(text) {
  const left = DESCRIPTION_LENGTH - text.trim().length;
  return left < 0 ? `${-left} Zeichen zu viel` : `noch ${left} Zeichen`;
}

// brew: the data of the batch; page: see brew_page.js
export function labelsTemplate(brew, page) {
  const { path } = page;
  const { labelled } = brewParts(brew, page);
  const automatic = automaticTexts(brew, page.nameOf);

  const text = (label, key, maxlength = 300) => labelled(label, html`
    <text-field label=${label} field="label_${key}" maxlength=${maxlength} .path=${path} .placeholder=${automatic[key]} .value=${brew[`label_${key}`]}></text-field>
  `, "wide");

  // while typing, before the field is saved
  const onInput = ({ currentTarget, target }) => {
    currentTarget.querySelector(".length").textContent = lengthText(target.value);
  };

  return html`
    <div class="area sides labels">
      <div>
        <h2>Vorderseite</h2>
        ${text("Etikettenname", "name", 100)}
        <h2>Rückseite</h2>
        <div class="labelled wide" @input=${onInput}>
          <span aria-hidden="true">Beschreibung</span>
          <notes-field label="Beschreibung" field="description" maxlength="300" .path=${path} .value=${brew.description}></notes-field>
          <span class="length" .textContent=${lengthText(brew.description ?? "")}></span>
        </div>
        <p class="hint">Leere Felder füllt die App selbst. Was du hier einträgst, gilt nur für das Etikett.</p>
        ${text("Malz", "malts")}
        ${text("Hopfen", "hops")}
        ${text("Hefe", "yeast")}
        ${text("Alkohol", "alcohol")}
        ${text("Stammwürze", "plato")}
        ${text("Bittere", "bitterness")}
      </div>
      <div>
        <h2>Vorschau</h2>
        <bottle-labels .content=${labelContent(brew, page.nameOf)}></bottle-labels>
      </div>
    </div>
  `;
}
