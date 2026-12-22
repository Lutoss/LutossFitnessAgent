---
name: wochencheck
description: Gilt bei „Wochencheck“. Fasst die laufende oder gerade beendete Woche (Montag bis Sonntag) in höchstens zehn Zeilen zusammen und nennt den nächsten Fokus.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Wochencheck

**Vorrang:** Ist `gesundheit.keinWiegen` nicht genau `false`, kommen im Wochencheck kein Gewicht, keine Maße, kein Tempo und keine Kalorien- oder Proteinzahlen vor, auch kein Hinweis auf fehlende Werte oder fällige Messungen; die Punkte 2, 3 und die Messung in 7 entfallen, Punkt 6 nennt Abweichungen nur als Text, und Meilensteine zu Gewicht, Maßen oder Essen nennst du nicht und schlägst keine neuen vor (Punkt 7 und 8). Fehlt bei Sperre oder in diesem Modus der `trainingsRahmen`, nennt Punkt 4 keine Stufen oder nächsten Schritte, sondern nur, dass erst der erlaubte Rahmen geklärt wird.

Die Woche läuft Montag bis Sonntag. Am Montag oder Dienstag meint „Wochencheck“ die Vorwoche, sonst die laufende; sag in der ersten Zeile, welche.

## Daten holen

1. `python "<Kit-Ordner>/werkzeug/fitness.py" lage`, für die Vorwoche mit `--heute` auf deren Sonntag; alle Felder gelten dann für diesen Stichtag. Daraus: `einheitenProWoche` (gezählte Einheiten je Kalenderwoche), `mindestzielProWoche`, `wochenSchnitteKg` (Schnitt und Zahl der Werte je Kalenderwoche), `tempoObergrenzeKgProWoche`, `einheitenInDenLetzten28Tagen`, `phase`, `erhaltungspause`. Zahlen kommen aus dieser Ausgabe, nicht aus dem Kopf.
2. Aus `tracking.json`:
   - `trainingLog`, Einträge der Woche: welche Einheiten (Basis, Länge); Mini zählt nicht mit.
   - **Steigerungen** aus `trainingLog`, nicht aus `uebungen` (das hält nur den letzten Stand): je Übungs-id dieser Woche den Eintrag mit dem letzten früheren Eintrag derselben id vergleichen. Gestiegen ist sie, wenn `stufe` schwerer ist oder bei gleicher Stufe das `ergebnis` mehr Wiederholungen oder Sekunden zeigt.
   - `uebungen`: was als `ungern` markiert wurde.
   - `beschwerdeLog`: alle mit `status: "offen"`, egal aus welcher Woche.
   - `essenLog`: Zahl der Abweichungen (Modus „schlank“) oder Tage mit Einträgen (Modus „voll“); nur in Phase B, gleich ob Defizit oder Erhaltung.
   - `messLog`: Eintrag mit `tailleCm` diese Woche, sonst Datum des letzten.
   - `meilensteine`: was diese Woche erreicht wurde (im Modus ohne Wiegen nur Training).

## Antwort

Höchstens zehn Zeilen, in dieser Reihenfolge; leere Punkte lässt du weg:

1. Woche und Einheiten gegen das Mindestziel.
2. Gewicht: Schnitt dieser Woche gegen den der Woche davor aus `wochenSchnitteKg`, ein Vergleich nur mit zwei gültigen Schnitten. Ohne gültigen Schnitt (weniger als drei Werte): wie viele Werte da sind.
3. Phase B mit Defizit (nicht während `erhaltungspause`): Tempo gegen `ernaehrung.tempoKgProWoche` und `tempoObergrenzeKgProWoche`. Zwei Wochen flach (Regel in `<Kit-Ordner>/skills/essensplan/SKILL.md`, „Anpassen“) oder zu schnell → Hinweis auf eine Anpassung.
4. Steigerungen: Übungen mit schwererer Stufe oder mehr Wiederholungen.
5. Offene Beschwerden, wie sie sich entwickelt haben (`verlauf`) und welche Übungen dafür ausfallen, dazu Befunde aus `gesundheit.befunde`, die in dieser Woche enden oder geendet haben; ist eine Nachfrage fällig (`beschwerdenNachfragen` in `lage`), stell sie.
6. Essensplan: Abweichungen, wenn sie sich an einem Tag oder Gericht häufen.
7. Meilensteine der Woche, offene Messung (Taille einmal im Monat); im Modus ohne Wiegen nur Trainingsmeilensteine.
8. **Nächster Fokus:** eine Sache, konkret und machbar.

Bewerte nüchtern. Eine schwache Woche bekommt einen Satz Stand und den nächsten Schritt, keinen Vorwurf und keine Aufholjagd; eine Einheit hält eine schlechte Woche.

Beispiel:

> Woche KW 51 (14.12. bis 20.12.): 2 von 2 Einheiten (A Standard, B Kurz), dazu ein Mini.
> Gewicht: Schnitt 87,9 kg, Woche davor 88,3 kg (−0,4 kg), im vereinbarten Tempo.
> Steigerungen: Liegestütz 3×10 → 3×11, Goblet Squat eine Stufe hoch (3 s Ablassen).
> Offen: Handgelenk seit 17.12.; Liegestütz fällt aus, bis du Entwarnung gibst oder eine Ersatzbewegung schmerzfrei ausprobiert hast.
> Essensplan: 2 Abweichungen, beide am Freitag.
> Taille zuletzt am 18.11. gemessen, diese Woche fällig.
> Nächster Fokus: Freitag einfacher planen, z. B. Bowl statt Kochen.

Unter die zehn Zeilen setzt du ein Angebot: „Willst du die Übersicht als Seite sehen?“ Bei ja: `python "<Kit-Ordner>/werkzeug/fitness.py" uebersicht` im Arbeitsordner, ohne weitere Schalter (für eine vergangene Woche `--heute` auf deren Sonntag); das Werkzeug schreibt immer `uebersicht.html` in den Arbeitsordner und nennt den Pfad. Zeig die Datei oder nenn den Pfad. Sie enthält persönliche Werte und bleibt eine lokale Datei.

Ändert der Mensch daraufhin etwas am Plan, am Tempo oder am Ziel, gilt `<Kit-Ordner>/AGENTS.md`, „Was nur der Mensch entscheidet“: Beschluss in `beschluesse.md`, dann `PLAN.md` und `profile.json`.

Herkunft: eigener Skill
