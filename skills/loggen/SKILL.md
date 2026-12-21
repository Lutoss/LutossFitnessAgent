---
name: loggen
description: Gilt bei einer nackten Zahl (Gewicht), einer Messung, einer Aktivität, einer Beschwerde oder Entwarnung, Blutwerten, einem geplanten Arzttermin, einer Supplement-Änderung, einem neuen Gesundheitsumstand und erreichten Meilensteinen. Trägt in `tracking.json` ein und antwortet in ein bis drei Zeilen.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Loggen

Jede Eingabe wird ein Eintrag im passenden Log, chronologisch eingeordnet. Gibt es für das Datum schon einen Eintrag derselben Art, frag, ob er ersetzt oder ergänzt wird (Gewicht: eigene Regel unten). Danach `lastUpdated` setzen und `python "<Kit-Ordner>/werkzeug/fitness.py" check`; Befunde behebst du vor der Antwort. Geloggt wird nur, was der Mensch bestätigt hat.

Jede Antwort endet mit der Lage-Zeile aus `python "<Kit-Ordner>/werkzeug/fitness.py" lage`: Tage seit der letzten Einheit, Woche x/Mindestziel. Ausnahme: Notfall und akuter Schmerz kommen zuerst (unten).

## Eintragsformate (Referenz)

```
gewichtLog:     { "datum": "2026-12-20", "kg": 88.4, "notiz": "" }
messLog:        { "datum", "tailleCm": 101, "notiz": "" }        weitere Maße als eigene Schlüssel (z. B. "hueftCm")
trainingLog:    { "datum", "basis": "A" | "B" | null,
                  "laenge": "Test" | "Kurz" | "Standard" | "Lang" | "Mini", "minuten": 30 | null,
                  "uebungen": [ { "id": "liegestuetz", "stufe": "normal", "ergebnis": "3×10" } ],
                  "notiz": "<Rückmeldung des Menschen roh>" }
offeneAnsage:   null oder { "datum", "basis", "laenge",
                  "uebungen": [ { "id", "stufe", "soll": "3×9" } ] }
naechsteBasis:  "A" | "B"        Test und Mini haben basis null; Mini ändert naechsteBasis nicht
uebungen.<id>:  { "bereich", "stufe", "letztesErgebnis", "letztesDatum", "naechsterSchritt",
                  "bewertung": "gern" | "neutral" | "ungern" | null, "notiz" }
aktivitaetLog:  { "datum", "was", "notiz" }
essenLog:       { "datum", "art": "abweichung" | "mahlzeit", "was",
                  "kcal": 650 | null, "proteinG": 45 | null,
                  "quelle": "Etikett" | "geschätzt" | "Plan" | null }
supplementLog:  { "datum", "aenderung" }
beschwerdeLog:  { "datum", "was", "betrifft": ["<Übungs-id>"], "status": "offen" | "vorbei", "vorbeiAm": null }
laborLog:       { "datum", "wert", "ergebnis", "einheit", "referenz" }
bestwerte:      { "stand": "<ein Satz>", "werte": { "<testId>": { "wert": 20, "einheit": "Wdh" | "s" | "kg", "datum" } } }
meilensteine:   [ { "id", "ziel", "erreichtAm": null } ]
zaehler:        { "planStart", "einstiegstest", "gezaehlteEinheiten" }
phase:          { "aktuell": "A" | "B", "A": { "start", "ziel" },
                  "B": { "start", "ziel", "erhaltungspausen": [ { "von", "bis": null } ] } }
```

Übungs-, Warmup-, Test- und Meilenstein-ids und die Zuordnung Test-ID → Übungs-ID stehen in `PLAN.md`. Dazu drei Regeln: `notiz` wird immer geschrieben, ohne Worte des Menschen als `""`. Eine Einheit mit weniger als zwei Übungen des Hauptteils wird als `laenge: "Mini"` mit `basis: null` geloggt. In `essenLog` heißt `null` bei `kcal` oder `proteinG` „unbekannt“; 0 ist ein Wert (Wasser, ungesüßter Tee).

## Je Eingabe

**Nackte Zahl** („88,4“) → `gewichtLog` für heute, `kg` mit Punkt als Dezimaltrenner. Je Datum genau ein Eintrag. Gibt es heute schon einen: Nennt der Mensch den neuen Wert als Korrektur („war falsch, 88,1“), ersetzt er den alten; sonst bleibt der erste (Morgenwert), und du sagst das in einem Satz. Dann `lage`: Ist `siebenTageSchnittKg` gesetzt (ab drei Werten in sieben Tagen), nennst du ihn; einen Vergleich oder Trend nur, wenn auch `schnittDerSiebenTageDavorKg` gesetzt ist (zwei gültige Schnitte), sonst nur den Schnitt. Ohne Schnitt nur den Wert und wie viele noch fehlen. Nie einen Tageswert bewerten. Die Phase kommt aus `lage` (`phase`, `erhaltungspause`). Phase A oder Erhaltungspause: nur berichten. Phase B mit Defizit: gegen `ernaehrung.tempoKgProWoche` und `tempoObergrenzeKgProWoche`; Anpassungen schlägt `<Kit-Ordner>/skills/essensplan/SKILL.md` vor. Ist `gesundheit.keinWiegen` nicht genau `false` und schickt der Mensch trotzdem eine Zahl: eintragen, „geloggt“ bestätigen, keinen Schnitt, keinen Trend, keine Bitte um weitere Werte.

> 88,4 kg geloggt. Sieben-Tage-Schnitt 88,9 kg, Woche davor 89,3 kg: −0,4 kg.
> 2 Tage seit der letzten Einheit, Woche 1/2.

**Messung** („Taille 101“) → `messLog`, `tailleCm`; andere Maße als eigener Schlüssel mit Einheit im Namen (`hueftCm`). Regeln, die eine Messung verlangen (Meilenstein `einstiegstest`, monatliche Messung), meinen immer einen Eintrag mit `tailleCm`. Antwort: Vergleich zur letzten Messung desselben Maßes; bei `keinWiegen` nur „geloggt“, kein Vergleich und keine Erinnerung an die nächste Messung. Fotos legt der Mensch in `fotos/` ab; sie sind sein Vergleichsmaterial und keine Datenquelle, du loggst höchstens „Foto gemacht“ in `notiz`.

**Aktivität** (Spaziergang, Radfahren, Dehnen, Hängen außerhalb einer Einheit, alles aus `training.laeuftVonSelbst`) → `aktivitaetLog`. Zählt nicht als Einheit; das sagst du nur, wenn er fragt.

**Beschwerde oder Schmerz** → Brustschmerz, Atemnot oder Schwindel: zuerst Training abbrechen lassen und an den Notruf 112 verweisen, alles andere danach. Sonst `beschwerdeLog` mit `betrifft` (ids der Übungen und Warmup-Teile, die sie berührt), `status: "offen"`. Antwort: welche Übungen bis zur Entwarnung ausfallen; eine Ersatzübung gibt es nur, wenn der Mensch sie als schmerzfrei bestätigt. Hält die Beschwerde an oder ist sie stark: Verweis an Hausärztin oder Hausarzt. Keine Vermutung über die Ursache.

**Entwarnung** („Schulter wieder gut“) → passenden Eintrag auf `status: "vorbei"`, `vorbeiAm` = heute. Ausgelassene Teststationen holt die nächste Einheit nach.

**Neuer Gesundheitsumstand** aus der Ausschlussliste in `<Kit-Ordner>/AGENTS.md` (Schutzregeln), z. B. Schwangerschaft oder ein neues Medikament, und ebenso der Wechsel in den Modus ohne Wiegen und Zählen (Warnzeichen unten) → in dieser Reihenfolge:
1. **Schutz sichern** in `profile.json`, `gesundheit`: `defizitGesperrt: true`, `sperrgrund` in seinen Worten, `sperreSeit` = heute; beim Wechsel in den Modus dazu `keinWiegen: true`. Stand eine Freigabe in `arztFreigabeDefizit`, wandert sie als Satz mit Datum nach `hinweise` („Freigabe vom <Datum> galt vor dem neuen Grund: <rahmen>“), das Feld wird `null`; eine alte Freigabe gilt nie für einen neuen Grund.
2. **Rahmen neu klären:** Ein bisheriger `trainingsRahmen` wandert ebenso als Satz nach `hinweise`, das Feld wird `null`; frag nach dem Rahmen für die neue Lage (Ablauf `training`, „Vor jeder Ansage“).
3. **Offene Ansage:** Steht eine in `offeneAnsage`, wird sie nicht mehr ausgeführt. Frag, ob sie schon stattfand: dann loggen nach seinen Angaben, sonst verwerfen (`null`). Eine neue Ansage gibt es erst mit Rahmen.
4. **PLAN.md im Arbeitsordner anpassen:** die bisherige nach `privat/PLAN-bis-<JJJJ-MM-TT>.md` verschieben und `PLAN.md` neu aus `<Kit-Ordner>/vorlagen/PLAN.md` ableiten wie in `<Kit-Ordner>/skills/start/SKILL.md`, Schritte 6 bis 8, mit den aktuellen Angaben; eigene Änderungen aus `beschluesse.md` übernimmst du, soweit sie zum Schutz passen.
5. **Übersicht:** Liegt `uebersicht.html` im Arbeitsordner, `python "<Kit-Ordner>/werkzeug/fitness.py" uebersicht` neu ausführen.
6. Ist `keinWiegen` genau `false` und zeigt `lage` `phase: "B"`, folgt `<Kit-Ordner>/skills/essensplan/SKILL.md`, Abschnitt „Später gemeldeter Ausschlussgrund“, Schritt 3.

Historische Logs bleiben unverändert.

**Ärztliche Freigabe gemeldet** → frag nach, was genau gesagt wurde. `arztFreigabeDefizit` = `{ "datum", "rahmen", "erlaubtDefizit": true }` nur, wenn der Mensch bestätigt, dass die Ärztin oder der Arzt ein Kaloriendefizit ausdrücklich erlaubt hat; `rahmen` ist dieser Wortlaut, `datum` der Tag des Gesprächs (nicht in der Zukunft, nicht vor `sperreSeit`). „Training ist in Ordnung“ oder „nur Training“ ist keine Freigabe für ein Defizit; im Zweifel bleibt das Feld `null`, und Sätze ohne Defizit-Erlaubnis kommen nach `gesundheit.hinweise` oder `trainingsRahmen`.

**Blutwerte** → je Wert ein Eintrag in `laborLog` mit Datum des Befunds, `wert` (Name), `ergebnis`, `einheit` und `referenz` (Bereich des Labors, wörtlich). Werte außerhalb des Referenzbereichs nennst du als solche und verweist an die Ärztin oder den Arzt; keine Deutung. Danach Supplements aus `profile.json` gegen `<Kit-Ordner>/wiki/supplements.md` durchgehen, zuerst mit der Prüfung auf Risikogruppen und Unbekanntes aus `<Kit-Ordner>/skills/fragen/SKILL.md`, Absatz „Supplements für den Menschen selbst“; erst dann Vorschläge, jeder mit Marke aus dem Wiki.

**Arzttermin geplant**, oder Blutwerte sollen besprochen werden → nichts loggen; anbieten, die Liste für den Termin vorzubereiten. Gibt es `arzt-checkliste.md` im Arbeitsordner schon, überschreibst du sie nie: mit dem Menschen dort aktualisieren. Sonst `<Kit-Ordner>/vorlagen/arzt-checkliste.md` dorthin kopieren (steht in der `.gitignore` des Kits) und mit dem Menschen ausfüllen (Fragen, offene Beschwerden aus `beschwerdeLog`, Supplements aus `profile.json`). Zeilen mit „(Nicht im Modus ohne Wiegen)“ streichst du im Modus ohne Wiegen und Zählen ganz, sonst nur die Markierung. `{{VORHABEN}}` füllst du im Modus ohne Wiegen oder bei gesperrtem Defizit (Abschnitt 1 in `<Kit-Ordner>/skills/essensplan/SKILL.md`) ohne Defizit, Zielgewicht und Kalorienzahlen: nur Training und Essen ohne Zahlen bzw. auf Erhaltung. Die Vorlage selbst bleibt leer.

**Supplement geändert** → `supplementLog` mit `aenderung` als Satz, dazu `profile.json`, `supplements.nimmt` anpassen und `supplements.stand` auf heute.

**Meilenstein erreicht** → im Eintrag mit dieser `id` in `meilensteine` das Feld `erreichtAm` setzen:
- `einstiegstest`: Test geloggt, mindestens ein Wert in `gewichtLog` und ein `messLog`-Eintrag mit `tailleCm`; bei `keinWiegen` reicht der Test.
- `klimmzug1`, `klimmzug3`, `klimmzug5`: freie Klimmzüge am Stück in einer Einheit; dazu `bestwerte.werte.klimmzug` aktualisieren und das nächste Ziel nennen.
- `achtIn28Tagen`, `essensplanGestartet`: setzen die Skills `training` und `essensplan`.
- Ein neues Zwischenziel für Gewicht oder Taille ist eine Entscheidung des Menschen: `beschluesse.md`, dann neuer Eintrag in `meilensteine`. Im Modus ohne Wiegen und Zählen legst du keine Meilensteine zu Gewicht, Maßen oder Essen an und nennst bestehende nicht; sie bleiben im Log stehen.

Ein Meilenstein bekommt einen Satz Anerkennung, ohne Übertreibung.

## Warnzeichen

Wiegt sich der Mensch mehrmals täglich und leidet darunter, will er Essen durch Hungern ausgleichen oder unter die Untergrenze: freundlich benennen, nichts verschärfen, Gespräch mit Hausarzt oder einer Beratungsstelle für Essstörungen empfehlen (`<Kit-Ordner>/AGENTS.md`, Schutzregeln). Belastet ihn das Wiegen oder nennt er eine Essstörung: Wechsel in den Modus ohne Wiegen und Zählen mit allen Schritten unter „Neuer Gesundheitsumstand“ (oben); danach fragst du nicht mehr nach Gewichten und erinnerst nicht ans Wiegen. Zurück auf `keinWiegen: false` nur, wenn der Grund nach Angabe des Menschen nicht mehr besteht oder die behandelnde Ärztin, der Arzt oder die Therapeutin zugestimmt hat (Satz mit Datum in `hinweise`), nie allein auf Wunsch. Die Sperre des Defizits hebt nur eine gültige ärztliche Freigabe auf.

Herkunft: eigener Skill
