"""Tests für werkzeug/fitness.py: Aufruf als Unterprozess, wie ein Nutzer.

Alle Testdaten sind erfunden und liegen in temporären Ordnern. Die Tests mit
"gegenprobe" im Namen stellen Fälle aus der Prüfung vom 20.12.2026 nach.
"""

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WERKZEUG = Path(__file__).resolve().parent.parent / "fitness.py"
VORLAGE = json.loads((WERKZEUG.parent.parent / "vorlagen" / "tracking.json").read_text(encoding="utf-8"))
VORLAGE_PROFIL = json.loads((WERKZEUG.parent.parent / "vorlagen" / "profile.json").read_text(encoding="utf-8"))
HEUTE = "2027-01-31"  # Stichtag für check, damit kein Test vom Kalendertag abhängt
UEBUNGEN = ["liegestuetz", "kniebeuge", "rudern"]
TAGE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
SCHLUSS_BEFUND = "Zeilen und Summen im Essensplan korrigieren."


def aufruf(*argumente, cwd=None):
    ergebnis = subprocess.run(
        [sys.executable, "-X", "utf8", str(WERKZEUG), *argumente],
        capture_output=True, text=True, encoding="utf-8", cwd=cwd,
    )
    return ergebnis.returncode, ergebnis.stdout, ergebnis.stderr


def uebung(uid):
    return {"id": uid, "stufe": "normal", "ergebnis": "3×10"}


def training(datum, laenge="Standard", basis="A", uebungen=None):
    """Gezählte Einheiten bekommen ohne Angabe so viele Übungen, wie sie zum Zählen brauchen."""
    if uebungen is None:
        uebungen = 0 if laenge == "Mini" else 2
    return {"datum": datum, "basis": basis, "laenge": laenge, "minuten": None,
            "uebungen": [uebung(uid) for uid in UEBUNGEN[:uebungen]], "notiz": ""}


def gewicht(datum, kg):
    return {"datum": datum, "kg": kg, "notiz": ""}


def essen(datum, art, kcal, protein, quelle):
    return {"datum": datum, "art": art, "was": "Testessen", "kcal": kcal, "proteinG": protein, "quelle": quelle}


def ohne_nan(text):
    def ablehnen(wert):
        raise ValueError(f"ungültiges JSON: {wert}")
    return json.loads(text, parse_constant=ablehnen)


class Ordner(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ordner = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def schreibe(self, name, inhalt, kodierung="utf-8"):
        pfad = self.ordner / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        if not isinstance(inhalt, str):
            inhalt = json.dumps(inhalt, ensure_ascii=False)
        pfad.write_text(inhalt, encoding=kodierung)
        return pfad

    def tracking(self, **aenderungen):
        daten = copy.deepcopy(VORLAGE)
        daten.update(aenderungen)
        self.schreibe("tracking.json", daten)
        return daten

    def profil(self, gesperrt=False, **ernaehrung):
        self.gesundheit(ernaehrung, defizitGesperrt=gesperrt)

    def gesundheit(self, ernaehrung=None, **gesundheit):
        """Vollständiges Profil aus der Vorlage; keinWiegen und defizitGesperrt ohne Angabe false."""
        profil = copy.deepcopy(VORLAGE_PROFIL)
        profil["gesundheit"].update({"keinWiegen": False, "defizitGesperrt": False, **gesundheit})
        profil["ernaehrung"].update(ernaehrung or {})
        self.schreibe("profile.json", profil)
        return profil

    def aufruf(self, *argumente):
        return aufruf("--ordner", str(self.ordner), *argumente)


# ---------------------------------------------------------------- check

class CheckTests(Ordner):
    def setUp(self):
        super().setUp()
        self.gesundheit()

    def check(self):
        return self.aufruf("check", "--heute", HEUTE)

    def test_leere_vorlage_ist_in_ordnung(self):
        self.tracking()
        code, aus, _ = self.check()
        self.assertEqual(code, 0)
        self.assertEqual(aus, "tracking.json in Ordnung (gewichtLog 0, messLog 0, trainingLog 0, aktivitaetLog 0, "
                              "essenLog 0, supplementLog 0, beschwerdeLog 0, laborLog 0)\nprofile.json in Ordnung\n")

    def test_null_gramm_protein_ist_gueltig_negatives_nicht(self):
        self.tracking(lastUpdated="2026-12-10", essenLog=[essen("2026-12-10", "mahlzeit", 90, 0, "Etikett")])
        code, aus, _ = self.check()
        self.assertEqual((code, aus.splitlines()[0][:25]), (0, "tracking.json in Ordnung "))
        self.tracking(lastUpdated="2026-12-10", essenLog=[essen("2026-12-10", "mahlzeit", 90, -1, "Etikett")])
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn("proteinG muss eine Zahl ab 0 sein", aus)

    def test_fehlender_schluessel(self):
        daten = copy.deepcopy(VORLAGE)
        del daten["messLog"]
        self.schreibe("tracking.json", daten)
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "Schlüssel fehlt: messLog. Aus vorlagen/tracking.json übernehmen.\n")

    def test_fehlende_erhaltungspausen_ist_befund(self):
        daten = copy.deepcopy(VORLAGE)
        del daten["phase"]["B"]["erhaltungspausen"]
        self.schreibe("tracking.json", daten)
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "Schlüssel fehlt: phase.B.erhaltungspausen. Aus vorlagen/tracking.json übernehmen.\n")

    def test_unsortiertes_log_nennt_index_und_datum_ohne_wert(self):
        self.tracking(lastUpdated="2026-12-10", gewichtLog=[gewicht("2026-12-05", 91.3), gewicht("2026-12-03", 91.7)])
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "gewichtLog[1] (2026-12-03): nicht chronologisch. gewichtLog nach datum sortieren.\n")
        self.assertNotIn("91", aus)

    def test_falscher_zaehler(self):
        self.tracking(lastUpdated="2026-12-10",
                      trainingLog=[training("2026-12-01", "Test", None), training("2026-12-03"),
                                   training("2026-12-04", "Mini", None)],
                      zaehler={"planStart": "2026-12-01", "einstiegstest": "2026-12-01", "gezaehlteEinheiten": 3})
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "zaehler.gezaehlteEinheiten stimmt nicht mit trainingLog überein: laut Log 2. "
                              "Zähler korrigieren.\n")

    def test_fehlende_datei_gibt_2(self):
        code, aus, fehler = self.check()
        self.assertEqual(code, 2)
        self.assertEqual(aus, "")
        self.assertEqual(fehler, f"tracking.json fehlt in {self.ordner}. Vorlage aus vorlagen/ kopieren "
                                 "oder --ordner angeben.\n")

    def test_doppeltes_gewichtsdatum_ist_befund(self):
        self.tracking(lastUpdated="2026-12-10", gewichtLog=[gewicht("2026-12-05", 82), gewicht("2026-12-05", 100)])
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "gewichtLog[1] (2026-12-05): zweiter Eintrag für dieses Datum. Je Datum ein Wert; "
                              "eine Korrektur ersetzt den ersten Eintrag.\n")

    def test_gegenprobe_status_liste_ohne_traceback(self):
        self.tracking(lastUpdated="2026-12-10", beschwerdeLog=[
            {"datum": "2026-12-05", "was": "Test", "betrifft": ["rudern"], "status": [], "vorbeiAm": None}])
        code, aus, fehler = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "beschwerdeLog[0] (2026-12-05): status hat keinen erlaubten Wert. "
                              "Erlaubt: offen, vorbei.\n")
        self.assertEqual(fehler, "")

    def test_gegenprobe_log_ist_zahl_ohne_traceback(self):
        self.tracking(essenLog=1)
        code, aus, fehler = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "essenLog ist keine Liste. Form aus vorlagen/tracking.json übernehmen.\n")
        self.assertEqual(fehler, "")

    def test_gegenprobe_kg_als_text_und_nan_ohne_wert(self):
        daten = copy.deepcopy(VORLAGE)
        daten.update(lastUpdated="2026-12-10", gewichtLog=[gewicht("2026-12-05", "82,5"), gewicht("2026-12-06", 0)])
        self.schreibe("tracking.json", json.dumps(daten).replace('"kg": 0', '"kg": NaN'))
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "gewichtLog[0] (2026-12-05): kg muss eine Zahl über 0 sein (keine Zeichenkette, kein NaN).\n"
                              "gewichtLog[1] (2026-12-06): kg muss eine Zahl über 0 sein (keine Zeichenkette, kein NaN).\n")
        self.assertNotIn("82", aus)

    def test_gegenprobe_fehlendes_kg_und_phase_null(self):
        self.tracking(lastUpdated="2026-12-10", gewichtLog=[{"datum": "2026-12-05", "notiz": ""}], phase=None)
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "phase ist kein Objekt. Form aus vorlagen/tracking.json übernehmen.\n"
                              "gewichtLog[0] (2026-12-05): Pflichtfeld kg fehlt.\n")

    def test_gegenprobe_mini_mit_basis(self):
        self.tracking(lastUpdated="2026-12-10", trainingLog=[training("2026-12-05", "Mini", "B")])
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "trainingLog[0] (2026-12-05): basis muss bei Test und Mini null sein.\n")

    def test_gegenprobe_pause_rueckwaerts(self):
        daten = copy.deepcopy(VORLAGE)
        daten["phase"]["B"]["erhaltungspausen"] = [{"von": "2026-12-20", "bis": "2026-12-10"}]
        self.schreibe("tracking.json", daten)
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "phase.B.erhaltungspausen[0] (2026-12-20): bis liegt vor von.\n")

    def test_gegenprobe_leere_kurzansage(self):
        self.tracking(offeneAnsage={"datum": "2026-12-20", "basis": "A", "laenge": "Kurz", "uebungen": []})
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "offeneAnsage: uebungen ist leer. Eine Ansage nennt mindestens eine Übung.\n")

    def test_gegenprobe_datum_ausserhalb_des_bereichs(self):
        self.tracking(lastUpdated="2026-12-10", gewichtLog=[gewicht("0001-01-01", 82)])
        code, aus, _ = self.check()
        self.assertEqual(code, 1)
        self.assertEqual(aus, "gewichtLog[0]: datum fehlt oder ist kein gültiges JJJJ-MM-TT (2000 bis 2100).\n")


class ProfilTypTests(Ordner):
    def test_gegenprobe_profil_abschnitt_ist_zahl_in_allen_befehlen(self):
        self.tracking()
        self.schreibe("essensplan/w.md", "## Montag\n")
        for abschnitt in ("alltag", "ernaehrung", "gesundheit"):
            self.schreibe("profile.json", {abschnitt: 3})
            for befehl in (["check"], ["lage", "--heute", "2026-12-21"], ["tag-summe", "--datum", "2026-12-21"],
                           ["plan-summe", "essensplan/w.md", "--untergrenze", "1.800"]):
                with self.subTest(abschnitt=abschnitt, befehl=befehl[0]):
                    code, _, fehler = self.aufruf(*befehl)
                    self.assertEqual(code, 2)
                    self.assertEqual(fehler, f"profile.json: {abschnitt} ist kein Objekt. "
                                             "Abschnitt aus vorlagen/profile.json übernehmen.\n")


# ---------------------------------------------------------------- lage

class LageTests(Ordner):
    def setUp(self):
        super().setUp()
        self.gesundheit()

    def lage(self, heute):
        code, aus, _ = self.aufruf("lage", "--heute", heute)
        self.assertEqual(code, 0)
        return ohne_nan(aus)

    def test_schnitt_erst_ab_drei_werten(self):
        self.tracking(gewichtLog=[gewicht("2026-12-15", 90.0), gewicht("2026-12-18", 89.5)])
        lage = self.lage("2026-12-20")
        self.assertIsNone(lage["siebenTageSchnittKg"])
        self.assertIsNone(lage["tempoObergrenzeKgProWoche"])
        self.assertEqual(lage["anzahlWerteSiebenTage"], 2)
        self.assertEqual(lage["letzterWertKg"], 89.5)

    def test_gegenprobe_erster_wert_des_tages_zaehlt(self):
        self.tracking(gewichtLog=[gewicht("2026-12-07", 91.0), gewicht("2026-12-14", 90.0),
                                  gewicht("2026-12-18", 89.5), gewicht("2026-12-20", 89.2),
                                  gewicht("2026-12-20", 100.0)])
        lage = self.lage("2026-12-20")
        self.assertEqual(lage["siebenTageSchnittKg"], 89.57)
        self.assertEqual(lage["anzahlWerteSiebenTage"], 3)
        self.assertEqual(lage["letzterWertKg"], 89.2)
        self.assertEqual(lage["tempoObergrenzeKgProWoche"], 0.9)
        self.assertIsNone(lage["schnittDerSiebenTageDavorKg"])

    def test_wochengrenze_montag_und_wochenlisten(self):
        # 2026-12-21 ist ein Montag; die Einheit am Sonntag davor gehört zu KW51.
        self.tracking(trainingLog=[training("2026-12-20"), training("2026-12-21", basis="B"),
                                   training("2026-12-21", "Mini", None)],
                      offeneAnsage={"datum": "2026-12-21", "basis": "A", "laenge": "Kurz",
                                    "uebungen": [{"id": "x", "stufe": "y", "soll": "3×5"}]})
        lage = self.lage("2026-12-21")
        self.assertEqual(lage["einheitenDieseWoche"], 1)
        self.assertEqual(lage["letzteGezaehlteEinheit"], "2026-12-21")
        self.assertEqual(lage["tageSeitLetzterEinheit"], 0)
        self.assertEqual(lage["offeneAnsageVom"], "2026-12-21")
        self.assertEqual(lage["einheitenProWoche"], [
            {"kw": "2026-KW48", "gezaehlt": 0}, {"kw": "2026-KW49", "gezaehlt": 0},
            {"kw": "2026-KW50", "gezaehlt": 0}, {"kw": "2026-KW51", "gezaehlt": 1},
            {"kw": "2026-KW52", "gezaehlt": 1}])

    def test_gegenprobe_rueckblick_zum_stichtag(self):
        daten = copy.deepcopy(VORLAGE)
        daten.update(trainingLog=[training("2027-01-04", "Test", None), training("2027-01-07")],
                     offeneAnsage={"datum": "2027-01-11", "basis": "B", "laenge": "Kurz",
                                   "uebungen": [{"id": "x", "stufe": "y", "soll": "2×10"}]},
                     gewichtLog=[gewicht(f"2027-01-{t:02d}", 82.0) for t in range(5, 12)])
        daten["phase"]["aktuell"] = "B"
        daten["phase"]["B"]["start"] = "2027-01-11"
        self.schreibe("tracking.json", daten)
        sonntag = self.lage("2027-01-10")
        self.assertEqual((sonntag["phase"], sonntag["offeneAnsageVom"]), ("A", None))
        self.assertEqual(sonntag["wochenSchnitteKg"][-1], {"kw": "2027-KW01", "schnittKg": 82.0, "werte": 6})
        montag_davor = self.lage("2027-01-04")
        self.assertEqual(montag_davor["einheitenDieseWoche"], 1)
        self.assertEqual(self.lage("2027-01-11")["phase"], "B")

    def test_gegenprobe_extreme_stichtage_geben_2(self):
        self.tracking()
        for heute in ("0001-01-01", "9999-12-31"):
            with self.subTest(heute=heute):
                code, _, fehler = self.aufruf("lage", "--heute", heute)
                self.assertEqual(code, 2)
                self.assertEqual(fehler, "--heute braucht ein Datum JJJJ-MM-TT zwischen 2000-01-01 und 2100-12-31.\n")

    def test_gegenprobe_nan_im_log_ergibt_gueltiges_json(self):
        daten = copy.deepcopy(VORLAGE)
        daten["gewichtLog"] = [gewicht("2026-12-18", 0), gewicht("2026-12-19", 82.0), gewicht("2026-12-20", 82.0)]
        self.schreibe("tracking.json", json.dumps(daten).replace('"kg": 0', '"kg": NaN'))
        lage = self.lage("2026-12-20")
        self.assertEqual((lage["anzahlWerteSiebenTage"], lage["siebenTageSchnittKg"]), (2, None))


# ---------------------------------------------------------------- plan-summe

def tag(name, zeilen, summe, kopf="| Zutat | Menge | kcal | Protein g | Quelle |\n|---|---|---|---|---|\n"):
    text = f"## {name}\n\n{kopf}"
    for zutat, kcal, protein in zeilen:
        text += f"| {zutat} | 1 | {kcal} | {protein} | Etikett |\n"
    if summe is not None:
        text += f"| **Summe** | | {summe[0]} | {summe[1]} | |\n"
    return text + "\n"


def woche(abweichend=None, tage=TAGE):
    """Gültige Tage zu 1.900 kcal und 80 g; abweichend ersetzt einzelne Tage durch fertigen Text."""
    abweichend = abweichend or {}
    text = "# Essensplan\n\n"
    for name in tage:
        text += abweichend.get(name, tag(name, [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")))
    return text + "## Einkaufsliste\n\n- Reis: 1 kg\n- Quark: 2 × 500 g; Markt A; 0,89 €; Angebot bis 09.01.\n"


def zeile_fuer(aus, anfang):
    return [z for z in aus.splitlines() if z.startswith(anfang)]


class PlanSummeTests(Ordner):
    def plan(self, text, *extra, kodierung="utf-8"):
        self.schreibe("essensplan/2026-KW52.md", text, kodierung)
        return self.aufruf("plan-summe", "essensplan/2026-KW52.md", *extra)

    def test_volle_woche_mit_tausenderpunkt_und_dezimalkomma(self):
        self.profil(untergrenzeKcal=1800)
        montag = tag("Montag", [("Eintopf", "1.250", "60,5"), ("Brot", "600", "20,4")], ("1.850", "80,9"))
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(code, 0)
        self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.850 kcal, 80,9 g Protein | "
                                                     "Summenzeile 1.850 kcal, 80,9 g | in Ordnung (geprüft gegen Untergrenze 1.800 kcal)"])
        self.assertEqual(aus.splitlines()[-1], "Essensplan in Ordnung, 7 Tage geprüft")

    def test_strich_ist_leere_zelle_und_befund(self):
        self.profil(untergrenzeKcal=1800)
        montag = tag("Montag", [("Eintopf", "1.200", "30"), ("Quark", "700", "50"), ("Wasser", "-", "-")], ("1.900", "80"))
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Montag"), [
            "Montag: gerechnet 1.900 kcal, 80 g Protein | Summenzeile 1.900 kcal, 80 g | "
            "Tabellenzeile 5, Spalte kcal: leere Zelle; Tabellenzeile 5, Spalte Protein g: leere Zelle"])

    def test_gegenprobe_summe_um_eins_daneben(self):
        self.profil(untergrenzeKcal=1700)
        dienstag = tag("Dienstag", [("Reis", "1.100", "30"), ("Quark", "700", "50")], ("1.801", "80"))
        code, aus, _ = self.plan(woche({"Dienstag": dienstag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Dienstag"), ["Dienstag: gerechnet 1.800 kcal, 80 g Protein | "
                                                       "Summenzeile 1.801 kcal, 80 g | Summe kcal weicht ab (geprüft gegen Untergrenze 1.700 kcal)"])
        self.assertEqual(aus.splitlines()[-1], f"1 Befund(e), 7 Tage geprüft. {SCHLUSS_BEFUND}")

    def test_tag_unter_untergrenze_aus_profile(self):
        self.profil(untergrenzeKcal=1800)
        mittwoch = tag("Mittwoch", [("Suppe", "900", "40")], ("900", "40"))
        code, aus, _ = self.plan(woche({"Mittwoch": mittwoch}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Mittwoch"), ["Mittwoch: gerechnet 900 kcal, 40 g Protein | "
                                                       "Summenzeile 900 kcal, 40 g | unter Untergrenze 1.800 kcal"])

    def test_gegenprobe_anzeige_rundet_nicht_ueber_die_grenze(self):
        self.profil(untergrenzeKcal=1700)
        # exakte Anzeige, nie auf die Grenze gerundet
        mittwoch = tag("Mittwoch", [("Suppe", "1.000", "20"), ("Brot", "699,999", "20")], ("1.699,999", "40"))
        code, aus, _ = self.plan(woche({"Mittwoch": mittwoch}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Mittwoch"), ["Mittwoch: gerechnet 1.699,999 kcal, 40 g Protein | "
                                                       "Summenzeile 1.699,999 kcal, 40 g | unter Untergrenze 1.700 kcal"])

    def test_gegenprobe_freiere_mahlzeit_wird_gegen_untergrenze_geprueft(self):
        self.profil(untergrenzeKcal=1700)
        samstag = tag("Samstag", [("Frühstück", "500", "30"), ("Freiere Mahlzeit Pizza", "250", "28")], ("750", "58"))
        code, aus, _ = self.plan(woche({"Samstag": samstag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Samstag"), ["Samstag: gerechnet 750 kcal, 58 g Protein | "
                                                      "Summenzeile 750 kcal, 58 g | unter Untergrenze 1.700 kcal"])

    def test_zu_viele_freiere_mahlzeiten(self):
        self.profil(untergrenzeKcal=1700)
        frei = tag("Samstag", [("Freiere Mahlzeit Pizza", "1.200", "50"), ("Quark", "700", "30")], ("1.900", "80"))
        code, aus, _ = self.plan(woche({"Samstag": frei, "Sonntag": frei.replace("## Samstag", "## Sonntag")}))
        self.assertEqual(code, 1)
        self.assertIn("Freiere Mahlzeiten: 2 in der Woche, erlaubt 1 (ernaehrung.freiereMahlzeitProWoche).",
                      aus.splitlines())

    def test_alter_marker_ist_befund(self):
        self.profil(untergrenzeKcal=1700)
        samstag = tag("Samstag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")).replace(
            "## Samstag\n\n", "## Samstag\n\nFreiere Mahlzeit: ohne Nachrechnen\n\n")
        code, aus, _ = self.plan(woche({"Samstag": samstag}))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[0], "Die Zeile „Freiere Mahlzeit: ohne Nachrechnen“ gilt nicht mehr. "
                                              "Freiere Mahlzeit als Tabellenzeile „Freiere Mahlzeit …“ mit vorsichtig "
                                              "niedrig geschätzten Werten eintragen.")

    def test_summenzeile_fehlt(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan(woche({"Freitag": tag("Freitag", [("Reis", "1.200", "30"), ("Quark", "700", "20")], None)}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Freitag"), ["Freitag: gerechnet 1.900 kcal, 50 g Protein | "
                                                      "Summenzeile keine | Summenzeile fehlt (geprüft gegen Untergrenze 1.800 kcal)"])

    def test_gegenprobe_zutat_nach_summe(self):
        self.profil(untergrenzeKcal=1800)
        freitag = tag("Freitag", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80")).rstrip("\n") + "\n| Öl | 1 | 500 | 0 | x |\n\n"
        code, aus, _ = self.plan(woche({"Freitag": freitag}))
        self.assertEqual(code, 1)
        self.assertEqual(zeile_fuer(aus, "Freitag"), ["Freitag: gerechnet 1.900 kcal, 80 g Protein | Summenzeile "
                                                      "1.900 kcal, 80 g | Zeile nach der Summenzeile; Summe muss die "
                                                      "letzte Zeile sein (geprüft gegen Untergrenze 1.800 kcal)"])

    def test_kein_tagesabschnitt(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan("# Plan\n\n## Einkaufsliste\n")
        self.assertEqual(code, 1)
        self.assertEqual(aus, "Kein Tagesabschnitt gefunden (## Montag bis ## Sonntag). Überschriften prüfen.\n")

    def test_gegenprobe_sechs_tage_sind_befund(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan(woche(tage=TAGE[1:]))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[0], "Wochentage: erwartet Montag bis Sonntag je einmal in dieser "
                                              "Reihenfolge, gefunden: Dienstag, Mittwoch, Donnerstag, Freitag, "
                                              "Samstag, Sonntag.")
        self.assertEqual(aus.splitlines()[-1], f"1 Befund(e), 6 Tage geprüft. {SCHLUSS_BEFUND}")

    def test_gegenprobe_sieben_montage_sind_befund(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan(woche(tage=["Montag"] * 7))
        self.assertEqual(code, 1)
        self.assertTrue(any(z.startswith("Wochentage: erwartet Montag bis Sonntag") for z in aus.splitlines()))

    def test_gegenprobe_datum_nach_wochentag_erlaubt_anderer_text_nicht(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan(woche({"Montag": tag("Montag 21.12.", [("Reis", "1.200", "30"), ("Quark", "700", "50")], ("1.900", "80"))}))
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 7 Tage geprüft"))
        code, aus, _ = self.plan(woche({"Montag": tag("Montag Ruhetag", [("Reis", "400", "20")], ("400", "20"))}))
        self.assertEqual(code, 1)
        self.assertEqual(aus.splitlines()[0], "Überschrift „## Montag Ruhetag“: nach dem Wochentag ist nur ein "
                                              "Datum erlaubt (z. B. „## Montag 11.01.“).")

    def test_startwoche_mit_ab(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan(woche(tage=TAGE[2:]), "--ab", "Mittwoch")
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 5 Tage geprüft"))

    def test_gegenprobe_bom_vor_erstem_tag(self):
        self.profil(untergrenzeKcal=1800)
        code, aus, _ = self.plan(woche(), kodierung="utf-8-sig")
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 7 Tage geprüft"))

    def test_gegenprobe_strenge_zahlen(self):
        self.profil(untergrenzeKcal=1800)
        faelle = {"1800 kJ": "keine gültige Zahl (nur Ziffern in deutscher Schreibweise, keine Einheit)",
                  "1.8.0.0,0": "keine gültige Zahl (nur Ziffern in deutscher Schreibweise, keine Einheit)",
                  "9" * 320: "Zahl mit mehr als sieben Stellen"}
        for zelle, meldung in faelle.items():
            with self.subTest(zelle=zelle[:12]):
                code, aus, fehler = self.plan(woche({"Montag": tag("Montag", [("Reis", zelle, "80")], ("1.900", "80"))}))
                self.assertEqual((code, fehler), (1, ""))
                self.assertEqual(zeile_fuer(aus, "Montag"), [f"Montag: gerechnet 0 kcal, 0 g Protein | Summenzeile "
                                                             f"1.900 kcal, 80 g | Tabellenzeile 3, Spalte kcal: {meldung}"])

    def test_gegenprobe_schmales_geschuetztes_leerzeichen(self):
        self.profil(untergrenzeKcal=1800)
        montag = tag("Montag", [("Reis", "1\u202f200", "30"), ("Quark", "700", "50")], ("1\u00a0900", "80"))
        code, aus, _ = self.plan(woche({"Montag": montag}))
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 7 Tage geprüft"))

    def test_ohne_untergrenze_ist_bedienfehler(self):
        self.profil()
        code, _, fehler = self.plan(woche())
        self.assertEqual(code, 2)
        self.assertEqual(fehler, "Keine Untergrenze: --untergrenze angeben oder ernaehrung.untergrenzeKcal in "
                                 "profile.json setzen.\n")

    def test_fehlende_datei_gibt_2(self):
        code, _, fehler = self.aufruf("plan-summe", "essensplan/fehlt.md", "--untergrenze", "1.800")
        self.assertEqual(code, 2)
        self.assertEqual(fehler, "Essensplan essensplan/fehlt.md nicht gefunden. Pfad prüfen.\n")

    def test_gegenprobe_gesperrt_prueft_gegen_erhaltung(self):
        for gesperrt in (None, True):
            with self.subTest(gesperrt=gesperrt):
                self.profil(gesperrt=gesperrt, untergrenzeKcal=1700, erhaltungKcalSchaetzung=2206)
                code, aus, _ = self.plan(woche())
                self.assertEqual(code, 1)
                self.assertEqual(aus.splitlines()[0], "Defizit gesperrt: geprüft wird gegen die Erhaltung")
                self.assertEqual(zeile_fuer(aus, "Montag"), ["Montag: gerechnet 1.900 kcal, 80 g Protein | Summenzeile "
                                                             "1.900 kcal, 80 g | unter Erhaltung 2.206 kcal"])

    def test_gegenprobe_gesperrt_ohne_erhaltung_gibt_2(self):
        self.gesundheit({"untergrenzeKcal": 1700}, defizitGesperrt=True, arztFreigabe="nur Training")
        code, _, fehler = self.plan(woche())
        self.assertEqual(code, 2)
        self.assertEqual(fehler, "Defizit gesperrt (gesundheit.keinWiegen oder gesundheit.defizitGesperrt ist nicht "
                                 "false und keine gültige arztFreigabeDefizit), aber ernaehrung.erhaltungKcalSchaetzung "
                                 "fehlt. Erhaltung schätzen und eintragen, dann erneut prüfen.\n")

    def test_kein_wiegen_rechnet_keine_plaene(self):
        # keinWiegen, das nicht genau false ist, beendet plan-summe mit Exit 2, auch "true", 1 und fehlend.
        for wert in (True, "true", 1, None, "fehlt"):
            with self.subTest(keinWiegen=wert):
                gesundheit = {"defizitGesperrt": False} if wert == "fehlt" else {"defizitGesperrt": False,
                                                                                  "keinWiegen": wert}
                self.schreibe("profile.json", {"gesundheit": gesundheit, "ernaehrung": {
                    "untergrenzeKcal": 1800, "erhaltungKcalSchaetzung": 2206}})
                code, aus, fehler = self.plan(woche())
                self.assertEqual((code, aus, fehler), (2, "", "Modus ohne Wiegen und Zählen: Das Kit rechnet hier "
                                                             "keine Pläne und Tage.\n"))

    def test_offene_erhaltungspause_ist_gueltig(self):
        daten = copy.deepcopy(VORLAGE)
        daten["phase"]["B"]["erhaltungspausen"] = [{"von": "2026-12-20", "bis": None}]
        self.schreibe("tracking.json", daten)
        code, _, _ = self.aufruf("check", "--heute", HEUTE)
        self.assertEqual(code, 0)

    def test_arztfreigabe_defizit_hebt_sperre_auf(self):
        self.gesundheit({"untergrenzeKcal": 1800, "erhaltungKcalSchaetzung": 2206}, defizitGesperrt=True,
                        sperreSeit="2026-11-01", arztFreigabeDefizit={"datum": "2026-12-01", "rahmen":
                                                                      "Defizit bis 500 kcal", "erlaubtDefizit": True})
        code, aus, _ = self.plan(woche())
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 7 Tage geprüft"))

    def test_gegenprobe_freigabe_ist_streng(self):
        # alte (vor sperreSeit), künftige, verneinte, ohne erlaubtDefizit, leerer Rahmen; defizitGesperrt "false".
        gueltig = {"datum": "2026-12-01", "rahmen": "Defizit bis 500 kcal", "erlaubtDefizit": True}
        faelle = {
            "alt": dict(sperreSeit="2026-12-10", arztFreigabeDefizit=gueltig),
            "zukunft": dict(arztFreigabeDefizit={**gueltig, "datum": "2099-01-01"}),
            "verneint": dict(arztFreigabeDefizit={**gueltig, "erlaubtDefizit": False}),
            "als Text": dict(arztFreigabeDefizit={**gueltig, "erlaubtDefizit": "true"}),
            "ohne Feld": dict(arztFreigabeDefizit={"datum": "2026-12-01", "rahmen": "Defizit bis 500 kcal"}),
            "leerer Rahmen": dict(arztFreigabeDefizit={**gueltig, "rahmen": " "}),
            "sperreSeit kaputt": dict(sperreSeit="irgendwann", arztFreigabeDefizit=gueltig),
        }
        for name, gesundheit in faelle.items():
            with self.subTest(fall=name):
                self.gesundheit({"untergrenzeKcal": 1800, "erhaltungKcalSchaetzung": 2206},
                                defizitGesperrt=True, **gesundheit)
                code, aus, _ = self.plan(woche())
                self.assertEqual((code, aus.splitlines()[0]), (1, "Defizit gesperrt: geprüft wird gegen die Erhaltung"))
        self.gesundheit({"untergrenzeKcal": 1800, "erhaltungKcalSchaetzung": 2206}, defizitGesperrt="false")
        code, aus, _ = self.plan(woche())
        self.assertEqual((code, aus.splitlines()[0]), (1, "Defizit gesperrt: geprüft wird gegen die Erhaltung"))

    def test_gegenprobe_untergrenze_deutsch_und_nur_anheben(self):
        self.profil(untergrenzeKcal=1800)
        dienstag = tag("Dienstag", [("Reis", "1.050", "30"), ("Quark", "700", "50")], ("1.750", "80"))
        code, aus, _ = self.plan(woche({"Dienstag": dienstag}), "--untergrenze", "1.700")
        self.assertEqual(code, 1)
        self.assertTrue(zeile_fuer(aus, "Dienstag")[0].endswith("| unter Untergrenze 1.800 kcal"))
        code, aus, _ = self.plan(woche(), "--untergrenze", "1.950")
        self.assertEqual(code, 1)
        self.assertTrue(zeile_fuer(aus, "Montag")[0].endswith("| unter Untergrenze 1.950 kcal"))

    def test_gegenprobe_untergrenze_nan_und_zu_niedrig(self):
        self.profil(untergrenzeKcal=1800)
        for wert in ("nan", "inf", "1.000", "1.200"):
            with self.subTest(wert=wert):
                code, _, fehler = self.plan(woche(), "--untergrenze", wert)
                self.assertEqual(code, 2)
                self.assertTrue(fehler.startswith("--untergrenze braucht eine Zahl über 1.200 kcal"))
        self.profil(untergrenzeKcal=1000)
        code, aus, _ = self.plan(woche())
        self.assertEqual(code, 1)
        self.assertTrue(aus.startswith("ernaehrung.untergrenzeKcal muss eine Zahl über 1.200 sein"))


# ---------------------------------------------------------------- tag-summe

class TagSummeTests(Ordner):
    def test_zwei_mahlzeiten_eine_geschaetzt(self):
        self.tracking(lastUpdated="2026-12-21", essenLog=[
            essen("2026-12-20", "mahlzeit", 700, 30, "Plan"),
            essen("2026-12-21", "mahlzeit", 650, 45, "Etikett"),
            essen("2026-12-21", "mahlzeit", 900, 35, "geschätzt"),
        ])
        self.gesundheit({"logModus": "voll", "zielKcal": 2000, "proteinG": 150, "untergrenzeKcal": 1800})
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2026-12-21")
        self.assertEqual(code, 0)
        self.assertEqual(ohne_nan(aus), {
            "datum": "2026-12-21", "logModus": "voll", "mahlzeiten": 2, "abweichungen": 0, "kcal": 1550,
            "proteinG": 80, "ohneKcal": 0, "ohneProtein": 0, "geschaetzt": 1, "grenzeArt": "untergrenze",
            "zielKcal": 2000,
            "proteinZielG": 150, "untergrenzeKcal": 1800, "hinweis": None, "befunde": [],
        })

    def test_gegenprobe_fehlendes_protein_und_schlanker_modus(self):
        self.tracking(lastUpdated="2026-12-21", essenLog=[
            essen("2026-12-21", "abweichung", None, None, None),
            essen("2026-12-21", "mahlzeit", 650, None, "geschätzt"),
        ])
        self.gesundheit()
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2026-12-21")
        self.assertEqual(code, 0)
        summe = ohne_nan(aus)
        self.assertEqual((summe["logModus"], summe["abweichungen"], summe["ohneProtein"], summe["proteinG"]),
                         ("schlank", 1, 1, 0))
        self.assertEqual(summe["hinweis"], "Log-Modus schlank: die Summe umfasst nur die erfassten Mahlzeiten, "
                                           "nicht den ganzen Tag. 0 Mahlzeit(en) ohne kcal, 1 ohne Protein: "
                                           "Summe unvollständig.")

    def test_untergrenze_unter_1200_ist_befund(self):
        self.tracking()
        self.gesundheit({"untergrenzeKcal": 1000})
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2026-12-21")
        self.assertEqual(code, 1)
        summe = ohne_nan(aus)
        self.assertIsNone(summe["untergrenzeKcal"])
        self.assertEqual(summe["befunde"], ["ernaehrung.untergrenzeKcal muss eine Zahl über 1.200 sein; darunter "
                                            "plant das Kit nicht (medizinische Betreuung). Wert in profile.json "
                                            "korrigieren."])


# ---------------------------------------------------------------- Arbeitsordner

class ArbeitsordnerTests(Ordner):
    def test_dateien_nur_aus_dem_aktuellen_ordner_nie_neben_dem_skript(self):
        self.tracking(lastUpdated="2026-12-18", trainingLog=[training("2026-12-18")],
                      zaehler={"planStart": None, "einstiegstest": None, "gezaehlteEinheiten": 1})
        self.profil(untergrenzeKcal=1800)
        self.schreibe("essensplan/2026-KW52.md", woche())
        code, aus, _ = aufruf("lage", "--heute", "2026-12-21", cwd=self.ordner)
        self.assertEqual((code, ohne_nan(aus)["letzteGezaehlteEinheit"]), (0, "2026-12-18"))
        code, aus, _ = aufruf("plan-summe", "essensplan/2026-KW52.md", cwd=self.ordner)
        self.assertEqual((code, aus.splitlines()[-1]), (0, "Essensplan in Ordnung, 7 Tage geprüft"))
        code, _, _ = aufruf("check", "--heute", HEUTE, cwd=self.ordner)
        self.assertEqual(code, 0)
        leer = Path(self._tmp.name) / "leer"
        leer.mkdir()
        code, _, fehler = aufruf("tag-summe", cwd=leer)
        # samefile statt Textvergleich: macOS nennt den echten Pfad (/private/var statt /var)
        ort = re.fullmatch(r"tracking\.json fehlt in (.+)\. Ordner prüfen oder --ordner angeben\.\n", fehler)
        self.assertTrue(code == 2 and ort and Path(ort[1]).samefile(leer), (code, fehler))


# ---------------------------------------------------------------- uebersicht

class UebersichtTests(Ordner):
    def seite(self, *extra):
        code, aus, fehler = self.aufruf("uebersicht", "--heute", "2026-12-21", *extra)
        self.assertEqual((code, fehler), (0, ""))
        pfad = Path(aus.strip())
        self.assertEqual(pfad, (self.ordner / "uebersicht.html").resolve())
        return pfad.read_text(encoding="utf-8")

    def bekanntes_log(self, **profil_gesundheit):
        self.tracking(lastUpdated="2026-12-21", naechsteBasis="B",
                      gewichtLog=[gewicht("2026-12-16", 90.0), gewicht("2026-12-18", 89.5), gewicht("2026-12-20", 89.2)],
                      trainingLog=[training("2026-12-21")],
                      zaehler={"planStart": None, "einstiegstest": "2026-12-01", "gezaehlteEinheiten": 1},
                      beschwerdeLog=[{"datum": "2026-12-19", "was": "Knie <b>links</b> & rechts", "betrifft": ["kniebeuge"],
                                      "status": "offen", "vorbeiAm": None}])
        self.schreibe("profile.json", {"gesundheit": {"defizitGesperrt": False, "keinWiegen": False,
                                                      **profil_gesundheit},
                                       "alltag": {"mindestEinheitenProWoche": 2},
                                       "ernaehrung": {"untergrenzeKcal": 1800, "zielKcal": 2000}})

    def test_leere_vorlage(self):
        self.tracking()
        seite = self.seite()
        self.assertIn("Noch keine Einträge", seite)
        self.assertNotIn("<svg", seite)

    def test_bekannte_werte_stehen_woertlich_auf_der_seite(self):
        self.bekanntes_log()
        seite = self.seite()
        for erwartet in ('<div class="zahl">89,57 kg</div>', '<div class="zahl">1 von 2</div>',
                         '<div class="zahl">Basis B</div>', "<svg", ">KW 52<", ">21.12.<"):
            self.assertIn(erwartet, seite)

    def test_keine_externen_ressourcen_und_kein_skript(self):
        self.bekanntes_log()
        seite = self.seite().lower()
        for verboten in ("http://", "https://", "<script", "<link", "@import"):
            self.assertNotIn(verboten, seite)

    def test_logtext_wird_maskiert(self):
        self.bekanntes_log()
        seite = self.seite()
        self.assertIn("Knie &lt;b&gt;links&lt;/b&gt; &amp; rechts", seite)
        self.assertNotIn("<b>links", seite)

    def test_kein_wiegen_zeigt_weder_schnitt_noch_gewichtsdiagramm(self):
        self.bekanntes_log(keinWiegen=True)
        seite = self.seite()
        self.assertNotIn("89,57", seite)
        self.assertNotIn("Sieben-Tage-Schnitt", seite)
        self.assertNotIn("Gewicht, letzte zwölf Wochen", seite)
        # keine Zielzahlen, keine Untergrenze, kein Planverweis, sondern der Satz
        self.assertIn("<p>Essen ohne Zahlen: Ideen für Mahlzeiten auf Zuruf.</p>", seite)
        for verboten in ("Untergrenze", "1.800", "2.000 kcal", "Plandatei", "essensplan/"):
            self.assertNotIn(verboten, seite)

    def test_riesiges_mindestziel_faellt_auf_zwei_zurueck(self):
        self.tracking(trainingLog=[training("2026-12-21")])
        self.schreibe("profile.json", '{"alltag": {"mindestEinheitenProWoche": 1' + "0" * 400 + "}}")
        seite = self.seite()
        self.assertIn('<div class="zahl">1 von 2</div>', seite)

    def test_voller_pfad_aus_anderem_arbeitsordner_schreibt_dorthin(self):
        self.tracking()
        code, aus, _ = aufruf("uebersicht", "--heute", "2026-12-21", cwd=self.ordner)
        self.assertEqual(code, 0)
        self.assertEqual(Path(aus.strip()), (self.ordner / "uebersicht.html").resolve())
        self.assertFalse((WERKZEUG.parent / "uebersicht.html").exists())
        self.assertFalse((WERKZEUG.parent.parent / "uebersicht.html").exists())


if __name__ == "__main__":
    unittest.main()
