// Loads the data of a page, now and whenever the page comes to the front again,
// so that changes made on another device appear.

import { request } from "./api.js";
import { anyUnsaved } from "./fields.js";
import { saver } from "./saver.js";

// fetchData(get) returns the data, onData(data) shows it. Data that is older than
// input on this page is only shown when there is nothing else yet.
// Returns {load, end}.
export function keepFresh(fetchData, onData, onError) {
  let active = true;
  let shown = false;
  let stale = false; // loaded while changes were on their way

  async function load() {
    const changes = saver.changes;
    const pending = saver.state !== "saved";
    let data;
    try {
      data = await fetchData((path) => request("GET", path));
    } catch (error) {
      if (active && !shown) onError(error);
      return;
    }
    if (!active) return;
    stale = pending || changes !== saver.changes || saver.state !== "saved" || anyUnsaved();
    if (stale && shown) return;
    shown = true;
    onData(data);
  }

  const onVisible = () => {
    if (document.visibilityState === "visible") load();
  };
  const onSaved = () => {
    if (stale && saver.state === "saved" && !anyUnsaved()) {
      stale = false;
      load();
    }
  };

  // the page may show a value that the backend didn't take
  const onRejected = () => {
    stale = true;
  };

  document.addEventListener("visibilitychange", onVisible);
  saver.addEventListener("change", onSaved);
  saver.addEventListener("rejected", onRejected);
  load();
  return {
    load,
    end() {
      active = false;
      document.removeEventListener("visibilitychange", onVisible);
      saver.removeEventListener("change", onSaved);
      saver.removeEventListener("rejected", onRejected);
    },
  };
}
