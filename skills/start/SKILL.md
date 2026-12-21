---
name: start
description: Erste Sitzung, wenn `profile.json` im Arbeitsordner fehlt oder der Mensch schreibt „Richte den Fitness-Agenten mit mir ein“. Fragt Ziel, Gesundheit, Alltag, Geräte und Essen ab und legt daraus Profil, Log, Beschlüsse und Plan an.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Erste Sitzung

Am Ende stehen `profile.json`, `tracking.json`, `beschluesse.md` und `PLAN.md` im Arbeitsordner, der Mensch hat den Plan bestätigt, und `python "<Kit-Ordner>/werkzeug/fitness.py" check` meldet nichts. Bis Profil und Log angelegt sind, loggst du nichts und sagst keine Einheit an. Die ausgelieferten Dateien des Kits (`skills/`, `wiki/`, `werkzeug/`, `vorlagen/`, `hooks/`, `AGENTS.md`, `README.md`, `ANLEITUNG.md`, `DATENSCHUTZ.md`) änderst du nie; im geklonten Kit sind Kit-Ordner und Arbeitsordner derselbe Ordner, dort schreibst du nur die persönlichen Dateien.

## 0. Vorhandene Dateien

Schau zuerst, was im Arbeitsordner liegt. Eine vorhandene Datei überschreibst du nie.
- `profile.json` ist ein Objekt mit `gesundheit` und `ernaehrung`, `tracking.json` ein Objekt mit `schemaVersion` und `gewichtLog`: Das Kit ist schon eingerichtet. Kein Neuanlegen; weiter nach `<Kit-Ordner>/AGENTS.md`.
- Nur eine der beiden Dateien liegt vor, oder eine passt nicht zu dieser Form (etwa eine fremde Datei gleichen Namens): Sag, was du gefunden hast, und frag, ob es eine alte Fassung zum Weiterführen ist, ob sie umbenannt werden soll oder ob ihr einen anderen Ordner nehmt. Bis zur Antwort kopierst du keine Vorlage.
- Liegt `PLAN.md`, `beschluesse.md` oder `mahlzeiten.md` schon da: ebenso fragen statt kopieren.

## 1. Sagen, was passiert

Beginn mit vier bis fünf Sätzen, ungefähr so:

> Ich richte dir jetzt deinen Trainings- und Essensbegleiter ein. Dafür stelle ich dir drei Blöcke Fragen und baue daraus deinen Plan; du siehst ihn, bevor etwas gilt. Deine Antworten speichere ich als Dateien in diesem Ordner. Ich lese sie bei jeder Antwort, und dabei verarbeitet der Anbieter meines Sprachmodells sie nach seinen Bedingungen; zu Git und GitHub gelangen sie nicht, solange eine `.gitignore` sie ausschließt und sie noch nie versioniert wurden (Einzelheiten in `<Kit-Ordner>/DATENSCHUTZ.md`). Am Ende bekommst du deine ersten Aufgaben.

## 2. Datenschutz prüfen

Erst klären, wie das Kit genutzt wird. Ist der Arbeitsordner zugleich der Kit-Ordner (geklont), gelten die Schritte 1 und 2. Ist das Kit ein Plugin, liegt der Arbeitsordner beim Menschen: frag, ob der Ordner ein Git-Repository ist oder von einem Cloud-Dienst synchronisiert wird (OneDrive, Dropbox, iCloud, Google Drive). Git: Schritte 1 und 2, und weil die `.gitignore` des Kits hier nicht greift, schlag vor, deren Zeilen für die persönlichen Dateien in die `.gitignore` dieses Ordners zu übernehmen. Cloud-Sync: sag, dass die Dateien dann auch beim Anbieter des Dienstes liegen; ob das passt, entscheidet der Mensch. Weder noch: die Dateien liegen nur auf diesem Rechner.

1. `git remote -v`. Gibt es ein Remote: `gh repo view --json visibility` (ohne `gh`: der Mensch schaut in den Einstellungen der Website nach). Öffentlich oder unklar: in einem Satz sagen, nichts pushen, auf `<Kit-Ordner>/DATENSCHUTZ.md` verweisen.
2. `git ls-files profile.json tracking.json PLAN.md beschluesse.md mahlzeiten.md arzt-checkliste.md wiki-notizen.md essensplan fotos privat uebersicht.html`. Gibt der Befehl etwas aus, ist eine persönliche Datei schon versioniert, und `.gitignore` schützt sie nicht mehr: sag es und verweis auf `<Kit-Ordner>/DATENSCHUTZ.md`, Abschnitt „Schon versioniert“. Eine leere Ausgabe heißt nicht, dass ältere Commits sauber sind; das prüft der Mensch vor einem Push nach demselben Abschnitt.

Warum: Ab der ersten Antwort liegen hier Gesundheitsdaten.

## 3. Fragen in drei Blöcken

Stell jeden Block als eine Nachricht mit nummerierten Fragen; warte die Antwort ab, dann der nächste Block. Lücken sind erlaubt und bleiben `null`; eine Lücke bei Block 1, Frage 3 schützt (Schritt 4).

**Block 1, Ziel und Gesundheit**
1. Was willst du erreichen, und was davon zuerst? (`ziel.hauptziel`, `ziel.nebenziele`)
2. Warum jetzt, was soll anders sein? (`ziel.warum`)
3. Trifft eines davon auf dich zu? Bitte jeden Punkt mit ja oder nein: (a) unter 18, (b) schwanger oder stillend, (c) Essstörung jetzt oder früher, (d) Untergewicht, (e) eine Krankheit oder Medikamente, die Gewicht, Blutzucker oder Herz betreffen, (f) das Wiegen belastet dich. Einzelheiten nur, wenn du magst.
4. Alter, Größe, Geschlecht (`person.*`). Nach dem Gewicht fragst du erst, wenn Frage 3 beantwortet ist und Schritt 4 kein `keinWiegen` ergibt, in einer eigenen Nachricht: „Gewicht heute, falls bekannt und falls du es nennen magst.“ Warum: Wer eine Essstörung hatte, soll gar nicht erst nach einer Zahl gefragt werden.
5. Beschwerden, Verletzungen, Bewegungen, die wehtun? (`gesundheit.hinweise`)

**Block 2, Alltag, Geräte, Training**
1. Wie oft pro Woche ist realistisch, auch in einer schlechten Woche? (`alltag.mindestEinheitenProWoche`)
2. Wie viel Zeit hast du meist: 15, 30 oder 45 Minuten? Was kommt typischerweise dazwischen? (`alltag.zeitProEinheitMin`, `alltag.wasDazwischenkommt`)
3. Wie viel bewegst du dich in Beruf und Alltag (überwiegend sitzend, stehend oder körperlich, Wege zu Fuß oder mit dem Rad)? Machst du Sport: wie oft pro Woche und wie lange je Einheit, in Minuten? (`alltag.bewegungImAlltag`, alles als Text. Warum: Den Zuschlag für Sport im Erhaltungsbedarf gibt es laut Wiki nur bei vier- bis fünfmal pro Woche je 30 bis 60 Minuten.)
4. Welche Geräte hast du zu Hause: Klimmzugstange (fest montiert oder Türreck, mit Anleitung?), Bänder (welche Stärken), Kettlebells (welche Gewichte, wie viele), ein standfester Stuhl? Was würdest du dir kaufen? (`geraete.vorhanden`, `geraete.wunschliste`)
5. Wie viel Training hast du schon gemacht, und was ist beim letzten Versuch schiefgegangen? Was machst du ohnehin gern? (`training.erfahrung`, `training.ausDemLetztenVersuchGelernt`, `training.laeuftVonSelbst`)

**Block 3, Essen und Einkauf**
1. Was zählt beim Essen: günstig, schnell, gesund, Meal Prep, Fertiggerichte? (`ernaehrung.kriterien`)
2. Wann isst du meist, wie viele Mahlzeiten? Schlaf grob? (`ernaehrung.essensfenster`, `alltag.schlafUndEssenszeiten`)
3. Was magst du, was nicht, was verträgst du nicht? Wie kochst du (Herd, Ofen, Heißluftfritteuse)? (`ernaehrung.magIch`, `magIchNicht`, `unvertraeglich`, `zubereitung`)
4. Postleitzahl, Märkte, Einkaufsrhythmus, Budget pro Woche? Nutzt du Kundenkarten oder Markt-Apps? (`einkauf.plz`, `maerkte`, `rhythmus`, `budgetProWocheEur`, `kundenkarten`; `einkauf.filialen` bleibt leer, die füllt der Ablauf `angebote`)
5. Nimmst du Supplements? (`supplements.nimmt`, `supplements.stand` = heute)

## 4. Sperre, Wiegen und Trainingsrahmen festlegen

- Jeder Punkt von Block 1, Frage 3 ausdrücklich mit nein beantwortet: `gesundheit.defizitGesperrt: false`, `sperreSeit: null`, `keinWiegen: false`.
- Mindestens ein ja (auch bei (f): ohne Wiegen gibt es keinen Trend, an dem ein Defizit sich prüfen ließe): `defizitGesperrt: true`, `sperreSeit` = heute, `sperrgrund` in den Worten des Menschen, `arztFreigabeDefizit: null`. Sag ihm: Das Kit plant dann nur Erhaltung, ein Defizit erst nach ärztlicher Freigabe dafür.
- Bei ja zu (c) oder (f), und ebenso, wenn irgendein Punkt offen oder unklar bleibt: Sperre wie eben (offen: `sperrgrund` „Gesundheitsfrage nicht beantwortet“) und `gesundheit.keinWiegen: true`, bis der Mensch jeden offenen Punkt ausdrücklich mit nein beantwortet. Dann gilt der Modus ohne Wiegen und Zählen aus `<Kit-Ordner>/AGENTS.md`: kein Wiege-Auftrag, keine Maße, keine Kalorien- oder Proteinzahlen; Warnzeichen freundlich benennen.
- Bei ja zu (a) oder (b): Eine Erhaltung aus der Formel gibt es nicht; Essen bleibt bei Ideen ohne Zahlen, bis eine ärztliche Vorgabe mit Zahlen vorliegt (`<Kit-Ordner>/skills/essensplan/SKILL.md`, Abschnitt 2).
- Gesperrt oder `keinWiegen`: Frag, in welchem Rahmen er trainieren darf und will (ärztliche Vorgaben, Bewegungen, die wegfallen, Belastung). Trag die Antwort in seinen Worten in `gesundheit.trainingsRahmen` ein. Bleibt sie offen, bleibt das Feld `null`, und der Ablauf `training` sagt nichts an, bis sie geklärt ist.

## 5. Dateien anlegen

Kopiere die Vorlagen aus `<Kit-Ordner>/vorlagen/` in den Arbeitsordner, nur wo keine Datei gleichen Namens liegt (Schritt 0); die Vorlagen selbst bleiben unverändert.

1. `profile.json`: Antworten eintragen; `person.startdatum` = heute; `lastUpdated` setzen.
2. `tracking.json`: `phase.A.start` = heute; `meilensteine` mit den ids, die nach Schritt 6 im Abschnitt „Meilensteine“ von `PLAN.md` stehen, je `{ "id", "ziel", "erreichtAm": null }`. Ein Gewicht von heute kommt nach `gewichtLog`, außer bei `keinWiegen`.
3. `beschluesse.md`: Beispielblock entfernen.
4. `PLAN.md`: alle `{{PLATZHALTER}}` füllen. `{{SCHWERPUNKT}}` folgt dem Hauptziel, Vorgabe Rumpf; bei einem anderen Schwerpunkt baust du Schwerpunkt 1 bis 3 als drei Leitern dieses Bereichs, zwei in Bewegung, eine haltend.

## 6. Plan an Modus und Geräte anpassen

Markierungen in `PLAN.md` auflösen, sodass nur ganze Sätze stehen bleiben:
- „(Nicht im Modus ohne Wiegen)“: bei `keinWiegen` die ganze Zeile streichen, sonst nur die Markierung. „(Nur im Modus ohne Wiegen)“ umgekehrt.
- Stange fehlt, gibt beim Prüfen nach oder ihre Befestigung ist ungeklärt: Zeilen mit „(Nicht ohne Stange)“ streichen, bei „(Ohne Stange)“ die Markierung entfernen; sonst umgekehrt. Damit fallen alle Stangenübungen weg, auch Hanging Knee Raise und der kniende Band-Crunch an der Stange; es gibt weder Sprung noch Aufstieg vom Stuhl. Zug nach oben wird Bauchlage I-Y-T-W (Schulterblatt-Muskulatur ohne Zuglast, keine Zugübung), Schwerpunkt 1 Reverse Crunch, Schwerpunkt 2 Dead Bug. Die Teststationen werden neu nummeriert.
- Stange vorhanden: vor dem Einstiegstest mit dem Menschen den Block „Stange sicher befestigen und prüfen“ in `<Kit-Ordner>/wiki/uebungen.md` durchgehen; bis das erledigt ist und sie nicht nachgegeben hat, gilt sie als nicht vorhanden. Start nur von einem standfesten Stuhl, nie mit Sprung.
- Andere Geräte: Gewichte einsetzen; nur eine Kettlebell: eine Laststufe, Stufen „leicht → schwer“ zusammenlegen. Fehlt ein Gerät: gerätefreie Variante aus `<Kit-Ordner>/wiki/uebungen.md` für denselben Bereich (Warmup: „Armkreisen (Warmup)“, „Kniebeuge ohne Gewicht“, „Bauchlage I-Y-T-W“); ohne Band bleibt an einer geprüften Stange Scapula Pull die Stufe statt des Band-Klimmzugs (Bauchlage I-Y-T-W gilt nur ohne nutzbare Stange).
- Jede Übung ohne Block in `<Kit-Ordner>/wiki/uebungen.md` bekommt im Plan „(ungeprüft)“ und eine Zeile in `wiki-notizen.md` im Arbeitsordner (anlegen, falls sie fehlt): `- **<Übung> fehlt:** im Pool seit <Datum>, Ausführungsblock mit Quelle und Video nötig.` Ohne persönliche Angaben. Warum: Ausführungshinweise ohne gelesene Quelle sind Modellwissen, und das sieht man ihnen nicht an.

## 7. Untergrenze und Tempo festlegen

Nicht gesperrt: Lies vorher `<Kit-Ordner>/wiki/fettabbau-und-protein.md` (Abnahmerate, Untergrenzen, Grenzen des Kits). Schlag eine Untergrenze und ein höchstes Tempo vor, mit Aussage und Marke aus dem Wiki; der Mensch entscheidet. Grenzen, die auch auf Wunsch gelten: Die Untergrenze liegt über 1.200 kcal, denn 1.200 kcal oder weniger gehören in ärztliche Betreuung; das Tempo liegt nicht über der Obergrenze des Wikis. Eintrag: `ernaehrung.untergrenzeKcal`, `ziel.tempo` als Satz („höchstens <Zahl> kg pro Woche“). `tempoKgProWoche`, `proteinG`, `zielKcal`, `erhaltungKcalSchaetzung` entstehen beim Start des Essensplans. Im Plan:
- `{{REGEL_UNTERGRENZE}}` → „**Nie unter <Zahl> kcal am Tag.**“
- `{{REGEL_TEMPO}}` → „**Tempo höchstens <Zahl> kg pro Woche** und nie über der Obergrenze, die `lage` als `tempoObergrenzeKgProWoche` nennt. Geht es schneller, werden die Mengen größer.“
- `{{DEFIZIT_STATUS}}` → „vereinbart“.

Gesperrt (ohne `keinWiegen`): `untergrenzeKcal` und `ziel.tempo` bleiben `null`. `{{REGEL_UNTERGRENZE}}` → „**Nie unter der geschätzten Erhaltung.**“, `{{REGEL_TEMPO}}` → „**Kein Abnahmetempo:** Geplant wird Erhaltung, bis eine ärztliche Freigabe für ein Defizit eingetragen ist.“, `{{DEFIZIT_STATUS}}` → „gesperrt bis zur ärztlichen Freigabe“. Bei ja zu (a) oder (b) stattdessen `{{REGEL_UNTERGRENZE}}` → „**Mengen und Kalorien erst nach ärztlicher Vorgabe mit Zahlen.**“; `{{REGEL_TEMPO}}` wie eben.

`keinWiegen`: Die Zeilen mit diesen Platzhaltern sind in Schritt 6 schon gestrichen; `{{DEFIZIT_STATUS}}` → „gesperrt; das Kit plant ohne Zahlen“.

## 8. Plan zeigen und bestätigen lassen

Lies `PLAN.md` einmal ganz: Kein `{{`, keine Markierung in Klammern und kein halber Satz darf stehen bleiben. Zeig eine Zusammenfassung in höchstens 15 Zeilen: Ziel, Mindestziel, Längen, Basis A und B mit den eingesetzten Übungen, ungeprüfte Übungen, Untergrenze und Tempo oder die Sperre, bei Sperre oder `keinWiegen` den Trainingsrahmen. Frag: „Passt das so, oder willst du etwas ändern?“ Änderungen einarbeiten, wieder zeigen.

Nach dem „passt“:
- `beschluesse.md`: je ein Beschluss für Ziel, Mindestziel, Untergrenze und Tempo (oder die Sperre), mit dem Warum des Menschen.
- `profile.json`: in `geschichte.planVersionen` den Eintrag `"1.0 (JJJJ-MM-TT): erste Fassung aus der ersten Sitzung"`.
- `tracking.json`: `zaehler.planStart` = heute, `lastUpdated` setzen.
- `python "<Kit-Ordner>/werkzeug/fitness.py" check`; Befunde beheben, bevor du antwortest.

## 9. Nächster Schritt

Prüf vorher noch einmal Schritt 4. Im Normalfall, in eigenen Worten:

> Eingerichtet. Als Erstes machst du den Einstiegstest (etwa 25 Minuten): schreib „Training“, wenn du Zeit hast, dann sage ich ihn dir an. Ab morgen wiegst du dich morgens nach dem Aufstehen und schickst mir nur die Zahl, z. B. „84,2“. Am Essen änderst du noch nichts; den Essensplan starten wir, wenn du „Essensplan starten“ schreibst.

Abweichungen:
- Gesperrt oder `keinWiegen` und `trainingsRahmen` leer: statt des Einstiegstests zuerst den Rahmen klären, etwa im Gespräch mit der Ärztin oder dem Arzt.
- `keinWiegen`: Der Satz zum Wiegen entfällt; der letzte Satz heißt: „Beim Essen helfe ich dir mit Ideen ohne Zahlen, wenn du magst.“
- Gesperrt ohne `keinWiegen`: Der letzte Satz heißt: „Einen Essensplan bauen wir auf Erhaltung, wenn du willst; ein Defizit erst mit ärztlicher Freigabe.“ Bei (a) oder (b): „Beim Essen helfe ich dir mit Ideen ohne Zahlen; Mengen erst mit einer ärztlichen Vorgabe.“

Herkunft: eigener Skill
