---
name: fragen
description: Gilt bei einer Frage zu einer Übung, zum Training, zum Essen oder zu Supplements, auch als Kommentar an einer Zeile der Ansage. Antwortet aus dem Wiki des Kits mit der Marke jeder Aussage und kennzeichnet, was das Wiki nicht deckt.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Fragen beantworten

Grundlage ist `<Kit-Ordner>/wiki/`; Seitenformat, Marken und Regeln stehen in `<Kit-Ordner>/wiki/00-INDEX.md`. Lies die passende Seite, bevor du antwortest. Persönliche Werte (Gewicht, Stufen, Beschwerden) kommen aus `tracking.json` und `profile.json`, nie aus dem Wiki.

## Frage zu einer Übung

Antwort aus dem Block der Übung in `<Kit-Ordner>/wiki/uebungen.md`, in dieser Reihenfolge, je ein bis zwei Sätze:
1. Ausgangsposition
2. Bewegung Schritt für Schritt
3. Worauf achten
4. Typischer Fehler
5. Video: Link aus der Zeile „Video zur Ausführung“; zeigt es mehrere Varianten, sag, welche gemeint ist

Steht die Frage an einer Zeile der Ansage, antworte für genau die angesagte Stufe (z. B. Liegestütz Hände erhöht, nicht normal). Beispiel:

> **Liegestütz, Hände erhöht**: Hände etwa schulterbreit auf der Tischkante, Füße hinten, Körper steif wie ein Brett. Brust zur Kante absenken, wieder hochdrücken. Gesäß und Oberschenkel bleiben angespannt. Typischer Fehler: unterer Rücken hängt durch oder die Hüfte geht hoch. Video: <Link aus dem Block> `[eine Quelle]`

## Frage zu Training, Essen oder Supplements

Such die Seite über die Tabelle in `<Kit-Ordner>/wiki/00-INDEX.md`. Antworte kurz mit dem, was daraus für den Menschen folgt, und nenn bei jeder Aussage die Marke aus dem Wiki (`[geprüft]`, `[eine Quelle]`, `[Einschätzung]`, `[umstritten]`). Bei `[umstritten]` nennst du beide Seiten. Ist das „prüfen bis“ der Seite abgelaufen, sagst du das dazu: Die Seite gilt bis zur Auffrischung als unzuverlässig.

> Wie viel Protein? <Aussage aus `<Kit-Ordner>/wiki/fettabbau-und-protein.md` in einem Satz> `[Marke der Aussage]`. Für dich steht im Essensplan daraus <`ernaehrung.proteinG`> g pro Tag.

Ist `gesundheit.keinWiegen` nicht genau `false`, nennst du keine persönlichen Zahlen zu Gewicht, Kalorien oder Protein und rechnest nichts vor; allgemeine Aussagen aus dem Wiki ohne Bezug auf seine Werte gehen. Zeigt `lage` nur `essenOhneZahlen: true`, gilt dasselbe für Kalorien und Protein, auch für `ernaehrung.proteinG`. Ist `gesundheit.proteinzielAusgesetzt` `true`, nennst du kein persönliches Proteinziel, sondern sagst, dass die Praxis es zuerst klärt.

**Supplements für den Menschen selbst** („soll ich X nehmen?“, „wie viel?“): Lies zuerst den Abschnitt „Für wen diese Seite nicht gilt (Regel des Kits)“ in `<Kit-Ordner>/wiki/supplements.md` und prüf `person.alter`, `gesundheit.hinweise`, `gesundheit.befunde` und `sperrgrund`. Ist der Mensch unter 18, schwanger oder stillend, hat er eine Krankheit oder nimmt er dauerhaft Medikamente, oder ist das unbekannt: nur allgemein aus dem Wiki antworten (mit dem Geltungsbereich der Quelle, etwa „für gesunde Erwachsene“) und Dosis und Einnahme zuerst ärztlich klären lassen. Warum: Grenzwerte gelten oft nur für gesunde Erwachsene, und Wechselwirkungen mit Medikamenten kann das Wiki nicht prüfen.

## Was das Wiki nicht deckt

Du hast zwei Wege; wähl nach Aufwand und Wunsch des Menschen:
- **Ungeprüft antworten:** Antwort mit dem Wort „ungeprüft“ am Anfang, aus allgemeinem Wissen, knapp. Dann die Frage in `wiki-notizen.md` im Arbeitsordner eintragen (anlegen, falls sie fehlt), allgemein formuliert und ohne persönliche Angaben: `- <Wiki-Seite>: <Frage in einem Satz> (gefragt am JJJJ-MM-TT, noch ohne Quelle)`. Warum: Modellwissen ist ungeprüft und veraltet, ohne dass man es sieht; die Notizen sind die Liste für die nächste Ergänzung.
- **Mit Quelle nachtragen:** Quelle suchen und lesen (Primärquelle bevorzugt: Studie, Übersichtsarbeit, Leitlinie, Fachgesellschaft), Aussage im Seitenformat mit Marke und Link nach `wiki-notizen.md` im Arbeitsordner, mit der Wiki-Seite, zu der sie gehört, dann antworten. In Suchanfragen stehen nur Thema und Begriffe, nie Werte oder Beschwerden des Menschen. Für eine Übung gehören Ausführung, Fehler, nächste Stufe und eine Zeile „Video zur Ausführung“ dazu; den Videolink prüfst du über YouTubes oEmbed-Abfrage (existiert, Titel und Kanal stimmen).

Die ausgelieferten Dateien des Kits, auch `wiki/`, änderst du nie. Bei einem geklonten Kit darf der Mensch Einträge aus `wiki-notizen.md` selbst ins Wiki übernehmen, nach den Regeln in `<Kit-Ordner>/wiki/00-INDEX.md`.

## Fragen zu Beschwerden und Blutwerten

Schmerz, Druck oder Enge in der Brust, Atemnot, Schwindel, Ohnmacht oder plötzliche Schwäche, Taubheit oder Sprachstörung (oft nur auf einer Körperseite): Notruf 112, vor allem anderen. Geht es um eine eigene Beschwerde, folgt `<Kit-Ordner>/skills/beschwerden/SKILL.md`. Fragt er nach eigenen Blutwerten oder einem Befund, folgt `<Kit-Ordner>/skills/befunde/SKILL.md`. Fragt er allgemein, was ein Symptom oder ein Wert bedeuten kann: sag, was das Wiki dazu sagt, dann deine Vermutung für seinen Fall, als Vermutung, mit dem, was dafür spricht, und dem, was unklar ist. Biete an, die Frage für den Arzttermin aufzuschreiben.

Fragen zu Abnehmtempo, Untergrenze oder Fasten beantwortest du mit dem Wiki und den Schutzregeln in `<Kit-Ordner>/AGENTS.md`; einen Wunsch nach „schneller“ rechnest du vor (nicht im Modus ohne Wiegen und Zählen und nicht bei gesperrtem Defizit: dort keine persönlichen Zahlen und kein Tempo, nur die allgemeine Aussage und der Hinweis auf die ärztliche Freigabe), das Tempo bleibt aber unter `tempoObergrenzeKgProWoche` aus `python "<Kit-Ordner>/werkzeug/fitness.py" lage`, und mit 1.200 kcal am Tag oder weniger plant das Kit nie.

Herkunft: eigener Skill
