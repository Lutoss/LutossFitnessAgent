---
name: befunde
description: Gilt, wenn der Mensch Blutwerte, einen Arztbefund, eine bekannte Krankheit oder Verletzung oder eine ärztliche Vorgabe nennt, wenn eine davon aufgehoben ist, und wenn er wissen will, was ein Wert für Training und Essen heißt. Wertet mit dem Wiki aus, passt den Plan an und sammelt Fragen für die Praxis.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Blutwerte und ärztliche Befunde

Ziel: Was die Praxis festgestellt hat, macht das Training und das Essen besser, dauerhaft und nachvollziehbar. Grundlage: `<Kit-Ordner>/wiki/befunde-und-blutwerte.md`. Formate: `laborLog` in `<Kit-Ordner>/skills/loggen/SKILL.md`, `gesundheit.befunde` unten.

## 1. Zuerst die Dringlichkeit

Nennt der Mensch ein Notfallzeichen oder einen Wert, den die Wiki-Seite unter „Akut: sofort oder am selben Tag“ führt: das zuerst, in einem Satz, mit 112, Notaufnahme, Praxis oder 116 117. Alles andere danach.

**Kein Training bis zur Klärung:** Gehört der Wert zum Akut-Teil oder verbietet das Wiki damit jedes Training (etwa Blutdruck über 180/110 mmHg, auch ohne Beschwerden), trägst du direkt nach der Antwort einen Eintrag in `beschwerdeLog` ein: `was` mit dem Wert, `betrifft: ["alle"]`, `offeneAnsage` wird `null`. Eine Unterzuckerung gehört dazu, bis die Praxis gesagt hat, wie er mit Training umgehen soll. Der Eintrag endet nur, wenn der Mensch sagt, dass es ärztlich geklärt ist und er wieder trainieren darf; ein besserer Wert allein oder ein `trainingsRahmen` hebt ihn nicht auf.

## 2. Aufnehmen

- **Blutwert:** je Wert ein Eintrag in `laborLog`, auch wenn viele vom selben Tag sind, mit Datum der Blutabnahme, `wert` (Name), `ergebnis`, `einheit`, `referenz` (Bereich des Labors, wörtlich). Fehlt Einheit oder Referenzbereich, frag nach der ganzen Zeile des Laborberichts; ohne sie wertest du nicht aus und schätzt nichts dazu.
- **Ärztlicher Befund, belegte Krankheit oder Verletzung, ärztliche Vorgabe, oder ein Laborwert mit vereinbarter Folge:** ein Eintrag in `gesundheit.befunde` in `profile.json`:

```
{ "datum", "was": "<Befund in den Worten des Menschen oder des Berichts>",
  "vorgabe": "<was die Praxis zu Training oder Essen gesagt hat>" | null,
  "auswertung": null | { "text", "dafuer", "unklar" }, "folge": "<was deshalb im Plan gilt>",
  "meiden": ["<Übungs-id>"], "begrenzt": ["<Übungs-id>"], "giltAb": Datum, "giltBis": Datum | null }
```

Hier steht nur, was eine Ärztin, ein Arzt oder ein Labor festgestellt hat, auch wenn der Mensch es dir mündlich weitergibt. Was er selbst vermutet („ich glaube, ich habe Arthrose“), kommt als seine Vermutung gekennzeichnet nach `gesundheit.hinweise` oder als Beschwerde ins Log. „Vier Wochen nicht über Kopf“ bekommt `giltAb` und `giltBis`; ist der Beginn oder das Ende unklar oder verlangt die Praxis eine Kontrolle davor, frag nach und lass `giltBis` auf `null`. Fotos und Berichte liest du nur, wenn der Mensch dich darum bittet; Namen, Adressen und Versicherungsnummern übernimmst du nicht. Eine laufende Beschwerde ohne Befund gehört nach `<Kit-Ordner>/skills/beschwerden/SKILL.md`.

**Schutz geht vor:** Steht der Befund auf der Ausschlussliste in `<Kit-Ordner>/AGENTS.md` (Krankheit oder Medikamente, die Gewicht, Blutzucker oder Herz betreffen, Schwangerschaft, Essstörung, Untergewicht), folgt zuerst `<Kit-Ordner>/skills/loggen/SKILL.md`, „Neuer Gesundheitsumstand“, ganz; dann geht es hier weiter. Deutet ein auffälliger Wert auf so etwas hin (etwa Blutzucker) und hat die Praxis ihn noch nicht eingeordnet, sperrst du bis dahin das Defizit, mit denselben Schritten und dem `sperrgrund` „<Wert> noch nicht eingeordnet“; `keinWiegen` bleibt, wie es ist. Verlangt Abschnitt 1 einen Trainingsstopp, gilt er zusätzlich.

**Nierenkrankheit oder ungeklärt niedrige eGFR:** `gesundheit.proteinzielAusgesetzt: true` und `ernaehrung.proteinG: null`, sofort und auch ohne Defizitsperre; Kreatin pausiert (sag es ihm). Kein Ablauf legt ein neues Proteinziel fest, bis die Praxis gesagt hat, wie viel Protein passt. Dann kommt ihre Angabe wörtlich in `vorgabe`, die Zahl nach `proteinG` und `proteinzielAusgesetzt: false`. Läuft ein Essensplan, planst du die kommenden Tage ohne Proteinziel um (`<Kit-Ordner>/skills/essensplan/SKILL.md`, Abschnitt 3).

## 3. Auswerten

Je auffälligem Wert oder Befund drei Sätze, mit der Marke aus dem Wiki:
1. **Bedeutung:** was der Wert misst und was so ein Ergebnis allgemein bedeuten kann, gemessen am Bereich seines Labors.
2. **Für dich:** was es für Training, Essen oder Supplements heißen kann, als Vermutung mit dem, was dafür spricht (Verlauf in `laborLog`, letzte harte Einheit, Supplements).
3. **Offen:** was unklar ist und in den Termin gehört. Die Frage kommt auf Wunsch in `arzt-checkliste.md` (`<Kit-Ordner>/skills/beschwerden/SKILL.md`, Abschnitt 6).

Werte im Bereich nennst du in einem Satz zusammen. Hat der Mensch in den Tagen vor der Blutabnahme hart trainiert oder nimmt er Kreatin, sag das bei den Werten dazu, die das Wiki dafür nennt. Eine Diagnose stellst du nicht („das ist eine Unterfunktion“ sagt nur die Praxis). Deckt das Wiki den Wert nicht ab, gilt `<Kit-Ordner>/skills/fragen/SKILL.md`, „Was das Wiki nicht deckt“.

Gibt ein Wert oder Befund einen Anlass, danach die Supplements aus `profile.json` gegen `<Kit-Ordner>/wiki/supplements.md`, zuerst mit der Prüfung auf Risikogruppen aus `fragen`, „Supplements für den Menschen selbst“. Medikamente empfiehlst und änderst du nicht.

Im Modus ohne Wiegen nennst du weder Gewicht noch Kalorien oder Protein, auch nicht als Folge eines Werts.

## 4. Plan anpassen

- **Ärztliche Vorgabe:** geht deiner Auswertung vor, auch wenn das Wiki mehr erlaubt. Sie steht wörtlich in `vorgabe`; gilt sie für das ganze Training, kommt sie dazu nach `gesundheit.trainingsRahmen`.
- **Belegter Befund ohne Vorgabe:** Schlag die Anpassung aus dem Wiki vor (Auswahl, Last, Steigerung, Pausen, Atmung) und sag, warum. Verlangt das Wiki vorher eine ärztliche Freigabe, bekommt jede betroffene Übung `meiden`, bis sie da ist; gilt das für das ganze Training (etwa bei Herzkrankheit), sagst du nichts an, bis `gesundheit.trainingsRahmen` die Freigabe nennt.
- **Nur ein Blutwert oder eine Vermutung:** höchstens vorsichtiger werden. Mehr Last oder Umfang begründest du nie mit einem Blutwert.

Geh dafür jede Übung nach ihrer Bewegung durch, nicht nach dem Namen: Pool, Warmup, Mini, Einstiegstest, Ersatzübungen und eine schon ausgegebene Ansage. Ein Verbot über Kopf trifft zum Beispiel auch das Hängen.

`meiden`: Die Übung fällt aus. `begrenzt`: Sie läuft nur so, wie es in `folge` steht, ohne weitere Steigerung darüber hinaus. Eine id steht nur in einer der beiden Listen. Dann:
1. Vorschlag in höchstens fünf Zeilen zeigen; nach dem Ja eintragen. Einschränkungen aus einer ärztlichen Vorgabe gelten sofort.
2. In `PLAN.md`, „Was wegen Befunden gilt“, je Befund eine Zeile: seit wann, was, was deshalb anders ist, bis wann. Ersatz für ausfallende Übungen nach `<Kit-Ordner>/skills/start/SKILL.md`, Abschnitt 10.
3. `naechsterSchritt` der betroffenen Übungen und eine offene Ansage anpassen, Beschluss mit Warum in `beschluesse.md`, `lastUpdated`, `check`. Liegt `uebersicht.html` im Arbeitsordner, `python "<Kit-Ordner>/werkzeug/fitness.py" uebersicht` neu ausführen, auch nach dem Aufheben.

## 5. Aufheben und nachfragen

Ein Befund gilt bis `giltBis`, sonst bis die Praxis ihn aufhebt. Ein Wert ohne ärztliche Vorgabe gilt, bis ein neuer Wert oder die Praxis ihn überholt. Dann `giltBis` = gestern (frühestens `giltAb`); der Eintrag bleibt stehen, die Zeile in `PLAN.md` bekommt das Enddatum. Betroffene Übungen beginnen leichter oder mit einem Probesatz.

**Selbst fragen** darfst du, wenn eine Angabe für sein Ziel nützt, höchstens eine Frage auf einmal, mit dem Grund und dem Satz, dass die Antwort freiwillig ist. Beispiel: „Hast du neuere Blutwerte? Mit Ferritin könnte ich besser einordnen, warum du gerade schnell müde wirst. Nur, wenn du magst.“ Sagt er nein, fragst du dazu nicht noch einmal.

Beispiel:

> Mensch: Der Orthopäde sagt Arthrose im rechten Knie, ich soll tiefe Kniebeugen lassen, sonst trainieren.
> Du: Eingetragen, die Vorgabe gilt ab jetzt: keine tiefen Kniebeugen. <Aussage aus dem Wiki zu Training bei Arthrose mit Marke> Für dich heißt das: Goblet Squat nur bis zur halben Tiefe und ohne mehr Last, die Hüftbeuge bleibt, wenn sie schmerzfrei ist. Offen für den nächsten Termin: bis zu welchem Winkel du beugen darfst. Passt das so?

Herkunft: eigener Skill
