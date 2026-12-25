# Übergabe: Etiketten drucken

Arbeitsdokument für den Branch `claude/labels`. **Vor dem Mergen löschen**; was bleiben soll, gehört in die Projektdokumente.

## Stand

- Auf dem Branch liegt nur dieses Dokument. Es gibt noch keinen Code, keine Tests und keinen Pull Request.
- Gestaltung und Verhalten sind mit dem Nutzer abgestimmt; er hat den Einbau in die App beauftragt.
- Der technische Plan unten ist ein Vorschlag aus dem Lesen des Codes. Er ist weder umgesetzt noch mit dem Nutzer besprochen.

## Ziel

Aus einem Sud direkt Flaschenetiketten erzeugen und über den Druckdialog des Browsers drucken: ein Etikett für die Vorderseite, eines für die Rückseite der Flasche.

# Mit dem Nutzer abgestimmt

## Material

- Bögen von HERMA aus Silphie-Papier, A4, 8 Etiketten zu 99,1 × 67,7 mm (2 Spalten, 4 Reihen). Das Papier ist naturbraun in Kraftpapier-Optik.
- 0,5-l-Flaschen mit Kronkorken, Tintenstrahldrucker mit Farbe.
- Der Drucker kann kein Weiß drucken. Helle Stellen im Emblem müssen frei bleiben, damit das Papier durchscheint.

## Gestaltung (Entwurf „A: Siegel“)

- **Vorderseite hochkant** (67,7 × 99,1 mm), mittig von oben nach unten: Emblem, „Bossel Bier“, Name des Suds, Braumonat und -jahr („Dezember 2017“).
- **Rückseite quer** (99,1 × 67,7 mm): Beschreibung, Zeilen für Malz, Hopfen und Hefe, Trennstrich, darunter Alkohol, Stammwürze und Bittere nebeneinander („5,5 % vol“, „13,8 °P“, „31 IBU“).
- Dieselbe Farbe für alle Sude. „Bossel Bier“ steht fest.
- Kräftig statt filigran, weil das Papier rau ist.

## Zu lange Texte

Die App schneidet nie still etwas ab.

- **Name:** kurze Namen groß in einer Zeile, längere kleiner auf bis zu drei Zeilen, Umbruch nur zwischen Wörtern. Reicht das nicht, trägt der Nutzer einen optionalen **Etikettennamen** ein. Den Zusatz „ (2)“ bei doppelten Namen lässt das Etikett weg.
- **Beschreibung:** neues Feld am Sud, vom Nutzer selbst geschrieben, wird mitkopiert. Beim Tippen steht dort, wie viel noch passt; angedacht sind etwa 120 Zeichen, der genaue Wert ist auszumessen.
- **Zutaten:** jede Sorte nur einmal, nach Menge sortiert, ohne Mengenangaben. „Malz“ als eigenes Wort am Ende entfällt („Pilsner Malz“ → „Pilsner“). Wird es eng, verkleinert die App die Schrift bis auf etwa 3,2 mm.
- **Passt es dann noch nicht:** Die Vorschau nennt das Problem, z. B. „Zutaten zu lang“. Der Nutzer kann die Zutatenzeilen nur für das Etikett kürzen, der Sud bleibt unverändert. Drucken geht erst, wenn alles passt.
- Die Vorschau zeigt genau das, was gedruckt wird.

## Fehlende Werte

- Aufs Etikett kommt nur, was gemessen oder aus Messwerten berechnet ist, also auch keine als „geplant“ gekennzeichnete Bittere. Fehlt ein Wert, rücken die anderen zusammen; fehlen alle, entfällt die Zeile samt Strich.
- Die Vorschau sagt, was fehlt, z. B. „Alkohol fehlt: °P nach der Gärung nicht eingetragen“.
- Statt eines Werts kann der Nutzer selbst etwas eintragen, z. B. „ca. 5,7 % vol“. Das gilt nur für das Etikett.

## Drucken

- Eine Reihe des Bogens ist eine Flasche: links die Vorderseite, rechts die Rückseite. Ein Bogen reicht für vier Flaschen.
- Die Anzahl wird aus Abfüllmenge und Flaschengröße vorgeschlagen und ist änderbar.
- Für angebrochene Bögen ist wählbar, ab welcher Stelle gedruckt wird.

# Maße des Entwurfs

Alles in mm. Schrift: Vollkorn. Farben: Grün `#1f4a33`, Text `#1b1b1b`.

**Bogen:** Rand links 4,65, oben 13,1; Spaltenabstand von Kante zu Kante 101,6 (2,5 Zwischenraum), Reihen ohne Zwischenraum. Die Werte sind aus der Etikettengröße gerechnet (Bogen mittig) und noch an keinem echten HERMA-Bogen geprüft. Die Vorderseite liegt um 90° gegen den Uhrzeigersinn gedreht in der linken Spalte.

| Vorderseite | Größe | Schnitt |
|---|---|---|
| Innenabstand | 4 | |
| Emblem | 50 breit, bei langen Namen 46 | |
| „Bossel Bier“ | 6, Zeilenhöhe 1,2, Abstand darüber 2,5 | 700, grün |
| Name | 15,5 („Export“) bis 8,2 („IPA Hallertau Blanc + Hüll Melon“, drei Zeilen), Zeilenhöhe 1,05 | 800 |
| Monat und Jahr | 4,8, Abstand darüber 1 | 600 |

| Rückseite | Größe | Schnitt |
|---|---|---|
| Innenabstand | 5 oben und unten, 8 seitlich; Abstand der Blöcke 3 | |
| Beschreibung | 5, Zeilenhöhe 1,25 | 700, grün |
| Zutaten | 3,8, Zeilenhöhe 1,25, Beschriftung 14,5 breit | 600, Beschriftung 800 grün |
| Trennstrich | 0,6, darunter 2,2 Abstand | grün |
| Messwerte | 5, auf die Breite verteilt | 800, grün |

Sortennamen bleiben beim Umbruch zusammen („Spalter Select“).

# Vorschlag für die Umsetzung

- **Bedienung:** fünfter Bereich „Etiketten“ im Sud (`AREAS` in `app/static/brew_page.js`). Damit gelten Speichern, Offline-Verhalten und Adresse wie in den anderen Bereichen. Der beim Öffnen gewählte Bereich ändert sich nicht.
- **Datenbank:** neue Migration am Ende der Liste mit Spalten an `brews`: `label_name` und `description`, dazu je eine Spalte für die eigenen Texte (`label_malts`, `label_hops`, `label_yeast`, `label_alcohol`, `label_plato`, `label_bitterness`). Leer heißt automatisch. Gespeichert statt nur auf der Seite gehalten, weil in der App jede Eingabe gespeichert wird.
- **Kopieren:** `description` wird übernommen. Vorschlag: `label_name` auch, die übrigen bleiben leer, denn sie gehören zu den Zutaten und Messwerten dieses einen Suds. `tests/test_copying.py` verlangt für jede Spalte eine Entscheidung.
- **Berechnete Werte:** `alcohol()` und `bitterness()` aus `calculations.js` (dort `planned` beachten). `wort()` liefert die Stammwürze und ist noch nicht exportiert.
- **Schrift:** Vollkorn als Datei mitliefern, damit nichts von außen geladen wird. Geeignet ist `files/vollkorn-latin-wght-normal.woff2` (44 KB) aus dem npm-Paket `@fontsource-variable/vollkorn` 6.0.0, Lizenz OFL 1.1, Lizenztext mitliefern. Vor dem Ausmessen auf die Schrift warten.
- **Emblem:** als eigene Datei über `<img>` einbinden, nicht eingebettet. Es nutzt eine Maske mit ID; mehrfach eingebettet können Masken aus ausgeblendeten Teilen der Seite beim Drucken ausfallen.
- **Einpassen:** Schriftgrößen in festen Stufen durchprobieren und im Browser messen. Vorschau in Originalgröße (mm), damit Vorschau und Druck gleich umbrechen.
- **Druck:** `window.print()`, `@page` mit A4 ohne Rand nur solange der Bereich offen ist, sonst wären andere Seiten betroffen. Im Druck alles außer den Bögen ausblenden.

# Offene Punkte

- Druckprobe des Nutzers auf Normalpapier (Skalierung 100 %) gegen einen HERMA-Bogen halten: Stimmen die Ränder?
- Verläuft die Tinte bei Kondenswasser, und lassen sich die permanent haftenden Etiketten von wiederverwendeten Flaschen ablösen? Das kann nur der Nutzer testen.

# Testen

- Fälle aus den echten Suden des Nutzers: „IPA Hallertau Blanc + Hüll Melon“ (längster Name, keine Messwerte, fünf Malze), „Red IPA“ (zehn Hopfengaben, fünf Sorten, kein Wert nach der Gärung), „Export“ (alle Werte vorhanden).
- Seitenzahl des Drucks prüfen, z. B. mit `page.pdf()`: keine leere letzte Seite, richtige Lage auf dem Bogen, Start mitten auf dem Bogen.
- Dazu wie immer die drei Bildschirme aus `tests/browser/conftest.py`.

# Vor dem Pull Request

- `specification.md`, `ui-concept.md` und `architecture.md` anpassen. Dort ist von vier Bereichen die Rede.
- Der Backlog hat dafür noch keinen Eintrag. Nächste freie ID ist B-016; nach `CLAUDE.md` in `BACKLOG_DONE.md` eintragen und die freie ID erhöhen.
- Titel zum Beispiel: `feat: print bottle labels`
- Dieses Dokument löschen.

# Emblem

Hopfendolde im Ährenkranz, einfarbig. Die Lücken sind durchsichtig.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="-14 0 228 200"><defs><mask id="ink" maskUnits="userSpaceOnUse" x="-14" y="0" width="228" height="200"><path d="M156.3 147.2Q163.5 139.2 159.3 127.4Q151.7 137.4 156.3 147.2ZM166.3 155.6Q180.8 157.5 190.7 143.8Q173.7 143 166.3 155.6ZM166.5 131.3Q171.4 121.7 164.3 111.3Q159.6 123 166.5 131.3ZM178.3 136.8Q192.8 135 198.8 119.1Q182.3 122.8 178.3 136.8ZM172.3 113.3Q174.6 102.7 165.1 94.5Q163.5 107 172.3 113.3ZM185.1 115.6Q198.6 110.1 200.5 93.3Q185.4 101 185.1 115.6ZM173.3 94.4Q172.8 83.5 161.5 78.1Q163.1 90.5 173.3 94.4ZM186.3 93.4Q198 84.6 195.4 67.8Q182.8 79.2 186.3 93.4ZM169.4 75.8Q166.2 65.5 153.9 63.1Q158.6 74.7 169.4 75.8ZM181.7 71.5Q190.8 60.1 184 44.5Q174.7 58.7 181.7 71.5ZM160.9 58.9Q155.2 49.7 142.7 50.6Q150.2 60.6 160.9 58.9ZM171.7 51.6Q177.6 38.2 167.1 24.9Q161.7 41 171.7 51.6ZM166.3 55.3Q164.1 38.1 149 29.6Q151.2 46.7 166.3 55.3Z" fill="#fff"/><path d="M159.3 127.4L166.5 114.2M190.7 143.8L202.4 134.4M164.3 111.3L167.9 96.8M198.8 119.1L207.8 107.1M165.1 94.5L164.8 79.5M200.5 93.3L206.1 79.3M161.5 78.1L157.4 63.7M195.4 67.8L197.3 52.9M153.9 63.1L146.2 50.2M184 44.5L182 29.7M142.7 50.6L132 40M167.1 24.9L161.3 11" stroke="#fff" stroke-width="2.4" stroke-linecap="round" fill="none"/><path d="M166.3 55.3A80 80 0 0 1 161.3 151.4Q136 180 90 192" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/><path d="M33.7 155.6Q26.3 143 9.3 143.8Q19.2 157.5 33.7 155.6ZM43.7 147.2Q48.3 137.4 40.7 127.4Q36.5 139.2 43.7 147.2ZM21.7 136.8Q17.7 122.8 1.2 119.1Q7.2 135 21.7 136.8ZM33.5 131.3Q40.4 123 35.7 111.3Q28.6 121.7 33.5 131.3ZM14.9 115.6Q14.6 101 -0.5 93.3Q1.4 110.1 14.9 115.6ZM27.7 113.3Q36.5 107 34.9 94.5Q25.4 102.7 27.7 113.3ZM13.7 93.4Q17.2 79.2 4.6 67.8Q2 84.6 13.7 93.4ZM26.7 94.4Q36.9 90.5 38.5 78.1Q27.2 83.5 26.7 94.4ZM18.3 71.5Q25.3 58.7 16 44.5Q9.2 60.1 18.3 71.5ZM30.6 75.8Q41.4 74.7 46.1 63.1Q33.8 65.5 30.6 75.8ZM28.3 51.6Q38.3 41 32.9 24.9Q22.4 38.2 28.3 51.6ZM39.1 58.9Q49.8 60.6 57.3 50.6Q44.8 49.7 39.1 58.9ZM33.7 55.3Q48.8 46.7 51 29.6Q35.9 38.1 33.7 55.3Z" fill="#fff"/><path d="M9.3 143.8L-2.4 134.4M40.7 127.4L33.5 114.2M1.2 119.1L-7.8 107.1M35.7 111.3L32.1 96.8M-0.5 93.3L-6.1 79.3M34.9 94.5L35.2 79.5M4.6 67.8L2.7 52.9M38.5 78.1L42.6 63.7M16 44.5L18 29.7M46.1 63.1L53.8 50.2M32.9 24.9L38.7 11M57.3 50.6L68 40" stroke="#fff" stroke-width="2.4" stroke-linecap="round" fill="none"/><path d="M33.7 55.3A80 80 0 0 0 38.7 151.4Q64 180 110 192" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/><path d="M100 46C99 34 104 24 113 18" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round"/><g transform="translate(102 45) scale(0.95 .95)"><path d="M0 0C6 -12 16 -13 20 -20C24 -12 32 -14 44 -12C38 -4 40 2 36 8C28 6 24 12 16 14C14 6 6 6 0 0Z" fill="#fff" stroke="#000" stroke-width="2.6"/><path d="M6 -1C14 -5 24 -7 32 -8" stroke="#000" stroke-width="2.4" stroke-linecap="round" fill="none"/></g><g transform="translate(98 45) scale(-0.95 .95)"><path d="M0 0C6 -12 16 -13 20 -20C24 -12 32 -14 44 -12C38 -4 40 2 36 8C28 6 24 12 16 14C14 6 6 6 0 0Z" fill="#fff" stroke="#000" stroke-width="2.6"/><path d="M6 -1C14 -5 24 -7 32 -8" stroke="#000" stroke-width="2.4" stroke-linecap="round" fill="none"/></g><g fill="#fff" stroke="#000" stroke-width="3.4" stroke-linejoin="round"><path d="M91.4 134.4C87.1 151.2 94.5 163 100 168C105.5 163 112.9 151.2 108.6 134.4Q100 129.1 91.4 134.4Z"/><path d="M76.2 116.8C70.9 133.5 78.2 145.3 85 150.3C91.9 145.3 102.9 133.5 97.5 116.8Q86.9 111.4 76.2 116.8Z"/><path d="M102.5 116.8C97.1 133.5 108.1 145.3 115 150.3C121.8 145.3 129.1 133.5 123.8 116.8Q113.1 111.4 102.5 116.8Z"/><path d="M64.7 99.1C59.5 115.8 65 127.6 71.8 132.6C78.6 127.6 91.1 115.8 85.8 99.1Q75.3 93.7 64.7 99.1Z"/><path d="M114.2 99.1C108.9 115.8 121.4 127.6 128.2 132.6C135 127.6 140.5 115.8 135.3 99.1Q124.7 93.7 114.2 99.1Z"/><path d="M89.5 99.1C84.2 115.8 93.2 127.6 100 132.6C106.8 127.6 115.8 115.8 110.5 99.1Q100 93.7 89.5 99.1Z"/><path d="M59 81.4C54.4 98.2 57.8 109.9 63.7 114.9C69.6 109.9 82 98.2 77.4 81.4Q68.2 76 59 81.4Z"/><path d="M122.6 81.4C118 98.2 130.4 109.9 136.3 114.9C142.2 109.9 145.6 98.2 141 81.4Q131.8 76 122.6 81.4Z"/><path d="M80.2 81.4C75.6 98.2 82 109.9 87.9 114.9C93.8 109.9 103.2 98.2 98.6 81.4Q89.4 76 80.2 81.4Z"/><path d="M101.4 81.4C96.8 98.2 106.2 109.9 112.1 114.9C118 109.9 124.4 98.2 119.8 81.4Q110.6 76 101.4 81.4Z"/><path d="M66.4 63.7C61.4 80.5 66.7 92.2 73.1 97.2C79.6 92.2 91.5 80.5 86.5 63.7Q76.4 58.3 66.4 63.7Z"/><path d="M113.5 63.7C108.5 80.5 120.4 92.2 126.9 97.2C133.3 92.2 138.6 80.5 133.6 63.7Q123.6 58.3 113.5 63.7Z"/><path d="M90 63.7C84.9 80.5 93.5 92.2 100 97.2C106.5 92.2 115.1 80.5 110 63.7Q100 58.3 90 63.7Z"/><path d="M79.5 46C74.9 62.8 81.2 74.5 87.1 79.6C93 74.5 102.5 62.8 97.9 46Q88.7 40.6 79.5 46Z"/><path d="M102.1 46C97.5 62.8 107 74.5 112.9 79.6C118.8 74.5 125.1 62.8 120.5 46Q111.3 40.6 102.1 46Z"/></g></mask></defs><rect x="-14" y="0" width="228" height="200" fill="#1f4a33" mask="url(#ink)"/></svg>
```
