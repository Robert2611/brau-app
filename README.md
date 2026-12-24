# Brau-App

Dokumentiert selbst gebraute Biere: einen Sud planen, am Brautag die Werte festhalten und einen alten Sud kopieren, um ihn wieder zu brauen. Bedienbar am PC und per Touch am Tablet.

- Was sie können soll: [`specification.md`](specification.md)
- Wie sie bedient wird: [`ui-concept.md`](ui-concept.md)
- Wie sie gebaut ist: [`architecture.md`](architecture.md)
- Was offen ist: [`BACKLOG.md`](BACKLOG.md), wie Version 1 entstand: [`plan.md`](plan.md)

## Installieren

Die App läuft als Docker-Container und wird von [`app-host`](https://github.com/Robert2611/app-host) installiert, aktualisiert und gesichert.

1. In der Oberfläche von `app-host` „App aufnehmen“ wählen und als Image `ghcr.io/robert2611/brau-app` eingeben.
2. Version wählen, Port (Standard 8081), Benutzername und Passwort festlegen.
3. Die App unter `http://<Adresse der VM>:8081` öffnen.

Ist das Image auf GitHub nicht öffentlich, braucht `app-host` einen Zugang zu ghcr.io, der es lesen darf.

## Entwickeln

Siehe [`CLAUDE.md`](CLAUDE.md).
