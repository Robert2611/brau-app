# Brau-App: Umsetzungsplan

Reihenfolge der Umsetzung von [`specification.md`](specification.md) und [`ui-concept.md`](ui-concept.md) nach [`architecture.md`](architecture.md).

Jeder Schritt endet mit grünen Tests und lässt sich einzeln ansehen. Ein Schritt ist erledigt, wenn sein „Fertig, wenn“ erfüllt ist; er wird dann hier abgehakt.

**Der Code beginnt erst, wenn UI-Konzept, Architektur und dieser Plan freigegeben sind.**

---

## 1. Gerüst und erstes Release

- [ ] FastAPI-App mit Einstellungen, Basic Auth, Origin-Prüfung, `/healthz` und leerer Startseite
- [ ] Datenbank mit Migrationen (noch ohne Fachtabellen), Export-Befehl
- [ ] Warnung und „Zuletzt gesichert“ aus der Statusdatei von `app-host`
- [ ] `Dockerfile`, `app-host/app.yaml`, `app-host/compose.yml`
- [ ] CI und Release-Workflow
- [ ] `CLAUDE.md` und `README.md`
- [ ] Release v0.1.0; auf der VM in `app-host` aufgenommen (von Hand)

**Fertig, wenn:** die leere App auf der VM unter Port 8081 mit Anmeldung läuft und `app-host` sie ohne Fehler sichert.

## 2. Stammdaten

- [ ] Tabellen und API für Hopfen, Malz und Hefe
- [ ] Gemeinsame Feld-Bausteine mit automatischem Speichern und Speicheranzeige
- [ ] Seite „Stammdaten“: anlegen, bearbeiten, archivieren, zurückholen

**Fertig, wenn:** sich alle drei Listen am PC und nur per Touch pflegen lassen und Eingaben ohne Speichern-Knopf erhalten bleiben.

## 3. Sud planen

- [ ] Tabellen und API für Sude, Malz, Hopfengaben und Rasten, Namensregel
- [ ] Startseite mit einfacher Liste und „Neuer Sud“
- [ ] Kopf des Suds mit den vier Bereichen, Bereich „Planen“ vollständig
- [ ] Neue Sorte direkt aus der Auswahlliste anlegen

**Fertig, wenn:** sich ein kompletter Sud am PC mit der Tastatur planen lässt und nach dem Neuladen alles da ist.

## 4. Brautag

- [ ] Bereich „Maischen“: gemessene Werte, Start/Ende, Jodprobe
- [ ] Bereich „Kochen“: Messwerte, Kochbeginn, Hopfen anpassen
- [ ] Passender Bereich beim Öffnen
- [ ] Verhalten bei Verbindungsfehlern

**Fertig, wenn:** ein Brautag im Browser-Test vollständig nur per Touch durchläuft, im Quer- und Hochformat.

## 5. Gärung und Abfüllung

- [ ] Bereich „Gärung/Abfüllung“ mit Gärdaten, Messwerten, Abfüllung, Zucker und Notizen
- [ ] Status offen/abgeschlossen

**Fertig, wenn:** alle Felder aus der Spezifikation erfasst werden können und ein abgeschlossener Sud bearbeitbar bleibt.

## 6. Kopieren

- [ ] Kopieren nach den Regeln der Spezifikation, Knopf auf der Startseite und im Sud

**Fertig, wenn:** Tests für jedes Feld belegen, dass es übernommen wird oder leer bleibt, und Änderungen an der Kopie das Original nicht berühren.

## 7. Suche und Archivieren

- [ ] Startseite mit „Offen“ und „Abgeschlossen“, Suche und Filter
- [ ] Sude archivieren, archivierte anzeigen und zurückholen

**Fertig, wenn:** jeder Sud über Suche oder Filter auffindbar ist, auch ein archivierter.

**Ab hier ist Version 1 vollständig: Release v1.0.0.**

## 8. Praxistest

- [ ] Ein echter Brautag am Surface Go (von Hand), Auffälligkeiten notieren
- [ ] Nachbessern

**Fertig, wenn:** ein Brautag ohne Zettel dokumentiert wurde.
