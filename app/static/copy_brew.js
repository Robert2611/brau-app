// Copies a batch. Input that is still on its way is saved before, so the copy has it.

import { saver } from "./saver.js";

export function copyBrew(id, { onDone, onError }) {
  saver.save({
    key: `api/brews/${id}#copy-${saver.changes}`, // never replaces another copy
    method: "POST",
    path: `api/brews/${id}/copy`,
    onDone,
    onError,
  });
}
