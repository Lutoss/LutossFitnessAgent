---
name: essensplan
description: Gilt bei „Essensplan starten“, „Plan für nächste Woche“, „Einkaufsliste“, wenn der Gewichtstrend in Phase B eine Anpassung der Mengen nahelegt, und wenn der Mensch später einen Ausschlussgrund meldet. Baut Wochenpläne mit Einkaufsliste, jeden Tag aus seinen Zutaten nachgerechnet.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Essensplan

Ein Wochenplan ist fertig, wenn `python "<Kit-Ordner>/werkzeug/fitness.py" plan-summe <Datei>` mit Exit-Code 0 endet und der Mensch ihn gesehen hat. Vorher zeigst du keine Summen.

## 0. Vorrang: Modus ohne Wiegen und Zählen

Ist `gesundheit.keinWiegen` nicht genau `false`, gilt nur dieser Abschnitt, auch wenn noch eine alte Plandatei mit Zahlen im Ordner liegt (sie bleibt liegen, du nutzt und zeigst sie nicht): Ideen für Mahlzeiten ohne Zahlen, in der Antwort, passend zu `ernaehrung.kriterien`, `magIch` und `unvertraeglich`, auf Wunsch mit Einkaufsliste ohne Mengen. Zeigt `lage` `essenOhneZahlen: true` (auch bei Minderjährigen, Schwangeren und Stillenden), gilt für das Essen dasselbe, in jedem Skill. Keine Plandatei, kein `plan-summe`, kein `tag-summe`, keine Kalorien, kein Protein, kein Wechsel nach Phase B. Meldet das Werkzeug in diesem Fall etwas wie „Erhaltung schätzen“, gilt das hier nicht. Warnzeichen nach `<Kit-Ordner>/AGENTS.md`, Schutzregeln.

## 1. Sperre prüfen, jedes Mal

Vor jeder Planung, auch jeder Folgewoche, jeder Mengenänderung und jedem Wiederanlauf liest du `gesundheit` in `profile.json`. **Gesperrt** heißt: `defizitGesperrt` ist nicht genau `false`, und `arztFreigabeDefizit` ist keine gültige Freigabe. Gültig ist sie nur als `{ "datum", "rahmen", "erlaubtDefizit": true }` mit `erlaubtDefizit` genau `true`, nicht leerem `rahmen` und einem `datum`, das nicht nach heute und nicht vor `sperreSeit` liegt. Das Freitextfeld `arztFreigabe` hebt keine Sperre auf. Dann wähl den Ablauf:

Die erste passende Zeile gilt:

| Lage | Ablauf |
|---|---|
| `phase.B.start` in `tracking.json` ist gesetzt: Es gab schon einen Plan mit Zahlen | (d) Folgewoche |
| erster Plan, gesperrt | (b) Erhaltung |
| erster Plan, nicht gesperrt, `lage` zeigt `siebenTageSchnittKg: null` | (c) Entwurf ohne Mengen |
| erster Plan, nicht gesperrt, Schnitt vorhanden | (a) Defizit |

## 2. Erhaltung schätzen

**Nicht für Minderjährige, Schwangere und Stillende:** Für sie rechnet das Kit keine Erhaltung aus der Formel (die Formel ist an gesunden Erwachsenen geprüft). Der Essensplan bleibt bei Ideen ohne Zahlen wie in Abschnitt 0, `gesundheit.essenOhneZahlen` steht auf `true`, bis eine ärztliche Vorgabe mit Zahlen vorliegt. Dann trägst du sie mit Wortlaut und Datum in `gesundheit.arztFreigabe` ein, ihre Zahlen in `erhaltungKcalSchaetzung` und `proteinG`, setzt `essenOhneZahlen: false` und planst genau damit über Ablauf (b) oder (d). Gibt es für die laufende Woche schon eine Plandatei, beginnst du damit am nächsten Montag und bleibst bis dahin bei Ideen ohne Zahlen; `false` setzt du erst an diesem Montag. Am selben Tag wie `false` kommt `gesundheit.essenZahlenAb` = heute dazu. Warum: Die Tage davor hatten keine Vorgabe; das Werkzeug rechnet sie dann nicht rückwirkend an den neuen Zahlen nach.

Sonst rechne genau nach dem Abschnitt „Erhaltungsbedarf schätzen“ in `<Kit-Ordner>/wiki/fettabbau-und-protein.md` (Formel, Stufe, Sonderfälle stehen dort; den Zuschlag für Sport gibt es nur bei der Häufigkeit und Dauer, die das Wiki nennt). Fehlt eine der dort verlangten Angaben in `person` oder `alltag.bewegungImAlltag` (Bewegung in Beruf und Alltag, Sport: wie oft pro Woche, wie lange je Einheit), frag danach. Zeig den Rechenweg Schritt für Schritt mit den eingesetzten Werten und nenn das Ergebnis ausdrücklich als Schätzung mit dem Unsicherheitsbereich aus dem Wiki; trag es in `ernaehrung.erhaltungKcalSchaetzung` ein. Nach zwei bis drei Wochen korrigierst du die Schätzung am Sieben-Tage-Schnitt, nach der Regel im Wiki.

## 3. Die vier Abläufe

**Ohne Proteinziel:** Ist `gesundheit.proteinzielAusgesetzt` `true`, oder nennen `hinweise`, `sperrgrund` oder `befunde` eine Nierenkrankheit oder eine ungeklärt niedrige eGFR (dann setzt du das Feld zuerst nach `<Kit-Ordner>/skills/befunde/SKILL.md`, Abschnitt 2), gilt in jedem Ablauf: `proteinG` bleibt `null` und zählt nicht als fehlend, du legst keins fest, planst nicht auf viel Protein und nennst kein Ziel. Die Spalte „Protein g“ bleibt in der Tabelle, damit die Praxis sie sehen kann.

In jedem Ablauf zuerst: Fehlt `mahlzeiten.md` im Arbeitsordner, Kopie von `<Kit-Ordner>/vorlagen/mahlzeiten.md` anlegen und die Beispielbausteine mit dem Menschen durch seine Lebensmittel ersetzen.

**(a) Defizit** („Essensplan starten“, nicht gesperrt, Schnitt vorhanden)
1. Erhaltung schätzen (Abschnitt 2). Fehlt `person.startgewichtKg`, trägst du `siebenTageSchnittKg` ein (liegt er unter 30 oder über 300 kg: den jüngsten bestätigten Einzelwert aus `gewichtLog`); daran prüft `check` das Tempo.
2. Mit dem Menschen festlegen, jede Zahl mit Herkunft: `ernaehrung.tempoKgProWoche` (höchstens `ziel.tempo` und höchstens `tempoObergrenzeKgProWoche` aus `python "<Kit-Ordner>/werkzeug/fitness.py" lage`), `ernaehrung.proteinG` (Abschnitt „Protein im Defizit“ im Wiki), `ernaehrung.zielKcal` (aus Erhaltung und Tempo, nie unter `untergrenzeKcal`). Fehlt `untergrenzeKcal`: erst festlegen wie in `<Kit-Ordner>/skills/start/SKILL.md`, Schritt 7; sie liegt immer über 1.200 kcal, auch auf Wunsch.
3. Beschluss in `beschluesse.md` (Tempo, Protein, Ziel-kcal, Warum), Werte in `profile.json`.
4. Wochenplan bauen (Abschnitt 4), `plan-summe` bestehen lassen.
5. Erst danach und nur dieses eine Mal: `phase.aktuell: "B"`, `phase.B.start` = erster Tag des Plans (die Phase eines Tages liest jeder Skill aus `lage`, Felder `phase` und `erhaltungspause`, nie aus `phase.aktuell`; so gilt B erst ab dem Starttag), Meilenstein `essensplanGestartet`, `lastUpdated`, `python "<Kit-Ordner>/werkzeug/fitness.py" check`.

**(b) Erhaltung bei Sperre**: Nur auf Wunsch des Menschen. Erhaltung schätzen, Plan mit `zielKcal` = `erhaltungKcalSchaetzung` bauen; `plan-summe` prüft bei Sperre selbst gegen die Erhaltung und sagt das in der ersten Zeile. Besteht der Plan, einmalig: `phase.aktuell: "B"`, `phase.B.start` = erster Tag des Plans, in `phase.B.erhaltungspausen` `{ "von": <phase.B.start>, "bis": null }`, Meilenstein `essensplanGestartet`, `check`. Phase B heißt nur: Ein Essensplan mit Zahlen läuft. Kein Tempo, keine Verkleinerung. Ein Defizit erst mit gültiger Freigabe (Abschnitt 1), dann in deren Rahmen über Ablauf (d).

**(c) Entwurf ohne Mengen**: Weniger als drei Gewichtswerte in sieben Tagen. Phase bleibt "A". Sag, wie viele Werte fehlen. Nur in der Antwort, nicht als Plandatei: welche Gerichte an welchem Tag, welche Bausteine aus `mahlzeiten.md`, vorläufige Einkaufsliste ohne Mengen. Kein `plan-summe`, keine kcal. Nach dem dritten Wert weiter mit (a).

**(d) Folgewoche** („Plan für nächste Woche“, und jeder weitere Plan nach dem ersten, auch nach einer Lücke oder nach der Rückkehr aus dem Schutz)
1. `phase.B.start` und der Meilenstein `essensplanGestartet` bleiben, wie sie sind; `phase.B.start` ist der Beginn des allerersten Plans, und an ihm hängt die Acht-Wochen-Zählung. Warum: Wandert der Start mit, fällt `lage` auf Phase A zurück, und die Pause ist nie fällig.
2. Art der Woche: Gesperrt oder offene Pause (`bis: null`) → Erhaltung, und es kommt keine zweite Pause dazu. Sonst Defizit mit den Werten aus `profile.json`. Endet eine Pause, bekommt sie vorher `bis` = Vortag des ersten Defizittags.
3. **Woche auf Erhaltung:** `erhaltungKcalSchaetzung` ist das Ziel; fehlt sie oder `proteinG`, nur diese festlegen (Abschnitt 2). Kein Tempo, kein Defizitziel, kein Schnitt nötig. **Defizitwoche:** Fehlt `zielKcal`, `proteinG` oder `tempoKgProWoche` (etwa nach der Rückkehr aus dem Schutz), legst du sie fest wie in (a), Schritte 1 bis 3; dafür braucht es einen Schnitt in `lage`. Sonst bleiben die Werte.
4. `lage` ansehen: Ist eine Anpassung (Abschnitt 6) oder eine Pause (Abschnitt 7) fällig, schlag sie jetzt vor. Ohne gültigen Schnitt bleiben die Mengen wie in der letzten Woche, und du sagst das; der Plan fällt deswegen nicht aus.
5. Frag in einem Satz, was letzte Woche gut lief oder störte und welche Vorräte da sind; häufen sich Abweichungen in `essenLog`, änderst du diese Stelle.
6. Neue Datei für die neue Kalenderwoche nach Abschnitt 4, `plan-summe`, `lastUpdated`, `check`.

## 4. Wochenplan bauen

Datei immer `essensplan/JJJJ-KWnn.md` mit der ISO-Kalenderwoche (`2027-KW02.md`); einen anderen Namen lehnt das Werkzeug ab. Es lässt nur diese Zeilen zu, alles andere ist ein Befund:
- Erste Zeile: Titel `# Essensplan KW nn`, nn wie im Dateinamen. Beginnt der Plan nicht am Montag, steht direkt darunter, einmal, `Startwoche: ab <Wochentag>` (ausgeschrieben, z. B. `Startwoche: ab Mittwoch`), und die Datei enthält nur die Tage ab diesem Tag. Sonst steht vor dem ersten Tag nichts.
- Tagesüberschriften `## Montag` bis `## Sonntag` in dieser Reihenfolge, ohne Einrückung, Datum dahinter erlaubt (`## Montag 11.01.` oder `## Montag 11.01.2027`, passend zur Kalenderwoche).
- Je Tag genau eine Tabelle: Kopfzeile `| Zutat | Menge | kcal | Protein g | Quelle |`, Trennzeile mit genau fünf Spalten, Zutatenzeilen mit genau fünf Zellen, `**Summe**` als letzte Zeile. `Zutat`, `Menge` und `Quelle` sind nie leer. Zahlzellen enthalten nur die Zahl, deutsch geschrieben (`1.950`, `6,4`), ohne Einheit und ohne Rechenausdruck (`*`, `+`, `-`, `/`, `x`, `×`).
- Unter der Tabelle nur Zeilen, die mit `Zubereitung:` beginnen.
- Nach dem Sonntag `## Einkaufsliste`, darunter nur Text und Listenzeilen, keine weitere Überschrift der Ebenen 1 und 2.
- In der ganzen Datei verboten: `<` (also auch HTML und Kommentare), Backslash, Backtick, `~~`, HTML-Entities (`&…;`), Tabulatorzeichen, Zeilen nur aus `=`, eingerückte Zeilen mit `#` oder `|`. Warum: Was ein Markdown-Programm anders anzeigt, als das Werkzeug rechnet, kann eine zu kleine Menge verstecken.

```
## Montag 11.01.

| Zutat | Menge | kcal | Protein g | Quelle |
|---|---|---|---|---|
| Frühstück: Skyr | 250 g | 160 | 27,5 | Etikett |
| Mittag: Hähnchenbrust | 200 g roh | 220 | 46 | Etikett |
| Mittag: Basmati-Reis | 80 g roh | 280 | 6,4 | Etikett |
| **Summe** | | 660 | 79,9 | |

Zubereitung: Hähnchen in Streifen braten, Reis kochen; Mittag für Mo bis Mi am Sonntag vorkochen.
```

(Zahlen sind Formatbeispiele, der Tag ist gekürzt.) Weitere Regeln:
- Die erste Zelle beginnt mit der Mahlzeit („Frühstück:“, „Mittag:“, „Abend:“, „Snack:“). Die Menge sagt `roh` oder `gegart`, wenn es einen Unterschied macht.
- Zusammensetzen aus `mahlzeiten.md`, gerechnet wird je Zutat. Kriterien aus `ernaehrung.kriterien`, `magIch`, `magIchNicht`, `unvertraeglich`, `zubereitung`, `essensfenster`.
- **Quelle je Zutat**, in dieser Reihenfolge: `Etikett`, `Mensch` (er hat den Wert genannt), `Open Food Facts` (nur der Produktname geht in die Abfrage), sonst `geschätzt`. Warum: Eine Schätzung, die wie ein Etikettwert aussieht, verschiebt die Summe, ohne dass es jemand merkt.
- **Freiere Mahlzeit:** `ernaehrung.freiereMahlzeitProWoche` Mal pro Woche eine Zeile, deren Zutat-Zelle wörtlich `Freiere Mahlzeit` enthält, ohne Fettdruck oder andere Auszeichnung, Quelle `geschätzt`, z. B. `| Freiere Mahlzeit (Abend, Pizza) | 1 Pizza | 700 | 28 | geschätzt |`. Schätze vorsichtig niedrig, nicht hoch: Für die Untergrenze zählt sie höchstens mit 800 kcal, und der Rest des Tages muss den Tag trotzdem über die Grenze bringen. Warum: Eine hohe Schätzung täuscht eine Zufuhr vor, die vielleicht nie stattfand. Jede andere einzelne Zeile über 1.500 kcal ist ein Befund: aufteilen oder, wenn sie es ist, als Freiere Mahlzeit kennzeichnen.
- Jeder Tag liegt auf oder über der Untergrenze, auch nach einer Verkleinerung, und nah am Ziel: `plan-summe` meldet einen Tag, der mehr als 15 % darüber liegt, und eine Woche, die im Mittel mehr als 5 % darüber liegt. Will der Mensch mehr essen, ändert er das Ziel (Beschluss), nicht die Prüfung.

**Startwoche:** Der Plan beginnt am ersten Tag, für den die Zutaten da sind: am Tag nach dem Einkauf oder früher mit Vorräten, die der Mensch ausdrücklich nennt. Frag danach, wenn Einkaufstag (`einkauf.rhythmus`) und Starttag auseinanderliegen.

**Umplanen mitten in der Woche** (Sperre, Tausch, Abweichung): Die Datei bleibt eine Woche; vergangene Tage bleiben stehen, wie sie waren, der heutige Tag und die folgenden ändern sich. `plan-summe` prüft jeden Tag gegen die Grenze, die an seinem Datum galt (vor `sperreSeit` bzw. vor dem `von` einer Pause die Untergrenze, ab dann die Erhaltung), und nennt sie je Tag; vergangene Tage bestehen deshalb. Meldet es trotzdem einen Befund an einem vergangenen Tag, änderst du den Tag nicht, sagst in einem Satz, dass er vor der Umstellung geplant war, und meldest den Befund als möglichen Werkzeugfehler; alle Tage ab heute müssen bestehen.

**Einkaufsliste** unter `## Einkaufsliste`, Pflicht in jeder Datei: je Produkt eine Listenzeile `- Produkt: Menge`, alle Zutaten zusammengefasst, Mengen in Packungen gerundet, keine Tabelle. Bei zweiwöchigem Einkauf gilt sie für zwei Pläne. Markt, Preis und Angebotsende hängt `<Kit-Ordner>/skills/angebote/SKILL.md` an (`- Haferflocken: 2 × 500 g; Markt A; 0,89 €; Angebot bis 09.01.`).

## 5. Nachrechnen und zeigen

`python "<Kit-Ordner>/werkzeug/fitness.py" plan-summe essensplan/JJJJ-KWnn.md` (die Startwoche liest das Werkzeug aus der Datei). Jeder Befund: Plan korrigieren, wieder laufen lassen. Warum: Summen, die eine KI im Kopf bildet, passen nicht verlässlich zu ihren Zutaten; so rutschen Tage unbemerkt unter die Untergrenze.

Dann höchstens acht Zeilen: Tagesspanne kcal und Protein aus der Ausgabe, was es an welchem Tag gibt, wann vorgekocht wird, Pfad der Datei, zum Schluss die Frage nach Angeboten. Sagt der Mensch ja, folgt `<Kit-Ordner>/skills/angebote/SKILL.md` mit dieser Einkaufsliste. Beispiel:

> KW 02 steht in `essensplan/2027-KW02.md`, nachgerechnet: 1.980 bis 2.060 kcal, 148 bis 162 g Protein je Tag. Sonntag vorkochen: Hähnchen-Reis für Mo bis Mi. Freiere Mahlzeit am Samstag, eingerechnet. Einkaufsliste hat 14 Posten; soll ich nach Angeboten in deinen Märkten suchen?

## 6. Anpassen (Phase B, Defizit)

Einmal pro Woche oder wenn ein Gewicht geloggt wird: `python "<Kit-Ordner>/werkzeug/fitness.py" lage`, Felder `wochenSchnitteKg` und `erhaltungspause`. Während einer Erhaltungspause wird nicht verkleinert.
- **Zwei Wochen flach:** zwei aufeinanderfolgende abgeschlossene Wochen mit gültigem Schnitt, deren Schnitt sich je um höchstens 0,2 kg vom Schnitt der Woche davor unterscheidet → kleinere Mengen vorschlagen (ein Baustein kleiner, Öl oder Nüsse weniger), nie unter die Untergrenze. Liegt der Plan schon an der Untergrenze, sagst du das und verkleinerst nicht weiter.
- **Schneller als `tempoKgProWoche`** oder schneller als `tempoObergrenzeKgProWoche`, oder die Leistung bricht ein (zwei schwächere Einheiten in Folge) → größere Mengen vorschlagen.

Bei jeder Mengenänderung: Sperre prüfen (Abschnitt 1), Tempo gegen `tempoObergrenzeKgProWoche` aus der aktuellen `lage` prüfen, aus den Zutaten nachrechnen (`plan-summe`), dann zeigen. Der Mensch entscheidet; eine Änderung von Tempo oder Untergrenze ist ein Beschluss.

## 7. Pause auf Erhaltung

Etwa acht Wochen nach `phase.B.start`, oder nach dem `bis` der letzten Pause in `phase.B.erhaltungspausen`, schlägst du eine Woche auf Erhaltung vor: Plan mit `erhaltungKcalSchaetzung` statt `zielKcal`, sonst gleich gebaut. Sagt der Mensch ja und ist keine Pause offen, hängst du `{ "von": "<Montag der Woche>", "bis": null }` an `phase.B.erhaltungspausen` an; nach der Woche setzt du `bis` auf ihren Sonntag und planst wieder mit dem Defizit. Die nächste Acht-Wochen-Zählung startet an diesem `bis`.

## 8. Später gemeldeter Ausschlussgrund

Nennt der Mensch einen Grund aus der Liste in `<Kit-Ordner>/AGENTS.md` (Schutzregeln), in dieser Reihenfolge:
1. Schutz sichern wie in `<Kit-Ordner>/skills/loggen/SKILL.md`, Eingabe „Neuer Gesundheitsumstand“ (`defizitGesperrt: true`, `sperreSeit` = heute, alte Freigabe nach `hinweise`, `zielKcal` und `tempoKgProWoche` auf `null`, bei Schwangerschaft, Stillzeit oder unter 18 `essenOhneZahlen: true`, Rahmen neu klären). Eine alte Freigabe gilt nie für einen neuen Grund.
2. Ist `keinWiegen` nicht genau `false` oder gilt `essenOhneZahlen`: hier enden, ab dann gilt Abschnitt 0; die bisherigen Logs und Dateien bleiben erhalten.
3. Sonst, wenn `lage` `phase: "B"` zeigt: Erhaltungspause ab heute. Ist schon eine offene Pause da (`bis: null`), bleibt sie die eine Pause; sonst `{ "von": heute, "bis": null }` anhängen, nie eine zweite offene. `phase.B.start` bleibt. Erhaltung schätzen, falls sie fehlt (Abschnitt 2), `zielKcal` darauf setzen, heute und die folgenden Tage auf Erhaltung umplanen (Regel „Umplanen mitten in der Woche“), vergangene Tage unverändert, Beschluss in `beschluesse.md`. Die Pause endet erst mit einer neuen gültigen Freigabe.

## Abweichungen

Was der Mensch anders gegessen hat, loggt `<Kit-Ordner>/skills/essen-loggen/SKILL.md`. Häufen sich Abweichungen am selben Tag oder Gericht, schlag vor, den Plan dort zu ändern.

Herkunft: eigener Skill
