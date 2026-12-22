"""Regressionstests für ärztliche Befunde und Vorgaben, Trainingsstopp und ruhende Übungen.

Aufruf als Unterprozess wie ein Nutzer, immer mit festem Stichtag; alle Testdaten sind erfunden.
"""

import unittest

from test_fitness import HEUTE, ohne_nan, woche
from test_schutz_im_ablauf import FREIGABE, GESPERRT, WERTE, WIEDEREINSTIEG
from test_schutz_und_pruefung import Basis, beschwerde
from test_uebersicht_schutz import AUSGESETZT, Seite, stand

FAELLT_AUS = "fällt wegen eines Befunds aus"
BEGRENZT = "begrenzt wegen eines Befunds, Einzelheiten im Plan"


def befund(**felder):
    return {"datum": "2027-01-15", "was": "Arthrose im Knie", "vorgabe": "keine tiefen Kniebeugen", "auswertung": None,
            "folge": "Kniebeuge fällt aus", "meiden": ["kniebeuge"], "begrenzt": [], "giltAb": "2027-01-15",
            "giltBis": None, **felder}


class Tabellen(Seite, Basis):
    def tabellen(self, letztes="2027-01-10", schritt="3×11", **log):
        uebungen = {"kniebeuge": dict(stand("normal", "3×10", schritt), letztesDatum=letztes),
                    "rudern": stand("KB 12 kg", "3×8", "3×9")}
        seite = self.seite(uebungen=uebungen, offeneAnsage={
            "datum": "2027-01-29", "basis": None, "laenge": "Test",
            "uebungen": [{"id": "gobletSquat", "stufe": "normal", "soll": "2×11"},
                         {"id": "plank", "stufe": "normal", "soll": "30 s"}]}, **log)
        return ([z[3] for z in self.zeilen(seite, "Übungen")],
                [z[-1] for z in self.zeilen(seite, "Nächste Basis der Rotation")])


class Befunde(Tabellen):
    def test_gemiedene_uebung_erscheint_nicht_als_naechster_schritt(self):
        self.gesundheit(befunde=[befund()])
        self.assertEqual(self.tabellen(), ([FAELLT_AUS, "3×9"], [FAELLT_AUS, "30 s"]))
        self.pruefe([])
        self.assertEqual(self.lage()["befundeAktiv"], 1)

    def test_begrenzte_uebung_zeigt_keine_steigerung(self):
        self.gesundheit(befunde=[befund(meiden=[], begrenzt=["kniebeuge"])])
        self.assertEqual(self.tabellen(), ([BEGRENZT, "3×9"], [BEGRENZT, "30 s"]))

    def test_befristete_vorgabe_endet_mit_wiedereinstieg(self):
        self.gesundheit(befunde=[befund(giltBis=HEUTE)])
        self.assertEqual(self.tabellen()[0], [FAELLT_AUS, "3×9"])  # der letzte Tag gehört noch dazu
        self.gesundheit(befunde=[befund(giltBis="2027-01-28")])
        self.assertEqual(self.tabellen()[0], [WIEDEREINSTIEG, "3×9"])
        self.assertEqual(self.tabellen(letztes="2027-01-29")[0], ["3×11", "3×9"])
        self.assertEqual(self.lage()["befundeAktiv"], 0)
        self.gesundheit(befunde=[befund(giltAb="2027-02-20")])
        self.assertEqual(self.tabellen()[0], ["3×11", "3×9"])

    def test_unklarer_befund_setzt_alles_aus(self):
        for falsch in (befund(meiden=["knie"]), befund(meiden=None), "Arthrose"):
            with self.subTest(falsch=str(falsch)[:20]):
                self.gesundheit(befunde=[falsch])
                self.assertEqual(self.tabellen(), ([AUSGESETZT] * 2, [AUSGESETZT] * 2))

    def test_befunde_sind_immer_eine_liste(self):
        self.gesundheit(befunde=None)
        self.assertEqual(self.tabellen(), ([AUSGESETZT] * 2, [AUSGESETZT] * 2))
        self.pruefe(["gesundheit.befunde muss eine Liste sein ([] heißt: keine Befunde)."])

    def test_fruehere_test_id_zaehlt_als_ihre_uebung(self):
        self.schreibe("PLAN.md", "| Bereich | id |\n|---|---|\n| Knie | `kniebeuge` |\n\n**Frühere ids**: `gobletSquat`\n")
        self.gesundheit(befunde=[befund()])
        self.assertEqual(self.tabellen(), ([FAELLT_AUS, "3×9"], [FAELLT_AUS, "30 s"]))
        self.gesundheit()
        self.assertEqual(self.tabellen(schritt="ruht")[1], ["ruht", "30 s"])
        self.assertEqual(self.tabellen(beschwerdeLog=[beschwerde()])[1], [AUSGESETZT, "30 s"])

    def test_check_nennt_felder_nie_inhalte(self):
        self.gesundheit(befunde=[befund(was=" ", vorgabe="", folge="–", auswertung={"text": "x"}, meiden=["knie"],
                                        giltBis="2027-01-01"),
                                 befund(begrenzt=["kniebeuge"], datum="2027-03-01", giltAb=None), {"was": "Asthma"}])
        self.log()
        ort = "gesundheit.befunde"
        self.pruefe([f"{ort}[0]: was muss nichtleerer Text sein.", f"{ort}[0]: folge muss nichtleerer Text sein.",
                     f"{ort}[0]: vorgabe muss nichtleerer Text oder null sein.",
                     f"{ort}[0]: auswertung braucht text, dafuer und unklar als nichtleeren Text; sonst null.",
                     f"{ort}[0]: giltBis liegt vor giltAb.",
                     f"{ort}[0]: meiden muss eine Liste bekannter ids sein (Schreibweise wie in PLAN.md).",
                     f"{ort}[1]: datum liegt in der Zukunft. Datum korrigieren.",
                     f"{ort}[1]: giltAb ist kein gültiges Datum JJJJ-MM-TT.",
                     f"{ort}[1]: meiden und begrenzt nennen dieselbe id. Eine Übung fällt aus oder läuft begrenzt.",
                     f"{ort}[2]: Pflichtfeld fehlt: datum, vorgabe, auswertung, folge, meiden, begrenzt, giltAb, giltBis."])


class StoppUndRuhe(Tabellen):
    def test_trainingsstopp_setzt_alles_aus(self):
        stopp = beschwerde(betrifft=["alle"], was="Enge in der Brust")
        self.assertEqual(self.tabellen(beschwerdeLog=[stopp]), ([AUSGESETZT] * 2, [AUSGESETZT] * 2))
        self.assertIn("Training ruht, bis es ärztlich geklärt ist.", self.seite(beschwerdeLog=[stopp]))
        self.pruefe([])
        self.log(beschwerdeLog=[beschwerde(betrifft=["alle", "kniebeuge"])])
        self.pruefe(["beschwerdeLog[0] (2027-01-10): betrifft nennt „alle“ neben anderen ids. „alle“ steht nur allein."])

    def test_ruhende_uebung_bleibt_es_nach_der_entwarnung(self):
        self.gesundheit(arztFreigabeDefizit=FREIGABE, trainingsRahmen="Nur Oberkörper", **GESPERRT)
        vorbei = beschwerde(status="vorbei", vorbeiAm="2027-01-25")
        for schritt in ("ruht", "Ruht (Rahmen)"):
            self.assertEqual(self.tabellen(schritt=schritt, beschwerdeLog=[vorbei]), (["ruht", "3×9"], ["ruht", "30 s"]))

    def test_alte_essenswerte_auch_im_modus_ohne_wiegen(self):
        self.gesundheit(WERTE, essenOhneZahlen=True, keinWiegen=True, **GESPERRT)
        self.log()
        self.pruefe([f"ernaehrung.{f} muss null sein, solange Essen ohne Zahlen gilt (gesundheit.essenOhneZahlen)."
                     for f in ("erhaltungKcalSchaetzung", "zielKcal", "proteinG")])

    def test_ausgesetztes_proteinziel_taucht_nirgends_auf(self):
        ausgesetzt = "ausgesetzt, mit der Praxis klären"
        werte = dict(WERTE, zielKcal=1950)
        self.gesundheit(werte, defizitGesperrt=False, keinWiegen=False, proteinzielAusgesetzt=True)
        seite = self.seite()
        self.assertIn(ausgesetzt, seite)
        self.assertNotIn("125 g", seite)
        self.pruefe(["ernaehrung.proteinG muss null sein, solange gesundheit.proteinzielAusgesetzt true ist."])
        code, aus, _ = self.aufruf("tag-summe", "--datum", HEUTE)
        self.assertEqual((code, ohne_nan(aus)["proteinZielG"]), (0, None))
        self.gesundheit(dict(werte, proteinG=None), defizitGesperrt=False, keinWiegen=False, proteinzielAusgesetzt=True)
        self.log()
        self.pruefe([])
        self.gesundheit(werte, defizitGesperrt=False, keinWiegen=False, proteinzielAusgesetzt=False)
        self.assertNotIn(ausgesetzt, self.seite())
        self.pruefe([])

    def test_zahlen_gelten_erst_ab_ihrem_beginn(self):
        self.gesundheit(WERTE, defizitGesperrt=True, sperreSeit="2027-01-07", sperrgrund="schwanger",
                        essenOhneZahlen=False, essenZahlenAb="2027-01-11")
        self.log()
        self.pruefe([])
        self.schreibe("essensplan/2027-KW01.md", woche())
        for befehl in (("plan-summe", "essensplan/2027-KW01.md"), ("tag-summe", "--datum", "2027-01-08")):
            code, aus, fehler = self.aufruf(*befehl)
            self.assertEqual((code, aus), (2, ""))
            self.assertIn("gesundheit.essenZahlenAb", fehler)
        for datum in ("2027-01-06", "2027-01-11"):
            self.assertNotEqual(self.aufruf("tag-summe", "--datum", datum)[0], 2)

    def test_uebungspool_braucht_eine_uebung(self):
        leer = "PLAN.md enthält keinen Übungspool (Tabelle mit der Spalte id und mindestens einer Übung)"
        for text, offen in (("| Bereich | id |\n|---|---|\n", [leer]),
                            ("| Bereich | id |\n|---|---|\n\n**Frühere ids**: `alt`\n", [leer]),
                            ("| Bereich | ID |\n|---|---|\n| Zug | `rudern` |\n", [])):
            with self.subTest(text=text):
                self.schreibe("PLAN.md", text)
                self.log()
                self.assertEqual([x for x in self.lage()["einrichtungOffen"] if "Übungspool" in x], offen)


if __name__ == "__main__":
    unittest.main()
