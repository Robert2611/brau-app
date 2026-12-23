// Saves changes one after the other and knows whether everything is saved.
//
// A change stays in the queue until the backend has answered. Without a
// connection it is sent again, also when the page shows something else by then.
//
// Events: "change" (of the state), "queued" (detail: the change), "answer" (detail:
// {change, answer}) and "rejected" (a change that trying again won't fix).

import { request } from "./api.js";

const RETRY_MS = 3 * 1000;

class Saver extends EventTarget {
  #queue = []; // {key, method, path, body, onDone, onError}; the first one is being sent
  #invalid = new Set(); // fields with input that can't be saved
  #sending = false;
  #failed = false;
  #timer;

  // Counts the changes, to notice that data loaded meanwhile is out of date.
  changes = 0;

  constructor() {
    super();
    addEventListener("online", () => this.#send());
    addEventListener("beforeunload", (event) => {
      // leaving a field saves it
      document.activeElement?.blur();
      if (this.state !== "saved") event.preventDefault();
    });
  }

  // "saved", "saving", "failed" (no connection, tries again) or "invalid"
  get state() {
    if (this.#queue.length > 0) return this.#failed ? "failed" : "saving";
    return this.#invalid.size > 0 ? "invalid" : "saved";
  }

  // Adds a change. A newer change with the same key replaces a waiting one, at the
  // end: what was entered last is also sent last.
  // onDone gets the answer, onError an ApiError that trying again won't fix.
  save(change) {
    this.changes += 1;
    const waiting = this.#queue.findIndex((other, index) => other.key === change.key && !(index === 0 && this.#sending));
    if (waiting >= 0) this.#queue.splice(waiting, 1);
    this.#queue.push(change);
    this.dispatchEvent(new CustomEvent("queued", { detail: change }));
    this.#update();
    this.#send();
  }

  // Whether a change with this key is waiting or being sent.
  has(key) {
    return this.#queue.some((change) => change.key === key);
  }

  setInvalid(key, invalid) {
    if (invalid) this.#invalid.add(key);
    else this.#invalid.delete(key);
    this.#update();
  }

  async #send() {
    if (this.#sending) return;
    clearTimeout(this.#timer);
    this.#sending = true;
    while (this.#queue.length > 0) {
      const change = this.#queue[0];
      let answer, error;
      try {
        answer = await request(change.method, change.path, change.body);
      } catch (caught) {
        error = caught;
      }
      if (error?.temporary) {
        // a newer value for the same field makes this one pointless
        if (this.#queue.some((other, index) => index > 0 && other.key === change.key)) this.#queue.shift();
        this.#failed = true;
        this.#timer = setTimeout(() => this.#send(), RETRY_MS);
        break;
      }
      this.#failed = false;
      this.#queue.shift();
      if (error) {
        change.onError?.(error);
        this.dispatchEvent(new Event("rejected"));
      } else {
        this.dispatchEvent(new CustomEvent("answer", { detail: { change, answer } }));
        change.onDone?.(answer);
      }
      this.#update();
    }
    this.#sending = false;
    this.#update();
  }

  #update() {
    this.dispatchEvent(new Event("change"));
  }
}

export const saver = new Saver();
