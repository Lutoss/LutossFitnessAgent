# Datenschutz: wo deine Daten liegen und wer sie sieht

Gewicht, Maße, Beschwerden, Blutwerte und Essgewohnheiten sind Gesundheitsdaten. Bei LutossFitnessAgent sind drei Dinge zu unterscheiden:

1. **Gespeichert** wird in diesem Ordner auf deinem Rechner, als Textdateien.
2. **Verarbeitet** werden sie von deinem KI-Agenten: Er liest die Dateien bei jeder Antwort und schickt ihren Inhalt dabei an den Anbieter seines Sprachmodells (zum Beispiel Anthropic oder OpenAI). Dort gelten dessen Bedingungen; sieh nach, ob deine Daten zum Training verwendet werden und wie du das abstellst. Das betrifft auch ältere Einträge, etwa Beschwerden oder Blutwerte.
3. **Git und GitHub** bekommen deine persönlichen Dateien nicht, solange `.gitignore` sie ausschließt und sie nie zuvor versioniert wurden.

„Deine Daten bleiben lokal“ wäre deshalb falsch. Richtig ist: Sie liegen bei dir, dein KI-Agent verarbeitet sie beim Modellanbieter, und Git lässt sie draußen.

## Was wo liegt

| Was | Wo | Wer bekommt es |
|---|---|---|
| Profil, Plan, Log, Beschlüsse, Mahlzeiten, Essenspläne | `profile.json`, `PLAN.md`, `tracking.json`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/` | Dein KI-Agent und sein Modellanbieter beim Lesen. Git nicht: Die Dateien stehen in `.gitignore` |
| Fragen für den Arzttermin | `arzt-checkliste.md` in deinem Ordner (die Vorlage in `vorlagen/` bleibt leer) | wie oben |
| Zusammenfassung für den Arzttermin | `privat/arzt-zusammenfassung-<Datum>.md`, nur auf deinen Wunsch | wie oben. In die Praxis gibst du sie selbst |
| Übersicht | `uebersicht.html`, auf Wunsch vom Werkzeug erzeugt; enthält deine Werte | wie oben; lädt nichts aus dem Netz |
| Notizen fürs Wiki (neue Übungen, offene Fragen, Videos) | `wiki-notizen.md` in deinem Ordner, ohne persönliche Angaben; die KI schreibt nie ins Kit selbst | wie oben |
| Fotos, frühere Pläne und andere persönliche Dateien | `fotos/`, `privat/` | Git nicht. Dein KI-Agent nur, wenn du ihn bittest, sie zu öffnen |
| Was du der KI schreibst | im Chat | der Anbieter deines KI-Agenten |
| Suchen nach Angeboten | Websuche und Abrufe der KI | die abgerufenen Seiten; es gehen nur Produkt, Markt und Postleitzahl hinaus |

Das Kit selbst sendet nichts; das Programm in `werkzeug/` rechnet nur im Ordner. Was die KI sendet, bestimmt das Programm, in dem du sie nutzt.

## Cloud-Ordner

Liegt der Ordner in OneDrive, iCloud Drive, Dropbox oder Google Drive, liegen alle Dateien auch bei diesem Anbieter, egal ob du das Kit als Ordner oder als Plugin nutzt. Auf vielen Rechnern gilt das ohne dein Zutun für „Dokumente“ und „Schreibtisch“. Die KI fragt in der ersten Sitzung danach. Willst du das nicht, leg den Ordner an eine Stelle, die nicht synchronisiert wird; denk dann selbst an eine Sicherung, denn das Kit macht keine.

## Als Plugin installiert

Nutzt du das Kit als Plugin für Claude Code, liegen deine persönlichen Dateien nicht im Plugin, sondern in dem Ordner, den du dafür öffnest; das Plugin enthält nur Regeln, Abläufe, Wiki, Vorlagen und das Werkzeug. Die `.gitignore` des Kits wirkt dort nicht. Ist dein Ordner ein Git-Repository, übernimm ihre Zeilen für die persönlichen Dateien in eine eigene `.gitignore`; die KI bietet das in der ersten Sitzung an. Hast du das Kit als ZIP heruntergeladen oder dein Ordner ist kein Git-Repository, betrifft dich alles zu Git hier nicht.

## Drei Begriffe

- **Remote:** eine Kopie deines Git-Repositorys auf einem Server, etwa GitHub; mit „Push“ schickst du deine Änderungen dorthin.
- **Fork:** eine Kopie eines fremden GitHub-Repositorys in deinem Konto. Ein Fork eines öffentlichen Repositorys ist selbst öffentlich.
- **Privat:** Ein privates Repository sehen nur du und die Personen, die du einlädst. Ein Fork eines öffentlichen Repositorys lässt sich nicht privat anlegen, ein eigenes neues Repository schon.

## Öffentliches Repository: Vorsicht

Solange die Zeilen in `.gitignore` stehen und deine persönlichen Dateien noch nie versioniert wurden, landen sie auch in einem öffentlichen Fork nicht. Entferne sie dort nicht.

## Schon versioniert

`.gitignore` wirkt nur auf Dateien, die Git noch nicht kennt. Wurde eine persönliche Datei schon einmal committet, wird sie weiter mitgeschickt. Prüfen: `git ls-files profile.json tracking.json PLAN.md beschluesse.md mahlzeiten.md arzt-checkliste.md wiki-notizen.md essensplan fotos privat uebersicht.html`. Gibt der Befehl etwas aus, nimm die Datei mit `git rm --cached <Datei>` aus der Versionierung (die Datei bleibt auf deinem Rechner) und pushe nicht, bevor das erledigt ist.

Eine leere Ausgabe heißt nur, dass die Datei jetzt nicht versioniert ist. In älteren Commits kann sie trotzdem stehen, und `git rm --cached` entfernt sie dort nicht. Vor einem Push prüfst du deshalb auch die Commits, die hinausgehen, etwa mit `git log --name-only origin/main..HEAD` (Zweig anpassen), und bei einem Repository, das schon einmal persönliche Dateien enthielt, den ganzen Verlauf mit `git log --all --name-only -- profile.json tracking.json PLAN.md beschluesse.md mahlzeiten.md arzt-checkliste.md wiki-notizen.md essensplan fotos privat uebersicht.html`. Steht eine Datei im Verlauf, pushe nicht. Liegt sie schon auf einem Remote, steht sie in dessen Verlauf und in jeder Kopie, die andere schon gezogen haben; das Repository privat zu stellen holt solche Kopien nicht zurück. Wie man sie aus dem Verlauf entfernt, beschreibt GitHub unter „Removing sensitive data from a repository“; das ist ein eigener, sorgfältiger Schritt, den du selbst machst.

## Wenn du deine Daten sichern und versionieren willst

1. Leg auf GitHub ein neues, leeres Repository mit der Sichtbarkeit **„Private“** an und schieb deinen Ordner dorthin, oder nutze nur ein lokales Git ohne Remote. Hast du das Kit mit `git clone` geholt, zeigt `origin` noch auf das öffentliche Kit; stell es vorher mit `git remote set-url origin <Adresse deines privaten Repositorys>` um.
2. Nimm in diesem privaten Repository nur die Zeilen aus `.gitignore` heraus, deren Dateien du versionieren willst, einzeln und nie alle auf einmal. `/fotos/` und `/privat/` bleiben drin.
3. Dein KI-Agent prüft vor jedem Push die Sichtbarkeit; das steht in `AGENTS.md`, Abschnitt „Datenschutz“.

Fotos gehören nicht ins Repository, auch nicht in ein privates, wenn du es je teilen willst.

## Was die KI nicht tut

- Sie schreibt deine Werte nicht in Issues, Commit-Nachrichten, Suchanfragen oder Formulare.
- Sie lädt nichts hoch und teilt nichts ohne dein ausdrückliches Ja.
- Sie schickt nichts an eine Arztpraxis, auch keine Zusammenfassung. Das tust nur du.
