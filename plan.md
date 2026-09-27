# Umsetzungsplan Brau-App (MVP V1)

Dieses Dokument zerlegt `specification.md` in Abschnitte, die jeweils **in genau einer Agent-Anfrage** umsetzbar sind. Auth, Login und Benutzerverwaltung entfallen bewusst (Einzelnutzer). V2-Themen (IBU, Ausbeute, Alkohol, Import/Export, Timer, Mehrbenutzer) gehören nicht in diese Abschnitte.

**Empfohlene Reihenfolge:** 1 → 2 → 3 → 4, danach 5 parallel zu 6 möglich, 7–12 nacheinander oder nach 6 in beliebiger Reihenfolge der Sud-Teilformulare, 13 nach 7–12, 14 nach 6 (Suche nach 13 sinnvoll), 15 nach 12, 16 jederzeit nach 1, vollständig erst nach 15.

**Abhängigkeitsgraph (vereinfacht):**

```text
1 Gerüst
└─ 2 Datenmodell
   └─ 3 Domain-Typen
      └─ 4 App-Shell
         ├─ 5 Stammdaten
         └─ 6 Leeren Sud anlegen
            ├─ 7 Schüttung          ─┐
            ├─ 8 Hopfengaben        │
            ├─ 9 Hefe + Wasser      ├─ 13 Kopieren
            ├─ 10 Maische           │
            ├─ 11 Messwerte         │
            └─ 12 Notizen/Status/Abfüllung ─┘
               └─ 14 Archiv (Suche/Filter)
                  └─ 15 Brautag-UX
16 Betrieb: nach 1 möglich, Abnahme nach 15
```

---

## Abschnitt 1 – Next.js-Projektgerüst

**Beschreibung:** Leeres Next.js-App-Router-Projekt mit TypeScript, Tailwind, shadcn/ui, Node-22-Ziel und Standalone-Output anlegen. Noch keine Fachlogik, nur lauffähiges Grundgerüst und Ordnerstruktur laut Spezifikation.

**Betroffene Dateien/Bereiche:**
- `package.json`, `tsconfig.json`, `next.config.ts`, `postcss.config.*`
- `src/app/layout.tsx`, `src/app/page.tsx`, `src/app/globals.css`
- `components.json` (shadcn), erste UI-Primitives unter `src/components/ui/`
- Platzhalter-Ordner: `src/app/`, `src/domain/`, `src/db/`, `deploy/`
- `.gitignore` (u. a. `.next/`, `node_modules/`, `data/*.db`)
- `README.md` nur mit Startbefehl, falls noch nicht vorhanden — keine Feature-Doku

**Abhängigkeiten:** keine.

**Akzeptanzkriterien:**
- `npm run dev` startet ohne Fehler.
- Startseite rendert eine minimale App-Hülle (Titel reicht).
- TypeScript, Tailwind und mindestens eine shadcn-Komponente (z. B. Button) sind eingebunden.
- `output: "standalone"` ist in der Next-Config gesetzt.
- Keine Auth, keine Datenbank, keine Fachseiten.

**Agent-Prompt-Hinweis:** Nur Scaffolding; keine Drizzle-Integration in diesem Abschnitt.

---

## Abschnitt 2 – SQLite, Drizzle und Fachschema

**Beschreibung:** Persistenzschicht mit SQLite-Datei und Drizzle ORM. Tabellen für Stammdaten und Sud inkl. Kindtabellen gemäß ER-Modell. Migrationen so, dass lokal `data/app.db` und später `DATABASE_URL` funktionieren.

**Betroffene Dateien/Bereiche:**
- `src/db/schema.ts` (oder aufgeteilt unter `src/db/`)
- `src/db/index.ts` (Client, `DATABASE_URL`)
- Drizzle-Config, Migrationen unter `src/db/migrations/` bzw. `drizzle/`
- `.env.example` mit `DATABASE_URL=file:./data/app.db` und `TZ=Europe/Berlin`
- npm-Scripts: `db:generate`, `db:migrate`

**Abhängigkeiten:** Abschnitt 1.

**Datenmodell (minimal, MVP):**
- `hop_varieties`: Name, Standard-Alphasäure
- `malt_varieties`: Name, optionales EBC
- `yeast_strains`: Name, optionaler Typ (ober-/untergärig)
- `brews`: Name, Brautag (Datum ohne Uhrzeit), geplante Abfüllmenge, tatsächliche Abfüllmenge (optional), Status (offen/abgeschlossen), Notizen, Hefe-FK + Hefemenge, Hauptguss, Nachguss; optional Messfelder direkt am Sud **oder** eigene `gravity_readings`-Tabelle mit Messpunkt-Enum (vor Kochen / nach Kochen / nach Gärung) — eine Variante wählen und durchziehen
- `brew_malts`: Sud-FK, Malzsorte-FK, Menge kg
- `brew_hops`: Sud-FK, Hopfensorte-FK, Menge g, Kochdauer/Zeitpunkt, Typ (Vorderwürze/Kochhopfen/Whirlpool/Dry Hop), Alphasäure %
- `mash_steps`: Sud-FK, Temperatur, Zeit, Reihenfolge
- Keine Recipe-Tabelle, keine Plan/Ist-Doppelung
- Technische IDs intern; fachliche Eindeutigkeit Name + Brautag am Sud (Unique-Constraint)

**Akzeptanzkriterien:**
- Schema bildet alle MVP-Felder aus der Spezifikation ab.
- Migration läuft lokal und erzeugt eine SQLite-Datei.
- Foreign Keys von Sud-Kindern und Stammdaten-Referenzen sind gesetzt.
- Keine UI, keine Seed-Daten zwingend (Seeds erst in Abschnitt 5, falls nötig).

**Agent-Prompt-Hinweis:** Eine klare Entscheidung Messwerte-am-Sud vs. `gravity_readings` dokumentieren; nicht beides halb umsetzen.

---

## Abschnitt 3 – Domain-Typen und Mapping

**Beschreibung:** TypeScript-Typen und Mapper zwischen DB-Zeilen und Fachobjekten. Grundlage für Server Actions und spätere Berechnungen, ohne diese in V1 zu implementieren.

**Betroffene Dateien/Bereiche:**
- `src/domain/types.ts` (Brew, MaltCharge, HopAddition, MashStep, GravityReading, Stammdaten)
- `src/domain/mapping.ts` (Drizzle-Row → Domain)
- Enums: Hopfengabe-Typ, Sud-Status, Hefetyp, Messpunkt
- Optional `src/domain/copy-brew.ts` nur als **Typen/Schnittstelle** der Kopierregeln — Implementierung erst in Abschnitt 13

**Abhängigkeiten:** Abschnitt 2.

**Akzeptanzkriterien:**
- Domain-Typen decken das fachliche Modell der Spezifikation ab (inkl. optionaler Mess- und Abfüllfelder).
- Mapper kompilieren gegen das Drizzle-Schema.
- Keine UI, keine Mutationen.

**Agent-Prompt-Hinweis:** Keine IBU-/Alkohol-/Ausbeute-Funktionen anlegen.

---

## Abschnitt 4 – App-Shell, Navigation und Basis-UX

**Beschreibung:** Gemeinsames Layout: Navigation zu Archiv, Brautag/Sud, Stammdaten. Tablet-first: große Klickflächen, klarer Header, keine Auth-Gates.

**Betroffene Dateien/Bereiche:**
- `src/app/layout.tsx`
- `src/components/` (Nav, PageHeader)
- Routen-Platzhalter: `src/app/archive/`, `src/app/brews/`, `src/app/brew-day/`, `src/app/master-data/`
- Tailwind-Anpassungen für Touch-Targets (große Buttons, ausreichend Abstand)

**Abhängigkeiten:** Abschnitt 1 (Layout-Komponenten von shadcn). Fachdaten aus 2/3 nicht zwingend, Links dürfen auf leere Seiten zeigen.

**Akzeptanzkriterien:**
- Alle Hauptbereiche sind per Navigation erreichbar.
- Layout ist auf Tablet-Breite bedienbar (große Nav-Ziele).
- Keine Login-Seite, keine geschützten Routen.
- Platzhalterseiten erklären kurz den Bereich, ohne CRUD.

**Agent-Prompt-Hinweis:** Keine Formulare für Sude/Stammdaten in diesem Abschnitt.

---

## Abschnitt 5 – Stammdaten pflegen

**Beschreibung:** CRUD für Hopfensorten, Malzsorten und Hefestämme. Listen + Anlegen/Bearbeiten/Löschen. Standard-Alphasäure nur als Vorschlag an der Hopfensorte, nicht als Sud-Istwert.

**Betroffene Dateien/Bereiche:**
- `src/app/master-data/` (Unterseiten Hopfen, Malz, Hefe)
- Server Actions unter `src/app/master-data/actions.ts` oder analog
- shadcn Form/Table/Dialog
- Optional Seed mit wenigen Beispielsorten zum manuellen Testen

**Abhängigkeiten:** Abschnitte 2, 3, 4.

**Akzeptanzkriterien:**
- Hopfen: Name + Standard-Alphasäure anlegen, ändern, listen.
- Malz: Name + optionales EBC.
- Hefe: Name + optionaler Typ (ober-/untergärig).
- Validierung: Namen Pflicht; numerische Felder plausibel.
- Löschen: Verhalten bei referenzierten Einträgen definieren und umsetzen (z. B. verhindern, solange Suds referenzieren) — in der Agent-Anfrage explizit machen.
- Keine Änderung der Alphasäure an der Sorte schreibt bestehende Hopfengaben um.

**Agent-Prompt-Hinweis:** Drei ähnliche CRUDs in einer Anfrage bündeln; Sud-Formulare nicht anfassen.

---

## Abschnitt 6 – Leeren Sud anlegen und Stammdaten des Suds

**Beschreibung:** Neuen Sud leer anlegen. Pflichtnahe Felder: Name, Brautag (Default: heutiges Datum in `Europe/Berlin`, ohne Uhrzeit), geplante Abfüllmenge. Speichern erzeugt einen unabhängigen Sud. Übersicht/Liste rudimentär, damit man den Sud öffnen kann.

**Betroffene Dateien/Bereiche:**
- `src/app/brews/new/`, `src/app/brews/[id]/`
- Server Actions: create/update der Kopfdaten
- `src/app/archive/page.tsx` als minimale Liste (Name, Brautag, Status) — Suche erst in 14

**Abhängigkeiten:** Abschnitte 2, 3, 4. Stammdaten (5) noch nicht nötig für einen wirklich leeren Sud.

**Akzeptanzkriterien:**
- Leerer Sud lässt sich anlegen; Brautag ist vorausgefüllt und änderbar.
- Unique-Regel Name + Brautag wird bei Konflikt verständlich gemeldet.
- Sud ist in einer einfachen Liste sichtbar und über Detailroute öffnbar.
- Kindlisten (Malz, Hopfen, …) dürfen leer sein.
- Kein Kopieren in diesem Abschnitt.

**Agent-Prompt-Hinweis:** Nur Kopfdaten; keine Schüttung/Hopfengaben.

---

## Abschnitt 7 – Schüttung

**Beschreibung:** Beliebig viele Malzpositionen am Sud: Sorte aus Stammdaten + Menge in kg. Hinzufügen, Ändern, Entfernen, Zwischenspeichern.

**Betroffene Dateien/Bereiche:**
- Sud-Detail / Teilformular Schüttung
- Server Actions für `brew_malts`
- Select der Malzsorten aus Stammdaten

**Abhängigkeiten:** Abschnitte 5 und 6.

**Akzeptanzkriterien:**
- Mehrere Positionen pro Sud möglich.
- Menge in kg speicherbar.
- Leere Schüttung bleibt gültig.
- UI touch-tauglich (große Buttons zum Zeile hinzufügen/entfernen).

---

## Abschnitt 8 – Hopfengaben

**Beschreibung:** Beliebig viele Hopfengaben: Sorte, Menge g, Kochdauer/Zeitpunkt, Typ, Alphasäure % (am Sud gespeichert, nicht live von der Sorte nachgezogen nach dem Setzen). Beim Hinzufügen Standard-Alphasäure der Sorte als Vorschlag übernehmen.

**Betroffene Dateien/Bereiche:**
- Sud-Teilformular Hopfen
- Server Actions für `brew_hops`
- Typ-Enum-UI (Vorderwürze, Kochhopfen, Whirlpool, Dry Hop)

**Abhängigkeiten:** Abschnitte 5 und 6.

**Akzeptanzkriterien:**
- Alle Felder der Spezifikation speicherbar.
- Alphasäure der Gabe ist unabhängig von späteren Stammdaten-Änderungen.
- Neue Gabe übernimmt Vorschlag aus Standard-Alphasäure der gewählten Sorte.
- Sortierung der Sortenauswahl: zuletzt in **diesem** Sud verwendete Sorten oben (UX-Leitplanke).
- Keine IBU-Berechnung.

---

## Abschnitt 9 – Hefe und Wasser

**Beschreibung:** Genau eine Hefe (Stamm + Menge g) sowie Hauptguss und Nachguss in Litern am Sud. Kein Mischen mehrerer Hefen. Kein pH, keine Salze.

**Betroffene Dateien/Bereiche:**
- Sud-Teilformulare Hefe und Wasser
- Update der Brew-Kopf-/Braufelder (Hefen-FK, Mengen)

**Abhängigkeiten:** Abschnitte 5 und 6.

**Akzeptanzkriterien:**
- Ein Hefestamm + Menge speicherbar; kein zweites Hefe-Feld.
- Hauptguss und Nachguss in Litern, direkt am Sud, ohne Plan/Ist-Trennung.
- Felder optional leer lassen können (schnelle Eingabe, wenige Pflichtfelder), sofern das Schema NULLs erlaubt — sonst klare Pflicht nur wo fachlich nötig.

---

## Abschnitt 10 – Maischerasten

**Beschreibung:** Beliebig viele Rasten mit Temperatur und Zeit. Reihenfolge erhalten. Keine Plan/Ist-Unterscheidung.

**Betroffene Dateien/Bereiche:**
- Sud-Teilformular Maische
- Server Actions für `mash_steps` (inkl. Sortierung/Up-Down oder Einfügereihenfolge)

**Abhängigkeiten:** Abschnitt 6.

**Akzeptanzkriterien:**
- Rasten anlegen, ändern, löschen, Reihenfolge nachvollziehbar.
- Temperatur und Zeit speicherbar.
- Leere Rastliste gültig.

---

## Abschnitt 11 – Messwerte

**Beschreibung:** Drei Messpunkte (vor Kochen, nach Kochen, nach Gärung), je optional: °P (maßgeblich), optisches °P, Volumen Liter. Keine weiteren Messpunkte. Keine Alkoholberechnung.

**Betroffene Dateien/Bereiche:**
- Sud-Teilformular Messwerte
- Persistenz gemäß in Abschnitt 2 gewähltem Modell
- Domain-Mapping für die drei Zeitpunkte

**Abhängigkeiten:** Abschnitte 3 und 6.

**Akzeptanzkriterien:**
- Alle neun optionalen Felder (3×3) unabhängig speicherbar.
- UI gruppiert klar nach Messpunkt.
- Optisches °P ist nur Dokumentation, kein Rechenfeld in V1.
- Werte in °P, nicht als Dichte.

---

## Abschnitt 12 – Abfüllung, Notizen, Status, Zwischenspeichern

**Beschreibung:** Geplante Abfüllmenge jederzeit änderbar; tatsächliche Abfüllmenge optional. Freie Notizen. Status offen/abgeschlossen, rein informativ. Jederzeit speichern; abgeschlossene Sude bleiben voll editierbar.

**Betroffene Dateien/Bereiche:**
- Sud-Kopf/Abschlussbereich
- Status-Toggle oder Select
- Speichern-Button, der den gesamten bisher vorhandenen Sud-Stand persistiert (oder konsistente Teilspeicher wie bisher)

**Abhängigkeiten:** Abschnitt 6; sinnvoll nach 7–11, damit „vollständig bearbeitbar“ alle Felder einschließt.

**Akzeptanzkriterien:**
- Statuswechsel ändert keine Sperre der Formulare.
- Tatsächliche Abfüllmenge kann leer bleiben.
- Notizen als Freitext.
- Speichern funktioniert unabhängig vom Status.
- Keine Uhrzeit am Brautag.

---

## Abschnitt 13 – Sud kopieren

**Beschreibung:** Aus einem bestehenden Sud einen neuen, vollständig unabhängigen Sud erzeugen. Kopierregeln strikt laut Spezifikation. Keine Restbeziehung zwischen Quelle und Kopie.

**Betroffene Dateien/Bereiche:**
- Action `copyBrew(sourceId)` in `src/domain/` + Server Action
- UI: Button in Archiv und/oder Sud-Detail
- Danach Redirect auf den neuen Sud (Bearbeiten)

**Abhängigkeiten:** Abschnitte 7–12 (sonst unvollständige Kopie). Abschnitt 5 für referenzierte Stammdaten-FKs.

**Kopierregeln:**
- Übernehmen: Name, Abfüllmenge (geplant), Schüttung, Hopfengaben (Sorte, Menge, Zeitpunkt, Typ, Alphasäure), Hefe+Menge, Wasser, Maischerasten.
- Nicht übernehmen: Würzemessungen, tatsächliche Abfüllmenge, Status (neuer Sud = offen), Brautag der Quelle (neuer Brautag = heute, änderbar).
- Name zunächst identisch; Unique Name+Brautag beachten (Konflikt lösen, z. B. gleicher Name am neuen Datum ist erlaubt).

**Akzeptanzkriterien:**
- Kopie hat neue ID; Änderungen an Quelle oder Kopie beeinflussen die jeweils andere nicht.
- Ausgeschlossene Felder sind leer bzw. Default, nicht die der Quelle.
- Alle übernommenen Kindzeilen sind neue Zeilen (keine geteilten IDs).
- Nach dem Kopieren ist der neue Sud bearbeitbar wie ein leer angelegter Sud.

**Agent-Prompt-Hinweis:** Keine „Rezeptverknüpfung“, kein Sync.

---

## Abschnitt 14 – Archiv: Liste, Suche, Filter, Detail

**Beschreibung:** Archiv zeigt alle Sude mit Brautag, Name, Status. Suche und Filter. Detailansicht zeigt sämtliche gespeicherten Daten (lesen + Link zum Bearbeiten, oder dieselbe Edit-Ansicht). Keine separate Rezeptsuche.

**Betroffene Dateien/Bereiche:**
- `src/app/archive/page.tsx` und ggf. `src/app/archive/[id]/`
- Query-Parameter oder Client-Filter: Textsuche Name, Filter Status, Sortierung Brautag
- Detail: alle Sektionen aus 6–12 anzeigen

**Abhängigkeiten:** Abschnitt 6 mindestens; vollständig nach 12–13.

**Akzeptanzkriterien:**
- Liste enthält mindestens Brautag, Name, Status.
- Suche findet Sude über die Bezeichnung.
- Filter nach Status (offen/abgeschlossen) und sinnvoll nach Brautag (z. B. Sortierung neueste zuerst).
- Detail zeigt Schüttung, Hopfen, Hefe, Wasser, Maische, Messwerte, Abfüllung, Notizen.
- Keine Rezept-Entität, keine zweite Suchwelt.

---

## Abschnitt 15 – Brautag-Ansicht (schnelle Eingabe)

**Beschreibung:** Dedizierte Brautag-Oberfläche: ein geöffneter Sud, tablet-first, große Targets, Messwerte am jeweiligen Punkt, Hopfen-Sortenauswahl mit „zuletzt in diesem Sud verwendet oben“, jederzeit speichern. Fachlich dieselben Daten wie die Sud-Bearbeitung, UX auf Brautag optimiert.

**Betroffene Dateien/Bereiche:**
- `src/app/brew-day/` (Sud wählen oder `brew-day/[id]`)
- Bestehende Formularbausteine wiederverwenden, Layout straffen (Abschnitte, große Inputs)
- Einstieg: offenen Sud des heutigen Datums vorschlagen, sonst Auswahl aus offenen Suden

**Abhängigkeiten:** Abschnitte 8, 11, 12, 14 (Auswahl existierender Sude).

**Akzeptanzkriterien:**
- Am Brautag sind die wichtigsten Felder ohne Desktop-Feinarbeit bedienbar.
- Speichern jederzeit möglich.
- Abgeschlossene Sude bleiben bearbeitbar, wenn bewusst geöffnet.
- Keine neuen Felder gegenüber dem Datenmodell.
- Wenige Pflichtfelder; leere optionale Blöcke blockieren Speichern nicht.

**Agent-Prompt-Hinweis:** Keine Timer, keine Offline-PWA.

---

## Abschnitt 16 – Betrieb und Deploy (LXC, systemd)

**Beschreibung:** Produktionsnahe Artefakte ohne Docker: systemd-Unit, Beispiel-Env, Deploy-Skript. App als Next-Standalone, SQLite unter `/var/lib/brau-app/app.db`, Bind 127.0.0.1:3000, TZ Europe/Berlin.

**Betroffene Dateien/Bereiche:**
- `deploy/brau-app.service`
- `deploy/.env.example` bzw. `deploy/env.example`
- `deploy/deploy.sh` (rsync/scp-Annahme, `systemctl restart`)
- Kurze Betriebsnotizen in `README.md` (Pfade `/opt/brau-app`, Node 22, Reverse-Proxy, Firewall-Hinweis)
- Sicherstellen, dass Standalone-Build und `DATABASE_URL=file:/var/lib/brau-app/app.db` dokumentiert und im Startprozess verwendet werden

**Abhängigkeiten:** Abschnitt 1 (Build). Inhaltlich unabhängig von UI; Abnahme des Gesamt-MVP nach 15.

**Akzeptanzkriterien:**
- `npm run build` erzeugt Standalone-Output.
- Unit-Datei startet Node auf dem Standalone-Server, Working Directory und Env klar.
- Persistenzpfad und `DATABASE_URL` sind dokumentiert.
- Kein Dockerfile als Betriebsgrundlage.
- Skript beschreibt Restart nach Deploy; keine Kubernetes-/Docker-Annahmen.

**Agent-Prompt-Hinweis:** Keine echte Server-Anmeldung nötig; Dateien und lokale Build-Prüfung reichen.

---

## Was bewusst nicht in eigenen Abschnitten landet

| Thema | Grund |
| --- | --- |
| Auth / geschützte Routen | Spezifikation: Einzelnutzer, kein Login |
| IBU, Ausbeute, Alkohol | V2 |
| JSON/BeerXML-Import, PDF/CSV-Export | V2 |
| Sonstige Zutaten, Wasserchemie | V2 |
| Timer, PWA-Offline, Mehrbenutzer | V2 |
| Docker/K8s/Postgres/Redis | bewusst ausgeschlossen |

---

## Vorschlag für Agent-Anfragen (Copy-Paste-Reihenfolge)

1. Abschnitt 1 ausführen  
2. Abschnitt 2 ausführen  
3. Abschnitt 3 ausführen  
4. Abschnitt 4 ausführen  
5. Abschnitt 5 ausführen  
6. Abschnitt 6 ausführen  
7. Abschnitte 7, 8, 9, 10, 11 nacheinander (untereinander nur schwach abhängig, alle brauchen 6; 7 und 8 brauchen 5)  
8. Abschnitt 12 ausführen  
9. Abschnitt 13 ausführen  
10. Abschnitt 14 ausführen  
11. Abschnitt 15 ausführen  
12. Abschnitt 16 ausführen (kann nach Abschnitt 1 vorgezogen werden, dann nach 15 nur Pfade/Env gegenprüfen)

Jede Anfrage sollte den **vollständigen Abschnitt** (Titel bis Akzeptanzkriterien) plus den Satz enthalten: *Nur diesen Abschnitt umsetzen, keinen Code für spätere Abschnitte, Spezifikation in `specification.md` einhalten.*
