# Fitnessplan „Training auf Zuruf“

> **Stand:** {{STAND}} | **Version:** 1.0
> **Entscheidungen dahinter:** [beschluesse.md](beschluesse.md)
> **Hintergrundwissen mit Quellen:** im Wiki des Kits, Seite `00-INDEX.md`
> **Pfade:** Das Wiki (`wiki/`), die Vorlagen (`vorlagen/`), das Werkzeug (`werkzeug/`) und die Abläufe (`skills/`) liegen im Kit-Ordner; bei einem geklonten Kit ist das dieser Ordner.

<!-- Vorlage. Der Ablauf `start` füllt jedes {{PLATZHALTER}} mit dem Menschen aus, passt Übungspool, Warmup, Einstiegstest und Mini an seine Geräte an und entfernt diesen Kommentar. Zeilen mit „(Nicht im Modus ohne Wiegen)“ streicht er bei `gesundheit.keinWiegen: true` ganz, sonst entfernt er nur die Markierung; Zeilen mit „(Nur im Modus ohne Wiegen)“ umgekehrt. Zeilen mit „(Nicht ohne Stange)“ streicht er in diesem Fall; Zeilen mit „(Ohne Stange)“ gelten nur, wenn die Stange fehlt, nachgibt oder ihre Befestigung ungeklärt ist; dann streicht er alle Stangenübungen und setzt diese Zeilen ein. Der Pool unten deckt Heimtraining mit Körpergewicht, Klimmzugstange, Widerstandsbändern und zwei Kettlebells ab (leicht: {{KB_LEICHT_KG}} kg, schwer: {{KB_SCHWER_KG}} kg). Bei nur einer Kettlebell gibt es nur eine Laststufe: Stufen „leicht → schwer“ fallen zusammen, und der Wechsel auf ein anderes Gewicht entfällt, bis eine zweite da ist. -->

## Ziel

1. **{{HAUPTZIEL}}**
2. Daneben: {{NEBENZIELE}}

Warum: {{WARUM}}

## So läuft es

1. **Der Mensch schreibt „Training“**, dazu wie viel Zeit er hat (15, 30 oder 45 Minuten) und ob etwas zwickt.
2. **Die KI gibt die Einheit für heute:** Übungen, Sätze, Wiederholungen, Pausen, je ein Ausführungshinweis. Sie wählt aus dem Log (was war zuletzt dran, welche Stufe, was liegt dem Menschen) und merkt sich die Ansage.
3. **Der Mensch meldet danach, was er geschafft hat** („alles geschafft“ genügt; Abweichungen in Stichworten; gern dazu, was gut lief oder nervte).
4. **Die KI loggt** und nennt die Zahl der Woche.

**Mindestziel: {{MINDESTZIEL_PRO_WOCHE}} Einheiten pro Woche** (Montag bis Sonntag). Eine Einheit hält eine schlechte Woche.

**Läuft von selbst, ohne Ansage:** {{LAEUFT_VON_SELBST}}. Das darf der Mensch melden; es zählt als Aktivität, nicht als Einheit.

## Begriffe

- **Sauber:** jede Wiederholung mit vollem Bewegungsweg, ohne Schwung und ohne dass die Haltung bricht (Hohlkreuz, hochgezogene Schultern). Das **saubere Ende** eines Satzes ist die letzte Wiederholung, die noch so gelingt.
- **Zwei Wiederholungen in Reserve:** Du hörst auf, wenn du noch ein bis zwei saubere Wiederholungen schaffen würdest.
- **Probesatz:** ein Satz in einer neuen Variante, bis noch zwei Wiederholungen in Reserve sind. Der Mensch meldet die Zahl; erst daraus entsteht die feste Dosis (zwei Drittel, gerundet).
- **Supersatz:** zwei Übungen im Wechsel ohne Pause dazwischen, dann Pause.

## Einheiten

Jede Einheit hat eine **Basis** (A oder B, immer im Wechsel) und eine **Länge** (nach der Zeit des Menschen). Nach dem Einstiegstest beginnt die Rotation mit A. **Schwerpunkt** ist der Bereich, der zum Hauptziel gehört; er ist in jeder Einheit dabei. Hier: **{{SCHWERPUNKT}}** (Vorgabe: Rumpf).

| Länge | Dauer | Sätze | Basis A | Basis B |
|---|---|---|---|---|
| **Kurz** | ~15 Min | 2 | Zug nach oben · Supersatz Drücken nach vorn + Beine, Knie · Schwerpunkt 1 | Zug nach oben · Supersatz Drücken nach oben + Beine, Hüfte · Schwerpunkt 2 |
| **Standard** | ~30 Min | 3 | Zug nach oben · Supersatz Drücken nach vorn + Zug zum Körper · Supersatz Beine, Knie + Schwerpunkt 1 | Zug nach oben · Supersatz Drücken nach oben + Beine, Hüfte · Supersatz Drücken nach vorn + Schwerpunkt 2 |
| **Lang** | ~45 Min | 3 | Standard A, dann Supersatz Seitheben + Face Pull, dann Schwerpunkt 3 | Standard B, dann Zug zum Körper, dann Supersatz Arme oder Swing |

Dazu zwei Sonderformen ohne Basis:

- **Einstiegstest** (~25 Min): einmalig als erste Einheit, siehe unten. Geht nur eine Station, ist es eine Mini, und der Test bleibt offen.
- (Nicht ohne Stange) **Mini** (5-10 Min): zwei Sätze Hängen (Dead Hang 2 × 20-30 s; wer noch nicht hängen kann: stehen 2 × 30 s, dann Scapula Pull 2 × 8-10) und zwei Sätze der Schwerpunkt-Übung in Bewegung (1 oder 2), die in der letzten Einheit nicht dran war. Für den Tag nach einer Einheit oder wenn nichts anderes geht. Das Mini-Hängen hat im Log die eigene id `haengen` und lässt `klimmzug` unberührt.
- (Ohne Stange) **Mini ohne Stange** (5 Min): zwei Sätze der Schwerpunkt-Übung in Bewegung (1 oder 2), die in der letzten Einheit nicht dran war; Hängen gibt es nicht.
- (Ohne Stange) **Ersatz in den Einheiten:** An die Stelle von „Zug nach oben“ tritt Bauchlage I-Y-T-W (2 bis 4 Wiederholungen, je Form 5 bis 10 s halten, id `klimmzug`, Stufe „Bauchlage I-Y-T-W“): eine Übung für die Schulterblatt-Muskulatur ohne Zuglast, keine Zugübung; eine belegte gerätefreie Zugübung gibt es im Wiki nicht. Schwerpunkt 1 wird der Reverse Crunch (id `rumpfHaengend`, Stufe „Reverse Crunch“), Schwerpunkt 2 dafür der Dead Bug (id `rumpfCrunch`, Stufe „Dead Bug“), damit Basis A und B nicht dieselbe Übung haben. Alle drei Blöcke stehen im Wiki des Kits, Seite `uebungen.md`.

Regeln für jede Einheit:

- **Warmup, 3 Minuten:** Armkreisen, Band Pull-Aparts ×15, Scapula-Liegestütze ×8, zwei leichte Goblet Squats. Ohne Band: Bauchlage I-Y-T-W statt Band Pull-Aparts; ohne Kettlebell: Kniebeuge ohne Gewicht statt Goblet Squats (beide Blöcke im Wiki des Kits, Seite `uebungen.md`). Schmerzt ein Teil, fällt er aus.
- **Jeder Satz endet mit zwei Wiederholungen in Reserve.** Bis zum Versagen nur beim Einstiegstest. Bei leichten Lasten (Bänder, leichte Kettlebell) zählt genau diese Nähe zum Versagen, sonst fehlt der Reiz. Ausnahme Swing: Der Satz endet, sobald die Bewegung langsamer oder unsauber wird.
- **Pausen:** nach einem Supersatz 60-90 Sekunden. Zug nach oben steht allein, mit zwei Minuten Pause; eine Schwerpunkt-Übung, die allein steht, hat 60 Sekunden Pause.
- **Wenn die Zeit nicht reicht:** In Standard und Lang entfällt zuerst der dritte Satz des letzten Supersatzes, dann der des ersten. In Kurz entfällt die zweite Runde des Supersatzes. Zug nach oben und Schwerpunkt bleiben.
- **Gezählt** werden Einstiegstest, Kurz, Standard und Lang, wenn mindestens zwei Übungen des Hauptteils (ohne Warmup) ausgeführt wurden. Darunter, und immer bei Mini, wird die Einheit als Mini geloggt: Sie zählt nicht und schaltet die Rotation nicht weiter.

**Einordnung der Menge:** Fachgesellschaften verbinden mehr Muskelaufbau mit zehn und mehr Sätzen pro Muskelgruppe und Woche; das ist ein Richtwert, keine Eintrittsschwelle. Zwei Einheiten bringen einem Wiedereinsteiger messbaren Fortschritt, eine dritte spürbar mehr, eine ausgefallene Woche kostet über Monate wenig (Wiki des Kits, Seite `training-grundlagen.md`).

### Welche Einheit heute

„Letzte Einheit“ meint immer die letzte **gezählte** Einheit.

**Schritt 1, Form und Länge.** Die erste passende Zeile entscheidet.

| Lage | Einheit |
|---|---|
| Noch kein Einstiegstest im Log | Einstiegstest |
| Letzte Einheit gestern oder heute | Mini; auf ausdrücklichen Wunsch die nächste Basis in Länge Kurz |
| Letzte Einheit vor 2 bis 14 Tagen | nächste Basis laut `naechsteBasis`, Länge nach Zeitangabe (15 → Kurz, 30 → Standard, 45 → Lang; ohne Angabe Standard) |
| Letzte Einheit vor mehr als 14 Tagen | nächste Basis, Länge nach Zeitangabe, aber höchstens zwei Sätze; jede Übung eine Stufe leichter als zuletzt. Steht eine Übung schon auf der untersten Stufe oder ist sie noch nicht eingestuft: unterste Stufe mit der unteren Zahl ihrer Dosis |

**Schritt 2, jede Übung der gewählten Einheit prüfen.** Gilt immer, auch für Einstiegstest und Warmup.

| Lage | Was geschieht |
|---|---|
| Der Mensch nennt eine Beschwerde oder im Log steht eine offene | betroffene Übungen, Warmup-Teile und Teststationen fallen aus. Eine Ersatzübung aus demselben Bereich nur, wenn der Mensch die Ersatzbewegung vorher als schmerzfrei bestätigt hat. Eine ausgelassene Teststation wird nach der Entwarnung nachgeholt |
| Ein Befund unter „Was wegen Befunden gilt“ läuft noch | gemiedene Übungen fallen aus, begrenzte laufen nur im genannten Umfang, auch in Warmup, Mini und Test; bei jedem Ersatz zählt die Bewegung |
| Eine Übung ist als „ungern“ markiert | durch eine aus demselben Bereich ersetzen, wenn der Pool eine hat |
| Eine Variante läuft zum ersten Mal und hat noch keine Dosis | Probesatz, dann feste Dosis (siehe Begriffe) |

### Was wegen Befunden gilt

Je ärztlichem Befund oder jeder Vorgabe eine Zeile; ohne Befund steht hier „nichts“. Die Einzelheiten stehen in `profile.json` unter `gesundheit.befunde`. Eine ärztliche Vorgabe geht jeder anderen Regel dieses Plans vor.

| Seit | Befund oder Vorgabe | Was deshalb anders ist | Bis |
|---|---|---|---|
| {{BEFUND_SEIT}} | {{BEFUND}} | {{BEFUND_FOLGE}} | {{BEFUND_BIS}} |

### Einstiegstest (erste Einheit)

Liefert die Startstufen. Je ein Versuch bis zum sauberen Ende, zwei Minuten Pause zwischen allen Versuchen.

(Nicht ohne Stange) Vor Station 1 und 2: Die Stange ist nach dem Block „Stange sicher befestigen und prüfen“ (Wiki des Kits, Seite `uebungen.md`) montiert und geprüft und hat dabei nicht nachgegeben; als Aufstiegshilfe dient ein standfester Stuhl. Fehlt die Stange, gibt sie nach oder ist die Befestigung ungeklärt, entfallen die Stationen 1, 2, 5 und 7 und jede andere Übung an der Stange; dann gibt es weder Sprung noch Aufstieg vom Stuhl.

| Nr. | Station | Was zählt | Test-ID in `bestwerte.werte` |
|---|---|---|---|
| 1 | (Nicht ohne Stange) Klimmzug: ein freier Versuch | Wiederholungen, auch null | `klimmzug` |
| 2 | (Nicht ohne Stange) Negativ-Klimmzug: vom Stuhl mit dem Kinn über die Stange, so langsam wie möglich ablassen | Sekunden | `negativ` |
| 3 | Liegestütze am Stück | saubere Wiederholungen | `liegestuetz` |
| 4 | Goblet Squat mit {{KB_SCHWER_KG}} kg, bei 15 aufhören (ohne Kettlebell: Kniebeuge ohne Gewicht, bei 15 aufhören; die Startstufe ist dann Kniebeuge ohne Gewicht mit zwei Dritteln des Werts) | Wiederholungen | `gobletSquat` |
| 5 | (Nicht ohne Stange) Hanging Knee Raise ohne Schwung | saubere Wiederholungen | `kneeRaise` |
| 6 | Plank, bei 90 aufhören | Sekunden | `plank` |
| 7 | (Nicht ohne Stange) Dead Hang, zuletzt, damit der Griff für die Klimmzüge frisch ist | Sekunden bis zum Loslassen | `deadHang` |

**Test-ID → Übungs-ID** (welcher Eintrag in `uebungen` aus welchem Testwert entsteht):

| Test-ID | Übungs-ID |
|---|---|
| (Nicht ohne Stange) `klimmzug`, `negativ` | `klimmzug` |
| `liegestuetz` | `liegestuetz` |
| `gobletSquat` | `kniebeuge` |
| (Nicht ohne Stange) `kneeRaise` | `rumpfHaengend` |
| `plank` | `rumpfHalten` |
| (Nicht ohne Stange) `deadHang` | `haengen` |

### Vom Test zur Startstufe

Startdosis ist, wo nichts anderes steht, **etwa zwei Drittel des Testwerts pro Satz, gerundet**. Sie geht der Spanne im Übungspool vor: Die Spanne ist das Ziel, auf das der Mensch hinarbeitet. Beispiel: 12 Liegestütze im Test ergeben 3 × 8. Startet eine Übung in einer anderen Variante als der getesteten (etwa Liegestütz mit erhöhten Händen), steht als Startstufe nur die Variante fest; die Dosis kommt aus dem Probesatz in der ersten Einheit.

Je Test gilt die **erste passende Zeile**, von oben gelesen:

| Test | Ergebnis | Startstufe |
|---|---|---|
| (Nicht ohne Stange) Klimmzug | mindestens 1 freier | freier Klimmzug, 3-5 Einzelwiederholungen mit 2 Min Pause |
| (Nicht ohne Stange) | 0 frei, Negativ unter 5 s und Dead Hang unter 20 s | Dead Hang, 3 Sätze mit zwei Dritteln der Testzeit |
| (Nicht ohne Stange) | 0 frei, Negativ unter 5 s | Band-Klimmzug; Probesatz mit dem dicksten Band, dann das dünnste Band, mit dem 5 saubere gehen, 3 × 3. Ohne Band: Scapula Pull, Dosis aus Probesatz |
| (Nicht ohne Stange) | 0 frei, Negativ 5 s oder länger | Negativ, 3 Sätze × 2 Wiederholungen à 5 s |
| Liegestütz | 20 oder mehr | Füße erhöht, Dosis aus Probesatz |
| | 8 bis 19 | normal |
| | unter 8 | Hände erhöht (standfester Stuhl oder Tischkante), Höhe so, dass 8 saubere gehen; Dosis aus Probesatz |
| Goblet Squat | 15 | schwere Kettlebell mit 3 s Ablassen, 3 × 10 |
| | 10 bis 14 | schwere Kettlebell |
| | unter 10 | leichte Kettlebell, 3 × 10 (bei nur einer Kettlebell: Kniebeuge ohne Gewicht, Dosis aus Probesatz) |
| (Nicht ohne Stange) Hanging Knee Raise | 3 oder mehr | Hanging Knee Raise |
| (Nicht ohne Stange) | unter 3 | Schwerpunkt 1 startet mit Reverse Crunch am Boden; Hängen wird über Mini aufgebaut |
| Plank | 60 s oder mehr | Long-Lever Plank, 3 × 20 s |
| | unter 60 s | Plank |
| (Nicht ohne Stange) Dead Hang | jede Zeit | Mini-Hängen (`haengen`) startet mit zwei Dritteln der Testzeit, höchstens 30 s |

**Nicht getestete Übungen** starten auf der untersten Stufe ihrer Leiter mit der unteren Wiederholungszahl. Schafft der Mensch dabei die obere Grenze mit Reserve, geht es beim nächsten Mal eine Stufe höher.

**Vor der ersten Überkopf-Presse:** Der Mensch hebt im Stand beide Arme ohne Last gestreckt über den Kopf. Gelingt das schmerzfrei und ohne Hohlkreuz, startet die Presse. Gelingt es ohne Schmerz nicht ganz, fällt „Drücken nach oben“ aus, bis er es klärt, und Drücken nach vorn rückt nach. Schmerzt es, gilt die Regel für Beschwerden: Der Bereich fällt aus, und Ersatz gibt es erst, wenn der Mensch die Ersatzbewegung als schmerzfrei bestätigt; nichts rückt automatisch nach. (Praxisregel des Kits, ungeprüft.)

**Probesatz vor jeder neuen Last:** Vor der ersten Arbeitslast über Kopf und vor jeder neuen Laststufe (andere Kettlebell, anderes Band) steht ein Probesatz. Der Mensch meldet, wie viele saubere Wiederholungen gingen und ob etwas zwickte; erst dann sagt die KI die Dosis an. Gelingen weniger als die untere Zahl der Dosis sauber, bleibt es bei der bisherigen Last; gibt es keine leichtere Last, folgt die leichtere Variante der Übung, oder sie fällt heute aus.

## Übungspool

Geräte: {{GERAETE}}. Ausführung, Fehler und Video je Übung: Wiki des Kits, Seite `uebungen.md`; dort stehen auch Varianten ohne Gerät, soweit belegt. Übungen ohne Block dort sind mit „(ungeprüft)“ markiert. In der Spalte id steht der Schlüssel in `tracking.json` unter `uebungen`; welche Variante läuft, steht dort in `stufe`.

| Bereich | id | Stufenleiter (leicht → schwer) mit Dosis | Warum im Pool |
|---|---|---|---|
| (Nicht ohne Stange) **Zug nach oben** | `klimmzug` | Dead Hang 3 × 20-30 s → Scapula Pull 3 × 8-10 → Band-Klimmzug 3 × 3-6 (dickes → dünnes Band) → Negativ 3 × 2-3 à 5 s (→ 8 s) → freier Klimmzug: Einzelwiederholungen, dann 3 × 3-6 | Breiter Rücken, Klimmzug als Meilenstein; steht immer zuerst, solange die Arme frisch sind |
| **Zug zum Körper** | `rudern` | einarmiges KB-Rudern {{KB_SCHWER_KG}} kg, 8-12 je Seite → mit 3 s Ablassen → mit Pause oben | Rückendicke, Ausgleich zum Drücken |
| **Drücken nach vorn** | `liegestuetz` | Liegestütz Hände erhöht → normal → Füße erhöht → mit 3 s Ablassen; 8-15 | Brust, vordere Schulter, Trizeps; der Rumpf arbeitet mit |
| **Drücken nach oben** | `overheadPress` | KB Overhead Press einarmig {{KB_LEICHT_KG}} kg, 8-12 → mit 3 s Ablassen → einarmig {{KB_SCHWER_KG}} kg, erst wenn im Probesatz die untere Zahl der Dosis (8) sauber gelingt, sonst bleibt die bisherige Last | Schulterbreite |
| **Beine, Knie** | `kniebeuge` | Goblet Squat {{KB_LEICHT_KG}} kg → {{KB_SCHWER_KG}} kg → 3 s Ablassen → Pause unten → Reverse Lunge / Split Squat mit {{KB_SCHWER_KG}} kg; 10-15 | Größte Muskelgruppe, hoher Energieumsatz |
| **Beine, Hüfte** | `hueftbeuge`, `swing` | KB Romanian Deadlift {{KB_SCHWER_KG}} kg, 10-15 → einbeinig; KB-Swing {{KB_SCHWER_KG}} kg, 10-15 schnelle Wiederholungen | Hintere Kette, Haltung; Swings bringen Puls ohne Extra-Cardio |
| **Schulter-Detail** | `seitheben`, `facePull` | Seitheben (Band oder leichte Kettlebell); Face Pull / Band Pull-Apart; 12-20 | Seitliche und hintere Schulter, Ausgleich zur Schreibtischhaltung |
| (Nicht ohne Stange) **Schwerpunkt 1, Rumpf hängend** | `rumpfHaengend` | Hanging Knee Raise 6-12 → langsamer ablassen → mit Becken einrollen. Hanging Leg Raise mit gestreckten Beinen nur, wenn der Mensch es ausdrücklich will: Ein Trainerverband rät davon ab | Gerader Bauchmuskel in Bewegung unter Last; trainiert Griff und Klimmzug mit |
| (Nicht ohne Stange) **Schwerpunkt 2, Rumpf Crunch** | `rumpfCrunch` | Reverse Crunch 10-15 → kniender Band-Crunch (Band oben an der Stange) | Bauchmuskel in Bewegung mit steigerbarem Widerstand |
| (Ohne Stange) **Ersatz für Zug nach oben** | `klimmzug` | Bauchlage I-Y-T-W, 2-4 Wiederholungen, je Form 5-10 s halten | Schulterblatt-Muskulatur ohne Zuglast, keine Zugübung; eine belegte gerätefreie Zugübung gibt es im Wiki nicht |
| (Ohne Stange) **Schwerpunkt 1, Rumpf in Bewegung** | `rumpfHaengend` | Reverse Crunch 10-15 | Gerader Bauchmuskel in Bewegung ohne Gerät |
| (Ohne Stange) **Schwerpunkt 2, Rumpf in Bewegung** | `rumpfCrunch` | Dead Bug, Dosis aus Probesatz | Rumpfkontrolle ohne Gerät; damit haben Basis A und B nicht dieselbe Übung |
| **Schwerpunkt 3, Rumpf halten** | `rumpfHalten` | Plank bis 3 × 60 s → Long-Lever Plank 20-45 s → Hollow Hold 20-45 s; als Abwechslung Dead Bug, Side Plank, Suitcase Carry {{KB_SCHWER_KG}} kg | Rumpfspannung für alle anderen Übungen; Ergänzung zur Übung in Bewegung, denn Halten allein ließ den Bauchmuskel in einer Studie nicht wachsen |
| **Arme (nur Lang B)** | `curl`, `trizeps` | Hammer Curl {{KB_LEICHT_KG}} kg; Trizepsdrücken am Band; 10-15 | Optik; entfällt, wenn die Zeit knapp ist |

**Warmup-ids** (damit eine Beschwerde sie nennen kann): `warmupArmkreisen`, `warmupBandPullApart`, `warmupSchulterblattLiegestuetz`, `warmupGobletSquat`.

**Frühere ids** (Übungen, die im Log stehen und nicht mehr im Pool sind): keine.

**Der Schwerpunkt ist in jeder Einheit dabei**, immer mit einer Übung in Bewegung (1 oder 2).

(Nicht im Modus ohne Wiegen) Beim Rumpf gilt: Bauchübungen machen den Muskel dicker; das Fett darüber geht über die Gesamtbilanz weg, nicht gezielt am Bauch (Wiki des Kits, Seite `bauchmuskeln.md`).

### Steigern

> **Obere Grenze der Dosis in allen Sätzen sauber geschafft → nächstes Mal eine Stufe schwerer.**

Die KI sagt immer eine feste Dosis an („3 × 9“), keine Spanne. Ist sie geschafft, kommen beim nächsten Mal ein bis zwei Wiederholungen (oder fünf Sekunden) dazu, bis die obere Grenze steht; dann folgt die nächste Stufe, wieder mit der unteren Zahl. Zwei spürbar schwächere Einheiten in Folge oder Schlaf und Energie im Keller: eine Woche mit zwei statt drei Sätzen.

Jede Rückmeldung zu einer Übung landet im Log: `gern`, `neutral`, `ungern`, dazu Probleme in Stichworten. Die KI wählt danach aus.

## Ernährung

(Nicht im Modus ohne Wiegen) Der Essensplan startet, wenn der Mensch es sagt, unabhängig von allen anderen Meilensteinen.

- (Nicht im Modus ohne Wiegen) **Phase A:** essen wie gewohnt, morgens wiegen und die Zahl schicken. Der Sieben-Tage-Schnitt dieser Zeit ist die Grundlage für die Mengen.
- (Nicht im Modus ohne Wiegen) **Phase B:** Ein Essensplan mit Zahlen läuft, als Defizit oder bei gesperrtem Defizit als Erhaltung: Wochenplan mit Einkaufsliste in `essensplan/`. Protein (bei Nierenkrankheit klärt es zuerst die Praxis) und Mengen, im Defizit auch das Tempo, legt die KI beim Start mit dem Menschen fest; bei Erhaltung gibt es kein Tempo (Wiki des Kits, Seite `fettabbau-und-protein.md`). Ziel im Defizit: Fett runter, Muskeln halten, Kraft möglichst weiter steigern.
- (Nur im Modus ohne Wiegen) **Essen ohne Zahlen:** Ideen für Mahlzeiten auf Zuruf. Es gibt kein Wiegen, keine Kalorien- oder Proteinzahlen und keinen Plan mit Mengen.
- **Kriterien:** {{ERNAEHRUNGS_KRITERIEN}}
- (Nicht im Modus ohne Wiegen) **Bausteine:** `mahlzeiten.md` im Arbeitsordner, angelegt beim ersten Essensplan als Kopie der Vorlage `mahlzeiten.md` aus dem Kit-Ordner.
- (Nicht im Modus ohne Wiegen) **Log:** Modus laut `profile.json` (`ernaehrung.logModus`); jeder Tagesplan wird aus seinen Zutaten neu gerechnet.

### Schutzregeln

- **Defizit:** {{DEFIZIT_STATUS}}
- (Nicht im Modus ohne Wiegen) {{REGEL_UNTERGRENZE}} Jeder Tagesplan wird aus seinen Zutaten nachgerechnet und gegen diese Grenze geprüft. Das Kit plant nie mit 1.200 kcal am Tag oder weniger, auch nicht auf Wunsch: Dieser Bereich gehört in ärztliche Betreuung.
- (Nicht im Modus ohne Wiegen) {{REGEL_TEMPO}}
- (Nicht im Modus ohne Wiegen) **{{FREIERE_MAHLZEIT_PRO_WOCHE}} freiere Mahlzeit pro Woche.** Sie steht im Plan als eigene Zeile mit vorsichtig niedrig geschätzten Werten; für die Untergrenze zählt sie höchstens mit 800 kcal, und auch dieser Tag liegt über der Untergrenze.
- (Nicht im Modus ohne Wiegen) **Nach etwa acht Wochen Defizit eine Woche auf Erhaltung.**
- (Nicht im Modus ohne Wiegen) Gewicht wird **nur als Sieben-Tage-Schnitt** bewertet.
- (Nur im Modus ohne Wiegen) **Kein Wiegen und kein Zählen:** Die KI fragt nicht nach Gewicht oder Maßen und nennt keine Kalorien- oder Proteinzahlen. Trainiert wird nur im Rahmen, den der Mensch genannt hat (`gesundheit.trainingsRahmen` in `profile.json`).
- Die Schutzregeln aus `AGENTS.md` gehen jedem Wunsch nach „schneller“ vor.

## Was gemessen wird

| Was | Wann | Wie |
|---|---|---|
| (Nicht im Modus ohne Wiegen) Gewicht | täglich morgens, ein Wert pro Tag | nackte Zahl an die KI |
| Einheit | nach jedem Training | Rückmeldung an die KI |
| (Nicht im Modus ohne Wiegen) Taille, dazu ein Foto für sich selbst | einmal im Monat | Maßband auf Bauchnabelhöhe; Foto in gleicher Pose und gleichem Licht, abgelegt in `fotos/` |
| Supplements | nur bei Änderung | ein Satz |
| Beschwerden, auch Muskelkater und kleine Zerrungen | wenn sie auftreten | ein Satz; die KI fragt kurz nach, gibt Tipps, passt das Training an und hält den Verlauf fest |
| Blutwerte und Arztbefunde | nach dem Arzttermin | Werte oder Befund nennen; die KI trägt ein, sagt, was es fürs Training und Essen heißen kann, passt den Plan an und sammelt Fragen für die Praxis |

## Meilensteine (ohne Datum, voneinander unabhängig)

In Klammern die id in `tracking.json` unter `meilensteine`.

- (Nicht im Modus ohne Wiegen) Einstiegstest gemacht, erstes Gewicht und erste Taille (`tailleCm` in `messLog`) im Log (`einstiegstest`).
- (Nur im Modus ohne Wiegen) Einstiegstest gemacht (`einstiegstest`).
- Acht gezählte Einheiten innerhalb von 28 Tagen (`achtIn28Tagen`): nächstes Gerät von der Wunschliste prüfen.
- (Nicht im Modus ohne Wiegen) Essensplan gestartet (`essensplanGestartet`).
- (Nicht ohne Stange) Erster freier Klimmzug (`klimmzug1`), dann 3 (`klimmzug3`), dann 5 (`klimmzug5`).
- (Nicht im Modus ohne Wiegen) Zwischenziele für Gewicht und Taille: werden gesetzt, sobald aktuelle Werte da sind.

## Geräte: was sich lohnt

| Gerät | Wann |
|---|---|
| nächstschwerere Kettlebell | nach acht gezählten Einheiten in 28 Tagen; eingesetzt je Übung einzeln (Goblet Squat, Romanian Deadlift, Swing, Rudern), sobald dort mit der schweren Kettlebell die obere Grenze steht und ein Probesatz sauber gelingt |
| Ab Wheel | sobald Plank 3 × 60 s und Hollow Hold 30 s sitzen; vor der ersten Ansage braucht es einen Ausführungsblock im Wiki des Kits; bis dahin „(ungeprüft)“ und eine Zeile in `wiki-notizen.md` |
| (Nicht ohne Stange) Gewichtsweste | wenn Liegestütze und Klimmzüge zu leicht werden |
| (Ohne Stange) Gewichtsweste | wenn Liegestütze zu leicht werden |

Weitere Wünsche stehen in `profile.json` unter `geraete.wunschliste`. Kaufen entscheidet der Mensch.

## Supplements

Stand in `profile.json` unter `supplements`; Einordnung gegen das Wiki des Kits, Seite `supplements.md`, endgültig nach Blutwerten und Arztgespräch.
