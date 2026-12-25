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
- **Berechnete Werte** stehen als Text bei den Eingaben und ändern sich, sobald ein Feld verlassen wird. Fehlt etwas dafür, steht dort „–“.
- So einfach wie möglich: wenige Pflichtfelder, keine Eingaben auf Vorrat.

# Ablauf

| Bereich | Wann | Was |
|---|---|---|
| **Planen** | Tage vorher | Sud neu anlegen oder kopieren, Zutaten, Wasser und Rasten eintragen, danach Zutaten bestellen |
| **Maischen** | Brautag | gemessene Temperaturen und Dauern der Rasten, Jodprobe |
| **Kochen** | Brautag | °P und Volumen davor und danach, Hopfen prüfen und bei Bedarf ändern |
| **Gärung/Abfüllung** | danach | Gärung, °P nach der Gärung, Abfüllung, Zucker |
| **Etiketten** | nach dem Abfüllen | Beschreibung, Vorschau, Bogen drucken |

- Zwischen den fünf Bereichen eines Suds kann man jederzeit wechseln.
- Beim Öffnen erscheint der passende Bereich: ohne Brautag oder davor „Planen“, am Brautag „Maischen“, danach „Gärung/Abfüllung“.
- Dieselben Werte (z. B. Hopfen, Hefe, Wasser, Notizen) können in mehreren Bereichen stehen. Es ist immer derselbe Wert.

# Startseite

```text
┌─────────────────────────────────────────────────┐
│ Sude  [Statistik] [Stammdaten] [Import] [+ NEU] │
│ [ Suche...                 ]       [ Filter ]   │
│ Offen                                           │
│   Helles          Brautag 09.01.   [ Kopieren ] │
│   Pale Ale        noch kein Brautag [ Kopieren ]│
│ Abgeschlossen                                   │
│   Weizen          14.11.2026       [ Kopieren ] │
│   Helles          03.10.2026       [ Kopieren ] │
│ Zuletzt gesichert: heute 12:41                  │
└─────────────────────────────────────────────────┘
```

- Oben stehen die offenen Sude, darunter die abgeschlossenen.
- Die Suche findet Name und Brautag, z. B. „helles 2026“, und gilt für beide Listen. Der Filter zeigt nur offene, nur abgeschlossene oder die archivierten Sude; diese lassen sich dort zurückholen.
- Suche und Filter bleiben stehen, wenn man einen Sud öffnet und zurückkommt.
- Unten steht, wann zuletzt gesichert wurde. Probleme mit Sicherung oder `app-host` erscheinen oben als Warnung.

# Kopf eines Suds

```text
┌─────────────────────────────────────────────────┐
│ ‹ Sude   Helles    Brautag 09.01.   [ offen ▾ ] │
│ gespeichert          [ Kopieren ] [ Archivieren ]│
├────────┬──────────┬────────┬─────────┬──────────┤
│ PLANEN │ Maischen │ Kochen │ Gärung/ │ Etiket-  │
│        │          │        │ Abfüll. │ ten      │
└────────┴──────────┴────────┴─────────┴──────────┘
```

- Jede Eingabe wird automatisch gespeichert; einen Speichern-Knopf gibt es nicht. Links steht, ob alles gespeichert ist. Klappt es nicht, erscheint deutlich „nicht gespeichert“.
- Fällt die Verbindung aus, während ein Sud offen ist, geht es in allen Bereichen weiter: Eingaben bleiben sichtbar und werden später gesendet. Neue Zeilen erscheinen erst mit der Verbindung.
- Sude werden archiviert statt gelöscht. Es gibt keine Rückfrage, denn derselbe Knopf holt den Sud zurück. Archivierte Sude sind im Kopf gekennzeichnet und bleiben bearbeitbar.
- „Kopieren“ legt die Kopie an und öffnet sie gleich in „Planen“.
- Gibt es Name und Brautag schon, hängt die App „(2)“ an den Namen an.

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
- Ein neuer Sud heißt „Neuer Sud“; der Name ist gleich markiert und wird beim Tippen ersetzt.
- Der Brautag darf leer bleiben.
- Fehlt eine Sorte, lässt sie sich direkt aus der Auswahlliste neu anlegen: Der letzte Eintrag „+ Neue Sorte …“ macht aus der Liste ein Namensfeld. Beim Verlassen entsteht die Sorte und ist gleich ausgewählt; ohne Namen kommt die Liste zurück. Gibt es den Namen schon, wird diese Sorte ausgewählt.
- Die Auswahl einer Hopfensorte trägt deren Alphasäure aus den Stammdaten ein. Danach gilt der Wert nur für diese Hopfengabe und lässt sich ändern.
- Einzelne Zeilen (Malz, Hopfen, Rast) lassen sich nach Rückfrage entfernen.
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
- „Eingemaischt“ hält den Zeitpunkt des Einmaischens fest.
- Rasten entfernen kann man im Bereich „Planen“.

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
- „Start“ trägt den Kochbeginn als Uhrzeit ein.
- Unter dem Hopfen steht die Bittere, hier und in „Planen“, unter den Messwerten nach dem Kochen die Sudhausausbeute.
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

- „Heute“ steht neben dem leeren Datumsfeld und trägt das aktuelle Datum ein; es lässt sich ändern.
- Neben der abgefüllten Menge steht die geplante.
- Unter der Abfüllung steht der Alkoholgehalt.
- Notizen sind ein einziges freies Textfeld, auch für Verkostung und Verbesserungen.

# Etiketten

```text
┌─────────────────────────────────────────────────┐
│ Etikettenname              [ BOGEN DRUCKEN ]    │
│ [ Export               ]   ┌─────────┐          │
│ Beschreibung               │ Emblem  │          │
│ [                      ]   │ Export  │          │
│ noch 18 Zeichen            └─────────┘          │
│ Malz, Hopfen, Hefe         ┌──────────────┐     │
│ [ Pilsner, Münchner    ]   │ Rückseite    │     │
│ Alkohol, Stammwürze,       └──────────────┘     │
│ Bittere [ 5,7 % vol    ]   Bittere fehlt: …     │
└─────────────────────────────────────────────────┘
```

- Leere Felder zeigen in Grau, was die App selbst einsetzt. Eine eigene Eingabe ersetzt es, nur auf dem Etikett.
- Die Vorschau zeigt beide Etiketten in Originalgröße, genau wie sie gedruckt werden. Darunter steht, was fehlt.
- Passt etwas nicht, steht über der Vorschau, was zu lang ist, und der Knopf ist gesperrt.
- „Bogen drucken“ öffnet den Druckdialog mit einem vollen Bogen. Wie viele Bögen es werden, stellt man dort ein.

# Import

```text
┌─────────────────────────────────────────────────┐
│ [ ‹ Sude ]  Rezept importieren                  │
│ [ Adresse des Rezepts              ] [ Laden ]  │
│ Schwalbe Pils                                   │
│ 2 × Malz, 3 × Hopfen, 4 × Rast                  │
│ Diese Sorten fehlen in den Stammdaten. …        │
│ Hefe                                            │
│  W34/70                 [ Neu anlegen        ▾ ]│
│ [ SUD ANLEGEN ]                                 │
└─────────────────────────────────────────────────┘
```

- Der Nutzer fügt die Adresse eines Rezepts auf maischemalzundmehr.de ein.
- Für jede unbekannte Sorte wählt er eine vorhandene oder lässt „Neu anlegen“ stehen. Bekannte Sorten werden nicht abgefragt.
- „Sud anlegen“ öffnet den neuen Sud in „Planen“.

# Statistik

```text
┌─────────────────────────────────────────────────┐
│ [ ‹ Sude ]  Statistik                           │
│ [Ausbeute][Verdampf.][Wasser ][Verlust][Vergär.]│
│ [ 57,3 % ][ 4,1 l/h ][1,45   ][ 1,8 l ][ 78 %  ]│
│ 61,0 % Bock, 06.08.2026                         │
│   Verlaufsdiagramm der gewählten Kennzahl       │
│ Sud          Ausbeute  Verdampf.  Wasser  …     │
│  Bock          61,0       5,6      1,21         │
│  Pale Ale      55,9       2,7      1,45         │
│ Vergärungsgrad je Hefe                          │
└─────────────────────────────────────────────────┘
```

- Oben steht der Durchschnitt jeder Kennzahl. Antippen zeigt ihren Verlauf.
- Im Diagramm wählt ein Tipp den nächstgelegenen Sud; sein Wert steht darüber. Die gestrichelte Linie ist der Durchschnitt.
- Die Tabelle beginnt mit dem neuesten Sud. Ein Tipp auf eine Zeile öffnet ihn.

# Stammdaten

Drei einfache Listen für Hopfen, Malz und Hefe mit Anlegen, Bearbeiten und Archivieren.

```text
┌─────────────────────────────────────────────────┐
│ [ ‹ Sude ]  Stammdaten              gespeichert │
│ HOPFEN    Malz    Hefe                          │
│ [ Neue Hopfensorte              ] [ + Anlegen ] │
│ Name                     Alphasäure             │
│ [ Hallertauer      ]     [ 4,0 ] %  [Archivieren]│
│ [ Perle            ]     [ 7,5 ] %  [Archivieren]│
│ [ Archivierte anzeigen (1) ]                    │
└─────────────────────────────────────────────────┘
```

- Ein neuer Eintrag braucht nur einen Namen. Er entsteht beim Verlassen des Feldes, mit Enter oder mit „Anlegen“ und steht zuerst oben; beim nächsten Öffnen ist die Liste nach Namen sortiert.
- Jeder Name kommt pro Liste nur einmal vor, archivierte zählen mit.
- Archivierte Einträge fehlen in den Auswahllisten und lassen sich zurückholen.
