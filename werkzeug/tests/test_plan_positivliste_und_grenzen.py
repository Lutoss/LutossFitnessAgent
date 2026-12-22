"""Regressionstests: Plandatei als Positivliste, Grenze je Datum, Übersicht im Schutz, Zählregel, Robustheit.

Die Fälle stammen aus der Abnahmeprüfung (Namen wie dort: sichtbar400, freiNB, pauseAktiv …); ihr Inhalt
steht hier im Test. Jeder Fall endete vorher mit Exit 0 und endet jetzt mit Exit 1 oder 2. Alle Testdaten
sind erfunden. Aufruf als Unterprozess wie ein Nutzer.
"""

import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from test_fitness import HEUTE, SCHLUSS_BEFUND, TAGE, VORLAGE, WERKZEUG, Ordner, ohne_nan, training, uebung

PLAN_NAME = ("Die Plandatei muss JJJJ-KWnn.md heißen (gültige Kalenderwoche, Jahr 2000 bis 2100), "
             "z. B. essensplan/2027-KW02.md.\n")
PAUSE_DEFEKT = ("phase.B.erhaltungspausen hat einen ungültigen Eintrag (von, bis oder Reihenfolge); "
                "bis zur Korrektur gilt jeder Tag als Erhaltung.")
KOPF = "| Zutat | Menge | kcal | Protein g | Quelle |\n|---|---|---|---|---|\n"
# Profil der Prüffälle: Untergrenze 1.700, Erhaltung 2.206, Ziel 1.800, Protein 120
ERNAEHRUNG = {"logModus": "voll", "untergrenzeKcal": 1700, "erhaltungKcalSchaetzung": 2206, "zielKcal": 1800,
              "proteinG": 120, "freiereMahlzeitProWoche": 1}
EINKAUF = "## Einkaufsliste\n\n- Testessen: 7 Teller\n"


def tabelle(zeilen, summe):
    text = KOPF + "".join("| " + " | ".join(z) + " |\n" for z in zeilen)
    return text + f"| **Summe** | | {summe[0]} | {summe[1]} | |\n"


def tag_text(kopf, zeilen=None, summe=("1.800", "20")):
    zeilen = zeilen or [("Mittag: Test", "1 Teller", "1.000", "10", "Etikett"),
                        ("Abend: Test", "1 Teller", "800", "10", "Etikett")]
    return f"## {kopf}\n\n" + tabelle(zeilen, summe) + "\nZubereitung: erwärmen.\n\n"


def plan(titel="# Essensplan KW 01\n\n", montag=None, tage=TAGE, rest=EINKAUF, kopf=lambda t: t):
    text = titel
    for name in tage:
        text += montag if (name == "Montag" and montag is not None) else tag_text(kopf(name))
    return text + rest


class Basis(Ordner):
    def setUp(self):
        super().setUp()
        self.gesundheit(dict(ERNAEHRUNG))
        self.tracking()

    def plan_summe(self, text, name="2027-KW01.md", kodierung="utf-8"):
        self.schreibe(f"essensplan/{name}", text, kodierung)
        return self.aufruf("plan-summe", f"essensplan/{name}")


# ---------------------------------------------------------------- Positivliste

class Planstruktur(Basis):
    def test_sichtbar400_versteckter_tag_im_html(self):
        # Setext-Überschrift mit 400 kcal sichtbar, der gerechnete Tag mit 1.800 kcal in <div hidden>.
        montag = ("Montag\n------\n\n" + tabelle([("Mittag: Test", "1 Teller", "400", "20", "Etikett")], ("400", "20"))
                  + "\n<div hidden>\n\n" + tag_text("Montag").replace("Zubereitung: erwärmen.\n\n", "")
                  + "</div>\n\nZubereitung: erwärmen.\n\n")
        code, aus, fehler = self.plan_summe(plan(montag=montag))
        self.assertEqual((code, fehler), (1, ""))
        self.assertEqual(aus.splitlines()[:4], [
            "Zeile 11: „<“ (HTML) ist in der Plandatei nicht erlaubt.",
            "Zeile 3 vor dem ersten Tag: dort stehen nur Titel und Startwochen-Zeile.",
            "Zeile 4: Unterstreichung als Überschrift ist nicht erlaubt; Tage stehen als „## Wochentag“.",
            "Montag: gerechnet 1.800 kcal, 20 g Protein | Summenzeile 1.800 kcal, 20 g | Zeile 21: im Tag stehen "
            "nur die Tabelle und darunter „Zubereitung:“ (geprüft gegen Untergrenze 1.700 kcal)"])

    def test_sichtbar_datiert_und_setext_vor_dem_tag(self):
        setext = "# Essensplan KW 01\nStartwoche: ab Sonntag\n\nMontag\n======\n\n" + tabelle(
            [("Mittag: Test", "1 Teller", "400", "20", "Etikett")], ("400", "20")) + "\n"
        code, aus, _ = self.plan_summe(plan(titel=setext, tage=["Sonntag"]))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[:2], [
            "Zeile 4 vor dem ersten Tag: dort stehen nur Titel und Startwochen-Zeile.",
            "Zeile 5: Unterstreichung als Überschrift ist nicht erlaubt; Tage stehen als „## Wochentag“."])

    def test_verbotene_zeichen(self):
        faelle = {
            "echtPipe": (r"| Salat\| 1 | 1.000 | 10 | Etikett |", "Zeile 7: Backslash ist in der Plandatei nicht erlaubt."),
            "strike": ("| ~~Abendessen~~ | 1 Teller | 1.000 | 10 | Etikett |",
                       "Zeile 7: Durchstreichung „~~“ ist in der Plandatei nicht erlaubt."),
            "htmlTeil": ("| <del>Abendessen</del> | 1 Teller | 1.000 | 10 | Etikett |",
                         "Zeile 7: „<“ (HTML) ist in der Plandatei nicht erlaubt."),
            "Backtick": ("| `Reis` | 1 Teller | 1.000 | 10 | Etikett |",
                         "Zeile 7: Backtick ist in der Plandatei nicht erlaubt."),
            "Entity": ("| Reis&shy;pfanne | 1 Teller | 1.000 | 10 | Etikett |",
                       "Zeile 7: HTML-Entity (&…;) ist in der Plandatei nicht erlaubt."),
            "Tab": ("| Reis\t| 1 Teller | 1.000 | 10 | Etikett |",
                    "Zeile 7: Tabulatorzeichen ist in der Plandatei nicht erlaubt."),
        }
        for name, (zeile, befund) in faelle.items():
            with self.subTest(fall=name):
                montag = tag_text("Montag").replace("| Mittag: Test | 1 Teller | 1.000 | 10 | Etikett |", zeile)
                code, aus, _ = self.plan_summe(plan(montag=montag))
                self.assertEqual((code, aus.splitlines()[0]), (1, befund))

    def test_html_block_um_eine_tabelle(self):
        montag = "<div hidden>\n\n" + tag_text("Montag") + "</div>\n\n"
        code, aus, _ = self.plan_summe(plan(montag=montag))
        self.assertEqual((code, aus.splitlines()[0]), (1, "Zeile 3: „<“ (HTML) ist in der Plandatei nicht erlaubt."))

    def test_eingerueckte_tabellenzeile(self):
        montag = tag_text("Montag").replace("| Abend: Test", "   | Abend: Test")
        code, aus, _ = self.plan_summe(plan(montag=montag))
        self.assertEqual((code, aus.splitlines()[0]), (1, "Zeile 8: eingerückte Überschrift oder Tabellenzeile ist "
                                                          "nicht erlaubt."))

    def test_titel_und_datum(self):
        faelle = [
            ("titelFalsch", plan(titel="# Essensplan KW 51\n\n"), "2026-KW50.md",
             "Titel nennt KW 51, der Dateiname KW 50."),
            ("titelFehlt", plan(titel=""), "2027-KW01.md",
             "Die Plandatei beginnt nicht mit dem Titel „# Essensplan KW nn“."),
            ("datum0kw", plan(montag=tag_text("Montag 04.01.0000")), "2027-KW01.md",
             "Überschrift „## Montag 04.01.0000“: dieses Datum gibt es nicht."),
            ("datum2101", plan(montag=tag_text("Montag 04.01.2101")), "2027-KW01.md",
             "Überschrift „## Montag 04.01.2101“: dieses Datum gibt es nicht."),
            ("abDoppelt", plan(titel="# Essensplan KW 01\nStartwoche: ab Mittwoch\nStartwoche: ab Mittwoch\n\n",
                               tage=TAGE[2:]), "2027-KW01.md",
             "Zeile 3: „Startwoche: ab …“ steht nur einmal, direkt unter dem Titel."),
            ("startUnten", plan(tage=TAGE[2:], rest=EINKAUF + "\nStartwoche: ab Mittwoch\n"), "2027-KW01.md",
             "Zeile 57: „Startwoche: ab …“ steht nur einmal, direkt unter dem Titel."),
        ]
        for name, text, datei, befund in faelle:
            with self.subTest(fall=name):
                code, aus, _ = self.plan_summe(text, name=datei)
                self.assertEqual(code, 1)
                self.assertIn(befund, aus.splitlines())

    def test_tabellenform(self):
        sechs = "## Montag\n\n| Zutat | Menge | kcal | Protein g | Quelle | Extra |\n|---|---|---|---|---|---|\n" \
                "| Mittag: Test | 1 | 1.800 | 20 | Etikett | x |\n| **Summe** | | 1.800 | 20 | | |\n\n"
        kurz = tag_text("Montag").replace("|---|---|---|---|---|", "|---|")
        for name, montag, urteil in (
                ("extraSpalte", sechs, "Montag: gerechnet 0 kcal, 0 g Protein | Summenzeile keine | Kopfzeile braucht "
                                       "genau einmal Zutat, Menge, kcal, Protein g und Quelle"),
                ("kurzStrich", kurz, "Montag: gerechnet 0 kcal, 0 g Protein | Summenzeile keine | zweite Tabellenzeile "
                                     "muss die Trennzeile |---|---|---|---|---| mit fünf Spalten sein")):
            with self.subTest(fall=name):
                code, aus, _ = self.plan_summe(plan(montag=montag))
                self.assertEqual(code, 1)
                self.assertEqual([z for z in aus.splitlines() if z.startswith("Montag")], [urteil])

    def test_sonntag_extra(self):
        rest = "### Korrektur Sonntag\n\n" + tabelle([("Abend: Test", "1", "-500", "0", "x")], ("-500", "0")) + "\n" + EINKAUF
        code, aus, _ = self.plan_summe(plan(rest=rest))
        self.assertEqual((code, aus.splitlines()[0]), (1, "Überschrift „Korrektur Sonntag“ nach dem Sonntag; dort folgt "
                                                          "nur „## Einkaufsliste“."))

    def test_einkaufsliste_ohne_tabelle_und_ohne_ueberschrift(self):
        code, aus, _ = self.plan_summe(plan(rest="## Einkaufsliste\n\n| Produkt | Menge |\n|---|---|\n| Reis | 1 kg |\n"))
        self.assertEqual((code, aus.splitlines()[0]), (1, "Zeile 75: unter „## Einkaufsliste“ stehen nur Text und "
                                                          "Listenzeilen ohne | (keine Tabelle), z. B. „- Haferflocken: "
                                                          "2 × 500 g“."))
        code, aus, _ = self.plan_summe(plan(rest=EINKAUF + "\n## Montag\n\n" + tabelle(
            [("Abend: Test", "1", "100", "0", "x")], ("100", "0"))))
        self.assertEqual(code, 1)
        self.assertIn("Überschrift „## Montag“ nach der Einkaufsliste; die Tage stehen davor.", aus.splitlines())


# ---------------------------------------------------------------- Freiere Mahlzeit

class FreiereMahlzeit(Basis):
    def montag(self, zutat):
        return tag_text("Montag", [(zutat, "1 Pizza", "1.500", "28", "geschätzt"),
                                   ("Mittag: Test", "1 Teller", "300", "0", "Etikett")], ("1.800", "28"))

    def test_schreibweisen_werden_erkannt(self):
        gekappt = ("Montag: gerechnet 1.800 kcal, 28 g Protein | Summenzeile 1.800 kcal, 28 g | unter Untergrenze "
                   "1.700 kcal (für die Untergrenze mit 800 kcal gerechnet)")
        for name, zutat in (("freiEinmal", "Freiere Mahlzeit"), ("freiDoppelt", "Freiere  Mahlzeit"),
                            ("freiNB", "Freiere\u00a0Mahlzeit"), ("schmal", "Freiere\u202fMahlzeit"),
                            ("breitenlos", "Freiere\u200bMahlzeit"), ("freiFormat", "**Freiere** Mahlzeit"),
                            ("unterstrichen", "_Freiere_ Mahlzeit"), ("breit", "ＦＲＥＩＥＲＥ Mahlzeit")):
            with self.subTest(fall=name):
                code, aus, _ = self.plan_summe(plan(montag=self.montag(zutat)))
                self.assertEqual(code, 1)
                self.assertEqual([z for z in aus.splitlines() if z.startswith("Montag")], [gekappt])
                self.assertEqual(aus.splitlines()[-1], f"1 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}")

    def test_tab_und_entity_sind_selbst_befunde(self):
        code, aus, _ = self.plan_summe(plan(montag=self.montag("Freiere\tMahlzeit")))
        self.assertEqual((code, aus.splitlines()[0]), (1, "Zeile 7: Tabulatorzeichen ist in der Plandatei nicht erlaubt."))
        code, aus, _ = self.plan_summe(plan(montag=self.montag("Freiere&nbsp;Mahlzeit")))
        self.assertEqual((code, aus.splitlines()[0]), (1, "Zeile 7: HTML-Entity (&…;) ist in der Plandatei nicht erlaubt."))

    def test_frei_datiert_an_jedem_tag(self):
        text = plan(kopf=lambda t: f"{t} {4 + TAGE.index(t):02d}.01.").replace(
            "| Mittag: Test | 1 Teller | 1.000 | 10 | Etikett |\n| Abend: Test | 1 Teller | 800 | 10 | Etikett |",
            "| Freiere  Mahlzeit | 1 Pizza | 1.500 | 28 | geschätzt |\n| Mittag: Test | 1 Teller | 300 | 0 | Etikett |"
        ).replace("| **Summe** | | 1.800 | 20 | |", "| **Summe** | | 1.800 | 28 | |")
        code, aus, _ = self.plan_summe(text)
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[-2:], ["Freiere Mahlzeiten: 7 in der Woche, erlaubt 1 "
                                                 "(ernaehrung.freiereMahlzeitProWoche).",
                                                 f"8 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}"])

    def test_einzelzeile_ueber_1500(self):
        montag = tag_text("Montag", [("Abend: Buffet", "1 Abend", "1.501", "20", "geschätzt"),
                                     ("Mittag: Test", "1 Teller", "300", "0", "Etikett")], ("1.801", "20"))
        code, aus, _ = self.plan_summe(plan(montag=montag))
        self.assertEqual(code, 1)
        self.assertEqual([z for z in aus.splitlines() if z.startswith("Montag")], [
            "Montag: gerechnet 1.801 kcal, 20 g Protein | Summenzeile 1.801 kcal, 20 g | Tabellenzeile 3: über 1.500 "
            "kcal in einer Zeile; als Freiere Mahlzeit kennzeichnen oder aufteilen (geprüft gegen Untergrenze 1.700 kcal)"])
        genau = montag.replace("1.501", "1.500").replace("1.801", "1.800")
        self.assertEqual(self.plan_summe(plan(montag=genau))[0], 0)


# ---------------------------------------------------------------- Dateiname und Grenze je Datum

class Dateiname(Basis):
    def test_name_ist_pflicht(self):
        for name in ("p.md", "plan.md", "9999-KW52.md", "2027-KW53.md", "2026-KW00.md", "1999-KW52.md",
                     "2101-KW01.md", "2027-KW1.md", "2027-kw01.md", "2027-KW01.txt"):
            with self.subTest(name=name):
                self.assertEqual(self.plan_summe(plan(), name=name), (2, "", PLAN_NAME))
        self.assertEqual(self.plan_summe(plan(titel="# Essensplan KW 53\n\n"), name="2026-KW53.md")[0], 0)


class GrenzeJeDatum(Basis):
    def pause(self, pausen, start="2026-12-14"):
        daten = copy.deepcopy(VORLAGE)
        daten["phase"]["aktuell"] = "B"
        daten["phase"]["B"]["start"] = start
        daten["phase"]["B"]["erhaltungspausen"] = pausen
        daten["essenLog"] = [{"datum": "2026-12-18", "art": "mahlzeit", "was": "Testessen", "kcal": 1800,
                              "proteinG": 20, "quelle": "Etikett"}]
        daten["lastUpdated"] = "2026-12-18"
        self.schreibe("tracking.json", daten)

    def kw51(self):
        return plan(titel="# Essensplan KW 51\n\n", kopf=lambda t: f"{t} {14 + TAGE.index(t)}.12.2026")

    def test_pause_aktiv_in_allen_drei_befehlen(self):
        self.pause([{"von": "2026-12-16", "bis": "2026-12-21"}])
        code, aus, _ = self.plan_summe(self.kw51(), name="2026-KW51.md")
        ok = "Summenzeile 1.800 kcal, 20 g | in Ordnung (geprüft gegen Untergrenze 1.700 kcal)"
        unter = "Summenzeile 1.800 kcal, 20 g | unter Erhaltung 2.206 kcal"
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines(), ["Erhaltungspause: geprüft wird gegen die Erhaltung"]
                         + [f"{t} {14 + i}.12.2026: gerechnet 1.800 kcal, 20 g Protein | {ok if i < 2 else unter}"
                            for i, t in enumerate(TAGE)]
                         + [f"5 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}"])
        summe = ohne_nan(self.aufruf("tag-summe", "--datum", "2026-12-18")[1])
        self.assertEqual({k: summe[k] for k in ("grenzeArt", "zielKcal", "untergrenzeKcal", "hinweis")},
                         {"grenzeArt": "erhaltung", "zielKcal": 2206, "untergrenzeKcal": 2206,
                          "hinweis": "An diesem Tag gilt die Erhaltung (Defizitsperre oder Erhaltungspause)."})
        summe = ohne_nan(self.aufruf("tag-summe", "--datum", "2026-12-15")[1])
        self.assertEqual({k: summe[k] for k in ("grenzeArt", "zielKcal", "untergrenzeKcal")},
                         {"grenzeArt": "untergrenze", "zielKcal": 1800, "untergrenzeKcal": 1700})
        self.assertEqual(self.aufruf("uebersicht", "--heute", "2026-12-18")[0], 0)
        seite = (self.ordner / "uebersicht.html").read_text(encoding="utf-8")
        self.assertIn("<dt>Ziel</dt><dd>2.206 kcal (Erhaltung)</dd>", seite)
        self.assertIn("<dt>Untergrenze</dt><dd>2.206 kcal (Erhaltung)</dd>", seite)
        self.assertIn('<p class="hinweis">Erhaltungspause: geplant wird Erhaltung.</p>', seite)
        self.assertNotIn("1.800 kcal", seite)

    def test_falscher_name_bei_aktiver_pause(self):
        self.pause([{"von": "2026-12-16", "bis": "2026-12-21"}])
        for name in ("p.md", "2027-KW53.md"):
            with self.subTest(name=name):
                self.assertEqual(self.plan_summe(self.kw51(), name=name), (2, "", PLAN_NAME))

    def test_defekte_pause_ist_befund(self):
        self.pause([{"von": "2026-12-20", "bis": "2027-02-30"}], start="2027-01-04")
        self.assertEqual(self.aufruf("check", "--heute", HEUTE), (1, "phase.B.erhaltungspausen[0]: bis ist weder null noch ein gültiges "
                                                   "JJJJ-MM-TT.\n", ""))
        code, aus, _ = self.plan_summe(plan(kopf=lambda t: f"{t} {4 + TAGE.index(t):02d}.01.2027"))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[:3], [
            "Erhaltungspause: geprüft wird gegen die Erhaltung", PAUSE_DEFEKT,
            "Montag 04.01.2027: gerechnet 1.800 kcal, 20 g Protein | Summenzeile 1.800 kcal, 20 g | unter Erhaltung "
            "2.206 kcal"])
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2026-12-18")
        summe = ohne_nan(aus)
        self.assertEqual((code, summe["grenzeArt"], summe["befunde"]), (1, "erhaltung", [PAUSE_DEFEKT]))

    def test_freigabe_wirkt_ab_ihrem_datum(self):
        self.gesundheit(dict(ERNAEHRUNG), defizitGesperrt=True, arztFreigabeDefizit={
            "datum": "2026-12-16", "rahmen": "Defizit bis 500 kcal", "erlaubtDefizit": True})
        code, aus, _ = self.plan_summe(self.kw51(), name="2026-KW51.md")
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[:4], [
            "Defizit freigegeben ab 16.12.2026: Tage davor gegen die Erhaltung, ab diesem Datum gegen die Untergrenze",
            "Montag 14.12.2026: gerechnet 1.800 kcal, 20 g Protein | Summenzeile 1.800 kcal, 20 g | unter Erhaltung "
            "2.206 kcal",
            "Dienstag 15.12.2026: gerechnet 1.800 kcal, 20 g Protein | Summenzeile 1.800 kcal, 20 g | unter Erhaltung "
            "2.206 kcal",
            "Mittwoch 16.12.2026: gerechnet 1.800 kcal, 20 g Protein | Summenzeile 1.800 kcal, 20 g | in Ordnung "
            "(geprüft gegen Untergrenze 1.700 kcal)"])
        for datum, art in (("2026-12-15", "erhaltung"), ("2026-12-16", "untergrenze")):
            with self.subTest(datum=datum):
                self.assertEqual(ohne_nan(self.aufruf("tag-summe", "--datum", datum)[1])["grenzeArt"], art)

    def test_unsichtbarer_rahmen_ist_leer(self):
        # Rahmen aus einem breitenlosen Leerzeichen
        for rahmen in ("\u200b", "\u2060 \ufeff", "\u00a0"):
            with self.subTest(rahmen=repr(rahmen)):
                self.gesundheit(dict(ERNAEHRUNG), defizitGesperrt=True, arztFreigabeDefizit={
                    "datum": "2026-12-10", "rahmen": rahmen, "erlaubtDefizit": True}, trainingsRahmen=rahmen)
                code, aus, _ = self.plan_summe(plan())
                self.assertEqual((code, aus.splitlines()[0]), (1, "Defizit gesperrt: geprüft wird gegen die Erhaltung"))
                self.assertEqual(self.aufruf("uebersicht", "--heute", "2026-12-18")[0], 0)
                self.assertIn("Erst den erlaubten Rahmen klären.",
                              (self.ordner / "uebersicht.html").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- Übersicht

class Uebersicht(Ordner):
    def seite(self, heute):
        code, aus, fehler = self.aufruf("uebersicht", "--heute", heute)
        self.assertEqual((code, fehler), (0, ""))
        return (self.ordner / "uebersicht.html").read_text(encoding="utf-8")

    def test_wechsel_in_den_schutz(self):
        self.gesundheit(defizitGesperrt=True, keinWiegen=True, trainingsRahmen=None)
        self.tracking(
            lastUpdated="2027-01-10",
            gewichtLog=[{"datum": f"2027-01-0{t}", "kg": 83, "notiz": ""} for t in (8, 9)],
            offeneAnsage={"datum": "2027-01-10", "basis": "A", "laenge": "Kurz",
                          "uebungen": [{"id": "warmupSchulterblattLiegestuetz", "stufe": "normal", "soll": "3×8"}]},
            uebungen={"liegestuetz": {"stufe": "NEUE-STUFE", "letztesDatum": "2027-01-11",
                                      "letztesErgebnis": "NEUES-ERGEBNIS", "naechsterSchritt": "NEUER-SCHRITT",
                                      "bereich": "Brust", "notiz": "", "bewertung": None}},
            meilensteine=[{"id": "einstiegstest", "ziel": "Test, erstes Gewicht und erste Taille", "erreichtAm": None},
                          {"id": "gewichtZiel", "ziel": "Ziel 75 kg, Taille 80 cm", "erreichtAm": None}])
        seite = self.seite("2027-01-10")
        for verboten in ("75 kg", "Taille", "Gewicht", "3×8", "warmup", "NEUE", "NEUER-SCHRITT", "83"):
            self.assertNotIn(verboten, seite)
        self.assertIn('<p class="hinweis">Erst den erlaubten Rahmen klären.</p>', seite)
        self.assertIn('Einstiegstest gemacht <span class="leise">(offen)</span>', seite)

    def test_verwaister_meilenstein_und_einsatz(self):
        self.gesundheit(defizitGesperrt=True, keinWiegen=True, trainingsRahmen=None)
        self.tracking(meilensteine=[{"id": "gewicht", "ziel": "Bis 75 kg", "erreichtAm": None}],
                      offeneAnsage={"datum": "2027-01-10", "laenge": "Kurz", "basis": "A",
                                    "uebungen": [{"id": "overheadPress", "stufe": "12 kg", "soll": "3×8"}]})
        seite = self.seite("2027-01-10")
        for verboten in ("Bis 75", "75 kg", "overheadPress", "12 kg", "3×8"):
            self.assertNotIn(verboten, seite)

    def test_neutrale_meilensteine_mit_rahmen(self):
        self.gesundheit(defizitGesperrt=True, keinWiegen=True, trainingsRahmen="nur Gehen und Mobilität")
        self.tracking(meilensteine=[{"id": "klimmzug1", "ziel": "erster Klimmzug bei 90 kg", "erreichtAm": "2027-01-05"},
                                    {"id": "taille95", "ziel": "Taille unter 95", "erreichtAm": None}],
                      uebungen={"klimmzug": {"stufe": "Negativ 5 s", "letztesDatum": "2027-01-05",
                                             "letztesErgebnis": "3×3", "naechsterSchritt": "3×4", "bewertung": None}})
        seite = self.seite("2027-01-10")
        self.assertIn('Erster freier Klimmzug <span class="leise">(erreicht am 05.01.2027)</span>', seite)
        for verboten in ("90 kg", "Taille"):
            self.assertNotIn(verboten, seite)
        self.assertIn("Negativ 5 s", seite)

    def test_rueckblick_im_fuss(self):
        self.gesundheit()
        self.tracking()
        self.assertIn("Rückblick: Stufen, Rotation und Profil zeigen den heutigen Stand, nicht den am Stichtag",
                      self.seite("2020-01-01"))
        self.assertNotIn("Rückblick", self.seite("2099-01-01"))


# ---------------------------------------------------------------- Zählregel und Typen

class Zaehlregel(Ordner):
    def test_nur_warmup_doppelt_ohne_id(self):
        befund = ("trainingLog[0] (2027-01-10): gezählte Einheit braucht mindestens zwei verschiedene Übungen "
                  "(id nichtleerer Text, kein Warmup); sonst als Mini loggen.")
        zaehler = "zaehler.gezaehlteEinheiten stimmt nicht mit trainingLog überein: laut Log 0. Zähler korrigieren."
        faelle = {
            "nurWarmup": ([uebung("warmupArmkreisen"), uebung("warmupGobletSquat")], [befund, zaehler]),
            "doppelt": ([uebung("liegestuetz"), uebung("liegestuetz")], [befund, zaehler]),
            "keineId": ([dict(uebung("x"), id=None), dict(uebung("x"), id=[])],
                        ["trainingLog[0] (2027-01-10).uebungen[0]: id muss nichtleerer Text sein.",
                         "trainingLog[0] (2027-01-10).uebungen[1]: id muss nichtleerer Text sein.", befund, zaehler]),
            "Leerzeichen": ([uebung(" "), uebung("liegestuetz")],
                            ["trainingLog[0] (2027-01-10).uebungen[0]: id muss nichtleerer Text sein.", befund, zaehler]),
        }
        self.gesundheit()
        for name, (uebungen, erwartet) in faelle.items():
            with self.subTest(fall=name):
                eintrag = dict(training("2027-01-10", "Kurz"), uebungen=uebungen)
                self.tracking(lastUpdated="2027-01-10", trainingLog=[eintrag],
                              zaehler={"planStart": None, "einstiegstest": None, "gezaehlteEinheiten": 1})
                self.assertEqual(self.aufruf("check", "--heute", HEUTE), (1, "\n".join(erwartet) + "\n", ""))
                lage = ohne_nan(self.aufruf("lage", "--heute", "2027-01-10")[1])
                self.assertEqual((lage["letzteGezaehlteEinheit"], lage["einheitenInDenLetzten28Tagen"]), (None, 0))

    def test_weitere_typen(self):
        self.gesundheit()
        self.tracking(lastUpdated="2027-01-10", notiz=123,
                      uebungen={"kniebeuge": {"stufe": None, "notiz": 17, "letztesDatum": "morgen", "bewertung": None}},
                      laborLog=[{"datum": "2027-01-10", "wert": "A", "ergebnis": [], "einheit": 5, "referenz": None}],
                      beschwerdeLog=[{"datum": "2027-01-10", "was": "Knie", "betrifft": ["kniebeuge"], "status": "vorbei",
                                      "vorbeiAm": "2027-01-09"}])
        code, aus, _ = self.aufruf("check", "--heute", HEUTE)
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines(), [
            "beschwerdeLog[0] (2027-01-10): vorbeiAm liegt vor datum.",
            "laborLog[0] (2027-01-10): einheit muss Text sein.",
            "laborLog[0] (2027-01-10): ergebnis muss Text oder Zahl sein.",
            "uebungen.kniebeuge: stufe muss Text sein.",
            "uebungen.kniebeuge: notiz muss Text oder null sein.",
            "uebungen.kniebeuge: letztesDatum ist weder null noch ein gültiges Datum JJJJ-MM-TT.",
            "notiz muss Text sein."])
        self.assertNotIn("Knie", aus)


# ---------------------------------------------------------------- exakt und robust

class Robust(Ordner):
    def test_grenze_exakt_aus_json(self):
        # Als float wäre 1700.0000000000000001 genau 1.700 und der Tag mit 1.700 kcal in Ordnung.
        self.schreibe("profile.json", '{"gesundheit": {"keinWiegen": false, "defizitGesperrt": false}, '
                                      '"ernaehrung": {"untergrenzeKcal": 1700.0000000000000001}}')
        alle = plan(montag=tag_text("Montag", [("Mittag: Test", "1", "900", "10", "x"),
                                                ("Abend: Test", "1", "800", "10", "x")], ("1.700", "20")))
        self.schreibe("essensplan/2027-KW01.md", alle)
        code, aus, _ = self.aufruf("plan-summe", "essensplan/2027-KW01.md")
        self.assertEqual((code, [z for z in aus.splitlines() if z.startswith("Montag")]), (1, [
            "Montag: gerechnet 1.700 kcal, 20 g Protein | Summenzeile 1.700 kcal, 20 g | unter Untergrenze "
            "1.700,0000000000000001 kcal"]))

    def test_tag_summe_gibt_genaue_zahlen_aus(self):
        self.gesundheit({"zielKcal": 1800.5, "untergrenzeKcal": 1700})
        self.tracking(lastUpdated="2027-01-10", essenLog=[
            {"datum": "2027-01-10", "art": "mahlzeit", "was": "a", "kcal": 0.1, "proteinG": 0.1, "quelle": "Etikett"},
            {"datum": "2027-01-10", "art": "mahlzeit", "was": "b", "kcal": 0.2, "proteinG": 0.2, "quelle": "Etikett"}])
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2027-01-10")
        self.assertEqual(code, 0)
        self.assertIn('"kcal": 0.3,', aus)
        self.assertIn('"zielKcal": 1800.5,', aus)

    def test_extrem_1e308(self):
        self.gesundheit()
        self.tracking(lastUpdated="2027-01-10", gewichtLog=[{"datum": f"2027-01-{t}", "kg": 1e308, "notiz": "", "bestaetigt": True}
                                                            for t in ("08", "09", "10")])
        for befehl in (["check", "--heute", HEUTE], ["lage", "--heute", "2027-01-10"], ["uebersicht", "--heute", "2027-01-10"]):
            with self.subTest(befehl=befehl[0]):
                code, _, fehler = self.aufruf(*befehl)
                self.assertEqual((code, fehler), (0, ""))
        lage = ohne_nan(self.aufruf("lage", "--heute", "2027-01-10")[1])
        self.assertEqual((lage["siebenTageSchnittKg"], lage["anzahlWerteSiebenTage"]), (None, 3))

    def test_einzelnes_surrogat(self):
        self.gesundheit()
        text = json.dumps(dict(VORLAGE, lastUpdated="2027-01-10", beschwerdeLog=[
            {"datum": "2027-01-10", "was": "SURROGAT", "betrifft": [], "status": "offen", "vorbeiAm": None}]))
        self.schreibe("tracking.json", text.replace("SURROGAT", "\\ud800"))
        self.assertEqual(self.aufruf("uebersicht", "--heute", "2027-01-10"), (
            2, "", "tracking.json oder profile.json enthält ein ungültiges Zeichen (einzelnes Surrogat). "
                   "Datei reparieren, dann erneut aufrufen.\n"))
        self.assertEqual(sorted(p.name for p in self.ordner.iterdir()), ["profile.json", "tracking.json"])
        for befehl in (["check", "--heute", HEUTE], ["lage"], ["tag-summe"]):
            with self.subTest(befehl=befehl[0]):
                self.assertNotIn("Traceback", self.aufruf(*befehl)[2])

    def test_temporaere_datei_wird_bei_fehler_entfernt(self):
        self.gesundheit()
        self.tracking()
        (self.ordner / "uebersicht.html").mkdir()  # Ziel ist ein Ordner: os.replace scheitert
        code, aus, fehler = self.aufruf("uebersicht", "--heute", "2027-01-10")
        self.assertEqual((code, aus), (2, ""))
        self.assertTrue(fehler.endswith("lässt sich nicht schreiben. Rechte im Arbeitsordner prüfen.\n"))
        self.assertEqual(sorted(p.name for p in self.ordner.iterdir()), ["profile.json", "tracking.json",
                                                                         "uebersicht.html"])

    def test_kein_bytecode_im_kit(self):
        kopie = self.ordner / "kit" / "werkzeug"
        kopie.mkdir(parents=True)
        for name in ("fitness.py", "uebersicht.py"):
            shutil.copy(WERKZEUG.parent / name, kopie / name)
        arbeit = self.ordner / "arbeit"
        arbeit.mkdir()
        (arbeit / "tracking.json").write_text(json.dumps(VORLAGE), encoding="utf-8")
        ergebnis = subprocess.run([sys.executable, "-X", "utf8", str(kopie / "fitness.py"), "--ordner", str(arbeit),
                                   "uebersicht", "--heute", "2027-01-10"], capture_output=True, text=True,
                                  encoding="utf-8")
        self.assertEqual((ergebnis.returncode, ergebnis.stderr), (0, ""))
        self.assertEqual(sorted(p.name for p in kopie.iterdir()), ["fitness.py", "uebersicht.py"])


# ---------------------------------------------------------------- Gegenrichtung

TAG_KW02 = [("Frühstück: Skyr", "250 g", "160", "27,5", "Etikett"),
            ("Mittag: Hähnchenbrust", "200 g roh", "220", "46", "Etikett"),
            ("Mittag: Basmati-Reis", "80 g roh", "280", "6,4", "Etikett"),
            ("Frühstück: Haferflocken", "100 g", "370", "13", "Etikett"),
            ("Snack: Nüsse", "30 g", "180", "5", "Etikett"),
            ("Snack: Apfel", "100 g", "47", "0,3", "Mensch"),
            ("Abend: Gemüse-Lasagne", "1 Packung", "700", "28", "Etikett")]
EINKAUF_KW02 = ("## Einkaufsliste\n\nFür die ganze Woche, Mengen in Packungen gerundet.\n\n"
                "- Skyr: 5 Becher zu 250 g\n- Hähnchenbrust: 5 Packungen zu 200 g\n- Reis: 1 kg\n"
                "- Haferflocken: 2 × 500 g; Markt A; 0,89 €; Angebot bis 09.01.\n- Nüsse: 250 g (gemischt)\n"
                "- Äpfel: 1 kg; Markt B; 1,99 €; Angebot bis 16.01.2027\n- Gemüse-Lasagne: 4 Packungen\n"
                "- Pizza: 1 Stück\n")


def plan_kw02(tage, tausch=False):
    text = "# Essensplan KW 02\n" + ("" if tage[0] == "Montag" else f"Startwoche: ab {tage[0]}\n") + "\n"
    for name in tage:
        zeilen = list(TAG_KW02)
        summe = ("1.957", "126,2")
        if name == "Samstag":
            zeilen[-1] = ("Freiere Mahlzeit (Abend, Pizza)", "1 Pizza", "700", "28", "geschätzt")
        if tausch and TAGE.index(name) >= 4:
            zeilen[1] = ("Mittag: Putenbrust", "200 g roh", "230", "47", "Etikett")
            summe = ("1.967", "127,2")
        text += (f"## {name} {11 + TAGE.index(name)}.01.\n\n" + tabelle(zeilen, summe)
                 + "\nZubereitung: Hähnchen in Streifen braten, Reis kochen, abends im Ofen backen.\n\n")
    return text + EINKAUF_KW02


class Gegenrichtung(Basis):
    def setUp(self):
        super().setUp()
        self.gesundheit(dict(ERNAEHRUNG, zielKcal=1950))  # Pläne mit 1.957 und 1.967 kcal liegen am Ziel

    def test_regulaere_plaene_der_pruefung(self):
        for name, tage, tausch in (("beispiel", TAGE, False), ("startwoche", TAGE[2:], False),
                                   ("tausch", TAGE[2:], True)):
            with self.subTest(fall=name):
                code, aus, fehler = self.plan_summe(plan_kw02(tage, tausch), name="2027-KW02.md", kodierung="utf-8-sig")
                self.assertEqual((code, fehler), (0, ""))
                erwartet = []
                for t in tage:
                    kcal, prot = ("1.967", "127,2") if tausch and TAGE.index(t) >= 4 else ("1.957", "126,2")
                    erwartet.append(f"{t} {11 + TAGE.index(t)}.01.: gerechnet {kcal} kcal, {prot} g Protein | "
                                    f"Summenzeile {kcal} kcal, {prot} g | in Ordnung (geprüft gegen Untergrenze "
                                    "1.700 kcal)")
                self.assertEqual(aus.splitlines(), erwartet + [f"Essensplan in Ordnung, {len(tage)} Tage geprüft"])

    def test_einkaufsliste_als_tabelle_ist_befund(self):
        text = plan_kw02(TAGE).replace(EINKAUF_KW02, "## Einkaufsliste\n\n| Produkt | Menge |\n|---|---|\n| Skyr | 5 |\n")
        code, aus, _ = self.plan_summe(text, name="2027-KW02.md")
        self.assertEqual((code, aus.splitlines()[0]), (1, "Zeile 110: unter „## Einkaufsliste“ stehen nur Text und "
                                                          "Listenzeilen ohne | (keine Tabelle), z. B. „- Haferflocken: "
                                                          "2 × 500 g“."))


if __name__ == "__main__":
    unittest.main()
