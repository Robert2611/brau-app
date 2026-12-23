# Brau-App: UI-Konzept

Wie die Oberfläche aufgebaut ist und wie sie bedient wird. Was die App fachlich können muss, steht in [`specification.md`](specification.md). Die Skizzen zeigen Inhalt und Anordnung, nicht das fertige Aussehen; alle Zahlen sind Beispiele.

---

# Grundsätze

- **Eine gemeinsame Oberfläche** für alle Geräte, keine getrennten Ansichten für PC und Tablet.
- **Planen** geschieht meist am PC, die Eingabe am **Brautag** an einem Surface Go. Alles muss auf beiden Geräten gehen.
- **Bedienung ohne Tastatur ist überall möglich**, damit später auch ein normales Android-Tablet genügt:
  - große Felder und Knöpfe
  - Zahlenfelder öffnen die Zifferntastatur und nehmen Komma und Punkt an
  - nichts ist nur per Mauszeiger (Hover), Rechtsklick oder Tastenkürzel erreichbar
  - das Feld, in das gerade getippt wird, bleibt neben der Bildschirmtastatur sichtbar
  - Hoch- und Querformat funktionieren
- **Mit Tastatur** geht es zügig mit Tab von Feld zu Feld.
- Das Handy wird nicht eigens berücksichtigt.
- So einfach wie möglich: wenige Pflichtfelder, keine Eingaben auf Vorrat.

# Ablauf

| Bereich | Wann | Was |
|---|---|---|
| **Planen** | Tage vorher | Sud neu anlegen oder kopieren, Zutaten, Wasser und Rasten eintragen, danach Zutaten bestellen |
| **Maischen** | Brautag | gemessene Temperaturen und Dauern der Rasten, Jodprobe |
| **Kochen** | Brautag | °P und Volumen davor und danach, Hopfen prüfen und bei Bedarf ändern |
| **Gärung/Abfüllung** | danach | Gärung, °P nach der Gärung, Abfüllung, Zucker |

- Zwischen den vier Bereichen eines Suds kann man jederzeit wechseln.
- Beim Öffnen erscheint der passende Bereich: ohne Brautag oder davor „Planen“, am Brautag „Maischen“, danach „Gärung/Abfüllung“.
- Dieselben Werte (z. B. Hopfen, Hefe, Wasser, Notizen) können in mehreren Bereichen stehen. Es ist immer derselbe Wert.

# Startseite

```text
┌─────────────────────────────────────────────────┐
│ Sude               [ Stammdaten ] [ + NEUER SUD ]│
│ Offen                                           │
│   Helles          Brautag 09.01.   [ Kopieren ] │
│   Pale Ale        noch kein Brautag [ Kopieren ]│
│ Archiv            [ Suche...     ] [ Filter ]   │
│   Weizen          14.11.2026       [ Kopieren ] │
│   Helles          03.10.2026       [ Kopieren ] │
└─────────────────────────────────────────────────┘
```

- Oben stehen die offenen Sude, darunter das Archiv.
- Suche und Filter finden alle Sude, auch die offenen.

# Kopf eines Suds

```text
┌─────────────────────────────────────────────────┐
│ ‹ Sude   Helles    Brautag 09.01.   [ offen ▾ ] │
├──────────┬──────────┬──────────┬────────────────┤
│ PLANEN   │ Maischen │ Kochen   │ Gärung/Abf.    │
└──────────┴──────────┴──────────┴────────────────┘
```

# Planen

```text
┌─────────────────────────────────────────────────────────────┐
│ Name [ Helles ]    Brautag [        ]    Abfüllmenge [ 20 ] l│
│                                                             │
│ Malz                          │ Wasser                      │
│  Pilsner     [ 4,0 ] kg       │  Hauptguss [ 18 ] l         │
│  Münchner    [ 0,5 ] kg       │  Nachguss  [ 14 ] l         │
│                   [ + Malz ]  │                             │
│ Hopfen                        │ Rasten                      │
│  Perle  Kochhopfen            │  Einmaischen [ 57 ] °C      │
│  [ 20 ] g [ 7,5 ] % [ 60 ] min│  1. Rast [ 63 ] °C [ 45 ] min│
│                 [ + Hopfen ]  │  2. Rast [ 72 ] °C [ 20 ] min│
│ Hefe                          │                  [ + Rast ] │
│  W-34/70     [ 12 ] g         │ Kochen [ 70 ] min           │
│                               │ Notizen [                 ] │
└─────────────────────────────────────────────────────────────┘
```

- Zwei Spalten; auf schmalen Bildschirmen rutschen sie untereinander.
- Der Brautag darf leer bleiben.
- Zum Bestellen reicht diese Ansicht. Eine eigene Einkaufsliste gibt es nicht.

# Maischen

```text
┌─────────────────────────────────────────────────┐
│             geplant         gemessen            │
│ Einmaischen 57 °C          [ 58 ] °C    ✓ 09:12 │
│ 1. Rast     63 °C 45 min   [ 64 ] °C [ 48 ] min │
│             09:30 – 10:18                       │
│ 2. Rast     72 °C 20 min   [ 72 ] °C [    ] min │
│             seit 10:31               [  ENDE  ] │
│ 3. Rast     78 °C 10 min   [    ] °C [    ] min │
│                                      [ START  ] │
│                                      [ + Rast ] │
│ [ ] Jodprobe in Ordnung                         │
│ Hauptguss [ 18 ] l         Nachguss [ 14 ] l    │
└─────────────────────────────────────────────────┘
```

- Rasten sind nur durchnummeriert und haben keine Namen.
- „Start“ und „Ende“ tragen die aktuelle Uhrzeit ein; die App berechnet daraus die gemessene Dauer.
- Uhrzeiten und Dauer lassen sich durch Antippen korrigieren.
- Die Knöpfe sind freiwillig: Temperatur und Dauer kann man auch ohne sie eintragen.

# Kochen

```text
┌─────────────────────────────────────────────────┐
│ Vorher   [    ] °P   [    ] °P opt.   [    ] l  │
│ Kochen   [ 70 ] min                  [ START ]  │
│ Hopfen   Perle       [ 20 ] g  [ 7,5 ] %  60 min│
│          Tettnanger  [ 15 ] g  [ 4,0 ] %  10 min│
│                                   [ + Hopfen ]  │
│ Nachher  [    ] °P   [    ] °P opt.   [    ] l  │
└─────────────────────────────────────────────────┘
```

- Der geplante Hopfen steht schon da. Abweichungen überschreiben den Wert.
- Bei der Auswahl der Hopfensorte stehen die in diesem Sud zuletzt verwendeten Sorten oben.

# Gärung/Abfüllung

```text
┌─────────────────────────────────────────────────┐
│ Hefe        W-34/70   [ 12 ] g                  │
│ Gärbeginn   [ HEUTE ]       Temperatur [   ] °C │
│ Nachher     [    ] °P   [    ] °P opt.   [   ] l│
│ Abgefüllt   [ HEUTE ]       Menge [    ] l      │
│ Zucker      [    ] g pro Flasche zu [ 0,5 ] l   │
│ Notizen     [                                 ] │
└─────────────────────────────────────────────────┘
```

- „Heute“ trägt das aktuelle Datum ein; es lässt sich ändern.
- Notizen sind ein einziges freies Textfeld, auch für Verkostung und Verbesserungen.

# Stammdaten

Drei einfache Listen für Hopfen, Malz und Hefe mit Anlegen und Bearbeiten.

---

# Noch offen

Wird zusammen mit der Architektur entschieden:

- **Speichern:** automatisch nach jeder Eingabe oder per Knopf
- **Gleicher Name:** was passiert, wenn es Name und Brautag schon gibt, und was bei Suden ohne Brautag gilt
- **Löschen** von Suden und Stammdaten
- **Notizen beim Kopieren:** übernehmen oder leer lassen
