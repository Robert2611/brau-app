# Backlog (offen)

Hier stehen nur offene Einträge. Ist einer erledigt, wandert er nach
[`BACKLOG_DONE.md`](BACKLOG_DONE.md), mit Datum und Pull Request oder Commit.
Neue Einträge bekommen die nächste freie ID; IDs werden nie wiederverwendet.
Die nächste freie ID ist B-018.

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

## B-009: Sonstige Zutaten
**Bereich:** Datenmodell, Oberfläche · **Priorität:** offen

Eigene Kategorie für Wasser-Salze, Klärmittel wie Irish Moss und Gewürze, dazu
eventuell Wasser-pH und Mineralwerte.

**Fertig, wenn:** ein Sud solche Zutaten enthält und sie mitkopiert werden.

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

## B-014: Rezepte aus anderen Quellen importieren
**Bereich:** Import · **Priorität:** offen

Zum Beispiel BeerXML oder eine JSON-Datei von maischemalzundmehr.de, falls der
Import über die Adresse einmal nicht mehr geht.

**Fertig, wenn:** aus einer solchen Datei ein geplanter Sud entsteht.

## B-015: Malz- und Wassermenge vorschlagen
**Bereich:** Planen · **Priorität:** offen · **Braucht:** einige erfasste Sude

Aus Abfüllmenge und gewünschter Stammwürze zurückrechnen, mit den eigenen
Durchschnittswerten der Statistik (Ausbeute, Verdampfung, Wasser im Malz,
Verlust bis zur Flasche). Zu klären: wo die gewünschte Stammwürze eingetragen
wird, und wie sich Haupt- und Nachguss aufteilen.

**Fertig, wenn:** die App beim Planen Malz- und Wassermenge vorschlägt.

## B-017: Druckprobe der Etiketten
**Bereich:** Etiketten · **Priorität:** hoch · **Braucht:** den Nutzer, Drucker und einen HERMA-Bogen

Die Ränder des Bogens sind nur gerechnet (links 4,65 mm, oben 13,1 mm). Einen Bogen
auf Normalpapier mit 100 % Skalierung drucken und gegen einen HERMA-Bogen halten.
Danach mit echten Etiketten prüfen:
- Verläuft die Tinte bei Kondenswasser?
- Lassen sich die Etiketten von der Flasche ablösen?

**Fertig, wenn:** die Etiketten auf dem echten Bogen richtig sitzen und auf der Flasche halten.
