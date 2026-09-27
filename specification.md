# Brau-App: Features und Architektur

Dokumentations-App zur Erfassung und Wiederholung von Bieren bzw. Suden.

---

# Feature-Liste

## Rahmenbedingungen

- Einzelnutzer, kein Login/keine Benutzerverwaltung
- Fokus: möglichst schnelle Dateneingabe am Brautag
- Online-Betrieb vorausgesetzt, keine Offline-Funktion nötig
- Die zentrale fachliche Einheit ist ein **Sud**
- Die App verwaltet keine getrennten Rezepte
- Ein neuer Sud kann entweder:
  - komplett leer angelegt werden oder
  - aus einem bereits vorhandenen Sud kopiert werden
- Beim Kopieren entsteht ein vollständig unabhängiger neuer Sud. Nach dem Kopieren bestehen keine Beziehungen zwischen den beiden Suden. Änderungen an einem Sud haben keinerlei Auswirkungen auf den anderen.

---

# MVP – Version 1

## 1. Sudverwaltung

### Neuen Sud anlegen

Ein neuer Sud kann leer angelegt werden.

Ein Sud enthält:

- Name/Bezeichnung des Suds
- Brautag
- geplante bzw. gewünschte Abfüllmenge
- Schüttung
- Hopfengaben
- Hefe
- Wasser
- Maischerasten
- optionale Notizen

### Sud aus bestehendem Sud kopieren

Beim Kopieren eines bestehenden Suds werden dessen Werte als Ausgangspunkt in einen neuen Sud übernommen.

Kopiert werden insbesondere:

- Name/Bezeichnung
- Abfüllmenge
- sämtliche Malzpositionen mit Mengen
- sämtliche Hopfengaben mit:
  - Hopfensorte
  - Menge
  - Kochdauer/Zeitpunkt
  - Typ
  - Alphasäure
- Hefe und Menge
- Wassermengen
- Maischerasten mit Temperatur und Zeit

Nicht als Messergebnis übernommen werden:

- Würzemessungen
- tatsächliche Abfüllmenge
- Status
- Brautag des ursprünglichen Suds

Der neue Sud ist nach dem Kopieren vollständig unabhängig vom ursprünglichen Sud.

Der Name wird zunächst übernommen. Der Brautag wird automatisch auf das aktuelle Datum gesetzt und kann geändert werden.

---

## 2. Stammdaten

Zentrale Listen für wiederverwendbare Auswahlwerte.

### Hopfensorten

- Name
- Standard-Alphasäure als Vorschlagswert

Die Alphasäure einer konkreten Hopfengabe wird direkt im jeweiligen Sud gespeichert.

### Malzsorten

- Name
- optional Farbe/EBC

### Hefestämme

- Name
- optional Typ (ober-/untergärig)

Die Stammdaten können gepflegt werden.

Bereits erfasste Sude können die Stammdaten direkt referenzieren. Die Stammdaten ändern sich grundsätzlich nicht; insbesondere die Alphasäure wird nicht dauerhaft an der Hopfensorte geändert, sondern pro Hopfengabe angegeben.

---

## 3. Schüttung

Die Schüttung ist eine beliebig lange Liste aus:

- Malzsorte
- Menge in kg

---

## 4. Hopfengaben

Ein Sud kann beliebig viele Hopfengaben enthalten.

Jede Hopfengabe enthält:

- Hopfensorte
- Menge in g
- Kochdauer bzw. Zeitpunkt
- Typ:
  - Vorderwürze
  - Kochhopfen
  - Whirlpool
  - Dry Hop
- Alphasäure in %

Für die spätere IBU-Berechnung ist bei Kochhopfen ausschließlich die Kochdauer relevant.

Bei nicht kochenden Hopfengaben dient der Zeitpunkt ausschließlich der Dokumentation und späteren Reproduzierbarkeit. Für solche Gaben kann beispielsweise `0 min` verwendet werden.

Wenn sich die tatsächlich verwendete Menge oder Alphasäure gegenüber einem ursprünglich übernommenen Wert unterscheidet, wird der Wert des Suds direkt angepasst. Es gibt keine getrennten Plan- und Istwerte.

---

## 5. Hefe

Pro Sud wird genau **eine Hefesorte** verwendet.

Ein Sud enthält:

- Hefestamm
- Menge in g

Das Mischen mehrerer Hefesorten wird nicht unterstützt.

---

## 6. Maische

Die Maische besteht aus beliebig vielen Rasten.

Jede Rast enthält:

- Temperatur
- Zeit

Es wird nicht zwischen geplanter und tatsächlicher Rast unterschieden. Die gespeicherten Werte beschreiben den tatsächlich gebrauten Sud.

---

## 7. Wasser

Für den Sud werden Wassermengen erfasst:

- Hauptguss
- Nachguss

Einheit ist **Liter**.

Die Mengen können beim Brauen direkt angepasst werden. Es gibt keine getrennten Plan- und Ist-Felder.

Wasser-pH und Mineral-/Salzwerte gehören nicht zum MVP.

---

## 8. Messwerte und Braudokumentation

Messwerte werden direkt am Sud gespeichert.

Es gibt drei definierte Messpunkte:

### Vor dem Kochen

Optional:

- Würze in °P
- optisch bestimmte Würze in °P
- Volumen in Litern

### Nach dem Kochen

Optional:

- Würze in °P
- optisch bestimmte Würze in °P
- Volumen in Litern

### Nach der Gärung

Optional:

- Würze in °P
- optisch bestimmte Würze in °P
- Volumen in Litern

Es wird nicht die Dichte selbst gespeichert, sondern direkt der Wert in **Grad Plato (°P)**.

Der aus der Dichte bestimmte °P-Wert ist der für spätere Berechnungen maßgebliche Wert.

Ein zusätzlich erfasster optisch bestimmter °P-Wert dient ausschließlich als zusätzliche Information bzw. Vergleichswert und wird nicht für Berechnungen verwendet.

Die Messwerte nach der Gärung werden unter anderem für eine spätere Berechnung des Alkoholgehalts benötigt.

---

## 9. Abfüllung

Ein Sud enthält eine Abfüllmenge.

Diese wird beim Anlegen bzw. Kopieren übernommen und kann jederzeit geändert werden.

Zusätzlich kann die **tatsächlich abgefüllte Menge in Litern** erfasst werden.

Die tatsächliche Abfüllmenge ist optional und kann auch erst später eingetragen werden.

---

## 10. Notizen und Abschluss

Pro Sud können freie Notizen erfasst werden.

Ein Sud kann als:

- offen
- abgeschlossen

markiert werden.

Der Status ist rein informativ. Auch ein abgeschlossener Sud bleibt vollständig bearbeitbar.

Ein Sud kann jederzeit zwischengespeichert werden, unabhängig vom Status.

Der Brautag wird beim Anlegen automatisch auf das aktuelle Datum gesetzt und kann geändert werden.

Eine Uhrzeit wird nicht gespeichert.

Name und Brautag bilden die eindeutige fachliche Identifikation eines Suds.

---

# 11. Archiv / Historie

Das Archiv enthält alle vorhandenen Sude.

Für jeden Sud werden mindestens angezeigt:

- Brautag
- Name/Bezeichnung
- Status

Die Detailansicht zeigt sämtliche für den Sud gespeicherten Daten.

Sude können gesucht und gefiltert werden.

Eine separate Rezeptsuche ist nicht vorgesehen.

---

# Spätere Erweiterungen (V2+)

- JSON-Import von maischemalzundmehr.de
- Weitere Import-Quellen, z. B. BeerXML
- Automatische IBU-Berechnung aus Alphasäure + Menge + Kochzeit
- Berechnung der Sudhausausbeute
- Berechnung des Alkoholgehalts
- Sonstige Zutaten als eigene Kategorie:
  - Wasser-Salze
  - Klärmittel wie Irish Moss
  - Gewürze
- Statistiken/Auswertungen über mehrere Sude
  - z. B. Ausbeute-Trends
- Export einzelner Sude, z. B. PDF/CSV
- Erinnerungen/Timer für Rasten und Hopfengaben
- Mehrbenutzer-/Team-Funktion, falls später erforderlich
- Wasser-pH und Mineral-/Salzwerte

---

# Tech-Stack und Architektur

## Rahmen

- Einzelnutzer, kein Login
- Schnelle Eingabe am Brautag
- Online, kein Offline
- Betrieb lokal entwickeln, produktiv in einem **Proxmox-LXC**
- Kein Docker erforderlich

## Stack

- **App:** Next.js (App Router) + TypeScript
  - UI und API in einer Codebasis
  - Server Actions für Formulare
  - Standalone-Build als normales Node-Projekt
- **UI:** Tailwind + shadcn/ui
  - touch-tauglich
  - große Targets
  - schnelle Formulare
- **Daten:** SQLite + Drizzle ORM
  - eine Datei im LXC
  - kein zusätzlicher Datenbankdienst
- **Runtime:** Node 22, Next standalone
- **Betrieb:** systemd-Unit `brau-app.service`

Bewusst nicht:

- Auth
- Postgres
- Redis
- Docker
- Kubernetes
- PWA-Offline

---

# Betriebsmodell

```mermaid
flowchart LR
  subgraph dev [Lokal]
    NextDev[Next.js Dev]
    SqliteDev[data/app.db]
    NextDev --> SqliteDev
  end

  subgraph proxmox [Proxmox]
    Proxy[ReverseProxy]
    Lxc[LXC]
    App[systemd brau-app]
    Data["/var/lib/brau-app"]
    Proxy --> Lxc
    Lxc --> App
    App --> Data
  end
```

- LXC: unprivileged, Debian 12/13 oder Ubuntu LTS
- Node 22 per NodeSource oder nvm
- App unter `/opt/brau-app`
- systemd startet den Next-Standalone-Server
- App lauscht auf `127.0.0.1:3000` oder der LXC-IP:3000
- Bestehender Reverse-Proxy terminiert HTTPS und leitet zur App weiter
- Persistenz:
  - `/var/lib/brau-app/app.db`
- `DATABASE_URL=file:/var/lib/brau-app/app.db`
- `TZ=Europe/Berlin`
- Deploy per `scp`/`rsync` und `systemctl restart brau-app`
- Kein Dockerfile als Betriebsgrundlage
- Firewall: Nur der Reverse-Proxy benötigt Zugriff auf den App-Port

---

# Fachliches Datenmodell (MVP)

Die zentrale fachliche Einheit ist **Sud**.

Es gibt keine separate Recipe-/Rezept-Entität.

```mermaid
erDiagram
  HopVariety ||--o{ BrewHop : used
  MaltVariety ||--o{ BrewMalt : used
  YeastStrain ||--o{ Brew : used
  Brew ||--|{ BrewMalt : schuettung
  Brew ||--o{ BrewHop : gaben
  Brew ||--o{ MashStep : rasten
  Brew ||--o{ GravityReading : messungen
```

## Stammdaten

### HopVariety

- Name
- Standard-Alphasäure

### MaltVariety

- Name
- optional EBC

### YeastStrain

- Name
- optional Typ

## Brew / Sud

Ein Sud enthält:

### Allgemeine Daten

- Name/Bezeichnung
- Brautag
- Abfüllmenge
- tatsächlich abgefüllte Menge
- Status
- Notizen

### Braudaten

- Schüttung
- Hopfengaben
- Hefe
- Wassermengen
- Maischerasten

### Messwerte

- °P vor dem Kochen
- optisch bestimmter °P-Wert vor dem Kochen
- Volumen vor dem Kochen
- °P nach dem Kochen
- optisch bestimmter °P-Wert nach dem Kochen
- Volumen nach dem Kochen
- °P nach der Gärung
- optisch bestimmter °P-Wert nach der Gärung
- Volumen nach der Gärung

Alle Daten eines Suds beschreiben den tatsächlich gebrauten Sud. Es gibt innerhalb des Suds keine getrennten Plan- und Ist-Datensätze.

Beim Kopieren eines Suds wird ein neuer, unabhängiger Sud erzeugt. Die vorhandenen Werte werden als Ausgangswerte übernommen und können anschließend vollständig verändert werden.

---

# App-Struktur

- `src/app/`
  - Sude
  - Stammdaten
  - Brautag
  - Archiv
- `src/app/api/` oder Server Actions
  - Mutationen
  - kein separates Backend
- `src/domain/`
  - Typen
  - Mapping und spätere Berechnungen
- `src/db/`
  - Drizzle-Schema
  - Migrationen
- `deploy/`
  - `brau-app.service`
  - Beispiel-Env
  - `deploy.sh`

---

# UX-Leitplanken Brautag

- Tablet-first
- große Buttons
- wenige Pflichtfelder
- schnelle Eingabe
- bestehende Werte beim Kopieren vorausgefüllt
- Hopfen: zuletzt im aktuellen Sud verwendete Sorten oben
- Messwerte direkt am jeweiligen Messpunkt
- jederzeitiges Zwischenspeichern
- auch abgeschlossene Sude vollständig bearbeitbar
- Archiv mit Liste und Detailansicht

---

# Was V1 bewusst weglässt

- IBU-Berechnung
- Sudhausausbeute-Berechnung
- Alkoholberechnung
- JSON-Import
- BeerXML
- sonstige Zutaten
- Statistiken
- PDF/CSV-Export
- Timer
- Mehrbenutzer
- Wasser-pH und Mineral-/Salzwerte
- weitere Messpunkte außerhalb der drei definierten Messzeitpunkte

Die Datenstruktur soll spätere Erweiterungen ermöglichen, ohne wieder eine separate Rezept-/Sud-Trennung einzuführen.
