# Brau-App: Anforderungen

Dokumentations-App zur Erfassung und Wiederholung von Bieren bzw. Suden.

---

# Feature-Liste

## Rahmenbedingungen

- Einzelnutzer, keine Benutzerverwaltung
- Zugang mit Benutzername und Passwort (HTTP Basic Auth), wie bei der Finanzprognose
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

# Betrieb und Updates

## Umgebung

- Die App läuft als **Docker-Container** in einer **Debian-VM** (Debian 12/13) auf Proxmox.
- In derselben VM läuft bereits der Container der **Finanzprognose**. Beide Apps laufen parallel und dürfen sich nicht gegenseitig stören (eigener Container, eigenes Installationsverzeichnis, eigene Daten, eigene NAS-Freigabe).
- Kein Reverse-Proxy: Die App wird direkt über IP und Port der VM aufgerufen. Sie bekommt einen eigenen Port; Standard ist **8081** (die Finanzprognose belegt 8080). Der Port ist bei der Installation einstellbar.
- Die Daten liegen außerhalb des Containers auf der VM und überstehen Updates.

## Updates

- Jedes GitHub-Release baut ein Docker-Image und veröffentlicht es auf ghcr.io; auf der VM wird nichts gebaut und es liegt dort kein Quellcode.
- Updates werden **gezogen, nicht geschoben**: Die VM holt neue Releases selbst ab, niemand greift von außen auf sie zu.
- Verwaltet werden die Updates mit **What's Up Docker (WUD)**, das als eigener Container auf der VM läuft. WUD ist die gemeinsame Oberfläche für alle Apps auf der VM (Brau-App, später auch weitere): Es zeigt neue Versionen an und spielt sie ein. Die Brau-App bringt dafür keinen eigenen Update-Code mit.
- Pro App ist einstellbar, ob neue Releases automatisch eingespielt oder nur angezeigt werden.
- **Kein automatisches Zurückrollen.** Klappt ein Release nicht, wird ein neues Release mit einer Korrektur veröffentlicht.
- Startet die App zum ersten Mal mit einer neuen Version, kopiert sie ihre Datenbank, **bevor** sie die Datenbank an die neue Version anpasst. So gehen bei einem fehlerhaften Release keine Einträge seit der letzten Sicherung verloren. Diese Kopien werden nie gelöscht.

## Sicherung

- Die Daten werden aufs NAS gesichert, **sobald seit einer Stunde keine Änderung mehr gekommen ist** und es seit der letzten Sicherung Änderungen gibt. Ein Brautag ist damit etwa eine Stunde nach der letzten Eingabe gesichert und nicht erst in der Nacht.
- Kommen ununterbrochen Änderungen, wird trotzdem spätestens einige Stunden nach der ersten ungesicherten Änderung gesichert (Vorschlag: 4 Stunden).
- Startet die App neu (z. B. nach einem Update) und gibt es ungesicherte Änderungen, gilt dieselbe Regel ab der letzten Änderung weiter.
- Wie bei der Finanzprognose:
  - alte Stände werden nie gelöscht
  - eine Marker-Datei im Zielordner verhindert, dass Sicherungen bei nicht eingebundenem NAS unbemerkt auf der lokalen Platte landen
  - nach einem Fehler wird es regelmäßig erneut versucht; ein Fehler wird in der App deutlich angezeigt
  - die App zeigt, wann zuletzt gesichert wurde, und die Sicherung ist auch per Knopf auslösbar
- Die Brau-App nutzt eine **eigene NAS-Freigabe**, nicht die der Finanzprognose. Sie wird bei der Installation eingerichtet.

## Installation

- Die Einrichtung auf der VM soll so einfach sein wie bei der Finanzprognose: ein Skript, das die App einrichtet, die NAS-Freigabe einbindet und die Einstellungen (Port, Passwort, Freigabe) abfragt. Was schon eingerichtet ist (Docker, Login bei ghcr.io, WUD), wird wiederverwendet.

## Offene Punkte

- Lassen sich Updates in WUD per Klick starten, oder nur automatisch? Vor der Festlegung in der WUD-Dokumentation prüfen.
- Wo liegen die Teile, die für alle Apps gleich sind (Installationsskript, NAS-Einbindung, Sicherungslogik)? Gemeinsames Repository oder je App?
- Wird die Finanzprognose ebenfalls auf WUD umgestellt?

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
