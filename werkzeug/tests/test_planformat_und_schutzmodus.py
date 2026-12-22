"""Regressionstests: Planformat, Modus ohne Wiegen, exaktes Rechnen, Phasen, Umplanen, Übersicht zum Stichtag.

Aufruf als Unterprozess wie ein Nutzer; alle Testdaten sind erfunden.
"""

import copy
import json
import sys
import unittest

from test_fitness import (HEUTE, SCHLUSS_BEFUND, TAGE, VORLAGE, Ordner, aufruf, essen, gewicht, ohne_nan, tag,
                          training, uebung, woche, zeile_fuer)

OHNE_ZAEHLEN = "Modus ohne Wiegen und Zählen: Das Kit rechnet hier keine Pläne und Tage.\n"
KOPF = "| Zutat | Menge | kcal | Protein g | Quelle |\n|---|---|---|---|---|\n"


def tag_roh(name, zeilen, summe):
    """Tag mit frei gewählten Zellen: zeilen sind Tupel (Zutat, Menge, kcal, Protein, Quelle)."""
    text = f"## {name}\n\n{KOPF}"
    for zeile in zeilen:
        text += "| " + " | ".join(zeile) + " |\n"
    return text + f"| **Summe** | | {summe[0]} | {summe[1]} | |\n\nZubereitung: alles kochen.\n\n"


class UebersichtSchreibtNurEinenOrt(Ordner):
    def test_ziel_gibt_es_nicht_mehr_und_log_bleibt_unveraendert(self):
        self.tracking(lastUpdated="2026-12-20", gewichtLog=[gewicht("2026-12-20", 82.0)])
        vorher = (self.ordner / "tracking.json").read_bytes()
        code, aus, fehler = self.aufruf("uebersicht", "--heute", "2026-12-21", "--ziel", "tracking.json")
        self.assertEqual((code, aus), (2, ""))
        self.assertIn("unrecognized arguments: --ziel tracking.json", fehler)
        self.assertEqual((self.ordner / "tracking.json").read_bytes(), vorher)
        self.assertFalse((self.ordner / "uebersicht.html").exists())

    def test_schreibt_atomar_ohne_reste(self):
        self.tracking()
        (self.ordner / "uebersicht.html").write_text("alt", encoding="utf-8")
        code, aus, _ = self.aufruf("uebersicht", "--heute", "2026-12-21")
        self.assertEqual(code, 0)
        self.assertEqual(sorted(p.name for p in self.ordner.iterdir()), ["tracking.json", "uebersicht.html"])
        self.assertTrue((self.ordner / "uebersicht.html").read_text(encoding="utf-8").startswith("<!DOCTYPE html>"))


class OhneWiegenUndZaehlen(Ordner):
    def test_lage_gibt_gewichtsfelder_als_null(self):
        self.tracking(gewichtLog=[gewicht(f"2026-12-{t}", 82.0) for t in (18, 19, 20)])
        self.gesundheit(keinWiegen=True)
        code, aus, _ = self.aufruf("lage", "--heute", "2026-12-20")
        lage = ohne_nan(aus)
        self.assertEqual(code, 0)
        self.assertEqual({k: lage[k] for k in ("keinWiegen", "siebenTageSchnittKg", "anzahlWerteSiebenTage",
                                               "letzterWertKg", "schnittDerSiebenTageDavorKg",
                                               "tempoObergrenzeKgProWoche", "wochenSchnitteKg")},
                         {"keinWiegen": True, "siebenTageSchnittKg": None, "anzahlWerteSiebenTage": None,
                          "letzterWertKg": None, "schnittDerSiebenTageDavorKg": None,
                          "tempoObergrenzeKgProWoche": None, "wochenSchnitteKg": None})

    def test_tag_summe_endet_mit_2(self):
        self.tracking(essenLog=[essen("2026-12-20", "mahlzeit", 500, 30, "Etikett")], lastUpdated="2026-12-20")
        for wert in (True, "true", 1):
            with self.subTest(keinWiegen=wert):
                self.gesundheit(keinWiegen=wert)
                self.assertEqual(self.aufruf("tag-summe", "--datum", "2026-12-20"), (2, "", OHNE_ZAEHLEN))


class StrengesPlanformat(Ordner):
    def plan(self, text, *extra, name="2026-KW52.md"):
        self.schreibe(f"essensplan/{name}", text)
        return self.aufruf("plan-summe", f"essensplan/{name}", *extra)

    def setUp(self):
        super().setUp()
        self.profil(untergrenzeKcal=1800)

    def test_versteckte_tabelle_im_html_kommentar(self):
        montag = tag("Montag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")) + \
            "<!--\n| Zutat | Menge | kcal | Protein g | Quelle |\n| Schokolade | 1 | -900 | 0 | x |\n-->\n\n"
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[0], "HTML-Kommentar „<!--“ in der Plandatei; Kommentare sind nicht erlaubt.")

    def test_zweite_tabelle_ohne_fuehrenden_strich(self):
        montag = tag("Montag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")) + "Öl | 1 EL | 900 | 0 | Etikett\n\n"
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.900 kcal, 80 g Protein | Summenzeile "
                                                     "1.900 kcal, 80 g | Zeile mit | außerhalb der einen Tabelle; "
                                                     "je Tag genau eine Tabelle (geprüft gegen Untergrenze 1.800 kcal)"])

    def test_eingerueckte_ueberschrift_mit_ab(self):
        versteckt = "   ## Montag\n\n" + KOPF + "| Suppe | 1 | 300 | 5 | x |\n| **Summe** | | 300 | 5 | |\n\n"
        text = "# Essensplan KW 52\n\n" + versteckt + "".join(
            tag(t, [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")) for t in TAGE[2:])
        code, aus, _ = self.plan(text, "--ab", "Mittwoch")
        self.assertEqual(code, 1)
        # eine eingerückte Überschrift ist selbst ein Befund und zählt nicht als Tag.
        self.assertEqual(aus.splitlines()[0], "Zeile 3: eingerückte Überschrift oder Tabellenzeile ist nicht erlaubt.")
        zwischen = woche({"Dienstag": "### Notiz\n\n" + tag("Dienstag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80"))})
        code, aus, _ = self.plan(zwischen)
        self.assertEqual((code, aus.splitlines()[0]), (1, "Überschrift „Notiz“ zwischen den Tagen; dort sind nur "
                                                          "die Tagesüberschriften erlaubt."))

    def test_rechenausdruck_in_der_zahl(self):
        for zelle in ("2*500", "1.000+900", "**1.900** kcal", "2x950"):
            with self.subTest(zelle=zelle):
                montag = tag("Montag", [("Reis", zelle, "80")], ("1.900", "80"))
                code, aus, _ = self.plan(woche({"Montag": montag}))
                self.assertEqual(code, 1)
                self.assertTrue(zeile_fuer(aus, "Montag")[0].startswith("Montag: gerechnet 0 kcal, 0 g Protein |"))
        montag = tag("Montag", [("Reis", "2*500", "80")], ("1.900", "80"))
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 0 kcal, 0 g Protein | Summenzeile 1.900 kcal, "
                                                     "80 g | Tabellenzeile 3, Spalte kcal: Rechenzeichen oder "
                                                     "Hervorhebung in der Zahl; nur die fertige Zahl eintragen"])
        fett = tag("Montag", [("Reis", "**1.200**", "30"), ("Quark", "700", "50")], ("1.900", "80"))
        self.assertEqual(self.plan(woche({"Montag": fett}))[0], 0)

    def test_leere_menge_und_quelle(self):
        montag = tag_roh("Montag", [("Frühstück: Reis", "", "1.200", "30", ""), ("Mittag: Quark", "1", "700", "50", "x")], ("1.900", "80"))
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.900 kcal, 80 g Protein | Summenzeile "
                                                     "1.900 kcal, 80 g | Tabellenzeile 3, Spalte Menge: leere Zelle; "
                                                     "Tabellenzeile 3, Spalte Quelle: leere Zelle (geprüft gegen Untergrenze 1.800 kcal)"])

    def test_doppelte_spalte_und_andere_spaltenzahl(self):
        doppelt = "## Montag\n\n| Zutat | Menge | kcal | kcal | Protein g | Quelle |\n|---|---|---|---|---|---|\n" \
                  "| Reis | 1 | 1.900 | 9 | 80 | x |\n| **Summe** | | 1.900 | 9 | 80 | |\n\n"
        code, aus, _ = self.plan(woche({"Montag": doppelt}))
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 0 kcal, 0 g Protein | Summenzeile keine | "
                                                     "Kopfzeile braucht genau einmal Zutat, Menge, kcal, Protein g "
                                                     "und Quelle"])
        spalten = tag("Montag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")).replace(
            "| Reis | 1 |", "| Reis | 1 | extra |")
        code, aus, _ = self.plan(woche({"Montag": spalten}))
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 700 kcal, 50 g Protein | Summenzeile 1.900 kcal, "
                                                     "80 g | Tabellenzeile 3: 6 statt 5 Spalten"])

    def test_datum_das_es_nicht_gibt(self):
        for kopf in ("Montag 99.99.", "Montag 31.02.", "Montag 29.02.2027"):
            with self.subTest(kopf=kopf):
                code, aus, _ = self.plan(woche({"Montag": tag(kopf, [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80"))}))
                self.assertEqual((code, aus.splitlines()[0]), (1, f"Überschrift „## {kopf}“: dieses Datum gibt es nicht."))
        # Den 29.02.2028 gibt es; in KW 09 2028 ist er ein Dienstag.
        code, _, _ = self.plan(woche({"Dienstag": tag("Dienstag 29.02.2028", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80"))}),
                               name="2028-KW09.md")
        self.assertEqual(code, 0)

    def test_freiere_mahlzeit_gekappt_auf_800(self):
        samstag = tag_roh("Samstag", [("Frühstück: Quark", "500 g", "900", "60", "Etikett"),
                                      ("Abend: Freiere Mahlzeit Buffet", "1 Abend", "9.000", "20", "geschätzt")],
                          ("9.900", "80"))
        code, aus, _ = self.plan(woche({"Samstag": samstag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Samstag"), ["Samstag: gerechnet 9.900 kcal, 80 g Protein | Summenzeile "
                                                      "9.900 kcal, 80 g | unter Untergrenze 1.800 kcal (für die "
                                                      "Untergrenze mit 800 kcal gerechnet)"])
        self.assertEqual(aus.splitlines()[-1], f"1 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}")

    def test_sieben_freiere_mahlzeiten_mit_vorsatz(self):
        frei = {t: tag_roh(t, [("Mittag: Reis", "1", "1.100", "60", "Etikett"),
                               ("Abend: Freiere Mahlzeit", "1", "700", "20", "geschätzt")], ("1.800", "80"))
                for t in TAGE}
        code, aus, _ = self.plan(woche(frei))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[-2:], ["Freiere Mahlzeiten: 7 in der Woche, erlaubt 1 "
                                                 "(ernaehrung.freiereMahlzeitProWoche).",
                                                 f"1 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}"])

    def test_startwoche_aus_der_datei(self):
        text = woche(tage=TAGE[2:]).replace("# Essensplan\n", "# Essensplan KW 52\nStartwoche: ab Mittwoch\n")
        code, aus, _ = self.plan(text)
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 5 Tage geprüft"))
        self.assertEqual(self.plan(text, "--ab", "Mittwoch")[0], 0)
        code, aus, fehler = self.plan(text, "--ab", "Donnerstag")
        self.assertEqual((code, aus, fehler), (2, "", "--ab und die Zeile „Startwoche: ab …“ in der Datei "
                                                      "widersprechen sich.\n"))

    def test_beispielplan_nach_dem_skill_besteht(self):
        # Mahlzeit als Vorsatz, Datum in der Überschrift, Zubereitung, Öl mit 0 g, BOM, Startwoche,
        # freiere Mahlzeit vorsichtig niedrig, Einkaufsliste nach Sonntag.
        self.profil(untergrenzeKcal=1800, zielKcal=1800, freiereMahlzeitProWoche=1)
        tage = []
        for nummer, name in enumerate(TAGE[2:], start=23):
            zeilen = [("Frühstück: Skyr", "250 g", "160", "27,5", "Etikett"),
                      ("Mittag: Hähnchenbrust", "200 g roh", "220", "46", "Etikett"),
                      ("Mittag: Basmati-Reis", "80 g roh", "280", "6,4", "Etikett"),
                      ("Mittag: Rapsöl", "10 g", "90", "0", "Etikett"),
                      ("Abend: Vollkornbrot", "150 g", "1.050", "15,1", "Etikett")]
            summe = ("1.800", "95")
            if name == "Samstag":
                zeilen[-1] = ("Freiere Mahlzeit (Abend, Pizza)", "1 Pizza", "700", "28", "geschätzt")
                zeilen.append(("Snack: Banane", "1 Stück", "350", "1,1", "Mensch"))
                summe = ("1.800", "109")
            tage.append(tag_roh(f"{name} {nummer}.12.", zeilen, summe))
        text = ("# Essensplan KW 52\nStartwoche: ab Mittwoch\n\n" + "".join(tage)
                + "## Einkaufsliste\n\n- Skyr: 5 Becher\n- Haferflocken: 2 × 500 g; Markt A; 0,89 €; Angebot bis 09.01.\n")
        self.schreibe("essensplan/2026-KW52.md", text, kodierung="utf-8-sig")
        code, aus, fehler = self.aufruf("plan-summe", "essensplan/2026-KW52.md")
        self.assertEqual((code, fehler), (0, ""))
        self.assertEqual(aus.splitlines(), [
            "Mittwoch 23.12.: gerechnet 1.800 kcal, 95 g Protein | Summenzeile 1.800 kcal, 95 g | in Ordnung (geprüft gegen Untergrenze 1.800 kcal)",
            "Donnerstag 24.12.: gerechnet 1.800 kcal, 95 g Protein | Summenzeile 1.800 kcal, 95 g | in Ordnung (geprüft gegen Untergrenze 1.800 kcal)",
            "Freitag 25.12.: gerechnet 1.800 kcal, 95 g Protein | Summenzeile 1.800 kcal, 95 g | in Ordnung (geprüft gegen Untergrenze 1.800 kcal)",
            "Samstag 26.12.: gerechnet 1.800 kcal, 109 g Protein | Summenzeile 1.800 kcal, 109 g | in Ordnung (geprüft gegen Untergrenze 1.800 kcal)",
            "Sonntag 27.12.: gerechnet 1.800 kcal, 95 g Protein | Summenzeile 1.800 kcal, 95 g | in Ordnung (geprüft gegen Untergrenze 1.800 kcal)",
            "Essensplan in Ordnung, 5 Tage geprüft"])


class ExaktRechnen(Ordner):
    def plan(self, text, *extra):
        self.schreibe("essensplan/2026-KW52.md", text)
        return self.aufruf("plan-summe", "essensplan/2026-KW52.md", *extra)

    def test_summe_genau_auf_der_toleranz(self):
        # 1.024,4 + 0,2 + 175,4 = genau 1.200; mit 500 genau 1.700. Als float wären es 1.700,0000000000002,
        # und die Summenzeile 1.699,5 läge knapp über der Toleranz 0,5.
        self.profil(untergrenzeKcal=1700)
        montag = tag("Montag", [("Eintopf", "1.024,4", "40"), ("Brühe", "0,2", "0"), ("Brot", "175,4", "10"),
                                ("Quark", "500", "30")], ("1.699,5", "80"))
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.700 kcal, 80 g Protein | Summenzeile "
                                                     "1.699,5 kcal, 80 g | in Ordnung (geprüft gegen Untergrenze 1.700 kcal)"])
        self.assertEqual(code, 0)

    def test_untergrenze_exakt_erreicht(self):
        # 1.200,1 + 499,8 = genau 1.699,9; als float 1.699,8999999999999 und damit fälschlich darunter.
        self.profil(untergrenzeKcal=1300)
        alle = {t: tag(t, [("Reis", "1.200,1", "40"), ("Quark", "499,8", "40")], ("1.699,9", "80")) for t in TAGE}
        code, aus, _ = self.plan(woche(alle), "--untergrenze", "1.699,9")
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.699,9 kcal, 80 g Protein | Summenzeile "
                                                     "1.699,9 kcal, 80 g | in Ordnung (geprüft gegen Untergrenze 1.699,9 kcal)"])
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 7 Tage geprüft"))

    def test_tag_summe_exakt(self):
        self.tracking(lastUpdated="2026-12-20", essenLog=[essen("2026-12-20", "mahlzeit", 1200.1, 0.1, "Etikett"),
                                                          essen("2026-12-20", "mahlzeit", 499.8, 0.2, "Etikett")])
        self.gesundheit()
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2026-12-20")
        summe = ohne_nan(aus)
        self.assertEqual((code, summe["kcal"], summe["proteinG"]), (0, 1699.9, 0.3))


class PhaseUndErhaltung(Ordner):
    def daten(self, pausen, start=None, aktuell="A"):
        daten = copy.deepcopy(VORLAGE)
        daten["phase"]["aktuell"] = aktuell
        daten["phase"]["B"]["start"] = start
        daten["phase"]["B"]["erhaltungspausen"] = pausen
        self.schreibe("tracking.json", daten)

    def test_lage_phase_folgt_b_start_und_meldet_pause(self):
        self.gesundheit()
        self.daten([{"von": "2026-12-14", "bis": None}], start="2026-12-14", aktuell="A")
        for heute, erwartet in (("2026-12-13", ("A", False)), ("2026-12-14", ("B", True)), ("2026-12-21", ("B", True))):
            with self.subTest(heute=heute):
                lage = ohne_nan(self.aufruf("lage", "--heute", heute)[1])
                self.assertEqual((lage["phase"], lage["erhaltungspause"]), erwartet)
        self.daten([{"von": "2026-12-01", "bis": "2026-12-07"}], start="2026-12-01", aktuell="B")
        lage = ohne_nan(self.aufruf("lage", "--heute", "2026-12-20")[1])
        self.assertEqual((lage["phase"], lage["erhaltungspause"]), ("B", False))

    def test_plan_summe_nimmt_erhaltung_bei_pause_in_der_woche(self):
        self.profil(untergrenzeKcal=1700, erhaltungKcalSchaetzung=2206)
        self.schreibe("essensplan/2026-KW52.md", woche())
        for pause, erste, code_soll in (
                ({"von": "2026-12-26", "bis": "2026-12-31"}, "Erhaltungspause: geprüft wird gegen die Erhaltung", 1),
                ({"von": "2026-11-01", "bis": None}, "Erhaltungspause: geprüft wird gegen die Erhaltung", 1),
                ({"von": "2026-11-01", "bis": "2026-11-30"}, "Montag: gerechnet 1.900 kcal, 80 g Protein | "
                                                             "Summenzeile 1.900 kcal, 80 g | in Ordnung (geprüft gegen Untergrenze 1.700 kcal)", 0)):
            with self.subTest(pause=pause):
                self.daten([pause])
                code, aus, _ = self.aufruf("plan-summe", "essensplan/2026-KW52.md")
                self.assertEqual((code, aus.splitlines()[0]), (code_soll, erste))
                if code_soll:
                    # Samstag liegt in beiden Pausen; Montag nur in der offenen (je Tag).
                    self.assertEqual(zeile_fuer(aus, "Samstag"), ["Samstag: gerechnet 1.900 kcal, 80 g Protein | "
                                                                  "Summenzeile 1.900 kcal, 80 g | unter Erhaltung "
                                                                  "2.206 kcal"])
                    montag = "unter Erhaltung 2.206 kcal" if pause["bis"] is None else \
                        "in Ordnung (geprüft gegen Untergrenze 1.700 kcal)"
                    self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.900 kcal, 80 g Protein | "
                                                                 f"Summenzeile 1.900 kcal, 80 g | {montag}"])


class GezaehlteEinheit(Ordner):
    def test_einheit_mit_einer_uebung_zaehlt_nicht(self):
        self.gesundheit()
        self.tracking(lastUpdated="2026-12-20", trainingLog=[training("2026-12-14", "Test", None),
                                                             training("2026-12-15", "Kurz", uebungen=1)],
                      zaehler={"planStart": None, "einstiegstest": "2026-12-14", "gezaehlteEinheiten": 1})
        code, aus, _ = self.aufruf("check", "--heute", HEUTE)
        self.assertEqual((code, aus), (1, "trainingLog[1] (2026-12-15): gezählte Einheit braucht mindestens zwei "
                                          "verschiedene Übungen (id nichtleerer Text, kein Warmup); sonst als Mini "
                                          "loggen.\n"))
        lage = ohne_nan(self.aufruf("lage", "--heute", "2026-12-20")[1])
        self.assertEqual((lage["letzteGezaehlteEinheit"], lage["einheitenInDenLetzten28Tagen"]), ("2026-12-14", 1))
        self.tracking(lastUpdated="2026-12-20", trainingLog=[training("2026-12-14", "Test", None, uebungen=0)])
        self.assertEqual(self.aufruf("check", "--heute", HEUTE)[1], "trainingLog[0] (2026-12-14): gezählte Einheit braucht "
                         "mindestens zwei verschiedene Übungen (id nichtleerer Text, kein Warmup); sonst als "
                         "Mini loggen.\n")

    def test_typen_der_felder(self):
        self.gesundheit()
        self.tracking(lastUpdated=42, aktivitaetLog=[{"datum": "2026-12-10", "was": [], "notiz": 1}],
                      supplementLog=[{"datum": "2026-12-11", "aenderung": None}],
                      trainingLog=[training("2026-12-12", "Mini", None, uebungen=0) | {
                          "uebungen": [{"stufe": "normal", "ergebnis": 5}]}])
        code, aus, _ = self.aufruf("check", "--heute", HEUTE)
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines(), [
            "trainingLog[0] (2026-12-12).uebungen[0]: Pflichtfeld id fehlt.",
            "trainingLog[0] (2026-12-12).uebungen[0]: ergebnis muss Text sein.",
            "aktivitaetLog[0] (2026-12-10): was muss Text sein.",
            "aktivitaetLog[0] (2026-12-10): notiz muss Text sein.",
            "supplementLog[0] (2026-12-11): aenderung muss Text sein.",
            "lastUpdated ist weder null noch ein gültiges Datum JJJJ-MM-TT."])

    def test_null_kcal_ist_ein_wert(self):
        self.tracking(lastUpdated="2026-12-20", essenLog=[essen("2026-12-20", "mahlzeit", 0, 0, "Etikett"),
                                                          essen("2026-12-20", "mahlzeit", None, 5, "geschätzt")])
        self.gesundheit()
        self.assertEqual(self.aufruf("check", "--heute", HEUTE)[0], 0)
        summe = ohne_nan(self.aufruf("tag-summe", "--datum", "2026-12-20")[1])
        self.assertEqual((summe["kcal"], summe["proteinG"], summe["ohneKcal"], summe["ohneProtein"]), (0, 5, 1, 0))


class UebersichtZumStichtag(Ordner):
    def seite(self, heute="2026-12-21"):
        code, aus, fehler = self.aufruf("uebersicht", "--heute", heute)
        self.assertEqual((code, fehler), (0, ""))
        return (self.ordner / "uebersicht.html").read_text(encoding="utf-8")

    def test_datiertes_wird_gefiltert(self):
        self.gesundheit(defizitGesperrt=False, trainingsRahmen=None)
        self.tracking(
            lastUpdated="2026-12-30",
            zaehler={"planStart": None, "einstiegstest": "2026-12-25", "gezaehlteEinheiten": 0},
            meilensteine=[{"id": "m1", "ziel": "Erster Klimmzug", "erreichtAm": "2026-12-28"}],
            bestwerte={"stand": "2026-12-28", "werte": {"klimmzug": {"wert": 1, "einheit": "Wdh", "datum": "2026-12-28"}}},
            uebungen={"klimmzug": {"stufe": "frei", "letztesErgebnis": "1×1", "letztesDatum": "2026-12-28",
                                   "naechsterSchritt": "2", "bewertung": None}},
            beschwerdeLog=[{"datum": "2026-12-10", "was": "Schulter", "betrifft": [], "status": "vorbei",
                            "vorbeiAm": "2026-12-27"},
                           {"datum": "2026-12-26", "was": "Knie", "betrifft": [], "status": "offen", "vorbeiAm": None}])
        seite = self.seite()
        self.assertIn("Erster Klimmzug <span class=\"leise\">(offen)</span>", seite)
        self.assertNotIn("erreicht am", seite)
        self.assertNotIn("<h3>Bestwerte</h3>", seite)
        # Übungen mit letztesDatum nach dem Stichtag erscheinen nicht.
        self.assertNotIn("klimmzug", seite)
        self.assertNotIn("1×1", seite)
        self.assertIn("Schulter", seite)
        self.assertNotIn("Knie", seite)
        self.assertIn("<h2>Nächste Basis der Rotation</h2>", seite)
        self.assertIn("Der Einstiegstest steht noch aus.", seite)
        self.assertNotIn("Erst den erlaubten Rahmen klären.", seite)

    def test_rahmen_klaeren_bei_sperre(self):
        self.gesundheit(defizitGesperrt=True, trainingsRahmen="  ")
        self.tracking()
        self.assertIn('<p class="hinweis">Erst den erlaubten Rahmen klären.</p>', self.seite())
        self.gesundheit(defizitGesperrt=True, trainingsRahmen="nur Gehen und Mobilität")
        self.assertNotIn("Erst den erlaubten Rahmen klären.", self.seite())

    def test_tabellen_brechen_um(self):
        self.gesundheit()
        self.tracking()
        seite = self.seite()
        for regel in ("html,body{overflow-x:hidden}", "overflow-wrap:anywhere", ".scroll{overflow-x:auto;max-width:100%}"):
            self.assertIn(regel, seite)


class UmplanenMittenInDerWoche(Ordner):
    """Grenze je Tag: vor sperreSeit die Untergrenze, ab sperreSeit die Erhaltung (Datum aus JJJJ-KWnn.md)."""

    def woche_1800(self):
        return woche({t: tag(t, [("Reis", "1.100", "40"), ("Quark", "700", "40")], ("1.800", "80")) for t in TAGE})

    def plan(self, text, name="2026-KW49.md"):
        self.schreibe(f"essensplan/{name}", text)
        return self.aufruf("plan-summe", f"essensplan/{name}")

    def gesperrt(self, sperre_seit, **mehr):
        self.gesundheit({"untergrenzeKcal": 1700, "erhaltungKcalSchaetzung": 2206, "zielKcal": 1800},
                        defizitGesperrt=True, sperreSeit=sperre_seit, **mehr)

    def test_sperre_ab_donnerstag(self):
        # KW49 2026: Montag 30.11., Donnerstag 03.12.
        self.gesperrt("2026-12-03")
        code, aus, _ = self.plan(self.woche_1800())
        ok = "Summenzeile 1.800 kcal, 80 g | in Ordnung (geprüft gegen Untergrenze 1.700 kcal)"
        unter = "Summenzeile 1.800 kcal, 80 g | unter Erhaltung 2.206 kcal"
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines(), [
            "Defizit gesperrt seit 03.12.2026: Tage ab diesem Datum gegen die Erhaltung, davor gegen die Untergrenze"]
            + [f"{t}: gerechnet 1.800 kcal, 80 g Protein | {ok}" for t in TAGE[:3]]
            + [f"{t}: gerechnet 1.800 kcal, 80 g Protein | {unter}" for t in TAGE[3:]]
            + [f"4 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}"])

    def test_strenger_fall_ohne_woche_oder_ohne_sperre_seit(self):
        self.gesperrt("2026-12-03")
        self.assertEqual(self.plan(self.woche_1800(), name="plan.md"),
                         (2, "", "Die Plandatei muss JJJJ-KWnn.md heißen (gültige Kalenderwoche, Jahr 2000 bis 2100), "
                                 "z. B. essensplan/2027-KW02.md.\n"))
        for sperre, name in ((None, "2026-KW49.md"),):
            with self.subTest(sperre=sperre, name=name):
                self.gesperrt(sperre)
                code, aus, _ = self.plan(self.woche_1800(), name=name)
                self.assertEqual(code, 1)
                self.assertEqual(aus.splitlines()[0], "Defizit gesperrt: geprüft wird gegen die Erhaltung")
                self.assertEqual(len(zeile_fuer(aus, "Montag: gerechnet 1.800 kcal, 80 g Protein | Summenzeile "
                                                      "1.800 kcal, 80 g | unter Erhaltung 2.206 kcal")), 1)

    def test_kaputtes_sperre_seit_und_trainingsrahmen_sind_befunde(self):
        for sperre, befund in (("irgendwann", "gesundheit.sperreSeit ist weder null noch ein gültiges Datum "
                                              "JJJJ-MM-TT. profile.json korrigieren."),
                               ("2099-01-01", "gesundheit.sperreSeit liegt in der Zukunft. profile.json korrigieren.")):
            with self.subTest(sperre=sperre):
                self.gesperrt(sperre)
                code, aus, _ = self.plan(self.woche_1800())
                self.assertEqual((code, aus.splitlines()[:2]), (1, ["Defizit gesperrt: geprüft wird gegen die "
                                                                    "Erhaltung", befund]))
        self.gesundheit({"untergrenzeKcal": 1700}, defizitGesperrt=False, trainingsRahmen=5)
        code, aus, _ = self.plan(self.woche_1800())
        self.assertEqual((code, aus.splitlines()[0]), (1, "gesundheit.trainingsRahmen ist weder null noch Text. "
                                                          "profile.json korrigieren."))

    def test_datum_in_der_ueberschrift_muss_zur_woche_passen(self):
        self.profil(untergrenzeKcal=1700)
        text = woche({"Montag": tag("Montag 30.11.", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")),
                      "Dienstag": tag("Dienstag 02.12.2026", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80"))})
        code, aus, _ = self.plan(text)
        self.assertEqual((code, aus.splitlines()[0]), (1, "Überschrift „## Dienstag 02.12.2026“: Datum passt nicht "
                                                          "zur Kalenderwoche im Dateinamen (erwartet 01.12.)."))
        self.assertEqual(aus.splitlines()[-1], f"1 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}")

    def test_einkaufsliste_nur_nach_sonntag(self):
        self.profil(untergrenzeKcal=1700)
        self.assertEqual(self.plan(woche())[0], 0)  # woche() endet mit ## Einkaufsliste nach dem Sonntag
        davor = woche({"Samstag": "## Einkaufsliste\n\n| Produkt | Menge |\n|---|---|\n\n"
                                  + tag("Samstag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80"))})
        code, aus, _ = self.plan(davor)
        self.assertEqual((code, aus.splitlines()[0]), (1, "Überschrift „Einkaufsliste“ zwischen den Tagen; dort "
                                                          "sind nur die Tagesüberschriften erlaubt."))
        vorne = woche().replace("# Essensplan\n", "# Essensplan KW 49\n\n## Einkaufsliste\n")
        code, aus, _ = self.plan(vorne)
        self.assertEqual((code, aus.splitlines()[0]), (1, "Überschrift „Einkaufsliste“ vor dem ersten Tag; davor "
                                                          "steht nur der Titel."))


class Robust(Ordner):
    def test_sehr_lange_ganzzahl(self):
        self.schreibe("tracking.json", json.dumps(VORLAGE).replace('"gezaehlteEinheiten": 0',
                                                                   '"gezaehlteEinheiten": 1' + "0" * 4500))
        self.gesundheit()
        code, aus, fehler = self.aufruf("check", "--heute", HEUTE)
        if not getattr(sys, "get_int_max_str_digits", int)():  # vor Python 3.9.14 liest json auch solche Zahlen
            self.assertEqual((code, aus, fehler), (1, "zaehler.gezaehlteEinheiten stimmt nicht mit trainingLog überein: "
                                                      "laut Log 0. Zähler korrigieren.\n", ""))
            for befehl in (["lage"], ["tag-summe"], ["uebersicht"]):
                with self.subTest(befehl=befehl[0]):
                    self.assertEqual(self.aufruf(*befehl)[::2], (0, ""))
            return
        self.assertEqual((code, aus, fehler), (1, "tracking.json lässt sich nicht parsen (Zeile ?). Datei reparieren.\n", ""))
        for befehl in (["lage"], ["tag-summe"], ["uebersicht"]):
            with self.subTest(befehl=befehl[0]):
                self.assertEqual(self.aufruf(*befehl), (2, "", "tracking.json lässt sich nicht lesen (Zeile ?). "
                                                               "Datei reparieren, dann erneut aufrufen.\n"))

    def test_extreme_und_gleiche_werte(self):
        self.gesundheit()
        for kg, erwartet in ((1e20, "Gewichtswerte außerhalb des darstellbaren Bereichs; Log prüfen."),
                             (82.0, '<polyline class="schnitt"')):
            with self.subTest(kg=kg):
                self.tracking(gewichtLog=[dict(gewicht(f"2026-12-{t}", kg), bestaetigt=True) for t in (18, 19, 20)])
                code, aus, fehler = self.aufruf("uebersicht", "--heute", "2026-12-21")
                self.assertEqual((code, fehler), (0, ""))
                self.assertIn(erwartet, (self.ordner / "uebersicht.html").read_text(encoding="utf-8"))
                code, aus, fehler = self.aufruf("lage", "--heute", "2026-12-21")
                self.assertEqual((code, fehler), (0, ""))
                self.assertEqual(ohne_nan(aus)["siebenTageSchnittKg"], kg)


if __name__ == "__main__":
    unittest.main()
