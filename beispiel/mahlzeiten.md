# Mahlzeiten-Baukasten

Bausteine, aus denen der Skill `essensplan` die Tagespläne zusammensetzt. Die Werte je Baustein sind gerundet.

Die Richtwerte dienen zum Zusammenstellen, nicht zum Rechnen: Jeder Tag im Essensplan wird aus den Kalorien und dem Protein seiner einzelnen Zutaten gerechnet (Etikett, Angabe des Menschen, Open Food Facts, sonst „geschätzt“) und mit `python "<Kit-Ordner>/werkzeug/fitness.py" plan-summe` nachgeprüft. Warum: Aus Richtwerten gebildete Tagessummen passen nicht verlässlich zu den echten Zutaten; so rutschen Tage unbemerkt unter die Untergrenze.

## Bausteine

| # | Baustein | Inhalt (Richtwerte) | ~kcal | ~Protein |
|---|---|---|---|---|
| **Q1** | Skyr-Frühstück | 250 g Skyr + 60 g Haferflocken + 150 g Beeren (TK) + 15 g Walnüsse | 550 | 39 g |
| **Q2** | Quark-Frühstück | 250 g Magerquark + 60 g Haferflocken + 120 g Banane + 15 g Walnüsse | 600 | 42 g |
| **H1** | Hähnchen-Reis | 180 g Hähnchenbrust + 75 g Basmati-Reis + 300 g Gemüse + 10 g Olivenöl | 630 | 52 g |
| **H2** | Linsensuppe mit Feta | 90 g Rote Linsen + 300 g Gemüse + 60 g Feta + 10 g Olivenöl | 630 | 36 g |
| **H3** | Lachs mit Kartoffeln | 150 g Lachsfilet + 350 g Kartoffeln + 250 g Gemüse | 640 | 41 g |
| **P1** | Linsen-Nudeln mit Thunfisch | 100 g Linsen-Nudeln + 250 g Passierte Tomaten + 130 g Thunfisch (Dose) + 150 g Gemüse | 600 | 63 g |
| **B1** | Brotzeit mit Ei | 120 g Vollkornbrot + 150 g Hüttenkäse + 120 g Eier + 200 g Gemüse | 630 | 45 g |

## Eigene Bausteine des Menschen

| # | Baustein | Inhalt | ~kcal | ~Protein | Quelle |
|---|---|---|---|---|---|
| | | | | | |

## Stellschrauben

- Größer oder kleiner wird über einzelne Bausteine gestellt (H1 ↔ H2, Q1 ↔ Q2, Öl und Nüsse), nicht über das Weglassen ganzer Mahlzeiten.
- Gemüse in mindestens einer Mahlzeit am Tag, großzügig: Volumen hilft gegen Hunger im Defizit.
- Die freiere Mahlzeit ersetzt einmal pro Woche ein Hauptgericht (Anzahl: `ernaehrung.freiereMahlzeitProWoche` in `profile.json`). Im Plan steht sie als eigene Zeile mit vorsichtig geschätzten Werten und zählt zur Tagessumme.
- Ergänzungen wie Q2 oder E1 runden einen Tag auf; als alleinige Mahlzeit sind sie zu klein.

Keine Tagespläne hier: Sie entstehen je Woche in `essensplan/`.
