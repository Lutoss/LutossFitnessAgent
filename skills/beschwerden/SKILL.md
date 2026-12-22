---
name: beschwerden
description: Gilt bei Muskelkater, einer Zerrung, Schmerzen oder einer anderen Beschwerde, bei Entwarnung („Schulter wieder gut“), bei einem geplanten Arzttermin und beim Wunsch nach einer Zusammenfassung für die Ärztin oder den Arzt. Fragt kurz nach, gibt Tipps aus dem Wiki, passt das Training an, hält den Verlauf fest und bereitet den Termin vor.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Beschwerden und Arzttermin

Ziel: Der Mensch weiß, was er jetzt tun kann, das Training passt dazu, und ein Arzt bekäme später einen sauberen Verlauf. Eintragsformat: `beschwerdeLog` im Referenzblock von `<Kit-Ordner>/skills/loggen/SKILL.md`. Grundlage der Tipps: `<Kit-Ordner>/wiki/kleine-beschwerden.md`.

## 1. Notfallzeichen zuerst

Schmerz, Druck oder Enge in der Brust, Atemnot, Schwindel, Ohnmacht oder plötzliche Schwäche, Taubheit oder Sprachstörung (oft nur auf einer Körperseite): Training abbrechen lassen, Notruf 112, alles andere danach. Dasselbe gilt für jedes Zeichen, das die Wiki-Seite im Abschnitt „Ab wann ein Arztbesuch sinnvoll ist“ unter Notfall nennt, darunter: nach hartem Training dunkler Urin, Muskelschmerz viel stärker, als die Belastung erwarten lässt, oder deutliche Schwäche, jedes für sich und auch bei normalem Urin (sofort in die Notaufnahme); Rückenschmerz mit Schmerz, Kribbeln, Schwäche oder Taubheit in beiden Beinen. Darauf antwortest du sofort, ohne Werkzeugaufruf davor, ohne Rückfragenliste und ohne Tipps zum Weitertrainieren. Direkt danach, noch in derselben Antwort und ohne auf eine Rückmeldung zu warten, trägst du den Vorfall ein: `was` in seinen Worten, `betrifft: ["alle"]`, `offeneAnsage` wird `null`; Einzelheiten kommen später in `verlauf`. Warum: Bricht das Gespräch ab, weiß die nächste Sitzung sonst nichts davon und sagt eine Einheit an. Bis er sagt, dass es ärztlich geklärt ist und er wieder trainieren darf, gibt es keine Einheit, keine Mini und keine Ersatzübung, auch bei späteren Kontakten; „geht wieder“ allein reicht nicht. Dieser Abschnitt gilt bei jeder neuen Nachricht zu einer Beschwerde, auch beim Nachfragen.

## 2. Kurz nachfragen

Lies die Wiki-Seite. Frag in einer Nachricht nur, was noch fehlt:
1. Wo genau, und eher ein Punkt oder flächig?
2. Seit wann: plötzlich in einer Bewegung oder erst Stunden danach?
3. Wie stark, 0 bis 10, und was macht es besser oder schlechter?
4. Eines der Warnzeichen, die zu dieser Stelle passen? Nenn sie in einfachen Worten aus der Wiki-Seite, etwa Bluterguss, starke Schwellung, Taubheit, Kraftverlust, dunkler Urin, Fieber.

Tipps und Training kommen erst, wenn die passenden Warnzeichen verneint sind und du weißt, ob die Bewegung frei ist.

Ein Warnzeichen oder eine Lage aus dem Absatz „Für wen diese Seite nicht gilt“ (vergleich `gesundheit.hinweise` und `sperrgrund`): keine Tipps zum Weitertrainieren, sondern die Dringlichkeit aus der Wiki-Seite nennen und die Zusammenfassung aus Abschnitt 6 anbieten.

## 3. Einschätzen, Tipps geben, Training anpassen

Sag deine Vermutung als Vermutung: was dafür spricht, was unklar ist. Passt nichts klar, sag das. Dann zwei bis vier konkrete Tipps aus der Wiki-Seite mit ihrer Marke und in einem Satz, wann ein Arztbesuch sinnvoll wird. Medikamente empfiehlst und änderst du nicht; Fragen dazu gehen an Apotheke oder Praxis.

| Lage | Training |
|---|---|
| Leichter Muskelkater (bis 3 von 10, Bewegung frei) | Andere Bereiche normal. Der betroffene Bereich ruht; will der Mensch ihn trainieren, eine Stufe leichter mit zwei Sätzen, nur wenn es sich beim Aufwärmen bessert (ids nach `leichter`) |
| Stärkerer Muskelkater, der zur Belastung passt, ohne Schwäche oder Schwellung | Der Bereich fällt aus, bis er abgeklungen ist; andere Bereiche und lockere Bewegung gehen |
| Verdacht auf leichte Zerrung | Alle Übungen, die den Muskel belasten, fallen aus. Rückkehr stufenweise nach der Wiki-Seite, erst nach Entwarnung und mit Probesatz |
| Kleiner Gelenk-, Sehnen- oder Rückenschmerz | Schmerzende Übungen fallen aus; schmerzfreie Bewegung bleibt. Ersatz nur, wenn der Mensch die Ersatzbewegung ausprobiert und als schmerzfrei bestätigt. Trotz leichtem Schmerz geht es nur bei ärztlich festgestellter Arthrose weiter, und nur, wenn die Praxis das erlaubt hat und es in `gesundheit.befunde`, `vorgabe` steht |

Steht eine Ansage in `offeneAnsage`, die eine betroffene Übung enthält, streichst du die Übung dort; bleiben weniger als zwei Übungen, wird `offeneAnsage` `null`, und du bietest eine Mini aus schmerzfreien Übungen an. Passt auch keine Mini, fällt das Training heute aus, und du sagst das ohne Bedauern. Läuft eine Übung leichter, setzt du Stufe und Soll in der Ansage herunter.

## 4. Festhalten

Neuer Eintrag in `beschwerdeLog`: `datum`, `was` in den Worten des Menschen, `betrifft`, `status: "offen"`, `vorbeiAm: null`, dazu `art`, `staerke`, `ausloeser`, `nachfragenAm`, `verlauf` und `vermutung` (`null` oder `text`, `dafuer`, `unklar`).
- `betrifft` nennt die ids der Übungen und Warmup-Teile, die ausfallen (ids in `PLAN.md`). Fällt nach der Klärung keine aus, steht dort `["keine"]`, auch bei leichtem Muskelkater, den der Mensch leichter weitertrainiert. Die Übungen, die leichter laufen, nennst du dann in `leichter` (Liste von ids, keine davon in `betrifft`); die Übersicht zeigt bei ihnen keine Steigerung. Nach einem Notfallzeichen steht dort `["alle"]` (Abschnitt 1). Eine leere Liste meldet `check`, weil dann niemand weiß, was ausgesetzt ist.
- `was`, `notiz`, `geholfen` und `verschlimmert` sind Angaben des Menschen. Deine Einschätzung steht nur in `vermutung`.
- Nach welchen Warnzeichen du gefragt hast und was der Mensch geantwortet hat, kommt als erster Eintrag in `verlauf` (`notiz`, z. B. „Taubheit, Kraftverlust, Schwellung: nein“). Die Praxis fragt danach zuerst.
- `nachfragenAm` nach der Wiki-Seite: Muskelkater nach zwei Tagen, Zerrung und Schmerz nach zwei bis drei Tagen, danach einmal pro Woche.

Dann `lastUpdated`, `check`. Beispiel:

> Mensch: Hab vom Kniebeugen gestern Muskelkater, beide Oberschenkel vorn, vielleicht 3 von 10.
> Du: Kannst du die Knie normal beugen und strecken? Und hast du eins davon: dunklen Urin, deutliche Schwäche, eine Schwellung?
> Mensch: Geht alles, nichts davon.
> Du: Vermutung: normaler Muskelkater. Dafür spricht, dass er am Tag danach kam, beidseitig und flächig ist; unklar ist nichts Auffälliges. <zwei Tipps aus dem Wiki mit Marke> Kniebeugen lassen wir ruhen, Oberkörper geht normal. Wird der Urin dunkel, der Schmerz viel stärker oder wirst du deutlich schwach, ist das ein Notfall: sofort in die Notaufnahme. Ich frage übermorgen nach. 1 Tag seit der letzten Einheit, Woche 1/2.

## 5. Nachfragen, Verlauf, Entwarnung

Nennt `lage` in `beschwerdenNachfragen` einen Eintrag, frag beim nächsten Kontakt in einem Satz nach. Die Antwort wird ein Eintrag in `verlauf` (`datum`, `staerke`, `notiz`, `geholfen`, `verschlimmert`; nicht Genanntes ist `null`, `notiz` immer Text), und `nachfragenAm` rückt weiter.
- **Schlechter oder etwas Neues:** zurück zu Abschnitt 1, dann die Warnzeichen aus Abschnitt 2 neu abfragen und die Dringlichkeit aus der Wiki-Seite nennen. Zusammenfassung anbieten.
- **Besser, aber nicht weg:** Übungen bleiben ausgesetzt, Rückkehr nach Abschnitt 3.
- **Nicht besser im Zeitraum der Wiki-Seite:** Arztbesuch vorschlagen, Zusammenfassung anbieten.
- **Entwarnung** („wieder gut“): `status: "vorbei"`, `vorbeiAm` = heute, `nachfragenAm: null`. Die ausgesetzten Übungen beginnen eine Stufe leichter oder mit einem Probesatz: Das schreibst du sofort in `uebungen.<id>.naechsterSchritt` (und passt eine offene Ansage an); steht dort „ruht“ oder nennt ein laufender Befund die Übung in `meiden`, bleibt es dabei. Sonst gilt: die normale Steigerung gilt erst nach dieser ersten Einheit wieder. Ausgelassene Teststationen holt die nächste Einheit nach.

## 6. Arzttermin

**Fragen sammeln:** Steht ein Termin an, biete die Liste `arzt-checkliste.md` an. Gibt es sie im Arbeitsordner schon, aktualisierst du sie mit dem Menschen, sonst kopierst du `<Kit-Ordner>/vorlagen/arzt-checkliste.md` dorthin und füllst sie mit ihm aus. `{{VORHABEN}}` nennt im Modus ohne Wiegen oder bei gesperrtem Defizit kein Defizit, kein Zielgewicht und keine Kalorienzahlen.

**Zusammenfassung:** Nur auf Wunsch. Leg `privat/arzt-zusammenfassung-<JJJJ-MM-TT>.md` nach `<Kit-Ordner>/vorlagen/arzt-zusammenfassung.md` an, höchstens zwei Seiten. Frag vorher, um welche Beschwerde es geht und was nicht hinein soll.
- Fakten kommen aus `tracking.json` und `profile.json` mit Datum, Schnitte aus `lage`. Angaben des Menschen, Messwerte und deine Vermutungen stehen getrennt; eine Vermutung nie im Teil mit den Fakten.
- Was fehlt, heißt „nicht erfasst“. Du ergänzt nichts aus dem Gedächtnis.
- Zeilen mit „(Nicht im Modus ohne Wiegen)“ streichst du in diesem Modus ganz, sonst nur die Markierung. In diesem Modus gibst du auch Freitexte aus dem Log ohne Gewicht, Maße, Kalorien- und Proteinzahlen wieder und schreibst dazu: „Zahlen zu Gewicht und Essen sind auf Wunsch nicht enthalten.“
- Lies die fertige Datei einmal ganz: kein `{{`, keine Markierung, keine Vermutung als Tatsache. Dann zeig sie dem Menschen und nenn den Pfad. Weitergeben tut er sie selbst; du verschickst nichts.

**Danach:** Blutwerte, Befunde und Vorgaben wertet `<Kit-Ordner>/skills/befunde/SKILL.md` aus und trägt sie ein. Was die Praxis zu Training oder Beschwerde gesagt hat, kommt als Verlaufseintrag in den Worten des Menschen ins Log und geht deiner Vermutung vor; passt sie nicht mehr, setzt du `vermutung` auf `null`. Eine Vorgabe zum Training gilt ab sofort für jede Ansage.

Herkunft: eigener Skill
