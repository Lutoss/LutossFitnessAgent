# Wiki: Gesundheit, Training, Essen

Stand: 2026-12-22. Nachschlagewerk für den Menschen und die KI dieses Kits. Hier steht allgemeines Wissen mit Quelle. Persönliche Werte, Befunde und Entscheidungen stehen in `tracking.json`, `profile.json` und `beschluesse.md`.

## Seiten

| Seite | Beantwortet |
|---|---|
| [training-grundlagen.md](training-grundlagen.md) | Wie viel Krafttraining braucht Muskelaufbau mindestens, und wie steigert man es? |
| [bauchmuskeln.md](bauchmuskeln.md) | Was macht Bauchmuskeln sichtbar, und was begrenzt das nach starkem Gewichtsverlust? (Körperfettwerte bisher nur für Männer belegt) |
| [uebungen.md](uebungen.md) | Wie führt man die Übungen der Planvorlage aus, was sind typische Fehler, wie geht die nächste Stufe? |
| [fettabbau-und-protein.md](fettabbau-und-protein.md) | Wie schnell abnehmen, ohne Muskeln zu verlieren, wie viel Protein braucht es dafür, wie schätzt man den Erhaltungsbedarf, und wo liegen die Grenzen des Kits? |
| [supplements.md](supplements.md) | Was ist zu häufig genommenen Supplements belegt, in welcher Dosis, mit welchen Grenzen? |
| [kleine-beschwerden.md](kleine-beschwerden.md) | Was hilft bei Muskelkater, einer leichten Zerrung und kleinen Schmerzen, wie passt man das Training an, und ab wann ist ein Arztbesuch sinnvoll? |
| [befunde-und-blutwerte.md](befunde-und-blutwerte.md) | Was können Blutwerte und bekannte Gesundheitsprobleme für Training, Essen und Supplements heißen, und was gehört in die Praxis? |

## Seitenformat

```
# <Titel>
Stand: JJJJ-MM-TT · prüfen bis: JJJJ-MM-TT · beantwortet: <Frage in einem Satz>

(optional) **Für wen diese Seite nicht gilt:** <ein Absatz>

## Kurz
Drei bis sechs Sätze: was daraus für einen Trainings- oder Essensplan folgt.

## Aussagen
### <Zwischenüberschrift>
**<Übungsname>**: <beteiligte Muskeln>
- <Aussage.> `[Marke]` [Quelle](https://…)

## Offen
- <Was die Quellen nicht klären.>
```

## Was belegt ist und was Orientierung

- **Jede Zeile im Abschnitt „Aussagen“, die mit einem Spiegelstrich beginnt, trägt genau eine Marke und mindestens einen Quellenlink.** Das ist die Aussagezeile; nur sie zählt als belegte Aussage.
- Eine Aussagezeile darf mehrere eng zusammengehörige Angaben aus derselben Quelle bündeln (z. B. Ausgangsposition und Bewegung, oder Fehler und nächste Stufe einer Übung).
- Die Kurzfassung fasst die Aussagezeilen der Seite zusammen und trägt selbst keine Marken. Zwischenüberschriften und die Muskelangaben in den Kopfzeilen der Übungsblöcke dienen der Orientierung und sind keine Aussagezeilen.
- **Regeln des Kits** sind Festlegungen dieses Kits, keine Aussagen einer Quelle. Sie beginnen mit „Regel des Kits:“, tragen die Marke `[Einschätzung]` und verlinken die Quellen, auf die sie sich stützen.

## Marken

- `[geprüft]`: Eine Primärquelle (Studie, Übersichtsarbeit, Leitlinie, Behörde, Fachgesellschaft), beim Schreiben gelesen, stützt die Aussage wörtlich.
- `[eine Quelle]`: Eine einzelne Quelle aus zweiter Hand (Fachartikel, Lehrbuchseite, Trainerverband).
- `[Einschätzung]`: Schluss über mehrere Quellen oder verbreitete Trainingspraxis ohne direkte Studie.
- `[umstritten]`: Quellen widersprechen sich; beide Seiten nennen.

## Regeln

- Jede Aussagezeile stützt sich auf eine Quelle, die beim Schreiben gelesen wurde, und verlinkt sie. Warum: Modellwissen ist ungeprüft und veraltet, ohne dass man es sieht.
- Eine Seite beantwortet eine Frage und bleibt unter 150 Zeilen; wird sie länger, entsteht eine zweite Seite. Ausnahme: `uebungen.md` ist ein Katalog mit einem Block je Übung und darf mitwachsen.
- Jeder Übungsblock endet mit einer Zeile „Video zur Ausführung“; fehlt ein passendes geprüftes Video, steht das unter „Offen“. Hinweisblöcke zum Gerät (z. B. Stange befestigen) haben kein Video. Jeder Videolink ist über YouTubes oEmbed-Abfrage geprüft. Diese Prüfung belegt nur, dass das Video existiert und Titel und Kanal zur Angabe passen; sie belegt nicht, dass das Video genau die angesagte Variante oder eine saubere Ausführung zeigt. Die Videos selbst hat niemand inhaltlich geprüft.
- Das Wiki beschreibt, ordnet ein und gibt Tipps bei kleinen Beschwerden, soweit eine gelesene Quelle sie trägt. Eine Diagnose, ein Medikament und die Behandlung einer Verletzung oder Krankheit sind Sache der Ärztin oder des Arztes.
- Was das Wiki nicht beantworten kann, kommt in den Abschnitt „Offen“ der Seite. Im laufenden Betrieb schreibt der Agent nicht ins Wiki: Neue Übungen, offene Fragen und nachgetragene Videos notiert er ohne persönliche Angaben in `wiki-notizen.md` im Arbeitsordner (von Git ausgeschlossen); der Mensch kann sie im eigenen geklonten Ordner von dort ins Wiki übernehmen.
- Neue Seite: Zeile in der Tabelle oben ergänzen. Seiten mit abgelaufenem „prüfen bis“ gelten als unzuverlässig, bis sie aufgefrischt sind.
