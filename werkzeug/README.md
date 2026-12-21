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

Kurz, Standard und Lang zählen mit mindestens zwei *verschiedenen* Übungen, deren `id` ein
nichtleerer Text ist und nicht mit `warmup` beginnt; ein Test zählt mit mindestens einer
solchen Übung. Dieselbe Regel gilt für `check`, `lage` und `uebersicht`.

## Grenze je Tag

`plan-summe`, `tag-summe` und `uebersicht` nehmen die Grenze eines Tages aus derselben
Funktion. Art `erhaltung` (Wert: die Erhaltung, mindestens die Untergrenze) gilt

- an Tagen mit Defizitsperre: `gesundheit.defizitGesperrt` nicht genau `false` (oder
  `keinWiegen`), ab `gesundheit.sperreSeit` (ohne gültiges Datum: an allen Tagen) und vor dem
  Datum einer gültigen `arztFreigabeDefizit` (`erlaubtDefizit: true`, sichtbarer `rahmen`,
  Datum nicht nach heute und nicht vor `sperreSeit`);
- in einer Erhaltungspause (`phase.B.erhaltungspausen`);
- an allen Tagen, solange eine Pause ein ungültiges `von` oder `bis` hat.

Sonst Art `untergrenze` mit `ernaehrung.untergrenzeKcal` (über 1.200 kcal). Ein Text aus
Leerzeichen und unsichtbaren Zeichen (z. B. breitenloses Leerzeichen) zählt als leer, bei
`rahmen` und `trainingsRahmen`.

## Befehle (Beispiele für den geklonten Ordner)

`check` prüft `tracking.json` streng: Schlüssel und Typen der Vorlage, Pflichtfelder je
Eintrag, Datum (2000 bis 2100) und Reihenfolge, je Datum ein Gewicht, Zahlen über 0 (in
`essenLog` `kcal` und `proteinG` ab 0), Textfelder als Text (auch in `laborLog` und
`uebungen.<id>`), Übungs-`id` als nichtleerer Text, `vorbeiAm` nicht vor `datum`, erlaubte
Werte, offene Ansage, Pausen, Zähler nach der Zählregel. Befunde nennen Schlüssel, Index und
Datum, nie Werte. `profile.json` prüft `check` nicht.

    python werkzeug/fitness.py check

`lage [--heute JJJJ-MM-TT]` gibt die Lage zum Stichtag als JSON aus. Felder: `heute`,
`keinWiegen`, `letzteGezaehlteEinheit`, `tageSeitLetzterEinheit`, `einheitenDieseWoche`,
`mindestzielProWoche`, `siebenTageSchnittKg`, `anzahlWerteSiebenTage`, `letzterWertKg`,
`schnittDerSiebenTageDavorKg`, `tempoObergrenzeKgProWoche`, `wochenSchnitteKg`,
`einheitenProWoche`, `einheitenInDenLetzten28Tagen`, `offeneAnsageVom`, `phase` („B“ ab
`phase.B.start`), `erhaltungspause` (am Stichtag).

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
- nach dem Sonntag `## Einkaufsliste`, darunter Text und Listenzeilen ohne `|` und ohne
  Überschrift der Ebenen 1 und 2 (z. B. `- Haferflocken: 2 × 500 g; Markt A; 0,89 €; Angebot bis 09.01.`).

In der ganzen Datei verboten: `<`, Backslash, Backtick, `~~`, HTML-Entities (`&…;`),
Tabulatorzeichen, Zeilen nur aus `=` oder `-` (Setext), eingerückte Zeilen mit `#` oder `|`.
Zahlen streng deutsch, exakt gerechnet. Eine Zeile, deren Zutat (nach Vereinheitlichung von
Leerraum, `*`, `_` und Groß-/Kleinschreibung) „freiere mahlzeit“ enthält, zählt für die Grenze
höchstens mit 800 kcal und gegen `ernaehrung.freiereMahlzeitProWoche`; jede andere Zeile über
1.500 kcal ist ein Befund. Meldet auch ein ungültiges `gesundheit.sperreSeit` oder
`gesundheit.trainingsRahmen` und eine defekte Erhaltungspause.

    python werkzeug/fitness.py plan-summe essensplan/2027-KW02.md

`tag-summe [--datum JJJJ-MM-TT]` summiert die erfassten Mahlzeiten eines Tages als JSON,
mit Zählern `ohneKcal` und `ohneProtein` (`null` fehlt, 0 ist ein Wert); im schlanken
Log-Modus ist das nicht der ganze Tag. `grenzeArt` ist `erhaltung` oder `untergrenze`; bei
`erhaltung` sind `zielKcal` und `untergrenzeKcal` die Erhaltung. Exit 1 mit `befunde` bei
defekter Pause oder fehlender Erhaltung.

    python werkzeug/fitness.py tag-summe --datum 2026-12-21

`uebersicht [--heute JJJJ-MM-TT]` schreibt `uebersicht.html` in den Arbeitsordner (über eine
Zwischendatei, die bei jedem Fehler entfernt wird): Lage, Diagramme, nächste Basis, Übungen,
Essen, Meilensteine und offene Beschwerden, alles zum Stichtag; Übungen mit Datum nach dem
Stichtag fehlen. Fehlt ein nötiger Trainingsrahmen, zeigt sie statt Ansage, Stufen und nächsten
Schritten nur „Erst den erlaubten Rahmen klären.“ Im Modus ohne Wiegen zeigt sie Meilensteine
nur mit festen Texten (Einstiegstest, acht Einheiten in 28 Tagen, 1, 3 und 5 Klimmzüge), nie
Freitexte. Liegt der Stichtag zurück, sagt der Fuß, dass Stufen, Rotation und Profil den
heutigen Stand zeigen. Gibt den Pfad aus. Ohne Netz, ohne Skript.

    python werkzeug/fitness.py uebersicht

## Was das Werkzeug nicht prüft

Ob kcal und Protein je Zutat zur Menge passen: `plan-summe` addiert nur. Ob Übungs-, Test-
und Meilenstein-IDs zum Plan passen. Ob ein Plan medizinisch passt: das Werkzeug ist kein Arzt.

Tests: `python -m unittest discover -s werkzeug/tests`
