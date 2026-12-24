# Backlog (offen)

Hier stehen nur offene Einträge. Ist einer erledigt, wandert er nach
[`BACKLOG_DONE.md`](BACKLOG_DONE.md), mit Datum und Pull Request oder Commit.
Neue Einträge bekommen die nächste freie ID; IDs werden nie wiederverwendet.
Die nächste freie ID ist B-014.

Was für Version 1 gebaut wurde, steht in [`plan.md`](plan.md).

---

## B-001: Praxistest am Surface Go
**Bereich:** Oberfläche · **Priorität:** hoch · **Braucht:** den Nutzer und das Surface Go

Bisher lief alles nur im simulierten Browser. Zuerst einen Testsud von der
Planung bis zur Abfüllung durchspielen, kopieren und archivieren, später einen
echten Brautag. Besonders prüfen:
- Bleibt das Feld neben der Bildschirmtastatur sichtbar, kommt die Zifferntastatur?
- Lassen sich Datum und Uhrzeit per Touch gut eintragen und korrigieren?
- Geht es ohne WLAN in allen Bereichen weiter, und ist danach alles gespeichert?

Auffälligkeiten werden eigene Einträge.

**Fertig, wenn:** ein Brautag ohne Zettel dokumentiert wurde.

## B-002: Release v1.0.0
**Bereich:** Release · **Priorität:** hoch · **Braucht:** den Testsud aus B-001

`"release-as": "1.0.0"` einmalig in `release-please-config.json` eintragen und
nach dem Release wieder entfernen (siehe `CLAUDE.md`, „Releases“).

**Fertig, wenn:** v1.0.0 auf der VM läuft und `release-as` wieder entfernt ist.

## B-003: Doppelte Einträge nach verlorener Antwort
**Bereich:** Speichern · **Priorität:** niedrig

Kommt beim Anlegen oder Kopieren die Antwort des Servers nicht mehr an, obwohl
er schon gespeichert hat, sendet die App die Anfrage noch einmal. Dann gibt es
den Sud, die Kopie oder die leere Zeile doppelt. Sorten sind nicht betroffen,
ihre Namen sind eindeutig. Mögliche Lösung: Die Oberfläche schickt eine Kennung
mit, an der das Backend die Wiederholung erkennt.

**Fertig, wenn:** ein Test die Antwort verwirft und danach nur ein Eintrag da ist.

## B-004: Nicht gesendete Eingaben überstehen das Neuladen
**Bereich:** Speichern · **Priorität:** niedrig

Die Warteschlange liegt nur im Arbeitsspeicher. Wird die Seite ohne WLAN neu
geladen oder ist der Akku leer, sind nicht gesendete Eingaben weg. Bewusst
zurückgestellt, weil es die App deutlich komplizierter macht. Nur angehen, wenn
das WLAN am Brauplatz länger ausfällt (zeigt sich in B-001).

**Fertig, wenn:** Eingaben ohne Verbindung nach einem Neustart des Browsers noch gesendet werden.

---

Die folgenden Einträge sind Ideen für die Zeit nach Version 1. Vor der Umsetzung
sind Einzelheiten zu klären.

## B-005: Alkoholgehalt berechnen
**Bereich:** Berechnungen · **Priorität:** offen

Aus den °P-Werten nach dem Kochen und nach der Gärung. Es zählt der Wert aus der
Dichte, nicht der optische. Zu klären: ob der Zucker in der Flasche mitzählt.

**Fertig, wenn:** der Alkoholgehalt im Sud steht, sobald beide Messwerte da sind.

## B-006: Bittere (IBU) berechnen
**Bereich:** Berechnungen · **Priorität:** offen

Aus Alphasäure, Menge und Kochzeit der Hopfengaben. Zu klären: die Formel, und
wie Vorderwürze- und Whirlpool-Hopfen zählen.

**Fertig, wenn:** die IBU beim Planen angezeigt und bei Änderungen am Hopfen angepasst werden.

## B-007: Sudhausausbeute berechnen
**Bereich:** Berechnungen · **Priorität:** offen

Aus Schüttung, °P und Volumen nach dem Kochen.

**Fertig, wenn:** die Ausbeute im Sud steht, sobald die Werte da sind.

## B-008: Rezepte importieren
**Bereich:** Import · **Priorität:** offen

JSON von maischemalzundmehr.de, später eventuell weitere Quellen wie BeerXML.
Ein Import legt einen Sud an, kein eigenes Rezept. Zu klären: wie fehlende
Sorten zugeordnet oder angelegt werden.

**Fertig, wenn:** aus einer JSON-Datei ein geplanter Sud entsteht.

## B-009: Sonstige Zutaten
**Bereich:** Datenmodell, Oberfläche · **Priorität:** offen

Eigene Kategorie für Wasser-Salze, Klärmittel wie Irish Moss und Gewürze, dazu
eventuell Wasser-pH und Mineralwerte.

**Fertig, wenn:** ein Sud solche Zutaten enthält und sie mitkopiert werden.

## B-010: Statistiken über mehrere Sude
**Bereich:** Auswertung · **Priorität:** offen · **Braucht:** B-007 für Ausbeute-Trends

**Fertig, wenn:** geklärt ist, welche Fragen beantwortet werden sollen, und die Auswertung sie beantwortet.

## B-011: Einzelnen Sud exportieren
**Bereich:** Export · **Priorität:** offen

Zum Beispiel als PDF oder CSV. Der vollständige Export für die Sicherung
(`python -m app.export`) besteht schon.

**Fertig, wenn:** ein Sud als Datei gespeichert werden kann.

## B-012: Timer für Rasten und Hopfengaben
**Bereich:** Oberfläche · **Priorität:** offen

Zu klären: wie sich die App bemerkbar macht, wenn der Bildschirm aus ist.

**Fertig, wenn:** die App am Ende einer Rast und zu jeder Hopfengabe erinnert.

## B-013: Mehrere Benutzer
**Bereich:** Zugang · **Priorität:** offen

Nur falls es später gebraucht wird. Heute gibt es eine gemeinsame Anmeldung.

**Fertig, wenn:** geklärt ist, ob und wofür es gebraucht wird, und das umgesetzt ist.
