// Shows the page that belongs to the address (the part after #).

import { AREAS, showBrewPage } from "./brew_page.js";
import { MASTER_DATA_KINDS, showMasterDataPage } from "./master_data_page.js";
import { showStartPage } from "./start_page.js";

const main = document.querySelector("main");
let endPage = () => {};

function route() {
  document.activeElement?.blur(); // leaving a field saves it
  endPage();
  // a new element, so nothing of the page before is left
  const root = document.createElement("div");
  root.className = "page";
  main.replaceChildren(root);
  const [, area, name, part] = location.hash.split("/");
  if (area === "master-data" && MASTER_DATA_KINDS.includes(name)) endPage = showMasterDataPage(root, name);
  else if (area === "brews" && /^\d+$/.test(name)) endPage = showBrewPage(root, name, AREAS.includes(part) ? part : AREAS[0]);
  else endPage = showStartPage(root);
}

addEventListener("hashchange", route);
route();
