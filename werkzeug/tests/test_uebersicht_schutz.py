"""Regressionstests für die Übersicht: Aussetzen bei offener Beschwerde, Ziel unter der Grenze, Rückfrage zum
Gewicht und die Positivliste im Modus ohne Wiegen.

Aufruf als Unterprozess wie ein Nutzer, immer mit festem Stichtag; alle Testdaten sind erfunden.
"""

import copy
import re
import unittest

from test_fitness import HEUTE, VORLAGE, VORLAGE_PROFIL, Ordner, gewicht, training
from test_schutz_und_pruefung import beschwerde, teil

AUSGESETZT = "ausgesetzt bis zur Entwarnung"
KLAEREN = "Erst klären, welche Übungen wegen einer Beschwerde oder eines Befunds ausfallen."


def stand(stufe, letztes, naechster, bereich="Bereich"):
    return {"bereich": bereich, "stufe": stufe, "letztesErgebnis": letztes, "letztesDatum": "2027-01-20",
            "naechsterSchritt": naechster, "bewertung": None, "notiz": ""}


class Seite(Ordner):
    def setUp(self):
        super().setUp()
        self.gesundheit()

    def seite(self, heute=HEUTE, **aenderungen):
        self.tracking(**dict({"lastUpdated": "2027-01-30"}, **aenderungen))
        code, _, fehler = self.aufruf("uebersicht", "--heute", heute)
        self.assertEqual((code, fehler), (0, ""))
        return (self.ordner / "uebersicht.html").read_text(encoding="utf-8")

    def zeilen(self, seite, titel):
        """Tabellenzeilen einer Karte als Listen von Zellentexten."""
        karte = seite.split(f"<h2>{titel}</h2>")[1].split("</section>")[0]
        return [[re.sub(r"<[^>]+>", "", z) for z in re.findall(r"<td[^>]*>(.*?)</td>", reihe)]
                for reihe in re.findall(r"<tr>(<td.*?)</tr>", karte)]


class OffeneBeschwerde(Seite):
    def beide_tabellen(self, eintrag, heute=HEUTE):
        seite = self.seite(
            heute, beschwerdeLog=[eintrag],
            uebungen={"kniebeuge": stand("normal", "3×10", "3×11"), "rudern": stand("KB 12 kg", "3×8", "3×9")},
            offeneAnsage={"datum": "2027-01-20", "basis": "A", "laenge": "Kurz",
                          "uebungen": [{"id": "kniebeuge", "stufe": "normal", "soll": "2×11"},
                                       {"id": "rudern", "stufe": "KB 12 kg", "soll": "2×9"}]})
        return (seite, [z[3] for z in self.zeilen(seite, "Übungen")],
                [z[1:] for z in self.zeilen(seite, "Nächste Basis der Rotation")])

    def test_nur_die_betroffene_uebung_ist_ausgesetzt(self):
        faelle = {"offen": beschwerde(), "Status unbekannt": beschwerde(status="besser"),
                  "vorbei ohne Datum": beschwerde(status="vorbei"),
                  "vorbei erst später": beschwerde(status="vorbei", vorbeiAm="2027-02-01"),
                  "kaputtes Datum": beschwerde(datum="neulich")}
        for name, eintrag in faelle.items():
            with self.subTest(fall=name):
                seite, uebungen, ansage = self.beide_tabellen(eintrag)
                self.assertEqual(uebungen, [AUSGESETZT, "3×9"])
                self.assertEqual(ansage, [[AUSGESETZT], ["KB 12 kg", "2×9"]])
                self.assertNotIn(KLAEREN, seite)

    def test_ungeklaert_setzt_alles_aus(self):
        for betrifft in ([], None, "kniebeuge", ["knie"], ["keine", "kniebeuge"], [5]):
            with self.subTest(betrifft=betrifft):
                seite, uebungen, ansage = self.beide_tabellen(beschwerde(betrifft=betrifft))
                self.assertEqual((uebungen, ansage), ([AUSGESETZT] * 2, [[AUSGESETZT]] * 2))
                self.assertIn(KLAEREN, seite)

    def test_nichts_ausgesetzt(self):
        for name, eintrag in {"keine Übung fällt aus": beschwerde(betrifft=["keine"]),
                              "vorbei": beschwerde(status="vorbei", vorbeiAm="2027-01-15"),
                              "beginnt später": beschwerde(datum="2027-02-01")}.items():
            with self.subTest(fall=name):
                seite, uebungen, ansage = self.beide_tabellen(eintrag)
                self.assertEqual((uebungen, ansage), (["3×11", "3×9"], [["normal", "2×11"], ["KB 12 kg", "2×9"]]))
                self.assertNotIn(KLAEREN, seite)

    def test_vermutung_steht_nicht_auf_der_seite(self):
        seite, _, _ = self.beide_tabellen(beschwerde(vermutung={
            "text": "Sehnenreizung", "dafuer": "zieht vorn", "unklar": "Auslöser"}))
        self.assertIn("Knie zwickt", seite)
        for wort in ("Sehnenreizung", "zieht vorn", "Auslöser"):
            self.assertNotIn(wort, seite)


class ZielUndGewicht(Seite):
    def test_ziel_unter_der_grenze_zeigt_keine_zahl(self):
        for ziel, erwartet in ((1500, "Ziel klären: Es liegt unter der Grenze."), (1950, "1.950 kcal")):
            with self.subTest(ziel=ziel):
                self.profil(untergrenzeKcal=1800, erhaltungKcalSchaetzung=2450, zielKcal=ziel)
                seite = self.seite()
                self.assertIn(f"<dt>Ziel</dt><dd>{erwartet}</dd>", seite)
                self.assertNotIn("1.500", seite)

    def test_in_der_pause_ist_die_erhaltung_das_ziel(self):
        self.profil(untergrenzeKcal=1800, erhaltungKcalSchaetzung=2450, zielKcal=1500)
        seite = self.seite(phase=teil("phase", aktuell="B", B={
            "start": "2026-11-02", "ziel": "", "erhaltungspausen": [{"von": "2027-01-25", "bis": None}]}))
        self.assertIn("<dt>Ziel</dt><dd>2.450 kcal (Erhaltung)</dd>", seite)
        self.assertNotIn("Ziel klären", seite)

    def test_auffaelliges_gewicht_wartet_auf_die_rueckfrage(self):
        werte = [gewicht("2027-01-28", 91.8), gewicht("2027-01-29", 91.6), gewicht("2027-01-30", 91.4),
                 gewicht("2027-01-31", 916)]
        seite = self.seite(gewichtLog=werte)
        self.assertIn("1 Gewichtswert wartet auf eine Rückfrage und ist nicht eingerechnet.", seite)
        self.assertIn("91,6 kg", seite)
        self.assertNotIn("Rückfrage", self.seite(gewichtLog=werte[:3]))


class OhneWiegen(Seite):
    GIFT = "88,4 kg bei 950 kcal"

    def setUp(self):
        super().setUp()
        self.gesundheit(keinWiegen=True, defizitGesperrt=True, sperreSeit="2027-01-02", trainingsRahmen="locker")

    def test_gift_in_jedem_textfeld(self):
        """Jeder Text beider Dateien, auch ids und Einheiten, trägt eine Körper- oder Kalorienzahl."""
        def vergiften(wert, schluessel=""):
            if isinstance(wert, dict):
                return {k: vergiften(v, k) for k, v in wert.items()}
            if isinstance(wert, list):
                return [vergiften(v) for v in wert] or [self.GIFT]
            if schluessel in ("datum", "letztesDatum", "erreichtAm", "sperreSeit", "von", "start", "status"):
                return wert  # sonst erscheint der Eintrag gar nicht
            return wert if isinstance(wert, (int, float)) else self.GIFT
        eintrag = {"id": "rudern", "stufe": "x", "ergebnis": "x"}
        logs = vergiften(dict(
            copy.deepcopy(VORLAGE), gewichtLog=[gewicht("2027-01-20", 88.4)],
            trainingLog=[dict(training("2027-01-20"), uebungen=[eintrag])],
            essenLog=[{"datum": "2027-01-20", "art": "mahlzeit", "was": "x", "kcal": 950, "proteinG": 1, "quelle": "x"}],
            beschwerdeLog=[beschwerde(vermutung={"text": "x", "dafuer": "x", "unklar": "x"})],
            uebungen={"rudern": stand("x", "x", "x"), self.GIFT: stand("x", "x", "x")},
            offeneAnsage={"datum": "2027-01-20", "basis": "A", "laenge": "Kurz",
                          "uebungen": [{"id": "x", "stufe": "x", "soll": "x"}]},
            bestwerte={"stand": "x", "werte": {"plank": {"wert": 88.4, "einheit": "x", "datum": "2027-01-20"},
                                               self.GIFT: {"wert": 950, "einheit": "x", "datum": "2027-01-20"}}},
            zaehler={"planStart": "2027-01-02", "einstiegstest": "2027-01-10", "gezaehlteEinheiten": 1}))
        logs["zaehler"]["einstiegstest"] = "2027-01-10"
        profil = vergiften(copy.deepcopy(VORLAGE_PROFIL))
        profil["gesundheit"].update(sperreSeit="2027-01-02", keinWiegen=True, trainingsRahmen=self.GIFT)
        self.schreibe("profile.json", profil)
        seite = self.seite(**logs)
        for wort in ("88,4", "88.4", "950", "kcal", " kg"):
            self.assertNotIn(wort, seite)
        self.assertIn("steht im Log", seite)
        self.assertEqual([z[0] for z in self.zeilen(seite, "Übungen")], ["Zug zum Körper", "weitere Übung"])

    def test_versteckte_zahlen_in_stufe_und_dosis(self):
        for stufe, dosis in (("KB 88 kg", "3×88"), ("Kettlebell 88,4 kg", "88,4"), ("Plank 88", "88"),
                             ("normal bei 88 kg", "3×10 mit 88 kg"), ("Goblet Squat 88 kg", "3×10 bei 45 kg"), ("BMI 31", "950 Wdh"),
                             ("ein Meter neunzig", "3×10, Bauch 98 cm")):
            with self.subTest(stufe=stufe, dosis=dosis):
                seite = self.seite(uebungen={"kniebeuge": stand(stufe, dosis, dosis)})
                self.assertEqual(self.zeilen(seite, "Übungen"), [
                    ["Beine, Knie", "steht im Log", "steht im Log (20.01.)", "steht im Log"]])

    def test_uebliche_stufen_und_dosen_bleiben_lesbar(self):
        for stufe, dosis in (("Band-Klimmzug", "3×8-10"), ("KB Romanian Deadlift, KB 16 kg", "3×8 je Seite"),
                             ("Hanging Knee Raise", "10/9/8"), ("Long-Lever Plank", "3×20 s"),
                             ("Negativ 5 s", "3 × 2 à 5 s"), ("Bauchlage I-Y-T-W", "12 Wdh"),
                             ("Kniebeuge ohne Gewicht", "Pause unten 3×10"),
                             ("Goblet Squat 12 kg", "3×10"), ("Band-Klimmzug mittel", "3×4")):
            with self.subTest(stufe=stufe, dosis=dosis):
                seite = self.seite(uebungen={"kniebeuge": stand(stufe, dosis, dosis)})
                self.assertEqual(self.zeilen(seite, "Übungen"), [["Beine, Knie", stufe, f"{dosis} (20.01.)", dosis]])

    def test_bestwerte_und_beschwerden(self):
        seite = self.seite(
            bestwerte={"stand": None, "werte": {
                "plank": {"wert": 42, "einheit": "s", "datum": "2027-01-10"},
                "klimmzug": {"wert": 88, "einheit": "kg", "datum": "2027-01-10"},
                "eigenerTest": {"wert": 5, "einheit": "Wdh", "datum": "2027-01-10"}}},
            beschwerdeLog=[beschwerde(betrifft=["kniebeuge", "warmupGobletSquat"])])
        self.assertEqual(self.zeilen(seite, "Meilensteine und Bestwerte"), [
            ["Plank", "42 s", "10.01.2027"], ["Klimmzug", "steht im Log", "10.01.2027"],
            ["weitere Übung", "steht im Log", "10.01.2027"]])
        self.assertIn("<strong>10.01.2027</strong> Beine, Knie, Warmup: Goblet Squat</li></ul>"
                      "<p>Einzelheiten stehen im Log.</p>", seite)
        self.assertNotIn("Knie zwickt", seite)


if __name__ == "__main__":
    unittest.main()
