# Brau-App: Architektur

Wie die App die Anforderungen aus [`specification.md`](specification.md) und [`ui-concept.md`](ui-concept.md) umsetzt. Aufbau und Technik folgen der Finanzprognose, damit beide Apps gleich gepflegt werden können.

---

# Technik

| Bereich | Wahl |
|---|---|
| Backend | Python 3.13, FastAPI, Pydantic, uvicorn mit genau einem Worker |
| Datenbank | SQLite im WAL-Modus, direktes SQL ohne ORM |
| Oberfläche | native JavaScript-Module mit mitgeliefertem lit-html, ohne Build-Schritt |
| Zugang | HTTP Basic Auth |
| Betrieb | ein Docker-Container, verwaltet von `app-host` |
| Tests | pytest, Playwright mit Chromium |

Code, Kommentare und Namen sind englisch. Deutsche Texte stehen nur in der Oberfläche; die API meldet Fehler als `{code, params}`, die Oberfläche übersetzt sie. Ausnahme sind die Beschriftungen in `app.yaml`, die `app-host` anzeigt.

---

# Datenmodell

Es gibt keine Rezept-Tabelle. Alle Werte außer dem Namen dürfen leer sein.

```mermaid
erDiagram
  malts ||--o{ brew_malts : ""
  hops ||--o{ brew_hops : ""
  yeasts |o--o{ brews : ""
  brews ||--o{ brew_malts : ""
  brews ||--o{ brew_hops : ""
  brews ||--o{ mash_steps : ""
  brews ||--o{ measurements : ""
```

| Tabelle | Felder (neben `id`) |
|---|---|
| `hops` | `name`, `default_alpha_pct`, `archived` |
| `malts` | `name`, `color_ebc`, `archived` |
| `yeasts` | `name`, `type` (`top`/`bottom`), `archived` |
| `brews` | siehe unten |
| `brew_malts` | `brew_id`, `position`, `malt_id`, `amount_kg` |
| `brew_hops` | `brew_id`, `position`, `hop_id`, `amount_g`, `time_min`, `type` (`first_wort`/`boil`/`whirlpool`/`dry_hop`), `alpha_pct` |
| `mash_steps` | `brew_id`, `position`, `planned_temp_c`, `planned_min`, `measured_temp_c`, `measured_min`, `started_at`, `ended_at` |
| `measurements` | `brew_id`, `point` (`pre_boil`/`post_boil`/`post_fermentation`), `plato`, `plato_optical`, `volume_l`; je Sud und Messpunkt höchstens eine Zeile |

Felder von `brews`:

- **Allgemein:** `name`, `brew_date`, `status` (`open`/`done`), `archived`, `notes`, `created_at`, `updated_at`
- **Zutaten:** `yeast_id`, `yeast_g`, `main_water_l`, `sparge_water_l`
- **Maischen:** `mash_in_planned_c`, `mash_in_measured_c`, `mash_in_at`, `iodine_ok`
- **Kochen:** `boil_min`, `boil_started_at`
- **Gärung und Abfüllung:** `fermentation_start`, `fermentation_temp_c`, `planned_volume_l`, `actual_volume_l`, `bottled_on`, `sugar_g_per_bottle`, `bottle_size_l` (Vorgabe 0,5)
- **Etikett:** `description`, `label_name`, `label_malts`, `label_hops`, `label_yeast`, `label_alcohol`, `label_plato`, `label_bitterness`; leer heißt, die App setzt den Text selbst ein

Datumsfelder sind `YYYY-MM-DD`, Uhrzeiten `YYYY-MM-DDTHH:MM` in Ortszeit (Europe/Berlin). Das Datum gehört dazu, damit eine Dauer auch über Mitternacht stimmt.

**Schemaänderungen** laufen beim Start als nummerierte Migrationen (`PRAGMA user_version`), jede in einer eigenen Transaktion. Migrationen löschen keine Daten. Stammt die Datenbank von einer neueren Version der App, startet die App nicht, statt mit einem unbekannten Schema zu schreiben.

---

# Regeln

## Eindeutiger Name

- Name und Brautag zusammen sind eindeutig, durch einen Index in der Datenbank gesichert. „Kein Brautag“ zählt dabei wie ein eigenes Datum, archivierte Sude zählen mit.
- Gibt es die Kombination schon, hängt das Backend „ (2)“, „ (3)“ … an. Das gilt beim Anlegen, beim Kopieren und beim Ändern von Name oder Brautag. Die Antwort enthält den endgültigen Namen, die Oberfläche zeigt ihn an.
- Beim Kopieren von „Helles (2)“ ist „Helles“ der Ausgangsname, damit nicht „Helles (2) (2)“ entsteht.
- Ein neuer leerer Sud heißt „Neuer Sud“, bis ein Name eingetragen wird. Den Vorgabenamen schickt die Oberfläche mit.

## Kopieren

- Läuft in einer Transaktion im Backend. Alle Zeilen sind neu, es bleibt kein Verweis auf das Original.
- Eine feste Liste (`copying.py`) nennt die Felder, die übernommen werden. Ein neues Feld wird also erst kopiert, wenn es dort eingetragen ist. Welche das sind, steht in der Spezifikation. Ein Test verlangt für jede Spalte eine Entscheidung.
- Notizen, Messwerte, gemessene Rastwerte und Uhrzeiten bleiben leer, der Status ist „offen“.

## Archivieren statt löschen

- Sude und Stammdaten werden nie gelöscht, sondern mit `archived` ausgeblendet, und lassen sich zurückholen.
- Archivierte Stammdaten fehlen in den Auswahllisten, bleiben aber in bestehenden Suden sichtbar.
- Einzelne Zeilen innerhalb eines Suds (Malz, Hopfengabe, Rast) werden nach Rückfrage wirklich entfernt.

## Alphasäure einer Hopfengabe

- Wechselt die Hopfensorte, setzt das Backend `alpha_pct` auf den Vorgabewert der neuen Sorte. Hat sie keinen, wird der Wert der vorherigen Sorte geleert; ein Wert, der vor der ersten Auswahl eingetragen wurde, bleibt stehen.
- Spätere Änderungen an den Stammdaten wirken nicht auf bestehende Hopfengaben.

## Dauer einer Rast

- „Start“ und „Ende“ schreiben die Uhrzeit. Stehen beide, setzt das Backend `measured_min` auf die Differenz.
- Liegt das Ende vor dem Beginn oder wird eine der beiden Uhrzeiten geleert, ist die Dauer leer.
- Die Oberfläche zeigt nur die Uhrzeit und findet das Datum selbst: Eine Korrektur bleibt so nah wie möglich am bisherigen Wert, ein neues Ende liegt nach dem Beginn. So stimmt die Dauer auch über Mitternacht.
- Eine von Hand eingetragene Dauer bleibt stehen, bis sich eine der beiden Uhrzeiten wieder ändert.

## Import eines Rezepts

- Zwei Schritte: `GET` liest das Rezept und ändert nichts, `POST` legt den Sud mit allen Zeilen in einer Transaktion an. Dazwischen ordnet der Nutzer die Sorten zu.
- Eine Sorte im `POST` ist eine ID oder ein Name. Gibt es den Namen noch nicht, entsteht sie.
- Werte, die das Backend nicht sicher versteht (unbekannte Einheit, Hopfenart oder Maischform), führen zu `recipe_format` statt zu einem falschen Sud.
- Was der Sud nicht aufnehmen kann, liefert das Backend unter `details`; die Oberfläche macht daraus den deutschen Text der Notizen.

---

## Etiketten

- `label_content.js` stellt die Texte zusammen, `bottle_labels.js` passt sie ein und druckt.
- Die Schriftgrößen werden in festen Stufen durchprobiert und im Browser gemessen. Vorschau und Bogen haben dieselben Maße in mm und dieselben Größen, brechen also gleich um.
- Der Bogen und die Regel `@page` (A4 ohne Rand) sind nur in der Seite, solange der Bereich offen ist. Andere Seiten werden normal gedruckt.
- Schrift (Vollkorn) und Emblem liefert die App mit und lädt sie beim Start, damit die Etiketten auch ohne Verbindung gehen.

# Automatisches Speichern

- Jedes Feld wird beim Verlassen gespeichert, Notizen zusätzlich nach kurzer Tipppause. Knöpfe, Häkchen und Auswahllisten speichern sofort. Ein Datum wird erst beim Verlassen gespeichert, weil beim Tippen andere gültige Daten entstehen. Einen Speichern-Knopf gibt es nicht.
- Gesendet wird nur das geänderte Feld (`PATCH`). Sind PC und Surface gleichzeitig offen, überschreiben sie sich so nicht gegenseitig; beim selben Feld gilt die letzte Eingabe.
- Kommt die Seite wieder in den Vordergrund, lädt sie den aktuellen Stand, sofern nichts Ungespeichertes offen ist (`fresh_data.js`).
- Alkoholgehalt, Bittere und Sudhausausbeute rechnet die Oberfläche aus dem geladenen Sud aus (`calculations.js`), damit sie auch ohne Verbindung stimmen. Sie werden nicht gespeichert; die Formeln beschreibt `specification.md`, Abschnitt 12.
- Der Kopf des Suds zeigt „gespeichert“, „speichert …“ oder deutlich „nicht gespeichert“. Bei einem Verbindungsfehler bleibt die Eingabe stehen und wird erneut gesendet; beim Schließen der Seite warnt der Browser.
- Ungültige Eingaben werden am Feld gemeldet und nicht gespeichert.
- Die Anzeige „gespeichert“/„nicht gespeichert“ ist immer gleich groß. Sonst würden Knöpfe und Reiter verrutschen, während man ein Feld durch Antippen von etwas anderem verlässt.
- Alle Änderungen laufen durch eine Warteschlange (`saver.js`), eine nach der anderen. Sie bleiben dort, bis das Backend geantwortet hat, auch wenn inzwischen eine andere Seite der App offen ist. Ein neuerer Wert für dasselbe Feld ersetzt einen wartenden und wird zuletzt gesendet.
- Ein offener Sud bleibt beim Wechsel des Bereichs im Speicher der Seite, samt allen noch nicht gesendeten Eingaben. Das Laden eines anderen Suds braucht eine Verbindung. Die Warteschlange übersteht kein Neuladen der Seite.
- Lehnt das Backend einen Wert ab, dessen Feld nicht mehr zu sehen ist, erscheint ein Hinweis, und die Seite lädt den gespeicherten Stand.

---

# API

| Anfrage | Zweck |
|---|---|
| `GET /api/brews` | Liste aller Sude, auch der archivierten |
| `POST /api/brews` | leerer Sud |
| `GET`, `PATCH /api/brews/{id}` | ganzer Sud lesen, Felder ändern |
| `POST /api/brews/{id}/copy` | Kopie anlegen |
| `POST /api/brews/{id}/malts`, `/hops`, `/mash-steps` | Zeile hinzufügen |
| `PATCH`, `DELETE /api/brews/{id}/malts/{row}` usw. | Zeile ändern oder entfernen |
| `PATCH /api/brews/{id}/measurements/{point}` | Messwerte eines Messpunkts; `GET` des Suds liefert alle drei unter `measurements` |
| `GET`, `POST /api/hops`, `/malts`, `/yeasts`; `PATCH …/{id}` | Stammdaten |
| `GET /api/statistics` | Werte aller nicht archivierten Sude mit Brautag; die Kennzahlen rechnet die Oberfläche aus (`calculations.js`) |
| `GET /api/recipe?address=` | Rezept von maischemalzundmehr.de lesen, ändert nichts |
| `POST /api/recipe` | Sud aus einem Rezept anlegen, samt fehlenden Sorten |
| `GET /api/app-host/status` | Status aus der Datei von `app-host` |
| `GET /healthz` | Health-Check, als Einziges ohne Anmeldung |

`GET /api/brews` liefert die Sude ohne Brautag zuerst, dann die neuesten. Gesucht und gefiltert wird in der Oberfläche, denn die Liste ist klein und ohnehin geladen. Verweist eine Änderung auf eine unbekannte Sorte, antwortet das Backend mit `unknown_reference`.

Archivieren und Zurückholen ist ein `PATCH` von `archived`. Die Listen der Stammdaten enthalten auch die archivierten Einträge. Einen Namen, den es in derselben Liste schon gibt, lehnt das Backend mit `name_taken` ab, ohne auf Groß- und Kleinschreibung zu achten.

---

# Sicherheit

- Basic Auth für Oberfläche und API. Ein leeres Passwort schaltet sie ab, nur für die lokale Entwicklung; im Betrieb protokolliert die App dann eine Warnung.
- Ändernde Anfragen mit fremdem oder fehlendem `Origin` werden abgelehnt, weil der Browser Basic-Auth-Daten automatisch mitschickt.
- Eingaben erscheinen nur als Text, nie als HTML. Das gilt auch für importierte Rezepte.
- Die einzige Verbindung nach außen ist der Import. Aus der eingefügten Adresse nimmt das Backend nur die Nummer des Rezepts und die Umrechnung, angefragt wird immer maischemalzundmehr.de (`mmum.py`).

---

# Betrieb mit `app-host`

- Im Image liegen `/app-host/app.yaml` und `/app-host/compose.yml`. Format und Abläufe legt `app-host` fest (`architecture.md` dort).
- Angaben in `app.yaml`: Name `brau-app`, Port 8081, Datenbank `brau.sqlite3`, Health-Check `/healthz`, Sicherung `on_change`, Einstellungen `BASIC_AUTH_USER` und `BASIC_AUTH_PASSWORD`.
- Der Container läuft unter der UID von `app-host` und schreibt nur nach `/data`.
- `python -m app.export` gibt alle Daten als JSON aus. `app-host` legt die Datei neben jede Sicherung.
- Die Warnung kommt aus dem Paket `app-host-client`. Weil sie nichts zeigt, solange alles in Ordnung ist, steht auf der Startseite zusätzlich klein „Zuletzt gesichert …“ mit Link zu `app-host`.

---

# Releases

Mit **release-please** von Google, eingerichtet wie bei `app-host`:

1. Jeder Pull Request wird per Squash gemergt. Sein Titel wird der eine Commit auf `main` und muss ein Conventional Commit auf Englisch sein; die CI prüft das.
2. release-please hält einen Release-Pull-Request offen, mit der nächsten Version und `CHANGELOG.md`. `fix:` erhöht die Patch-Version, `feat:` die Minor-Version, ein `!` (Breaking Change) die Major-Version, vor 1.0 nur die Minor-Version. `docs:`, `ci:`, `chore:` usw. lösen allein kein Release aus.
3. Der Nutzer mergt diesen Pull Request, wenn er ein Release möchte. Das erzeugt den Tag `vX.Y.Z` und das GitHub-Release.
4. Der Tag startet `release.yml`: Tests, dann das Image mit der Version als Tag und Label bauen und auf ghcr.io veröffentlichen.
5. `app-host` findet die neue Version und installiert sie, automatisch oder per Klick.

- Das erste Release ist v0.1.0 (`initial-version`). Der Sprung auf v1.0.0 wird einmalig mit `release-as` in der Konfiguration ausgelöst und der Eintrag danach entfernt.
- release-please braucht das Secret `RELEASE_PLEASE_TOKEN`: ein fein abgestuftes Token des Nutzers für dieses Repository mit Lese- und Schreibrecht auf „Contents“ und „Pull requests“. Mit dem Standard-Token von GitHub würden weder die CI des Release-Pull-Requests noch der Image-Bau starten.

---

# Review und automatisches Mergen

Derselbe Ablauf wie bei `app-host`; Workflows und Regeln werden von dort übernommen und angepasst.

1. **Branch:** Änderungen kommen über Pull Requests von `claude/*`-Branches, nie direkt auf `main`.
2. **Review:** Ein unabhängiger Claude (`claude-review.yml`) prüft jeden Push nach `.github/REVIEW.md` und kommentiert mit **Blocking:** oder **Nit:**. Blockierende Funde machen den Check „Claude review“ rot.
3. **Nachbessern:** Der Agent, der den Pull Request geöffnet hat, behebt oder beantwortet jeden Kommentar und schließt die Diskussion. Nach drei Runden ohne Erfolg bekommt der Pull Request das Label `needs-human`, dann entscheidet der Nutzer.
4. **Mergen:** `auto-merge.yml` schaltet für `claude/*` das automatische Mergen von GitHub ein. GitHub mergt, sobald alle Pflicht-Checks grün und alle Diskussionen geschlossen sind. Agenten mergen und genehmigen nie selbst.

- Pflicht-Checks für `main`: „Commit messages“, „Python tests“, „Image test“ und „Claude review“. Solange „Python tests“ und „Claude review“ nicht verlangt werden, schaltet `auto-merge.yml` nichts ein.
- Von Hand gemergt werden: der Release-Pull-Request (ohne Claude-Review), Pull Requests von anderen Branches und solche, die `claude-review.yml` ändern. Letztere kann der Reviewer nicht prüfen, auch nicht den ersten, der ihn einführt.
- `REVIEW.md` nennt statt der Regeln von `app-host` die der Brau-App: Datenverlust (Migrationen, Speichern, Archivieren), Kopierregeln, Vertrag mit `app-host`, Bedienung ohne Tastatur, deutsche Texte nur in der Oberfläche.
- Das Review braucht das Secret `CLAUDE_CODE_OAUTH_TOKEN` (aus `claude setup-token`). `auto-merge.yml` nutzt `RELEASE_PLEASE_TOKEN`, damit nach dem Mergen die Workflows auf `main` starten.

---

# Repository

```
app/
  main.py               App zusammensetzen
  settings.py           Einstellungen aus Umgebungsvariablen
  auth.py               Basic Auth, Origin-Prüfung
  errors.py             Fehler als {code, params}
  app_host_routes.py    Status und Warnung
  export.py             Export-Befehl
  brews/                Routen, Modelle, Kopieren, Namensregel
  master_data/          Routen und Modelle der Stammdaten
  recipes/              Import von maischemalzundmehr.de
  db/                   Verbindung, Schema, Migrationen
  static/               Oberfläche: ein Modul je Bereich, gemeinsame Feld-Bausteine
app-host/               app.yaml, compose.yml
tests/                  API-, Datenbank- und Browser-Tests
Dockerfile
ci/                     Prüfung der Pull-Request-Titel, Test des Images
.github/workflows/      ci.yml, pr-title.yml, claude-review.yml, auto-merge.yml, release-please.yml, release.yml
.github/REVIEW.md       Regeln für das Review
release-please-config.json, .release-please-manifest.json
```

- Schreibzugriffe laufen nacheinander (eine Sperre im Prozess, `BEGIN IMMEDIATE`). Deshalb nur ein Worker.
- Die Feld-Bausteine (Zahl, Auswahl, Uhrzeit-Knopf, Datum mit „Heute“) übernehmen Speichern, Komma/Punkt und Fehleranzeige. Die Bereiche setzen sie nur zusammen.

# Tests

- **API und Datenbank** mit pytest, jeder Test mit eigener Datenbank. Besonders geprüft: Kopieren, Namensregel, Rastdauer, Migrationen.
- **Browser** mit Playwright in drei Größen: PC, Surface Go quer (1200 × 800) und Tablet hochkant (800 × 1280, nur Touch).
- Die CI prüft `app.yaml` mit `app-host-validate`, baut das Image und startet es wie `app-host` (`ci/test_image.sh`): fremde UID, leerer Datenordner, Health-Check, Anmeldung und Export.
