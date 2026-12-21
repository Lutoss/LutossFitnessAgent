# LutossFitnessAgent

> Bist du eine KI: Lies zuerst `AGENTS.md` und folge dem Abschnitt „Erstkontakt“, bevor du dem Menschen antwortest.

Ein Ordner, der aus deinem KI-Agenten einen eigenen Fitness-Agenten macht: Er baut mit dir einen Trainingsplan, sagt dir auf Zuruf die Einheit für heute, führt dein Log, plant dein Essen mit Einkaufsliste, sucht Angebote der Supermärkte in deiner Nähe und beantwortet Fragen mit Quelle. Alles liegt als Textdatei in diesem Ordner; dein KI-Agent liest es und verarbeitet es dabei bei seinem Modellanbieter (siehe [DATENSCHUTZ.md](DATENSCHUTZ.md)).

Der Film zum Kit (80 Sekunden, mit Ton):

https://github.com/user-attachments/assets/159047d9-bba8-4b7d-9791-1a35af34a2df

Das Kit ist aus einem echten Fitness-Projekt abgeleitet und verallgemeinert. Auf welchen Lehren es beruht, steht in [ANLEITUNG.md](ANLEITUNG.md).

## Für wen

Für Erwachsene, die abnehmen oder fitter werden wollen und schon mit einem KI-Agenten arbeiten, der Dateien in einem Ordner lesen und schreiben kann (zum Beispiel Claude Code, Claude Cowork oder Codex). Programmieren musst du nicht.

## So startest du

Es gibt zwei Wege. Beide führen in dieselbe erste Sitzung.

**A. Als Ordner, mit jedem KI-Agenten.** Lade dieses Repository herunter (als ZIP, mit `git clone` oder über „Use this template“) und öffne den Ordner mit deinem KI-Agenten. Schreib:

```
Lies AGENTS.md und richte das Kit mit mir ein.
```

Deine persönlichen Dateien entstehen dann in diesem Ordner; die `.gitignore` hält sie aus Git heraus, solange sie noch nie versioniert wurden.

**B. Als Plugin für Claude Code.** In Claude Code:

```
/plugin marketplace add Lutoss/LutossFitnessAgent
/plugin install fitness-agent@lutoss-fitness-agent
```

Öffne danach einen leeren Ordner für deine eigenen Daten und schreib dort:

```
Richte den Fitness-Agenten mit mir ein
```

Im Plugin heißen die Abläufe `/fitness-agent:<name>`, zum Beispiel `/fitness-agent:training`; meist reicht aber ein normaler Satz. Deine Daten liegen in deinem Ordner, nicht im Plugin. Ist dieser Ordner ein Git-Repository oder wird er von einem Cloud-Dienst synchronisiert, fragt die KI in der ersten Sitzung danach und erklärt, was das bedeutet.

Ehrlich dazu: Der Hook, der der KI beim Start die Regeln mitgibt, und das Werkzeug brauchen Python 3.9 oder neuer. Ob der Hook in Claude Cowork läuft, ist nicht geprüft; deshalb lesen die Abläufe `AGENTS.md` selbst, wenn sie sie noch nicht kennen.

**Danach, auf beiden Wegen:** Die KI stellt dir drei Blöcke Fragen (Ziel und Gesundheit, Alltag und Geräte, Essen und Einkauf), legt Profil und Plan an und gibt dir die ersten Aufgaben, in der Regel den Einstiegstest und morgens wiegen. Belastet dich das Wiegen oder hattest du eine Essstörung, läuft das Kit ohne Wiegen und ohne Zahlen.

Danach reicht ein Satz: `Training, 30 Minuten`, `88,4`, `Plan für nächste Woche`, `Angebote`, `Wochencheck`, `Übersicht`.

## Was drin ist

| Ordner oder Datei | Inhalt |
|---|---|
| [ANLEITUNG.md](ANLEITUNG.md) | Wie das Kit gedacht ist, Lehren, auf denen es beruht, Tipps |
| [AGENTS.md](AGENTS.md), `CLAUDE.md` | Regeln für die KI |
| `skills/` | Acht Abläufe: Start, Training, Loggen, Essensplan, Essen loggen, Angebote, Fragen, Wochencheck |
| `vorlagen/` | Leere Ausgangsdateien für Profil, Plan, Log und Beschlüsse, Mahlzeiten-Baukasten, Liste für den Arzttermin |
| `wiki/` | Nachschlagewerk zu Training, Fettabbau, Bauchmuskeln, Übungen und Supplements; jede Aussagezeile trägt eine Quelle und eine Marke, wie sicher sie ist |
| `werkzeug/` | Ein kleines Programm, das dein Log prüft und Essenspläne nachrechnet; es sichert nichts und schreibt nur die Übersicht |
| Übersicht | Auf „Übersicht“ erzeugt das Werkzeug `uebersicht.html` in deinem Ordner: Lage der Woche, Gewichtsverlauf, Einheiten je Woche, nächste Basis der Rotation, Übungsstand, Essen, Meilensteine und offene Beschwerden auf einer Seite, ohne Netz, hell und dunkel, auch auf dem Handy lesbar. Sie enthält deine Werte und bleibt eine lokale Datei |
| `.claude-plugin/`, `hooks/` | Plugin-Beschreibung für Claude Code und der Start-Hook, der der KI die Regeln mitgibt |
| [DATENSCHUTZ.md](DATENSCHUTZ.md) | Wo deine Daten liegen, wer sie verarbeitet und wie sie aus Git draußen bleiben |

## Was du brauchst

- Einen KI-Agenten mit Zugriff auf diesen Ordner.
- Python 3.9 oder neuer für `werkzeug/` (die KI ruft es selbst auf).
- Für die Angebotssuche: einen KI-Agenten, der im Netz suchen kann.
- Eine Waage und ein Maßband, außer im Modus ohne Wiegen.
- Geräte nach Möglichkeit: Die Planvorlage ist für Training zu Hause mit Klimmzugstange, Bändern und Kettlebells ausgearbeitet. Ohne sie passt die erste Sitzung Warmup, Test und Übungen an; Übungen ohne Gerät stehen nur dann mit Quelle im Wiki, wenn sie dort einen Block haben, sonst sind sie als ungeprüft markiert.

## Was es nicht ist

- **Keine medizinische Beratung.** Die KI stellt keine Diagnosen; mit Beschwerden und Blutwerten verweist sie an deine Ärztin oder deinen Arzt.
- **Kein Erfolgsversprechen.** Ob das System über Monate trägt, ist nicht belegt.
- **Nicht für jeden gedacht.** Wer unter 18 ist, schwanger ist oder stillt, eine Essstörung hat oder hatte, untergewichtig ist oder eine Krankheit hat oder Medikamente nimmt, die Gewicht, Blutzucker oder Herz betreffen, bekommt von der KI keinen Defizit-Plan ohne ärztliche Freigabe. Mit 1.200 kcal am Tag oder weniger plant das Kit nie.
- **Keine App im Hintergrund.** Es gibt keine Erinnerungen; die KI antwortet, wenn du dich meldest. Die Übersicht ist eine Seite, die auf Wunsch neu entsteht, kein laufendes Programm.

## Deine Daten

Profil, Plan, Log, Übersicht und alle anderen persönlichen Dateien stehen in `.gitignore` und gelangen so nicht zu Git und GitHub, solange sie noch nie versioniert wurden (beim Plugin gilt das für deinen eigenen Ordner nur, wenn du die Zeilen übernimmst; die KI bietet es an). Dein KI-Agent liest sie und verarbeitet sie bei seinem Modellanbieter. Lies [DATENSCHUTZ.md](DATENSCHUTZ.md), bevor du einen Fork anlegst oder etwas hochlädst.

## Lizenz

MIT, siehe [LICENSE](LICENSE).
