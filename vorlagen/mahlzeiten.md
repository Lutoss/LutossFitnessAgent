# Mahlzeiten-Baukasten

Bausteine, aus denen der Skill `essensplan` die Tagespläne zusammensetzt. **Die Bausteine unten sind Beispiele** mit groben Richtwerten. Der Mensch ersetzt sie durch seine eigenen Lebensmittel; beim Start des Essensplans legt die KI dafür eine Kopie als `mahlzeiten.md` im Arbeitsordner an und pflegt nur diese.

Die Richtwerte dienen zum Zusammenstellen, nicht zum Rechnen: Jeder Tag im Essensplan wird aus den Kalorien und dem Protein seiner einzelnen Zutaten gerechnet (Etikett, Angabe des Menschen, Open Food Facts, sonst „geschätzt“) und mit `python "<Kit-Ordner>/werkzeug/fitness.py" plan-summe` nachgeprüft. Warum: Aus Richtwerten gebildete Tagessummen passen nicht verlässlich zu den echten Zutaten; so rutschen Tage unbemerkt unter die Untergrenze.

## Bausteine (Beispiele)

| # | Baustein | Inhalt (Richtwerte) | ~kcal | ~Protein |
|---|---|---|---|---|
| **H1** | Protein-Hauptgericht groß | 250 g Hähnchen, Pute, mageres Rind oder Lachs (roh gewogen) + 80 g Reis (roh) oder 400 g Kartoffeln (roh) + Gemüse + 1 EL Öl | 800-900 | 60-70 g |
| **H2** | Protein-Hauptgericht kompakt | wie H1, aber 200 g Fleisch oder Fisch (roh gewogen) + 60 g Reis (roh) oder 300 g Kartoffeln (roh), Gemüse satt | 600-700 | 50-55 g |
| **P1** | Linsen-Pasta-Teller | 100 g Rote-Linsen-Nudeln (roh) + Tomatensoße + 150 g Hähnchen (roh gewogen) oder 1 Dose Thunfisch + Gemüse | 700-800 | 55-65 g |
| **B1** | Protein-Bowl (TK) | 1 Tiefkühl-Bowl + 1 Dose Thunfisch oder 2 Eier dazu | 550-650 | 50-55 g |
| **Q1** | Quark-Block | 300 g Magerquark oder Skyr + 40 g Haferflocken + Obst + 15 g Nüsse | 500-550 | 40-45 g |
| **Q2** | Quark-Block leicht | 250 g Skyr oder Magerquark + Obst | 250-300 | 30-35 g |
| **E1** | Eier-Baustein | 3 Eier + Gemüse (Pfanne oder Heißluftfritteuse) | 300-350 | 20-25 g |
| **S** | Shake | 30-40 g Proteinpulver mit Wasser | 130-170 | 27-35 g |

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
