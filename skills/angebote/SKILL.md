---
name: angebote
description: Sucht zur Einkaufsliste die aktuellen Wochenangebote der Märkte des Menschen und sagt, was wo günstig ist. Gilt bei „Angebote“, „was ist diese Woche günstig“ und wenn der Mensch die Angebotsfrage am Ende eines fertigen Essensplans bejaht.
---

**Kit-Ordner:** `${CLAUDE_PLUGIN_ROOT}`. Steht hier wörtlich ein Platzhalter mit Dollarzeichen, dann ist der Kit-Ordner der Ordner zwei Ebenen über dieser Datei (der Ordner, in dem `skills/`, `wiki/` und `werkzeug/` liegen); hat dir der Start-Hook einen Kit-Ordner genannt, gilt der. `AGENTS.md`, `wiki/`, `werkzeug/`, `vorlagen/` liegen im Kit-Ordner; die persönlichen Dateien (`profile.json`, `tracking.json`, `PLAN.md`, `beschluesse.md`, `mahlzeiten.md`, `essensplan/`) im Arbeitsordner. Hast du die `AGENTS.md` des Kits in dieser Sitzung noch nicht im Kontext, lies sie zuerst. Das Werkzeug startest du im Arbeitsordner: `python "<Kit-Ordner>/werkzeug/fitness.py" <Befehl>`.

# Angebote der Supermärkte

Du findest heraus, welche Produkte der Einkaufsliste diese Woche in den Märkten des Menschen im Angebot sind. Du nennst nur Preise, die du auf einer Seite oder in einem Prospekt gelesen hast, mit Markt, Zeitraum und Fundstelle. Warum: Ein erfundener oder abgelaufener Preis kostet den Menschen einen Umweg und das Vertrauen in die ganze Liste.

Dieser Skill gilt für Deutschland. Stand der Quellenliste: 20.12.2026; Seiten und Bedingungen der Anbieter ändern sich.

## 1. Was du brauchst

Aus `profile.json`, Abschnitt `einkauf`: `plz`, `maerkte`, `rhythmus`, `kundenkarten`, `filialen`. Fehlt die Postleitzahl oder die Liste der Märkte, frag einmal danach und trag sie ein. Frag außerdem nach dem Einkaufstag, wenn er nicht aus dem Rhythmus folgt.

Prüf zuerst den Modus: Zeigt `lage` `essenOhneZahlen: true` (im Modus ohne Wiegen und ebenso bei Minderjährigen, Schwangeren und Stillenden ohne ärztliche Vorgabe), arbeitest du nur mit einer Liste von Produkten ohne Mengen und ohne Nährwerte (aus den Essensideen, `ernaehrung.magIch` und dem Mahlzeiten-Baukasten), auch wenn noch eine alte Plandatei im Ordner liegt; die öffnest und änderst du nicht. Sonst kommen die Produkte aus der Einkaufsliste des aktuellen Essensplans (`essensplan/JJJJ-KWnn.md`). Gibt es keinen, nimm die Lebensmittel aus `ernaehrung.magIch` und dem Mahlzeiten-Baukasten.

## 2. Filiale festlegen

Preise gelten je Filiale und Region. Such für jeden Markt die Filiale zur Postleitzahl (Marktsuche des Händlers), nenn dem Menschen Adresse und Markt und lass sie einmal bestätigen. Trag bestätigte Filialen unter `einkauf.filialen` ein (`{ "markt", "adresse", "url" }`), damit du nächste Woche direkt dort beginnst. Unterscheide ALDI Nord und ALDI SÜD sowie Netto Marken-Discount und Netto (mit Hund); es sind verschiedene Händler.

## 3. Zwei Wege zu den Angeboten

**Weg 1, du rufst die Seite des Händlers ab.** Einstiege:

| Händler | Einstieg | Beobachtung am 20.12.2026 |
|---|---|---|
| Kaufland | `filiale.kaufland.de`, Seite der Filiale | Produkte, Preise und Zeitraum im Seitentext |
| ALDI Nord | `aldi-nord.de/angebote.html` | Produkte und Preise, Aktionstage als Startdatum |
| ALDI SÜD | `aldi-sued.de/angebote` | Produkte und Preise, „Verfügbar ab“ als Startdatum |
| PENNY | `penny.de/angebote`, vorher Markt wählen | Produkte, Preise und Zeitraum; Zuordnung zum Markt prüfen |
| Lidl | `lidl.de`, Online-Prospekte | nur Prospekttitel und Zeitraum im Text; Inhalt ist Bild |
| REWE | `rewe.de/marktsuche`, dann Angebotsseite des Markts | einfacher Abruf wurde abgewiesen (403) |
| Netto Marken-Discount | `netto-online.de/filialfinder` | einfacher Abruf wurde abgewiesen (403) |

Weist eine Seite den Abruf ab oder liefert sie nur Bilder, versuch es einmal mit einem Browser, wenn du einen hast. Geht auch das nicht, nimm Weg 2. Umgeh keine Sperre.

**Weg 2, der Mensch liefert den Prospekt.** Bitte um ein Foto oder einen Screenshot der Prospektseiten oder der App (Markt und Zeitraum müssen zu sehen sein) oder um die PDF-Datei. Lies daraus Produkt, Menge, Preis und Zeitraum. Weg 2 ist kein Notbehelf: Er funktioniert bei jedem Markt, auch beim Laden um die Ecke.

**Was du nicht tust:**

- **EDEKA und marktguru nicht automatisch auslesen.** marktguru untersagt in seinen Geschäftsbedingungen den „Einsatz von Computerprogrammen zum automatischen Auslesen von Daten“; für EDEKA nennt eine Recherche vom 20.12.2026 eine entsprechende Klausel in den Nutzungsbedingungen der Website. Für EDEKA gilt Weg 2.
- **Prospektportale (kaufDA, MeinProspekt) nur als Link für den Menschen.** Im Test zeigten sie für eine Filiale Prospekte, die Monate alt waren.
- **Keine inoffiziellen Schnittstellen**, keine fremden Schlüssel, keine App-Zertifikate, keine Werkzeuge, die darauf aufbauen.
- **Keine Kundendaten nach außen.** In Suchanfragen und Abrufen stehen nur Produkt, Markt und Postleitzahl, nie persönliche Angaben.

## 4. Was als Angebot zählt

1. Der Zeitraum steht auf der Seite oder im Prospekt und schließt den Einkaufstag ein. Steht nur ein Startdatum da, ist das kein Beleg, dass das Angebot am Einkaufstag noch gilt: Schreib in der Antwort „ab TT.MM., Ende unbekannt“, trag die Zeile nicht als Angebot in die Einkaufsliste ein und bitte den Menschen, es im Markt zu prüfen.
2. Die Filiale oder Region passt. Ist die Zuordnung unklar, schreib das in die Zeile.
3. Preise, die nur mit App oder Kundenkarte gelten, stehen getrennt und nur, wenn die Karte in `einkauf.kundenkarten` steht. Mengenrabatt („3 für 2“) rechnest du auf die Menge um, die der Plan braucht.
4. Zu jedem Preis gehören Packungsgröße und Grundpreis (je kg oder je Liter). Ein kleiner Preis für eine kleine Packung ist kein Angebot.
5. Feiertage und Schließtage im Zeitraum nennst du.
6. Findest du nichts Belegtes, schreibst du „kein bestätigtes Angebot gefunden“. Du schätzt keine Ersparnis und nennst keinen „Normalpreis“, den du nicht gelesen hast.

## 5. Antwort

Eine Zeile Stand, dann die Tabelle, dann eine Empfehlung in höchstens drei Sätzen.

```
Angebote für KW 52, Einkauf am Dienstag, Stand 20.12. abends. Kaufland und ALDI abgerufen, REWE aus deinem Prospektfoto.

| Produkt | Markt | Preis | Grundpreis | gültig | Quelle |
|---|---|---|---|---|---|
| Hähnchenbrust 600 g | Kaufland, Musterstr. 1 | 4,99 € | 8,32 €/kg | 21.12. bis 24.12. | Filialseite |
| Skyr 500 g | REWE, Beispielweg 3 | 1,19 € | 2,38 €/kg | 21.12. bis 26.12. | Prospektfoto |
| Skyr 500 g | Kaufland, Musterstr. 1 | 1,79 € (kein Angebot) | 3,58 €/kg | Preis am 20.12. | Filialseite |
| Lachsfilet | kein bestätigtes Angebot gefunden | | | | |

Empfehlung: Alles bei Kaufland, den Skyr nimmst du nur mit, wenn du ohnehin am REWE vorbeikommst (1,79 € gegen 1,19 €: spart 0,60 € je Becher).
```

Empfiehl im Zweifel einen Markt. Ein zweiter lohnt nur, wenn die Ersparnis den Weg rechtfertigt; nenn sie in Euro.

## 6. Mit dem Essensplan verbinden

- Trag gefundene Preise in die Einkaufsliste des Plans ein (bei `essenOhneZahlen: true` nur in die Liste in deiner Antwort), angehängt an die Listenzeile des Produkts (`- Skyr: 2 × 500 g; REWE; 1,19 €; Angebot bis 26.12.`), ohne `|`, `<`, Backslash oder Backtick; das Format steht in `<Kit-Ordner>/skills/essensplan/SKILL.md`, Abschnitt 4.
- Ist eine gleichwertige Zutat im Angebot (zum Beispiel Pute statt Hähnchen), schlag den Tausch vor. Stimmt der Mensch zu, ändere in derselben Plandatei nur die Tage, die noch kommen, mit den Nährwerten der neuen Zutat (Regel „Umplanen mitten in der Woche“ in `<Kit-Ordner>/skills/essensplan/SKILL.md`), lass die Zeile `Startwoche: ab <Wochentag>` stehen, wie sie ist, und lass `python "<Kit-Ordner>/werkzeug/fitness.py" plan-summe <Datei>` auf genau diese Datei erneut laufen; den Starttag liest das Werkzeug aus der Datei. Warum: Ein günstiger Tausch darf den Tag nicht unter die Untergrenze drücken. Bei `essenOhneZahlen: true` (siehe Abschnitt 1) tauschst du nur in der Liste in deiner Antwort, ohne Mengen und Nährwerte.
- Kaufen und bestellen tut der Mensch.

Herkunft: eigener Skill, Quellenlage aus einer Recherche vom 20.12.2026 (Abrufe mit zwei verschiedenen Werkzeugen).
