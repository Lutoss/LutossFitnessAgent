"""Regressionstests für den Wechsel zwischen Schutz und Alltag: Essen ohne Zahlen, leichter trainieren und
Wiedereinstieg nach einer Beschwerde, Trainingsrahmen, ids und unsichtbarer Text.

Aufruf als Unterprozess wie ein Nutzer, immer mit festem Stichtag; alle Testdaten sind erfunden.
"""

import unittest

from test_fitness import HEUTE, gewicht, training, uebung, woche
from test_schutz_und_pruefung import Basis, beschwerde, teil
from test_uebersicht_schutz import AUSGESETZT, Seite, stand

LEICHTER = "leichter, bis es abgeklungen ist"
WIEDEREINSTIEG = "Wiedereinstieg: leichter oder mit Probesatz"
WERTE = {"untergrenzeKcal": 1800, "erhaltungKcalSchaetzung": 2450, "zielKcal": 2450, "proteinG": 125}
GESPERRT = {"defizitGesperrt": True, "sperreSeit": "2027-01-20", "sperrgrund": "schwanger"}
FREIGABE = {"datum": "2027-01-25", "rahmen": "bis 300 kcal", "erlaubtDefizit": True}


class EssenOhneZahlen(Seite, Basis):
    def plan(self):
        (self.ordner / "essensplan").mkdir(exist_ok=True)
        self.schreibe("essensplan/2027-KW04.md", woche())

    def test_alte_werte_erscheinen_nirgends(self):
        self.plan()
        self.gesundheit(WERTE, essenOhneZahlen=True, **GESPERRT)
        seite = self.seite(gewichtLog=[gewicht(f"2027-01-{t}", 70) for t in (28, 29, 30)])
        self.assertIn("Essen ohne Zahlen", seite)
        for rest in ("2.450", "1.800", "125 g", "KW04"):
            self.assertNotIn(rest, seite)
        lage = self.lage()
        self.assertEqual((lage["essenOhneZahlen"], lage["tempoObergrenzeKgProWoche"], lage["siebenTageSchnittKg"]),
                         (True, None, 70))
        for befehl in (("tag-summe", "--datum", HEUTE), ("plan-summe", "essensplan/2027-KW04.md")):
            code, aus, fehler = self.aufruf(*befehl)
            self.assertEqual((code, aus), (2, ""))
            self.assertIn("ärztliche Vorgabe mit Zahlen", fehler)
        felder = ("erhaltungKcalSchaetzung", "zielKcal", "proteinG")
        self.pruefe([f"ernaehrung.{f} muss null sein, solange Essen ohne Zahlen gilt (gesundheit.essenOhneZahlen)."
                     for f in felder])

    def test_mit_aerztlicher_vorgabe_gelten_die_zahlen_wieder(self):
        self.gesundheit(WERTE, essenOhneZahlen=False, **GESPERRT)
        self.assertIn("2.450 kcal (Erhaltung)", self.seite())
        self.pruefe([])

    def test_unter_18_gilt_ohne_eintrag(self):
        profil = self.gesundheit(WERTE)
        profil["person"]["alter"] = 17
        self.schreibe("profile.json", profil)
        self.log()
        self.assertIs(self.lage()["essenOhneZahlen"], True)
        _, aus, _ = self.aufruf("check", "--heute", HEUTE)
        self.assertIn("person.alter liegt unter 18, dann muss gesundheit.defizitGesperrt true sein.", aus)
        self.assertIn("person.alter liegt unter 18, dann muss gesundheit.essenOhneZahlen true sein", aus)
        profil["person"]["alter"] = 18
        self.schreibe("profile.json", profil)
        self.assertIs(self.lage()["essenOhneZahlen"], False)
        self.pruefe([])

    def test_ungueltiger_wert_schuetzt(self):
        self.gesundheit(essenOhneZahlen="nein", **GESPERRT)
        self.log()
        self.assertIs(self.lage()["essenOhneZahlen"], True)
        self.pruefe(["gesundheit.essenOhneZahlen muss true, false oder null sein."])


class LeichterUndWiedereinstieg(Seite, Basis):
    def tabellen(self, eintrag, ansage="2027-01-20", letztes="2027-01-20", uid="kniebeuge"):
        uebungen = {"kniebeuge": dict(stand("normal", "3×10", "3×11"), letztesDatum=letztes),
                    "rudern": stand("KB 12 kg", "3×8", "3×9")}
        seite = self.seite(beschwerdeLog=[eintrag], uebungen=uebungen,
                           offeneAnsage={"datum": ansage, "basis": None, "laenge": "Test",
                                         "uebungen": [{"id": uid, "stufe": "normal", "soll": "2×11"},
                                                      {"id": "plank", "stufe": "normal", "soll": "30 s"}]})
        return ([z[3] for z in self.zeilen(seite, "Übungen")],
                [z[-1] for z in self.zeilen(seite, "Nächste Basis der Rotation")])

    def test_leichter_ersetzt_den_naechsten_schritt(self):
        eintrag = beschwerde(datum="2027-01-21", betrifft=["keine"], leichter=["kniebeuge"])
        self.assertEqual(self.tabellen(eintrag), ([LEICHTER, "3×9"], [LEICHTER, "30 s"]))
        # eine Ansage nach der Beschwerde ist schon leichter gewählt
        self.assertEqual(self.tabellen(eintrag, ansage="2027-01-22")[1], ["2×11", "30 s"])
        self.pruefe([])
        vorbei = dict(eintrag, status="vorbei", vorbeiAm="2027-01-25")
        self.assertEqual(self.tabellen(vorbei), (["3×11", "3×9"], ["2×11", "30 s"]))

    def test_leichter_wird_geprueft(self):
        self.log(beschwerdeLog=[beschwerde(betrifft=["keine"], leichter=["knie"])])
        self.pruefe(["beschwerdeLog[0] (2027-01-10): leichter muss eine Liste bekannter ids sein (Schreibweise wie in "
                     "PLAN.md)."])
        self.log(beschwerdeLog=[beschwerde(leichter=["kniebeuge"])])
        self.pruefe(["beschwerdeLog[0] (2027-01-10): leichter und betrifft nennen dieselbe id. Eine Übung fällt aus "
                     "oder läuft leichter."])

    def test_nach_der_entwarnung_kommt_der_wiedereinstieg(self):
        eintrag = beschwerde(status="vorbei", vorbeiAm="2027-01-25")
        self.assertEqual(self.tabellen(eintrag), ([WIEDEREINSTIEG, "3×9"], [WIEDEREINSTIEG, "30 s"]))
        self.assertEqual(self.tabellen(eintrag, ansage="2027-01-26")[1], ["2×11", "30 s"])
        self.assertEqual(self.tabellen(eintrag, letztes="2027-01-25")[0], ["3×11", "3×9"])

    def test_test_ids_gehoeren_zu_ihrer_uebung(self):
        self.assertEqual(self.tabellen(beschwerde(), uid="gobletSquat")[1], [AUSGESETZT, "30 s"])

    def test_keine_ist_reserviert(self):
        self.schreibe("PLAN.md", "| Bereich | id |\n|---|---|\n| Zug | `keine` |\n")
        self.assertEqual(self.tabellen(beschwerde(betrifft=["keine", "kniebeuge"])),
                         ([AUSGESETZT] * 2, [AUSGESETZT] * 2))


class RahmenUndText(Seite, Basis):
    def test_rahmen_gilt_auch_ohne_sperre(self):
        satz = "Es gilt ein Trainingsrahmen: Angesagt wird nur, was hineinpasst."
        uebungen = {"rudern": stand("KB 12 kg", "3×8", "3×9")}
        self.gesundheit(arztFreigabeDefizit=FREIGABE, trainingsRahmen="Nur Beine", **GESPERRT)
        self.assertIn(satz, self.seite(uebungen=uebungen))
        self.gesundheit()
        self.assertNotIn(satz, self.seite(uebungen=uebungen))

    def test_unsichtbarer_rahmen_ist_keine_freigabe(self):
        for zeichen in ("\ufe0f", "\u2800", "\u3164", "\u200b", "–"):
            with self.subTest(zeichen=ascii(zeichen)):
                self.gesundheit(WERTE, arztFreigabeDefizit=dict(FREIGABE, rahmen=zeichen), **GESPERRT)
                self.log()
                code, aus, _ = self.aufruf("check", "--heute", HEUTE)
                self.assertEqual(code, 1)
                self.assertIn("keine gültige Freigabe", aus)


class IdsUndStartgewicht(Basis):
    def test_eigene_warmup_id_braucht_das_praefix(self):
        satz = ("PLAN.md: Jede id in der Zeile „**Warmup-ids**“ beginnt mit warmup, sonst zählt sie als Übung des "
                "Hauptteils.")
        self.log()
        self.schreibe("PLAN.md", "**Warmup-ids**: `mobilisieren`.\n")
        self.pruefe([satz])
        self.schreibe("PLAN.md", "**Warmup-ids**: `warmupMobilisieren`.\n")
        self.pruefe([])

    def test_einstiegstest_braucht_einen_gezaehlten_test(self):
        satz = ("zaehler.einstiegstest nennt einen Tag ohne gezählten Test in trainingLog (laenge Test, mindestens zwei "
                "Übungen). Sonst null.")
        mini = dict(training("2027-01-10", "Mini", None), uebungen=[uebung("rumpfHalten")])
        self.log(trainingLog=[mini], zaehler=teil("zaehler", einstiegstest="2027-01-10"))
        self.pruefe([satz])
        self.log(trainingLog=[mini])
        self.pruefe([])
        self.log(trainingLog=[training("2027-01-10", "Test", None)],
                 zaehler=teil("zaehler", einstiegstest="2027-01-10", gezaehlteEinheiten=1))
        self.pruefe([])

    def test_bestaetigtes_startgewicht_ausserhalb_des_bereichs(self):
        profil = self.gesundheit({"tempoKgProWoche": 1.5})
        profil["person"].update(startgewichtKg=301, startdatum="2027-01-10")
        self.schreibe("profile.json", profil)
        self.log(gewichtLog=[gewicht("2027-01-10", 301)])
        self.assertEqual(self.aufruf("check", "--heute", HEUTE)[0], 1)
        self.log(gewichtLog=[dict(gewicht("2027-01-10", 301), bestaetigt=True)])
        self.pruefe([])


if __name__ == "__main__":
    unittest.main()
