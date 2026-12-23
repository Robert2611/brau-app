// Shows the page that belongs to the address (the part after #).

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
  const [, area, name] = location.hash.split("/");
  if (area === "master-data" && MASTER_DATA_KINDS.includes(name)) endPage = showMasterDataPage(root, name);
  else endPage = showStartPage(root);
}

addEventListener("hashchange", route);
route();
