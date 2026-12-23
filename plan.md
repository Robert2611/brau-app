# Brau-App: Umsetzungsplan

Reihenfolge der Umsetzung von [`specification.md`](specification.md) und [`ui-concept.md`](ui-concept.md) nach [`architecture.md`](architecture.md).

Jeder Schritt kommt als ein oder mehrere Pull Requests nach `main`, endet mit grünen Tests und lässt sich einzeln ansehen. Ein Schritt ist erledigt, wenn sein „Fertig, wenn“ erfüllt ist; er wird dann hier abgehakt.

**Der Code beginnt erst, wenn UI-Konzept, Architektur und dieser Plan freigegeben sind.**

---

## 1. Gerüst und erstes Release

- [ ] FastAPI-App mit Einstellungen, Basic Auth, Origin-Prüfung, `/healthz` und leerer Startseite
- [ ] Datenbank mit Migrationen (noch ohne Fachtabellen), Export-Befehl
- [ ] Warnung und „Zuletzt gesichert“ aus der Statusdatei von `app-host`
- [ ] `Dockerfile`, `app-host/app.yaml`, `app-host/compose.yml`
- [ ] CI, dazu die Prüfung der Pull-Request-Titel (Conventional Commits)
- [ ] Review durch Claude und automatisches Mergen wie bei `app-host`, mit eigener `REVIEW.md`
- [ ] release-please: Workflow, Konfiguration und Manifest, erstes Release v0.1.0
- [ ] Release-Workflow: Der Tag baut das Image und veröffentlicht es auf ghcr.io
- [ ] GitHub-Einstellungen (von Hand): Secrets `RELEASE_PLEASE_TOKEN` und `CLAUDE_CODE_OAUTH_TOKEN`; Auto-Merge erlauben; nur Squash-Merge mit dem Titel des Pull Requests als Commit-Nachricht; Regelsatz für `main` mit den Pflicht-Checks und geschlossenen Diskussionen, ohne Pflicht-Genehmigung
- [ ] `CLAUDE.md` und `README.md`
- [ ] Erster Pull Request mit dem Gerüst von Hand gemergt
- [ ] Release-Pull-Request für v0.1.0 gemergt, Image auf ghcr.io für `app-host` abrufbar, App auf der VM aufgenommen (von Hand)

**Fertig, wenn:** die leere App auf der VM unter Port 8081 mit Anmeldung läuft, `app-host` sie ohne Fehler sichert und release-please nach der nächsten Änderung von selbst einen neuen Release-Pull-Request öffnet.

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

**Ab hier ist Version 1 vollständig: Release v1.0.0, einmalig mit `release-as` ausgelöst.**

## 8. Praxistest

- [ ] Ein echter Brautag am Surface Go (von Hand), Auffälligkeiten notieren
- [ ] Nachbessern

**Fertig, wenn:** ein Brautag ohne Zettel dokumentiert wurde.
