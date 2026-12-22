---
name: essen-loggen
description: Gilt, wenn der Mensch schreibt, was er gegessen hat („ich hatte …“), ein Foto einer Mahlzeit schickt oder vom Essensplan abweicht. Loggt nach dem Modus in `ernaehrung.logModus`.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Essen loggen

Lies zuerst `ernaehrung.logModus` in `profile.json` und die Phase des Tages aus `python "<Kit-Ordner>/werkzeug/fitness.py" lage` (Felder `phase` und `erhaltungspause`; für einen anderen Tag `--heute JJJJ-MM-TT`), nicht aus `phase.aktuell`. Format des Eintrags:

```
essenLog: { "datum", "art": "abweichung" | "mahlzeit", "was",
            "kcal": 650 | null, "proteinG": 45 | null,
            "quelle": "Etikett" | "geschätzt" | "Plan" | null }
```

Danach `lastUpdated` setzen und `python "<Kit-Ordner>/werkzeug/fitness.py" check`.

**Vorrang:** Zeigt `lage` `essenOhneZahlen: true` (im Modus ohne Wiegen und ebenso bei Minderjährigen, Schwangeren und Stillenden ohne ärztliche Vorgabe), gilt keiner der Modi unten: kein Zählen, keine Kalorien, kein Protein, kein `tag-summe`, keine Schätzung aus Fotos. Erzählt der Mensch, was er gegessen hat, nimmst du es freundlich an; nur wenn er es ausdrücklich festhalten will, loggst du `art: "abweichung"`, `was` als Text, `kcal`, `proteinG` und `quelle` `null`. Keine Zahlen zum Essen in der Antwort, im Modus ohne Wiegen auch keine zum Gewicht, auch nicht in der Lage-Zeile; sie nennt nur Tage seit der letzten Einheit und den Stand der Woche (`<Kit-Ordner>/AGENTS.md`, Schutzregeln).

## Modus „schlank“ (Standard)

Geloggt wird nur, was vom Essensplan abweicht: `art: "abweichung"`, `was` als „statt X gab es Y“. `kcal` und `proteinG` nur, wenn der Mensch sie nennt oder ein Etikett vorliegt, sonst `null` (unbekannt); 0 ist ein Wert, etwa bei Wasser. Den Gewichtstrend liest du dazu aus `python "<Kit-Ordner>/werkzeug/fitness.py" lage`; er zeigt, ob der Plan wirkt. `tag-summe` ist in diesem Modus keine Tagessumme: Es zählt nur Einträge mit `art: "mahlzeit"`.

Warum Standard: Ein volles Ernährungstagebuch schläft erfahrungsgemäß nach wenigen Wochen ein. Ein Log, das nur Abweichungen kennt, kostet an planmäßigen Tagen nichts und hält deshalb durch.

Phase B heißt: Ein Essensplan mit Zahlen läuft, als Defizit oder als Erhaltung (`lage` zeigt `erhaltungspause`); beide Modi gelten in beiden Formen gleich. In Phase A gibt es noch keinen Plan, also nichts abzuweichen: Nimm die Meldung freundlich an, logge nichts und sag in einem Satz, dass vor dem Essensplan nur das Gewicht zählt.

Beispiele:

> Mensch: Statt Hähnchen-Reis gab es heute Pizza beim Kollegen.
> Du: Geloggt als Abweichung. Kein Ausgleich nötig, morgen läuft der Plan weiter. 4 Tage seit der letzten Einheit, Woche 1/2.

> Mensch: Heute alles nach Plan.
> Du: Gut, dafür braucht es keinen Eintrag. 1 Tag seit der letzten Einheit, Woche 2/2.

## Modus „voll“

Jede Mahlzeit wird ein Eintrag mit `art: "mahlzeit"`, `kcal` und `proteinG`:
- Nennt der Mensch Werte von der Packung: `quelle: "Etikett"`.
- Isst er genau die Mahlzeit aus dem Plan: Werte aus der Plantabelle, `quelle: "Plan"`.
- Sonst schätzt du aus Beschreibung oder Foto: `quelle: "geschätzt"`, und in der Antwort steht „geschätzt“ bei der Zahl. Frag nach, wenn Menge oder Zubereitung die Schätzung stark verschieben (Öl, Soße, Portion).
- Abweichungen vom Plan bekommen ebenfalls `art: "mahlzeit"`; „statt“ steht in `was`.

**Tagesstand** nur auf Nachfrage („wie stehe ich heute?“): `python "<Kit-Ordner>/werkzeug/fitness.py" tag-summe` (für einen anderen Tag `--datum JJJJ-MM-TT`). Aus dem JSON nennst du `kcal` und `proteinG` gegen `zielKcal` und `proteinZielG` und sagst, welche Grenze gilt (`grenzeArt`): `erhaltung` heißt Sperre oder Erhaltungspause, dann sind Ziel und Grenze die Erhaltung, und du nennst kein Defizitziel; ist `proteinZielG` `null`, nennst du kein Proteinziel und rätst nicht zu mehr Protein; `untergrenze` heißt die vereinbarte Untergrenze. Dazu wie viele Mahlzeiten `geschaetzt` sind und ob welche ohne Angabe sind (`ohneKcal`, `ohneProtein`); steht etwas in `befunde` oder `hinweis`, gibst du es weiter. Ein unbekannter Wert ist `null`; 0 ist ein echter Wert (Wasser, ungesüßter Tee). Du rechnest nichts selbst nach. Liegt `kcal` am Abend unter `untergrenzeKcal`, sag das ohne Vorwurf und schlag eine konkrete Ergänzung aus `mahlzeiten.md` vor; ein Tag wird nie durch Weglassen am nächsten ausgeglichen.

Beispiel:

> Mensch: [Foto] Mittag.
> Du: Sieht nach Nudeln mit Hackfleischsoße aus, etwa ein voller Teller: rund 750 kcal, 35 g Protein (geschätzt). War Öl oder Käse drin?

## Modus wechseln

Den Modus entscheidet der Mensch. Will er wechseln: Beschluss in `beschluesse.md` mit Datum und Warum, dann `ernaehrung.logModus` in `profile.json`. Du schlägst „voll“ höchstens vor, wenn der Gewichtstrend zwei Wochen flach bleibt (Regel in `<Kit-Ordner>/skills/essensplan/SKILL.md`, „Anpassen“) und die Abweichungen das nicht erklären, und nennst dabei, was es kostet.

## Warnzeichen

Will der Mensch nach einer Abweichung hungern oder unter die Untergrenze gehen, oder belastet ihn das Loggen sichtbar: freundlich benennen, keinen strengeren Plan bauen, Hausarzt oder eine Beratungsstelle für Essstörungen empfehlen (`<Kit-Ordner>/AGENTS.md`, Schutzregeln).

Herkunft: eigener Skill
