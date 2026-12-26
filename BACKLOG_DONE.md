# Backlog (erledigt)

Archiv der erledigten Einträge aus [`BACKLOG.md`](BACKLOG.md), die neuesten
zuerst. Für die Arbeit an offenen Einträgen muss man es nicht lesen.

Die Schritte 1 bis 7 von Version 1 stehen in [`plan.md`](plan.md).

## B-016: Flaschenetiketten drucken
**Bereich:** Etiketten · **Priorität:** mittel
**Erledigt:** 2026-12-25 in PR #16

Aus einem Sud direkt Etiketten für Vorder- und Rückseite der Flasche drucken.

**Lösung:** Fünfter Bereich „Etiketten“ im Sud mit eigenen Texten, Vorschau in
Originalgröße und Druck eines vollen Bogens für vier Flaschen. Die Zahl der Bögen
wählt der Nutzer im Druckdialog. Die Druckprobe auf echten Bögen ist B-017.

**Fertig, wenn:** sich aus einem Sud ein Bogen drucken lässt und nichts still abgeschnitten wird.

## B-010: Statistiken über mehrere Sude
**Bereich:** Auswertung · **Priorität:** offen
**Erledigt:** 2026-12-24 in PR #15

**Lösung:** Seite „Statistik“ mit Sudhausausbeute, Verdampfung, Wasser im Malz,
Verlust bis zur Flasche und Vergärungsgrad: Durchschnitt, Verlauf und Tabelle,
dazu der Vergärungsgrad je Hefe. Mengenvorschläge aus diesen Werten sind B-015.

**Fertig, wenn:** geklärt ist, welche Fragen beantwortet werden sollen, und die Auswertung sie beantwortet.

## B-008: Rezepte importieren
**Bereich:** Import · **Priorität:** offen
**Erledigt:** 2026-12-24 in PR #14

JSON von maischemalzundmehr.de. Ein Import legt einen Sud an, kein eigenes Rezept.

**Lösung:** Der Nutzer fügt die Adresse des Rezepts ein, das Backend holt den
JSON-Export der Seite (`app/recipes/`). Unbekannte Sorten ordnet der Nutzer vor
dem Anlegen zu. Was der Sud nicht aufnehmen kann, steht in den Notizen. Dateien
und BeerXML sind jetzt B-014.

**Fertig, wenn:** aus einem Rezept der Seite ein geplanter Sud entsteht.

## B-007: Sudhausausbeute berechnen
**Bereich:** Berechnungen · **Priorität:** offen
**Erledigt:** 2026-12-24 in PR #13

Aus Schüttung, °P und Volumen nach dem Kochen.

**Lösung:** steht im Bereich „Kochen“ unter den Messwerten nach dem Kochen. Der
Nutzer misst das Volumen heiß, deshalb zieht die App 4 % ab.

**Fertig, wenn:** die Ausbeute im Sud steht, sobald die Werte da sind.

## B-006: Bittere (IBU) berechnen
**Bereich:** Berechnungen · **Priorität:** offen
**Erledigt:** 2026-12-24 in PR #13

Aus Alphasäure, Menge und Kochzeit der Hopfengaben.

**Lösung:** Formel von Tinseth, Anzeige unter dem Hopfen in „Planen“ und „Kochen“.
Vorderwürzehopfen zählt mit der Gesamtkochdauer, Whirlpool und Dry Hop zählen
nicht. Vor dem Brautag gelten 12 °P und die Abfüllmenge, danach die Messwerte.

**Fertig, wenn:** die IBU beim Planen angezeigt und bei Änderungen am Hopfen angepasst werden.

## B-005: Alkoholgehalt berechnen
**Bereich:** Berechnungen · **Priorität:** offen
**Erledigt:** 2026-12-24 in PR #13

Aus den °P-Werten nach dem Kochen und nach der Gärung. Der Wert aus der
Dichte geht vor, der optische zählt nur, wenn er fehlt.

**Lösung:** Formel von Balling, Anzeige unter der Abfüllung. Der Zucker in der
Flasche zählt mit und wird einzeln genannt. Der optische Wert nach der Gärung wird
um den Einfluss des Alkohols korrigiert (Terrill). Alle drei Werte rechnet
`app/static/calculations.js` aus, gespeichert wird nichts.

**Fertig, wenn:** der Alkoholgehalt im Sud steht, sobald beide Messwerte da sind.
