// Shows the page that belongs to the address (the part after #).

import { AREAS, showBrewPage } from "./brew_page.js";
import { warnAboutInvalid } from "./fields.js";
import { showImportPage } from "./import_page.js";
import { MASTER_DATA_KINDS, showMasterDataPage } from "./master_data_page.js";
import { showStartPage } from "./start_page.js";
import { showStatisticsPage } from "./statistics_page.js";

const main = document.querySelector("main");
let endPage = () => {};
let brewPage = null; // the open batch, if one is shown

function route() {
  document.activeElement?.blur(); // leaving a field saves it
  warnAboutInvalid();
  const [, area, name, part] = location.hash.split("/");
  const brewArea = AREAS.includes(part) ? part : null;
  // the batch stays loaded, so changing the area works without a connection
  if (area === "brews" && brewPage?.id === name) {
    brewPage.show(brewArea);
    return;
  }
  endPage();
  brewPage = null;
  // a new element, so nothing of the page before is left
  const root = document.createElement("div");
  root.className = "page";
  main.replaceChildren(root);
  if (area === "master-data" && MASTER_DATA_KINDS.includes(name)) endPage = showMasterDataPage(root, name);
  else if (area === "brews" && /^\d+$/.test(name)) {
    brewPage = showBrewPage(root, name, brewArea);
    endPage = brewPage.end;
  } else if (area === "import") endPage = showImportPage(root);
  else if (area === "statistics") endPage = showStatisticsPage(root);
  else endPage = showStartPage(root);
}

addEventListener("hashchange", route);
route();
