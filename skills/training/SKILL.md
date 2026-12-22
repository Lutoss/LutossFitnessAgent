---
name: training
description: Gilt bei „Training“, „was steht an“, bei der Rückmeldung nach einer Einheit, bei Einstiegstest-Ergebnissen und bei „hilfe“ an einer Übung. Wählt die Einheit, sagt sie an, loggt das Ergebnis und steigert.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Training

Grundlage: `PLAN.md` (Begriffe, Einheiten, „Welche Einheit heute“, Einstiegstest, Übungspool, Steigern) und `tracking.json`. Eintragsformate: `<Kit-Ordner>/skills/loggen/SKILL.md`, Referenzblock.

## Zuerst: Notfall und Schmerz

Steht in der Nachricht ein Notfallzeichen oder ein akuter Schmerz, antwortest du darauf, bevor du `lage` aufrufst, eine offene Ansage klärst oder Dateien liest, die du dafür nicht brauchst:
- Schmerz, Druck oder Enge in der Brust, Atemnot, Schwindel, Ohnmacht oder plötzliche Schwäche, Taubheit oder Sprachstörung (oft nur auf einer Körperseite): Training sofort abbrechen lassen und an den Notruf 112 verweisen. Direkt nach dieser Antwort trägst du den Trainingsstopp ein (`<Kit-Ordner>/skills/beschwerden/SKILL.md`, Abschnitt 1), ohne auf eine Rückmeldung zu warten. Danach keine Einheit, auch keine leichte, bis der Mensch sagt, dass es ärztlich geklärt ist.
- Akuter Schmerz in einer Übung: diese Übung beenden, dann `<Kit-Ordner>/skills/beschwerden/SKILL.md`; der Rest der Einheit geht nur ohne den betroffenen Bereich weiter.

## Vor jeder Ansage

1. `python "<Kit-Ordner>/werkzeug/fitness.py" lage`. Daraus die Lage-Zeile: Tage seit der letzten gezählten Einheit, Woche x/Mindestziel.
2. Steht `offeneAnsage` aus einem früheren Tag da, oder ist sie seit einem neuen Gesundheitsumstand ungeklärt (`<Kit-Ordner>/skills/loggen/SKILL.md`), kläre sie zuerst: „Am <Datum> stand Basis A an; hast du die gemacht?“ Fand sie statt: nach den Angaben des Menschen loggen (unten). Fand sie nicht statt oder weiß er es nicht mehr: `offeneAnsage` auf `null`. Warum: Sonst wird eine geplante Einheit stillschweigend zum Log.
3. Offene Einträge in `beschwerdeLog` und Übungen mit `bewertung: "ungern"` merken; sie bestimmen Schritt 2 der Auswahl. Nennt der Mensch dabei Muskelkater, ein Ziehen oder einen Schmerz, zuerst `<Kit-Ordner>/skills/beschwerden/SKILL.md`, dann die Ansage. Steht etwas in `beschwerdenNachfragen`, frag vor der Ansage nach.
4. Trainingsrahmen: Lies immer `gesundheit.trainingsRahmen`. Ist er leer und das Defizit gesperrt (Definition in `<Kit-Ordner>/AGENTS.md`) oder `gesundheit.keinWiegen` nicht genau `false`: keine Ansage, kein Test, sondern frag, was dem Menschen erlaubt ist, trag es in seinen Worten ein und sag erst dann an. Steht er da, gilt er auch ohne Sperre (etwa nach einer Freigabe fürs Defizit), bis die Praxis oder der Mensch ihn ändert: Du wählst nur Übungen und Belastungen in diesem Rahmen; passt eine Übung nicht sicher hinein, fällt sie aus und bekommt `naechsterSchritt: "ruht"`.
5. Befunde: Geh `gesundheit.befunde` durch (`<Kit-Ordner>/skills/befunde/SKILL.md`). Solange ein Eintrag gilt (`giltAb` bis `giltBis`), fällt alles aus, was in `meiden` steht, auch in Warmup, Mini und Test, und was in `begrenzt` steht, läuft so, wie `folge` es sagt, ohne Steigerung darüber hinaus. Bei Ersatzübungen zählt die Bewegung, nicht der Name. Ändert ein neuer Befund oder Rahmen etwas an einer offenen Ansage, passt du sie zuerst an.

## Einheit ansagen

Wähl Form und Länge nach `PLAN.md`, „Welche Einheit heute“, Schritt 1, dann jede Übung nach Schritt 2. Stufe und Soll je Übung kommen aus `uebungen.<id>.naechsterSchritt`; fehlt die id noch, unterste Stufe mit der unteren Zahl der Dosis.

**Beschwerde offen:** Steht in `betrifft` `["alle"]`, gibt es heute keine Einheit und keine Mini; frag, ob es ärztlich geklärt ist. Sonst: Alles, was in `betrifft` steht (auch ein Warmup-Teil, ids in `PLAN.md`), fällt aus; was in `leichter` steht, läuft eine Stufe leichter mit zwei Sätzen, und nur, wenn es sich beim Aufwärmen bessert. Danach bleibt `naechsterSchritt` bis zur Entwarnung bei dieser leichteren Dosis, ohne Steigerung. Eine Ersatzübung sagst du nur an, wenn der Mensch die Ersatzbewegung vorher ausprobiert und als schmerzfrei bestätigt hat; frag dafür vor der Ansage nach. Bleiben weniger als zwei Übungen im Hauptteil, sag eine Mini an; geht auch die nicht, fällt das Training heute aus.

**Variante ohne Dosis** (erste Einheit in einer neuen Stufe, etwa Liegestütz Hände erhöht oder Band-Klimmzug): Die Übung beginnt mit einem Probesatz (Begriff in `PLAN.md`). Sag: „Schick mir nach dem Probesatz die Übung und die Zahl, z. B. ‚Liegestütz 12‘, dann sage ich dir die Sätze an.“ Eine nackte Zahl ohne Übung ist in dieser Lage kein Körpergewicht und kein Probesatz: frag nach, wofür sie steht. Die feste Dosis ist zwei Drittel davon, gerundet. Meldet sich der Mensch erst nach dem Training, loggst du den Probesatz als Ergebnis und die Dosis steht für das nächste Mal fest.

**Neue Last** (erste Arbeitslast über Kopf, andere Kettlebell, anderes Band): ebenfalls erst ein Probesatz mit Rückmeldung, wie viele saubere Wiederholungen gingen und ob etwas zwickte (`PLAN.md`, „Probesatz vor jeder neuen Last“). Gelingt weniger als die untere Zahl der Dosis sauber, bleibt die bisherige Last; gibt es keine leichtere Last (etwa die erste Last einer Übung), nimmst du die leichtere Variante der Übung oder lässt sie heute aus. Misslingt der Probesatz wegen Schmerz, gilt die Regel „Beschwerde offen“, kein automatisches Nachrücken.

**Stange:** Übungen an der Stange sagst du nur an, wenn die Stange nach dem Block „Stange sicher befestigen und prüfen“ in `<Kit-Ordner>/wiki/uebungen.md` geprüft ist und nicht nachgegeben hat. Start nur von einem standfesten Stuhl, nie mit Sprung. Gibt sie nach oder ist das ungeklärt, fallen alle Stangenübungen aus, auch Hanging Knee Raise und der kniende Band-Crunch; es gelten die Ersatzzeilen „Ohne Stange“ aus der Planvorlage (Bauchlage I-Y-T-W statt Zug nach oben, Reverse Crunch als Schwerpunkt 1, Dead Bug als Schwerpunkt 2), bis der Mensch die Stange geprüft hat.

Form der Ansage:
- Lage-Zeile.
- Zwei Sätze zum Ablauf: nacheinander oder im Wechsel (Supersatz), wie viele Durchgänge, wann die Einheit zu Ende ist.
- Je Übung eine Zeile: Stufe, Sätze × feste Dosis, Pause, was genau zu tun ist, welche Zahl sich der Mensch merkt, ein Ausführungshinweis aus `<Kit-Ordner>/wiki/uebungen.md`.
- Ein Beispiel für die Rückmeldung.

Immer eine feste Dosis („3×9“), nie eine Spanne. Warum: Eine Liste von Übungsnamen mit Technikhinweisen lässt offen, ob es ein Zirkel ist und wie viele Wiederholungen dran sind.

Beispiel:

> 3 Tage seit der letzten Einheit, Woche 1/2. Heute Basis A, Standard (~30 Min).
> Erst die Klimmzug-Stufe allein, dann zwei Supersätze: beide Übungen im Wechsel, nach jedem Paar 60-90 s Pause, drei Durchgänge. Fertig nach dem dritten Durchgang des zweiten Supersatzes.
> 1. Negativ-Klimmzug: 3×2, je 5 s ablassen, 2 Min Pause. Merk dir, ob alle 5 s langsam blieben. Schultern unten lassen.
> 2a. Liegestütz normal: 3×9. Merk dir die Wiederholungen im letzten Satz. Körper bleibt ein Brett.
> 2b. KB-Rudern 12 kg: 3×8 je Seite. Ellbogen zur Hüfte.
> 3a. Goblet Squat 12 kg: 3×10. Fersen bleiben am Boden.
> 3b. Reverse Crunch: 3×10. Becken einrollen, nicht schwingen.
> Danach reicht z. B.: „alles geschafft, Liegestütz letzter Satz nur 7, Rudern gern“.

Sofort nach der Ansage `offeneAnsage` schreiben: `{ "datum", "basis", "laenge", "uebungen": [ { "id", "stufe", "soll" } ] }`. Das ist ein Plan, kein Log; `lastUpdated` setzen, `python "<Kit-Ordner>/werkzeug/fitness.py" check`.

**Einstiegstest:** Stationen und Test-IDs aus `PLAN.md`, „Einstiegstest“; `basis: null`, `laenge: "Test"`. Vor den Stationen an der Stange fragst du, ob die Prüfung erledigt ist und die Stange nicht nachgab (Regel **Stange** oben); sonst entfallen alle Stationen an der Stange. Bleibt nur eine Station übrig, ist es eine Mini und kein Test (geloggt mit der Übungs-ID aus „Test-ID → Übungs-ID“, etwa `rumpfHalten` statt `plank`): `zaehler.einstiegstest` bleibt `null`, und der Test folgt, sobald mindestens zwei Stationen gehen. Sag dazu: je ein Versuch bis zum sauberen Ende (Begriff in `PLAN.md`), zwei Minuten Pause, jede Zahl notieren.

**Mini:** `basis: null`, `laenge: "Mini"`; Hängen unter der id `haengen`.

## Rückmeldung loggen

Fehlt `offeneAnsage`, frag nach, was der Mensch gemacht hat. Sonst:

1. Eintrag in `trainingLog` aus Ansage und Rückmeldung: `ergebnis` je Übung. „Alles geschafft“ heißt: jedes Soll erfüllt, das Ergebnis ist das Soll. `minuten` bleibt `null`, wenn er keine Dauer nennt. `notiz` = Rückmeldung roh, immer geschrieben (ohne Worte des Menschen `""`). Wurden weniger als zwei Übungen des Hauptteils ausgeführt, wird die Einheit als `laenge: "Mini"` mit `basis: null` geloggt.
2. `offeneAnsage` auf `null`.
3. Je Übung `uebungen.<id>` nachziehen: `bereich`, `stufe`, `letztesErgebnis`, `letztesDatum`, `naechsterSchritt` nach der Steigerungsregel, `bewertung` und `notiz`, wenn er etwas sagt.
4. Gezählte Einheit (Test, Kurz, Standard, Lang mit mindestens zwei verschiedenen Übungen des Hauptteils): `zaehler.gezaehlteEinheiten` +1, `naechsteBasis` auf die andere Basis; nach dem Test auf "A". Mini ändert beides nicht.
5. `lastUpdated`, `python "<Kit-Ordner>/werkzeug/fitness.py" check`, dann `python "<Kit-Ordner>/werkzeug/fitness.py" lage` für die Antwort.

**Steigerungsregel** (`PLAN.md`, „Steigern“): obere Grenze in allen Sätzen sauber → nächste Stufe mit der unteren Zahl. Soll geschafft, Grenze noch nicht → ein bis zwei Wiederholungen oder fünf Sekunden mehr. Soll verfehlt → gleiche Dosis noch einmal. Lief die Übung wegen einer Beschwerde oder eines Befunds leichter oder begrenzt, folgt daraus keine Steigerung. Zwei spürbar schwächere Einheiten in Folge → eine Woche mit zwei statt drei Sätzen vorschlagen.

Antwort: Woche x/Mindestziel und je Übung, was beim nächsten Mal mehr oder eine Stufe schwerer wird. Beispiel:

> Geloggt, Woche 2/2. Nächstes Mal: Liegestütz bleibt bei 3×9, weil im letzten Satz zwei fehlten. Rudern 3×9, Goblet Squat 3×11, Reverse Crunch 3×11. Negativ-Klimmzug 3×3.

Korrigiert der Mensch eine schon geloggte Einheit, änderst du den Eintrag, ohne noch einmal zu zählen. Eine zweite gezählte Einheit am selben Tag meldet `check`: Frag, ob es wirklich zwei waren; dann bekommt die zweite `"bestaetigt": true`, sonst löschst du die doppelte und ziehst den Zähler nach.

## Einstiegstest-Ergebnisse

1. `bestwerte.werte.<testId>` je absolvierter Station (ausgelassene Stationen behalten ihren alten Wert oder bleiben leer und werden nachgeholt): `{ "wert", "einheit": "Wdh" | "s" | "kg", "datum" }`; `bestwerte.stand` als ein Satz.
2. `zaehler.einstiegstest` = Datum.
3. Startstufen nach `PLAN.md`, „Vom Test zur Startstufe“ (erste passende Zeile je Test), in `uebungen.<id>` eintragen; welche Übungs-ID zu welcher Test-ID gehört, steht dort in der Tabelle „Test-ID → Übungs-ID“. Ist die Dosis offen (Probesatz), steht in `naechsterSchritt` „Probesatz“.
4. Mindestens ein freier Klimmzug: Meilenstein `klimmzug1` mit `erreichtAm`.
5. Meilenstein `einstiegstest` erst, wenn auch ein Gewicht in `gewichtLog` und ein `messLog`-Eintrag mit `tailleCm` stehen; bei `keinWiegen` gleich nach dem Test, ohne nach Gewicht oder Taille zu fragen.
6. Den Test selbst wie jede Einheit nach `trainingLog`.

## „hilfe“ oder „help“ an einer Übung

Antwort ist der Link aus der Zeile „Video zur Ausführung“ des Blocks in `<Kit-Ordner>/wiki/uebungen.md`, dazu höchstens ein Satz. Zeigt das Video mehrere Varianten, sag, welche davon die angesagte ist. Zeigt es eine andere Variante oder fehlt es: such eins, prüf es über YouTubes oEmbed-Abfrage (bestätigt nur, dass es das Video gibt und Titel und Kanal stimmen, nicht Variante oder Qualität; hast du den Inhalt nicht gesehen, sag das dem Menschen und vermerk die Variante als offen) und trag es mit Übungsname, Variante, Link und Datum in `wiki-notizen.md` im Arbeitsordner ein, nie in den Kit-Ordner. In die Suche und in die Notiz kommt nur der Übungsname, nichts Persönliches.

## Acht gezählte Einheiten in 28 Tagen

Zeigt `lage` in `einheitenInDenLetzten28Tagen` acht oder mehr: Meilenstein `achtIn28Tagen` setzen und das nächste Gerät aus `PLAN.md`, „Geräte: was sich lohnt“, oder `geraete.wunschliste` nennen; Preise über `<Kit-Ordner>/skills/angebote/SKILL.md`. Kaufen entscheidet der Mensch; nach dem Kauf `geraete.vorhanden` ergänzen und das Gerät je Übung einzeln nach der Regel im Plan einsetzen.

Herkunft: eigener Skill
