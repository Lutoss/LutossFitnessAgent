# Werkzeug `fitness.py` des LutossFitnessAgent

Voraussetzung: Python 3.9 oder neuer, keine weiteren Pakete. Das Werkzeug läuft immer im
Arbeitsordner (dort liegen `tracking.json` und `profile.json`) und sucht persönliche Dateien
nur dort, nie neben dem Skript. `--ordner <Pfad>` wählt einen anderen Arbeitsordner. Es legt
keinen Bytecode (`__pycache__`) im Kit-Ordner an.

- Geklont (Kit-Ordner = Arbeitsordner): `python werkzeug/fitness.py <Befehl>`
- Als Plugin, aus dem Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`

Exit-Codes: 0 in Ordnung, 1 Befund, 2 Bedienfehler oder Datei fehlt. Nur `uebersicht`
schreibt eine Datei. Ist `gesundheit.keinWiegen` nicht genau `false` (Modus ohne Wiegen und
Zählen), enden `plan-summe` und `tag-summe` mit Exit 2, `lage` gibt Gewichtsfelder als `null`
aus, `uebersicht` zeigt weder Gewicht noch Zielzahlen. Zahlen aus JSON liest das Werkzeug
exakt (keine Rundung über Gleitkomma).

## Gezählte Einheit

Test, Kurz, Standard und Lang zählen mit mindestens zwei *verschiedenen* Übungen, deren `id`
ein nichtleerer Text ist und nicht mit `warmup` beginnt. Darunter ist es ein Mini mit
`basis: null`. Dieselbe Regel gilt für `check`, `lage` und `uebersicht`. Eigene Warmup-ids müssen
deshalb mit `warmup` beginnen. `zaehler.einstiegstest` braucht einen gezählten Test am selben Tag.

## Bestätigte Ausnahme

Ein Eintrag in `gewichtLog` oder `trainingLog` darf `"bestaetigt": true` tragen: Der Mensch hat
den ungewöhnlichen Wert auf Rückfrage bestätigt. Jeder andere Wert ist ein Befund.

## Auffälliges Gewicht

Auffällig ist ein Gewicht ohne `bestaetigt: true`, wenn es außerhalb von 30 bis 300 kg liegt
oder vom Bezugswert um mehr als 4 % abweicht, plus 1 % je volle Woche Abstand, höchstens 20 %.
Bezugswert ist der letzte nicht auffällige oder bestätigte Eintrag davor, für den ersten Eintrag
`person.startgewichtKg` (wenn `person.startdatum` gültig ist und nicht nach ihm liegt). `check`
meldet solche Einträge als Rückfrage mit Datum, `lage` und `uebersicht` rechnen ohne sie. Im
Modus ohne Wiegen gibt es diese Prüfung nicht.

## Bekannte ids

Bekannt sind die Übungs-, Warmup- und Test-ids der Planvorlage und dazu, was `PLAN.md` im
Arbeitsordner in Backticks nennt: in einer Tabellenspalte mit dem Kopf `id` (Übungen) oder
`Test-ID in …` (Tests) und in Zeilen, die mit `**Warmup-ids**` oder `**Frühere ids**` beginnen.
Test-ids gelten in `bestwerte.werte` und in einer Einheit der Länge Test.

## Offene Beschwerde

Offen ist jede Beschwerde, die nicht `status: "vorbei"` mit gültigem `vorbeiAm` (nicht vor
`datum`) bis zum Stichtag hat; nur ein gültiges `datum` nach dem Stichtag nimmt sie aus.
`betrifft` nennt die ids, die bis zur Entwarnung ausfallen; `["keine"]` heißt, dass geklärt ist:
keine fällt aus, `["alle"]`: Trainingsstopp, etwa nach einem Notfallzeichen. `leichter` (freiwillig) nennt ids, die bis zur Entwarnung leichter laufen.

## Befunde

`gesundheit.befunde` hält ärztliche Befunde und Vorgaben: `datum`, `was`, `vorgabe`, `auswertung`,
`folge`, `meiden`, `begrenzt` (Listen bekannter ids), `giltAb`, `giltBis`. Ein Eintrag gilt von
`giltAb` bis einschließlich `giltBis` (`null`: offen); ein ungültiges Datum beendet ihn nicht. Ist
nicht lesbar, welche Übungen ein geltender Eintrag trifft, setzt die Übersicht alle aus. Das Feld
ist immer eine Liste, `[]` heißt: keine Befunde. Eine Test-ID zählt immer auch als ihre Übung.

Bei `gesundheit.proteinzielAusgesetzt: true` (Nierenkrankheit, ungeklärt niedrige eGFR) verlangt
`check` `ernaehrung.proteinG: null`, `tag-summe` gibt `proteinZielG: null` aus, und die Übersicht
zeigt statt der Zahl „ausgesetzt, mit der Praxis klären“.

## Grenze je Tag

`plan-summe`, `tag-summe` und `uebersicht` nehmen die Grenze eines Tages aus derselben
Funktion. Art `erhaltung` (Wert: die Erhaltung, mindestens die Untergrenze) gilt

- an Tagen mit Defizitsperre: `gesundheit.defizitGesperrt` nicht genau `false` (oder
  `keinWiegen`), ab `gesundheit.sperreSeit` (ohne gültiges Datum: an allen Tagen) und vor dem
  Datum einer gültigen `arztFreigabeDefizit` (`erlaubtDefizit: true`, sichtbarer `rahmen`,
  Datum nicht nach heute und nicht vor `sperreSeit`);
- in einer Erhaltungspause (`phase.B.erhaltungspausen`);
- an allen Tagen, solange eine Pause ein ungültiges `von` oder `bis` hat.

Sonst Art `untergrenze` mit `ernaehrung.untergrenzeKcal` (über 1.200 kcal). An Tagen mit
Erhaltung ist sie auch das Ziel. An den anderen ist `ernaehrung.zielKcal` das Ziel; liegt es unter
der Untergrenze oder fehlt diese, melden `plan-summe` und `tag-summe` das als Befund, und
`uebersicht` zeigt statt der Zahl „Ziel klären: …“. Als ausgefüllt gilt ein Text
(`rahmen`, `trainingsRahmen`, Einkaufsliste) nur mit mindestens einem Buchstaben oder einer Ziffer.

## Essen ohne Zahlen

Steht `gesundheit.essenOhneZahlen` auf `true` (Minderjährige, Schwangere, Stillende, bis eine
ärztliche Vorgabe mit Zahlen vorliegt), enden `plan-summe` und `tag-summe` mit Exit 2, `uebersicht`
zeigt „Essen ohne Zahlen“ ohne Link auf einen Plan, und `lage` nennt keine Tempo-Obergrenze. Bei
`person.alter` unter 18 gilt das auch ohne Eintrag, außer das Feld ist genau `false`. `check`
verlangt dazu `defizitGesperrt: true` und `null` bei `erhaltungKcalSchaetzung`, `zielKcal`,
`proteinG` und `tempoKgProWoche`. `gesundheit.essenZahlenAb` ist der erste Tag mit ärztlicher
Zahlenvorgabe; für Tage ab `sperreSeit` davor enden `plan-summe` und `tag-summe` mit Exit 2.

## Befehle (Beispiele für den geklonten Ordner)

`check [--heute JJJJ-MM-TT]` prüft `tracking.json` und, wenn vorhanden, `profile.json` zum
Stichtag (ohne Angabe heute). Befunde nennen Schlüssel, Index und Datum, nie Werte; eine
unbekannte id nennt er nur mit ihrer Stelle. In `tracking.json`:

- Schlüssel, Typen und `schemaVersion` der Vorlage, Pflichtfelder je Eintrag, Datum (2000 bis
  2100) und Reihenfolge, je Datum ein Gewicht, Zahlen über 0 (in `essenLog` `kcal` und `proteinG`
  ab 0), Textfelder als Text, erlaubte Werte, offene Ansage;
- auffällige Gewichte, `bestaetigt`, unbekannte ids und eine zweite gezählte Einheit am selben
  Datum ohne `bestaetigt: true`;
- Daten nach dem Stichtag, außer bei `phase.B.start`, Pausen, `offeneAnsage.datum` und
  `nachfragenAm`;
- `beschwerdeLog`: `betrifft` bei offener Beschwerde nicht leer, `keine` und `alle` nur allein, `vorbeiAm`
  nicht vor `datum`; freiwillig `art` (muskelkater, zerrung, schmerz, sonstiges), `staerke` (0 bis
  10), `ausloeser`, `nachfragenAm`, `verlauf` (alle fünf Felder, nach Datum geordnet) und
  `vermutung` (`text`, `dafuer`, `unklar`, alle drei nichtleer);
- `bestwerte`: `wert` ab 0, `einheit` Wdh, s oder kg, `datum`; `meilensteine`: `id` und `ziel` als
  Text, `erreichtAm`, jede id einmal;
- Zähler nach der Zählregel, keine gezählte Einheit vor `zaehler.planStart`, kein Essensplan, der
  ganz vor `phase.B.start` liegt, höchstens eine offene Pause (`bis: null`), und zwar die letzte;
- ist `planStart` gesetzt: ein Übungspool (Tabelle mit Spalte `id` und mindestens einer Übung), keine Platzhalter (`{{`) und Vorlagen-Markierungen mehr in `PLAN.md`.

In `profile.json` (fehlt sie, steht dort nur ein Hinweis): alle Schlüssel der Vorlage, zusätzliche
sind erlaubt, `null` heißt offen. Bereiche: Alter 1 bis 120, Größe 100 bis 250 cm, Startgewicht 30
bis 300 kg (darüber oder darunter nur, wenn derselbe Wert in `gewichtLog` bestätigt ist), Mindestziel 1 bis 14 Einheiten, Untergrenze, Erhaltung und Ziel über 1.200 kcal,
Protein über 0 bis 400 g, Tempo über 0 bis 1 % des Startgewichts je Woche, freiere Mahlzeiten 0
bis 7, `logModus` schlank oder voll. Zusammenhänge: `keinWiegen: true` verlangt
`defizitGesperrt: true`, dieses verlangt `sperreSeit`, `false` verlangt `sperreSeit: null`; ist
`planStart` gesetzt, darf keins von beiden offen sein; eine Freigabe muss gültig sein. Das Ziel
liegt bei Sperre am Stichtag nicht unter der Erhaltung, sonst nicht unter der Untergrenze. Eine
Erhaltungspause ohne Sperre ändert daran nichts.

    python werkzeug/fitness.py check

`lage [--heute JJJJ-MM-TT]` gibt die Lage zum Stichtag als JSON aus. Felder: `heute`,
`keinWiegen`, `essenOhneZahlen`, `letzteGezaehlteEinheit`, `tageSeitLetzterEinheit`, `einheitenDieseWoche`,
`mindestzielProWoche`, `siebenTageSchnittKg`, `anzahlWerteSiebenTage`, `letzterWertKg`,
`schnittDerSiebenTageDavorKg`, `tempoObergrenzeKgProWoche`, `wochenSchnitteKg`,
`einheitenProWoche`, `einheitenInDenLetzten28Tagen`, `offeneAnsageVom`, `phase` („B“ ab
`phase.B.start`), `erhaltungspause` (am Stichtag). Dazu:

- `gewichtRueckfrage`: Daten der auffälligen Gewichte, `null` im Modus ohne Wiegen;
- `beschwerdenNachfragen`: `datum` und `nachfragenAm` offener Beschwerden, deren `nachfragenAm`
  erreicht ist;
- `befundeAktiv`: Zahl der geltenden Einträge in `gesundheit.befunde`;
- `einrichtungOffen`: was zur fertigen Einrichtung fehlt, in Klartext; eine leere Liste heißt
  fertig.

    python werkzeug/fitness.py lage --heute 2026-12-21

`plan-summe <Datei> [--untergrenze N] [--ab <Wochentag>]` prüft einen Wochenplan. Die Datei
muss `JJJJ-KWnn.md` heißen (gültige ISO-Kalenderwoche, Jahr 2000 bis 2100), sonst Exit 2.
Erlaubt sind nur diese Zeilen, alles andere ist ein Befund:

- als erste Zeile der Titel `# …`; nennt er „KW nn“, passt nn zum Dateinamen;
- höchstens einmal, direkt darunter, `Startwoche: ab <Wochentag>` (`--ab` darf ihr nicht
  widersprechen); vor dem ersten Tag sonst nichts;
- Tagesüberschriften `## <Wochentag>`, `## <Wochentag> TT.MM.` oder `## <Wochentag> TT.MM.JJJJ`,
  ohne Einrückung, in Reihenfolge, Datum passend zur Kalenderwoche;
- je Tag genau eine Tabelle: Kopfzeile mit Zutat, Menge, kcal, Protein g, Quelle, Trennzeile
  mit genau fünf Spalten, Zutatenzeilen mit genau fünf Zellen, Summenzeile als letzte Zeile
  (Toleranz 0,5); darunter nur Zeilen, die mit `Zubereitung:` beginnen;
- nach dem Sonntag `## Einkaufsliste` (Pflicht, mit mindestens einer Zeile `- …`), darunter Text
  und Listenzeilen ohne `|` und ohne Überschrift der Ebenen 1 und 2
  (z. B. `- Haferflocken: 2 × 500 g; Markt A; 0,89 €; Angebot bis 09.01.`).

In der ganzen Datei verboten: `<`, Backslash, Backtick, `~~`, HTML-Entities (`&…;`),
Tabulatorzeichen, Zeilen nur aus `=` oder `-` (Setext), eingerückte Zeilen mit `#` oder `|`.
Zahlen streng deutsch, exakt gerechnet. Eine Zeile, deren Zutat (nach Vereinheitlichung von
Leerraum, `*`, `_` und Groß-/Kleinschreibung) „freiere mahlzeit“ enthält, zählt für die Grenze
höchstens mit 800 kcal und gegen `ernaehrung.freiereMahlzeitProWoche`; jede andere Zeile über
1.500 kcal ist ein Befund.

Nach oben: Ein Tag über 115 % seines Ziels ist ein Befund, ebenso eine Datei, deren Tagesmittel
über 105 % des mittleren Ziels liegt. Hier zählt eine freiere Mahlzeit voll. Fehlt
`ernaehrung.zielKcal`, sagt ein Hinweis, dass nach oben nicht geprüft wurde.

Meldet auch ein ungültiges `gesundheit.sperreSeit` oder `gesundheit.trainingsRahmen` und eine
defekte Erhaltungspause.

    python werkzeug/fitness.py plan-summe essensplan/2027-KW02.md

`tag-summe [--datum JJJJ-MM-TT]` summiert die erfassten Mahlzeiten eines Tages als JSON,
mit Zählern `ohneKcal` und `ohneProtein` (`null` fehlt, 0 ist ein Wert); im schlanken
Log-Modus ist das nicht der ganze Tag. `grenzeArt` ist `erhaltung` oder `untergrenze`; bei
`erhaltung` sind `zielKcal` und `untergrenzeKcal` die Erhaltung. Exit 1 mit `befunde` bei
defekter Pause, fehlender Erhaltung oder unklarem Ziel (dann `zielKcal: null`).

    python werkzeug/fitness.py tag-summe --datum 2026-12-21

`uebersicht [--heute JJJJ-MM-TT]` schreibt `uebersicht.html` in den Arbeitsordner (über eine
Zwischendatei, die bei jedem Fehler entfernt wird): Lage, Diagramme, nächste Basis, Übungen,
Essen, Meilensteine und offene Beschwerden, alles zum Stichtag; Übungen mit Datum nach dem
Stichtag fehlen. Fehlt ein nötiger Trainingsrahmen, zeigt sie statt Ansage, Stufen und nächsten
Schritten nur „Erst den erlaubten Rahmen klären.“ Übungen, die wegen einer offenen Beschwerde
ausfallen, tragen statt Ansage und nächstem Schritt „ausgesetzt bis zur Entwarnung“; ist nicht
sicher, welche betroffen sind, gilt das für alle. Übungen aus `leichter` tragen „leichter, bis es
abgeklungen ist“, Übungen nach einer Entwarnung „Wiedereinstieg: leichter oder mit Probesatz“, bis
sie wieder im Log stehen. Übungen aus `meiden` tragen „fällt wegen eines Befunds aus“, aus
`begrenzt` „begrenzt wegen eines Befunds, Einzelheiten im Plan“; steht `naechsterSchritt` auf
„ruht“, bleibt es dabei, auch nach einer Entwarnung. Gilt ein `trainingsRahmen`, sagt sie das, ohne ihn zu zeigen. Die Vermutung zeigt sie nie. Auffällige Gewichte
zählt sie nur („… warten auf eine Rückfrage“).

Im Modus ohne Wiegen kommt nur auf die Seite, was eine Positivliste erlaubt: feste Namen zu den
ids der Planvorlage (sonst „weitere Übung“), Daten und Zähler, Stufen aus den Wörtern der
Planvorlage mit Gewichten bis 48 kg nur hinter `Kettlebell`, `KB` oder einer Übung mit Kettlebell, Sätze, Wiederholungen
und Sekunden in Mustern wie `3×10`, `3×20 s`, `3×8 je Seite`, `10/9/8`, Bestwerte zu bekannten
Tests in Wdh oder s und Meilensteine mit festen Texten (Einstiegstest, acht Einheiten in 28 Tagen,
1, 3 und 5 Klimmzüge). Alles andere wird zu „steht im Log“. Beschwerden stehen dort nur mit Datum
und Übung.

Liegt der Stichtag zurück, sagt der Fuß, dass Stufen, Rotation und Profil den
heutigen Stand zeigen. Gibt den Pfad aus. Ohne Netz, ohne Skript.

    python werkzeug/fitness.py uebersicht

## Was das Werkzeug nicht prüft

Ob kcal und Protein je Zutat zur Menge passen: `plan-summe` addiert nur. Ob Meilenstein-ids zum
Plan passen. Ob `phase.A.start` und `supplements.stand` in der Zukunft liegen. Ob ein Plan
medizinisch passt, prüft es nicht.

Tests: `python -X utf8 -m unittest discover -s werkzeug/tests`
