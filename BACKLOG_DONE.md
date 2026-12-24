# Backlog (erledigt)

Archiv der erledigten Einträge aus [`BACKLOG.md`](BACKLOG.md), die neuesten
zuerst. Für die Arbeit an offenen Einträgen muss man es nicht lesen.

Die Schritte 1 bis 7 von Version 1 stehen in [`plan.md`](plan.md).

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
