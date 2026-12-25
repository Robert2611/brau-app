# Brau-App: Anforderungen

Dokumentations-App zur Erfassung und Wiederholung von Bieren bzw. Suden. Aufbau und Bedienung der Oberfläche beschreibt [`ui-concept.md`](ui-concept.md), die Technik [`architecture.md`](architecture.md).

---

# Feature-Liste

## Rahmenbedingungen

- Einzelnutzer, keine Benutzerverwaltung
- Zugang mit Benutzername und Passwort (HTTP Basic Auth), wie bei der Finanzprognose
- **Sprache:** Code, Kommentare, Datei-, Feld- und Befehlsnamen sind englisch. Nur die Oberfläche (Texte, die der Nutzer sieht) ist deutsch.
- Fokus: möglichst schnelle Dateneingabe am Brautag
- Ein Sud wird schon vor dem Brautag geplant und angelegt, damit die Zutaten bestellt werden können
- Online-Betrieb vorausgesetzt, keine Offline-Funktion nötig
- Die zentrale fachliche Einheit ist ein **Sud**
- Die App verwaltet keine getrennten Rezepte
- Ein neuer Sud kann entweder:
  - komplett leer angelegt werden,
  - aus einem bereits vorhandenen Sud kopiert werden oder
  - aus einem Rezept von maischemalzundmehr.de entstehen (Abschnitt 13)
- Beim Kopieren entsteht ein vollständig unabhängiger neuer Sud. Nach dem Kopieren bestehen keine Beziehungen zwischen den beiden Suden. Änderungen an einem Sud haben keinerlei Auswirkungen auf den anderen.

---

# MVP – Version 1

## 1. Sudverwaltung

### Neuen Sud anlegen

Ein neuer Sud kann leer angelegt werden.

Ein Sud enthält:

- Name/Bezeichnung des Suds
- Brautag (darf leer bleiben, solange er nicht feststeht)
- geplante bzw. gewünschte Abfüllmenge
- Schüttung
- Hopfengaben
- Hefe
- Wasser
- Einmaischtemperatur und Maischerasten
- Gesamtkochdauer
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
- geplante Einmaischtemperatur und Maischerasten mit geplanter Temperatur und Dauer
- Gesamtkochdauer
- Zucker pro Flasche und Flaschengröße
- Beschreibung und Etikettenname

Nicht als Messergebnis übernommen werden:

- Würzemessungen
- gemessene Temperaturen und Dauern der Maische, Jodprobe
- Uhrzeiten
- Gärbeginn, Gärtemperatur und Abfülldatum
- tatsächliche Abfüllmenge
- Notizen
- die übrigen eigenen Texte für das Etikett
- Status
- Brautag des ursprünglichen Suds

Der neue Sud ist nach dem Kopieren vollständig unabhängig vom ursprünglichen Sud.

Der Name wird zunächst übernommen. Der Brautag bleibt leer, bis er eingetragen wird.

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

Die Stammdaten können gepflegt werden. Nicht mehr benötigte Einträge werden archiviert statt gelöscht: Sie fehlen dann in den Auswahllisten, bleiben in bestehenden Suden aber sichtbar.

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

Für die Berechnung der Bittere (Abschnitt 12) ist bei Kochhopfen ausschließlich die Kochdauer relevant.

Bei allen anderen Hopfengaben dient der Zeitpunkt ausschließlich der Dokumentation und späteren Reproduzierbarkeit. Für solche Gaben kann beispielsweise `0 min` verwendet werden.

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

Die Maische besteht aus dem Einmaischen und beliebig vielen Rasten. Rasten sind durchnummeriert und haben keine Namen.

- **Einmaischen:** Temperatur geplant und gemessen
- **Jede Rast:** Temperatur und Dauer, jeweils geplant und gemessen
- **Jodprobe:** in Ordnung ja/nein

Nur hier und bei der Abfüllmenge gibt es getrennte geplante und tatsächliche Werte. Bei der Maische ist das nötig, weil sich Temperatur und Dauer am Brautag nicht immer genau einhalten lassen. Alle gemessenen Werte sind optional.

Beginn und Ende einer Rast sowie der Zeitpunkt des Einmaischens können per Knopf als Uhrzeit festgehalten werden. Aus Beginn und Ende berechnet die App die gemessene Dauer. Uhrzeiten und Dauer sind korrigierbar.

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

Außerdem werden die Gesamtkochdauer in Minuten und optional der Kochbeginn als Uhrzeit (per Knopf) erfasst.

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

Der aus der Dichte bestimmte °P-Wert ist der für Berechnungen maßgebliche Wert.

Der optisch bestimmte °P-Wert ist ein Vergleichswert. Für Berechnungen wird er nur verwendet, wenn der Wert aus der Dichte fehlt. Eingetragen wird er so, wie er abgelesen wird, auch nach der Gärung.

Das Volumen nach dem Kochen wird an der heißen Würze gemessen.

---

## 9. Gärung und Abfüllung

Optional werden Gärbeginn (Datum), Gärtemperatur in °C und Abfülldatum erfasst.

Ein Sud enthält eine Abfüllmenge.

Diese wird beim Anlegen bzw. Kopieren übernommen und kann jederzeit geändert werden.

Zusätzlich kann die **tatsächlich abgefüllte Menge in Litern** erfasst werden.

Die tatsächliche Abfüllmenge ist optional und kann auch erst später eingetragen werden.

Der Zucker für die Nachgärung wird direkt in die Flasche gegeben und optional in **Gramm pro Flasche** erfasst, zusammen mit der Flaschengröße in Litern (Vorgabe 0,5 l). Speise (Würzezugabe) wird nicht erfasst.

---

## 10. Notizen und Abschluss

Pro Sud können freie Notizen erfasst werden: ein einziges Textfeld, auch für Verkostung und Verbesserungen.

Ein Sud kann als:

- offen
- abgeschlossen

markiert werden.

Der Status ist rein informativ. Auch ein abgeschlossener Sud bleibt vollständig bearbeitbar.

Jede Eingabe wird automatisch gespeichert, unabhängig vom Status. Einen Speichern-Knopf gibt es nicht.

Sude werden nicht gelöscht, sondern archiviert, und können zurückgeholt werden.

Der Brautag ist beim Anlegen leer und kann jederzeit gesetzt oder geändert werden. Er ist ein Datum ohne Uhrzeit.

Name und Brautag bilden die eindeutige fachliche Identifikation eines Suds. Gibt es die Kombination schon, hängt die App automatisch „(2)“, „(3)“ usw. an den Namen an. Das gilt auch für Sude ohne Brautag.

---

# 11. Übersicht / Historie

Die Übersicht enthält alle Sude, getrennt nach offen und abgeschlossen. Archivierte Sude sind ausgeblendet und lassen sich über den Filter anzeigen.

Für jeden Sud werden mindestens angezeigt:

- Brautag
- Name/Bezeichnung
- Status

Die Detailansicht zeigt sämtliche für den Sud gespeicherten Daten.

Sude können gesucht und gefiltert werden.

Eine separate Rezeptsuche ist nicht vorgesehen.

---

# 12. Berechnungen

Berechnete Werte werden nur angezeigt, nicht gespeichert. Fehlt etwas dafür, steht dort „–“.

Für die Würze zählt immer der genauere Wert aus der Dichte. Fehlt er, gilt der optische. Nach der Gärung misst man optisch wegen des Alkohols zu viel; das korrigiert die App mit der linearen Formel von Terrill.

- **Alkoholgehalt** in % vol nach Balling, aus °P nach dem Kochen und nach der Gärung. Der Zucker in der Flasche zählt mit (0,51 g Alkohol je Gramm) und wird zusätzlich einzeln genannt.
- **Bittere** in IBU nach Tinseth, aus Menge, Alphasäure und Kochdauer. Vorderwürzehopfen zählt mit der Gesamtkochdauer, Whirlpool und Dry Hop zählen nicht. Solange °P oder Volumen nach dem Kochen fehlen, wird mit 12 °P bzw. der Abfüllmenge gerechnet und der Wert als „geplant“ gekennzeichnet.
- **Sudhausausbeute** in %, aus Schüttung, °P und Volumen nach dem Kochen.

Weil das Volumen nach dem Kochen heiß gemessen wird, rechnet die App 4 % davon ab.

---

# 13. Import von maischemalzundmehr.de

- Der Nutzer fügt die Adresse eines Rezepts ein, die App holt es über den JSON-Export der Seite und legt einen Sud an. Ein eigenes Rezept entsteht nicht.
- Wurde das Rezept auf der Seite umgerechnet, steht das in der Adresse und gilt auch für den Import.
- Übernommen werden Name, Malz, Hopfen (Stopfhopfen als Dry Hop), Hefe, Haupt- und Nachguss, Einmaischtemperatur, Rasten und Kochdauer. Bei Dekoktion gilt das gesamte Einmaisch- und Zubrühwasser als Hauptguss.
- Wofür der Sud kein Feld hat, kommt in die Notizen: Adresse, Autor, Biersorte, Ausschlagwürze, Stammwürze, Bittere, Dekoktionsschritte, Abmaischtemperatur, weitere Zutaten, Gärtemperatur, Endvergärungsgrad, Karbonisierung, Beschreibung und Anmerkungen.
- Die Abfüllmenge bleibt leer, denn die Seite nennt nur die Ausschlagwürze.
- Sorten mit gleichem Namen werden erkannt, Groß- und Kleinschreibung zählt nicht. Für jede andere wählt der Nutzer vor dem Anlegen eine vorhandene Sorte oder lässt sie neu anlegen; neue Hopfensorten bekommen die Alphasäure des Rezepts als Vorschlagswert.

---

# 14. Statistik

Die Statistik vergleicht alle nicht archivierten Sude mit Brautag. Sude ganz ohne Werte erscheinen nicht. Fehlt etwas für eine Kennzahl oder ergibt sie einen unmöglichen (negativen) Wert, steht dort „–“, und der Sud zählt bei dieser Kennzahl nicht mit.

- **Sudhausausbeute** in %, wie in Abschnitt 12.
- **Verdampfung** in Litern pro Stunde: Volumen vor dem Kochen minus Volumen nach dem Kochen, geteilt durch die Gesamtkochdauer. Beide Volumen gelten so, wie sie heiß gemessen wurden.
- **Wasser im Malz** in Litern pro kg: Haupt- und Nachguss minus Volumen vor dem Kochen, geteilt durch die Schüttung.
- **Verlust bis zur Flasche** in Litern: Volumen nach dem Kochen minus tatsächlich abgefüllte Menge.
- **Vergärungsgrad** (scheinbar) in %, aus °P nach dem Kochen und nach der Gärung, zusätzlich als Durchschnitt je Hefe.

Auch das Volumen vor dem Kochen wird heiß gemessen. Für „Wasser im Malz“ und „Verlust bis zur Flasche“ rechnet die App deshalb 4 % ab.

---

# 15. Etiketten

Aus einem Sud entstehen zwei Etiketten je Flasche, gedruckt über den Druckdialog des Browsers.

- **Bogen:** A4 mit 8 Etiketten zu 99,1 × 67,7 mm (2 Spalten, 4 Reihen). Eine Reihe ist eine Flasche: links die Vorderseite, rechts die Rückseite. Die App druckt immer einen vollen Bogen für vier Flaschen; die Zahl der Bögen wählt der Nutzer im Druckdialog.
- **Vorderseite** (hochkant): Emblem, „Bossel Bier“, Name, Monat und Jahr des Brautags.
- **Rückseite** (quer): Beschreibung, Malz, Hopfen, Hefe, darunter Alkohol, Stammwürze und Bittere.
- **Name:** ohne den Zusatz „ (2)“, je nach Länge in einer Zeile oder kleiner auf bis zu drei Zeilen. Statt des Namens kann ein eigener Etikettenname eingetragen werden.
- **Beschreibung:** schreibt der Nutzer selbst, höchstens 120 Zeichen und vier Zeilen.
- **Zutaten:** jede Sorte einmal, nach Menge sortiert, ohne Mengen. „Malz“ als eigenes Wort am Ende entfällt. Wird es eng, verkleinert die App die Schrift von 3,8 bis auf 3,2 mm.
- **Werte:** nur gemessene oder aus Messwerten berechnete (Abschnitt 12), also keine „geplante“ Bittere. Was fehlt, entfällt, und die Vorschau sagt, warum.
- Jede Zutatenzeile und jeder Wert lässt sich nur für das Etikett durch einen eigenen Text ersetzen, z. B. „ca. 5,7 % vol“.
- Abgeschnitten wird nie etwas. Passt etwas nicht, nennt die Vorschau es, und gedruckt werden kann erst, wenn alles passt.

---

# Spätere Erweiterungen (V2+)

Ideen für die Zeit nach Version 1 stehen als Einträge in [`BACKLOG.md`](BACKLOG.md).

---

# Betrieb

## Umgebung

- Die App läuft als **Docker-Container** in einer **Debian-VM** (Debian 13) auf Proxmox, parallel zu anderen Apps (z. B. der Finanzprognose). Die Apps dürfen sich nicht gegenseitig stören (eigener Container, eigene Daten, eigener Port).
- Kein Reverse-Proxy: Die App wird direkt über IP und Port der VM aufgerufen. Standard-Port ist **8081** (die Finanzprognose belegt 8080); bei der Installation einstellbar.
- Releases entstehen mit **release-please** aus den Commit-Nachrichten: Version und Änderungsliste werden automatisch vorbereitet, der Nutzer gibt das Release durch Mergen frei.
- Jedes GitHub-Release baut ein Docker-Image und veröffentlicht es auf ghcr.io. Auf der VM wird nichts gebaut und es liegt dort kein Quellcode.
- Die Daten liegen außerhalb des Containers in einem Ordner auf der VM und überstehen Updates.

## Verwaltung durch `app-host`

Installation, Updates und Sicherung übernimmt **`app-host`**, ein eigenes Verwaltungstool mit eigenem Repository. Es läuft als systemd-Dienst direkt auf der VM (kein Container), betreut alle Apps der VM gemeinsam und hat eine eigene Weboberfläche. Die Brau-App bringt **keinen eigenen Code für Installation, Updates oder Sicherung** mit.

Die Brau-App liefert dafür:

- eine **Beschreibungsdatei** im Image mit ihren eigenen Angaben, z. B. Name, Image, Standard-Port, Datenbankdatei, Health-Check, optional einen Export-Befehl und die Regel für die Sicherung
- ihre Compose-Datei
- die Version als Label im Image
- einen Health-Check, an dem `app-host` erkennt, ob die App nach dem Start läuft
- optional einen Befehl, der die Daten als lesbare JSON-Datei ausgibt und den `app-host` bei jeder Sicherung aufruft
- eine **Statusanzeige** (siehe unten)

## Statusanzeige von `app-host` in der App

- Die Brau-App liest die Statusdatei, die `app-host` regelmäßig in einen eingebundenen Ordner schreibt (Format: Spezifikation von `app-host`). Sie schreibt selbst nichts dorthin. Ist die Brau-App in Python geschrieben, nutzt sie dafür das gemeinsame Paket von `app-host`.
- Sie zeigt:
  - eine deutliche Warnung, wenn `app-host` nicht erreichbar ist (Statusdatei fehlt oder ist zu alt)
  - eine deutliche Warnung, wenn die letzte Sicherung fehlgeschlagen ist oder das NAS nicht eingebunden ist
  - wann zuletzt gesichert wurde
  - ob eine neuere Version verfügbar ist
  - einen Link zur Oberfläche von `app-host`
- Updates und Sicherungen werden nicht in der Brau-App ausgelöst, sondern in der Oberfläche von `app-host`.

## Was die Brau-App von `app-host` erwartet

Die Einzelheiten gehören in die Spezifikation von `app-host`. Für die Brau-App wichtig:

- **Updates werden gezogen:** `app-host` holt neue Releases selbst von ghcr.io. Pro App einstellbar: automatisch einspielen oder nur anzeigen und per Klick einspielen.
- **Vor jedem Update wird die Datenbank gesichert.** Ein automatisches Zurückrollen gibt es nicht; klappt ein Release nicht, kommt ein neues Release mit einer Korrektur.
- **Sicherung aufs NAS nach der Regel `on_change` mit den Standardwerten, also sobald seit einer Stunde keine Änderung mehr gekommen ist** und es seit der letzten Sicherung Änderungen gibt; bei ununterbrochenen Änderungen spätestens 4 Stunden nach der ersten ungesicherten Änderung. Ein Brautag ist damit kurz nach der letzten Eingabe gesichert.
- Alle Apps sichern in **dieselbe NAS-Freigabe, jede in einen eigenen Ordner**.
- Wie bei der Finanzprognose: alte Stände werden nie gelöscht, eine Marker-Datei schützt vor Sicherungen bei nicht eingebundenem NAS, nach Fehlern wird erneut versucht.
- Letzte Sicherung, Fehler, Versionen und verfügbare Updates sind in der Oberfläche von `app-host` sichtbar; Sicherung und Update lassen sich dort per Knopf auslösen. Das Wichtigste davon zeigt auch die Brau-App selbst an (siehe Statusanzeige).

---

# UX-Leitplanken

Einzelheiten: [`ui-concept.md`](ui-concept.md)

- eine gemeinsame Oberfläche: Planen meist am PC, Brautag am Surface Go, alles auf beiden bedienbar
- vollständig ohne Tastatur bedienbar, damit später auch ein Android-Tablet genügt
- große Buttons
- wenige Pflichtfelder
- schnelle Eingabe
- bestehende Werte beim Kopieren vorausgefüllt
- Hopfen: zuletzt im aktuellen Sud verwendete Sorten oben
- Messwerte direkt am jeweiligen Messpunkt
- Uhrzeiten per Knopfdruck
- automatisches Speichern nach jeder Eingabe
- auch abgeschlossene Sude vollständig bearbeitbar
- Übersicht mit Liste und Detailansicht

---

# Was V1 bewusst weglässt

- BeerXML
- sonstige Zutaten
- PDF/CSV-Export
- Timer
- Mehrbenutzer
- Wasser-pH und Mineral-/Salzwerte
- weitere Messpunkte außerhalb der drei definierten Messzeitpunkte

Die Datenstruktur soll spätere Erweiterungen ermöglichen, ohne wieder eine separate Rezept-/Sud-Trennung einzuführen.
