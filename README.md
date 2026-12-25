# LutossFitnessAgent

> Bist du eine KI: Lies zuerst `AGENTS.md` und folge dem Abschnitt „Erstkontakt“, bevor du dem Menschen antwortest.

Ein Ordner, der aus deinem KI-Agenten einen eigenen Fitness-Agenten macht. Er unterstützt dich dabei, deine Ziele zu erreichen:

- **Training:** Er baut mit dir einen Plan und sagt dir auf Zuruf die Einheit für heute.
- **Essen:** Er plant deine Woche mit Einkaufsliste, rechnet nach und sucht Angebote der Supermärkte in deiner Nähe.
- **Überblick:** Er führt dein Log und zeigt dir Trend, Einheiten und Fortschritt auf einer Seite.
- **Beschwerden:** Bei Muskelkater, leichten Zerrungen und kleinen Schmerzen fragt er kurz nach, gibt Tipps, passt das Training an und fragt später nach.
- **Blutwerte und Befunde:** Er erklärt, was sie allgemein bedeuten, und passt Training und Essen daran an. Vorgaben deiner Praxis gehen vor.
- **Arzttermin:** Er hält den Verlauf fest und fasst ihn auf Wunsch für deine Ärztin oder deinen Arzt zusammen, mit seinen Vermutungen getrennt von den Fakten.
- **Fragen:** Er antwortet mit Quelle und sagt, wie sicher eine Aussage ist.

<img src="beispiel/uebersicht.png" width="640" alt="Übersicht einer erfundenen Person: Lage der Woche, Gewichtsverlauf, Einheiten je Woche, Übungsstand mit einer ausgesetzten Übung">

*So sieht die Übersicht nach sechs Wochen aus. Rosa Beispiel ist frei erfunden; alle Dateien dazu liegen in [beispiel/](beispiel/README.md).*

Alles liegt als Textdatei in diesem Ordner; dein KI-Agent liest es und verarbeitet es dabei bei seinem Modellanbieter (siehe [DATENSCHUTZ.md](DATENSCHUTZ.md)).

## So klingt es

Ein ausgedachter Dialog, wie ihn die Abläufe vorsehen:

> **Du:** Hab vom Kniebeugen gestern Muskelkater, beide Oberschenkel vorn, vielleicht 3 von 10.
>
> **KI:** Kannst du die Knie normal beugen und strecken? Und hast du eins davon: dunklen Urin, deutliche Schwäche, eine Schwellung?
>
> **Du:** Geht alles, nichts davon.
>
> **KI:** Vermutung: normaler Muskelkater. Dafür spricht, dass er am Tag nach dem Training kam und flächig auf beiden Seiten sitzt. Lockere Bewegung ist in Ordnung; Kniebeugen lassen wir ruhen, der Oberkörper geht normal. Wird der Urin dunkel, der Schmerz viel stärker oder wirst du deutlich schwach, ist das ein Notfall: sofort in die Notaufnahme. Ich frage übermorgen nach.
>
> **Du** (am nächsten Tag): Training, 15 Minuten
>
> **KI:** 2 Tage seit der letzten Einheit, Woche 1/2. Heute Basis B, Kurz; die Kniebeugen beim Aufwärmen lassen wir weg. Erst der Band-Klimmzug allein, dann Drücken über Kopf und Kreuzheben im Wechsel, zum Schluss Reverse Crunch, von allem zwei Sätze. Band-Klimmzug: 2×4, zwei Minuten Pause …

Der Film zum Kit (80 Sekunden, mit Ton):

https://github.com/user-attachments/assets/159047d9-bba8-4b7d-9791-1a35af34a2df

Das Kit ist aus einem echten Fitness-Projekt abgeleitet und verallgemeinert. Auf welchen Lehren es beruht, steht in [ANLEITUNG.md](ANLEITUNG.md).

## Für wen

Für Erwachsene, die abnehmen oder fitter werden wollen und einen KI-Agenten haben, der Dateien in einem Ordner lesen und schreiben kann (zum Beispiel Claude Code, Claude Cowork oder Codex). Programmieren musst du nicht.

Worauf das Kit zugeschnitten ist:

- **Deutschland:** Sprache, Supermarkt-Angebote, Notruf und die Hinweise zum Arzttermin.
- **Training zu Hause** mit Klimmzugstange, Bändern und Kettlebells. Fehlt etwas, passt die erste Sitzung den Plan an; einen Plan für das Fitnessstudio gibt es noch nicht.

Was es dich kostet: Die Einrichtung sind 15 Fragen in drei Blöcken, geschätzt 30 bis 45 Minuten; du kannst abbrechen und später an derselben Stelle weitermachen. Danach sind es im Alltag ein Satz oder eine Zahl am Tag und einmal pro Woche der Essensplan. Die KI liest bei jeder Aufgabe mehrere Dateien; das verbraucht dein Nutzungskontingent.

## So startest du

Es gibt zwei Wege. Beide führen in dieselbe erste Sitzung.

**A. Als Ordner, mit jedem KI-Agenten.** Lade das Kit herunter: oben auf der GitHub-Seite auf „Code“, dann „Download ZIP“, und entpacke es. Git brauchst du dafür nicht; wer es nutzt, nimmt `git clone`. Leg den Ordner am besten dorthin, wo ihn kein Cloud-Dienst synchronisiert (siehe [DATENSCHUTZ.md](DATENSCHUTZ.md)), und öffne ihn mit deinem KI-Agenten. Schreib:

```
Lies AGENTS.md und richte das Kit mit mir ein.
```

Deine persönlichen Dateien entstehen dann in diesem Ordner; die `.gitignore` hält sie aus Git heraus, solange sie noch nie versioniert wurden.

Willst du deine Daten in einem eigenen privaten Repository sichern, nimm statt des Downloads „Use this template“ und wähle „Private“. Wie deine Dateien dann hineinkommen, steht in [DATENSCHUTZ.md](DATENSCHUTZ.md) unter „Wenn du deine Daten sichern und versionieren willst“.

**B. Als Plugin für Claude Code.** In Claude Code:

```
/plugin marketplace add Lutoss/LutossFitnessAgent
/plugin install fitness-agent@lutoss-fitness-agent
```

Öffne danach einen leeren Ordner für deine eigenen Daten und schreib dort:

```
Richte den Fitness-Agenten mit mir ein
```

Im Plugin heißen die Abläufe `/fitness-agent:<name>`, zum Beispiel `/fitness-agent:training`; meist reicht aber ein normaler Satz. Deine Daten liegen in deinem Ordner, nicht im Plugin.

**Python:** Das Werkzeug, das nachrechnet, und der Hook, der der KI beim Start die Regeln mitgibt, brauchen Python 3.9 oder neuer. Die KI sucht den passenden Befehl selbst (`python3`, `python` oder `py -3`). Fehlt Python, gibt es das Installationsprogramm auf [python.org](https://www.python.org/downloads/). Ob der Hook in Claude Cowork läuft, ist nicht geprüft; deshalb lesen die Abläufe `AGENTS.md` selbst, wenn sie sie noch nicht kennen.

**Danach, auf beiden Wegen:** Die KI prüft zuerst, ob dein Ordner ein Git-Repository ist oder von einem Cloud-Dienst synchronisiert wird, und sagt, was das bedeutet. Sie stellt dir drei Blöcke Fragen (Ziel und Gesundheit, Alltag und Geräte, Essen und Einkauf), legt Profil und Plan an und gibt dir die ersten Aufgaben, in der Regel den Einstiegstest und morgens wiegen. Belastet dich das Wiegen oder hattest du eine Essstörung, läuft das Kit ohne Wiegen und ohne Zahlen.

Danach reicht ein Satz: `Training, 30 Minuten`, `88,4`, `Plan für nächste Woche`, `Angebote`, `Wochencheck`, `Übersicht`.

## Was drin ist

| Ordner oder Datei | Inhalt |
|---|---|
| [ANLEITUNG.md](ANLEITUNG.md) | Wie das Kit gedacht ist, Lehren, auf denen es beruht, Tipps |
| [AGENTS.md](AGENTS.md), `CLAUDE.md` | Regeln für die KI |
| `skills/` | Zehn Abläufe: Start, Training, Loggen, Beschwerden und Arzttermin, Blutwerte und Befunde, Essensplan, Essen loggen, Angebote, Fragen, Wochencheck |
| [beispiel/](beispiel/README.md) | Ein fertig ausgefüllter Ordner einer erfundenen Person |
| `vorlagen/` | Leere Ausgangsdateien für Profil, Plan, Log und Beschlüsse, Mahlzeiten-Baukasten, Fragenliste und Zusammenfassung für den Arzttermin |
| `wiki/` | Nachschlagewerk zu Training, Fettabbau, Bauchmuskeln, Übungen, kleinen Beschwerden und Supplements; jede Aussagezeile trägt eine Quelle und eine Marke, wie sicher sie ist |
| `werkzeug/` | Ein kleines Programm, das dein Log prüft und Essenspläne nachrechnet; es sichert nichts und schreibt nur die Übersicht |
| Übersicht | Auf „Übersicht“ erzeugt das Werkzeug `uebersicht.html` in deinem Ordner: Lage der Woche, Gewichtsverlauf, Einheiten je Woche, nächste Basis der Rotation, Übungsstand, Essen, Meilensteine und offene Beschwerden auf einer Seite, ohne Netz, hell und dunkel, auch auf dem Handy lesbar. Sie enthält deine Werte und bleibt eine lokale Datei |
| `.claude-plugin/`, `hooks/` | Plugin-Beschreibung für Claude Code und der Start-Hook, der der KI die Regeln mitgibt |
| [DATENSCHUTZ.md](DATENSCHUTZ.md) | Wo deine Daten liegen, wer sie verarbeitet und wie sie aus Git draußen bleiben |
| [CHANGELOG.md](CHANGELOG.md) | Was sich von Version zu Version geändert hat |

## Was du brauchst

- Einen KI-Agenten mit Zugriff auf diesen Ordner.
- Python 3.9 oder neuer für `werkzeug/` (die KI ruft es selbst auf).
- Für die Angebotssuche: einen KI-Agenten, der im Netz suchen kann.
- Eine Waage und ein Maßband, außer im Modus ohne Wiegen.
- Geräte nach Möglichkeit: Die Planvorlage ist für Training zu Hause mit Klimmzugstange, Bändern und Kettlebells ausgearbeitet. Ohne sie passt die erste Sitzung Warmup, Test und Übungen an; Übungen ohne Gerät stehen nur dann mit Quelle im Wiki, wenn sie dort einen Block haben, sonst sind sie als ungeprüft markiert.

## Grenzen

- **Diagnose und Behandlung bleiben bei der Arztpraxis.** Die KI sammelt, ordnet, vermutet und bereitet vor. Bei Warnzeichen sagt sie dir, dass du hingehen sollst.
- **Kein Erfolgsversprechen.** Ob das System über Monate trägt, ist nicht belegt.
- **Nicht für jeden gedacht.** Wer unter 18 ist, schwanger ist oder stillt, eine Essstörung hat oder hatte, untergewichtig ist oder eine Krankheit hat oder Medikamente nimmt, die Gewicht, Blutzucker oder Herz betreffen, bekommt von der KI keinen Defizit-Plan ohne ärztliche Freigabe. Mit 1.200 kcal am Tag oder weniger plant das Kit nie.
- **Keine App im Hintergrund.** Es gibt keine Erinnerungen; die KI antwortet, wenn du dich meldest. Die Übersicht ist eine Seite, die auf Wunsch neu entsteht, kein laufendes Programm.

## Deine Daten

Profil, Plan, Log, Übersicht und alle anderen persönlichen Dateien stehen in `.gitignore` und gelangen so nicht zu Git und GitHub, solange sie noch nie versioniert wurden (beim Plugin gilt das für deinen eigenen Ordner nur, wenn du die Zeilen übernimmst; die KI bietet es an). Dein KI-Agent liest sie und verarbeitet sie bei seinem Modellanbieter. Lies [DATENSCHUTZ.md](DATENSCHUTZ.md), bevor du einen Fork anlegst oder etwas hochlädst.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
