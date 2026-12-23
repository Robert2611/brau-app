// The line "Zuletzt gesichert …". Problems are shown by <app-host-warning>.

const INTERVAL_MS = 60 * 1000;

export function formatTime(date, now = new Date()) {
  const time = date.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" });
  const yesterday = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 1);
  if (date.toDateString() === now.toDateString()) return `heute ${time}`;
  if (date.toDateString() === yesterday.toDateString()) return `gestern ${time}`;
  const day = date.toLocaleDateString("de-DE", { day: "2-digit", month: "2-digit", year: "numeric" });
  return `${day} ${time}`;
}

function render(element, status) {
  const text = status.last_backup_at
    ? `Zuletzt gesichert: ${formatTime(new Date(status.last_backup_at))}`
    : "Noch nicht gesichert";
  element.replaceChildren(text);
  if (/^https?:\/\//.test(status.app_host_url ?? "")) {
    const link = document.createElement("a");
    link.href = status.app_host_url;
    link.target = "_blank";
    link.rel = "noopener";
    link.textContent = "app-host öffnen";
    element.append(" · ", link);
  }
  element.hidden = false;
}

// Keeps the line up to date and returns a function that ends it.
export function startLastBackup(element) {
  async function refresh() {
    try {
      const response = await fetch("api/app-host/status", { cache: "no-store" });
      if (response.ok) render(element, await response.json());
    } catch {
      // no connection: keep what is shown and try again in a minute
    }
  }
  refresh();
  const timer = setInterval(refresh, INTERVAL_MS);
  return () => clearInterval(timer);
}
