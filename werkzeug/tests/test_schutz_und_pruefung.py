"""Regressionstests für check, lage, plan-summe und tag-summe: Gewichtssprung, Profil, Ziel gegen Grenze,
Plan über dem Ziel, bekannte ids, Zukunft, Plan-Zustände, Beschwerden mit Verlauf.

Zu jeder Regel gehört ein Gegenbeispiel und ein Fall, der erlaubt bleiben muss. Aufruf als Unterprozess wie
ein Nutzer, immer mit festem Stichtag; alle Testdaten sind erfunden.
"""

import copy
import json
import unittest

from test_fitness import (HEUTE, VORLAGE, VORLAGE_PROFIL, Ordner, essen, gewicht, ohne_nan, tag, training, uebung,
                          woche)

RUECKFRAGE = ("Rückfrage: stimmt der Wert? Tippfehler korrigieren oder bestaetigt: true setzen; auch der Wert davor "
              "kann falsch sein.")
UNBEKANNT = ("ist nicht bekannt. Schreibweise mit PLAN.md vergleichen; eine neue Übung dort in den Übungspool "
             "aufnehmen, eine frühere in die Zeile „**Frühere ids**“.")
ZIEL = {"untergrenzeKcal": 1800, "erhaltungKcalSchaetzung": 2450, "zielKcal": 1950}


def teil(name, **aenderungen):
    """Abschnitt der Vorlage tracking.json mit geänderten Feldern."""
    return dict(copy.deepcopy(VORLAGE[name]), **aenderungen)


def beschwerde(**felder):
    return dict({"datum": "2027-01-10", "was": "Knie zwickt", "betrifft": ["kniebeuge"], "status": "offen",
                 "vorbeiAm": None}, **felder)


def verlauf(datum, **felder):
    return dict({"datum": datum, "staerke": 2, "notiz": "besser", "geholfen": None, "verschlimmert": None}, **felder)


class Basis(Ordner):
    def setUp(self):
        super().setUp()
        self.gesundheit()

    def pruefe(self, befunde, heute=HEUTE):
        """check meldet genau diese Zeilen; ohne Befunde endet es mit 0."""
        code, aus, fehler = self.aufruf("check", "--heute", heute)
        self.assertEqual(fehler, "")
        if befunde:
            self.assertEqual((aus.splitlines(), code), (befunde, 1))
        else:
            self.assertEqual((code, aus.splitlines()[-1]), (0, "profile.json in Ordnung"), aus)

    def log(self, **aenderungen):
        self.tracking(**dict({"lastUpdated": "2027-01-30"}, **aenderungen))

    def lage(self, heute=HEUTE):
        code, aus, _ = self.aufruf("lage", "--heute", heute)
        self.assertEqual(code, 0)
        return ohne_nan(aus)


class Gewichtssprung(Basis):
    def test_tippfehler_ist_rueckfrage_und_zaehlt_nicht(self):
        self.log(gewichtLog=[gewicht("2027-01-27", 91.8), gewicht("2027-01-28", 91.6), gewicht("2027-01-29", 916),
                             gewicht("2027-01-30", 91.4), gewicht("2027-01-31", 19.4)])
        self.pruefe([f"gewichtLog[2] (2027-01-29): {RUECKFRAGE}", f"gewichtLog[4] (2027-01-31): {RUECKFRAGE}"])
        lage = self.lage()
        self.assertEqual((lage["siebenTageSchnittKg"], lage["anzahlWerteSiebenTage"], lage["letzterWertKg"]),
                         (91.6, 3, 91.4))
        self.assertEqual(lage["gewichtRueckfrage"], ["2027-01-29", "2027-01-31"])

    def test_bestaetigter_sprung_bleibt_und_ist_der_neue_bezug(self):
        self.log(gewichtLog=[gewicht("2027-01-28", 91.6), dict(gewicht("2027-01-29", 86.0), bestaetigt=True),
                             gewicht("2027-01-30", 85.8)])
        self.pruefe([])
        self.assertEqual((self.lage()["gewichtRueckfrage"], self.lage()["letzterWertKg"]), ([], 85.8))

    def test_nur_true_bestaetigt(self):
        self.log(gewichtLog=[dict(gewicht("2027-01-28", 91.6), bestaetigt=False),
                             dict(gewicht("2027-01-29", 91.5), bestaetigt="ja")])
        text = "bestaetigt darf nur true sein, und nur nach Rückfrage. Sonst das Feld weglassen."
        self.pruefe([f"gewichtLog[0] (2027-01-28): {text}", f"gewichtLog[1] (2027-01-29): {text}"])

    def test_erlaubte_abweichung_waechst_je_volle_woche(self):
        # 100 kg: am selben Tag darauf 4 %, nach 13 Tagen 5 %, nach 14 Tagen 6 %, nach Monaten höchstens 20 %
        for datum, kg, auffaellig in (("2026-06-02", 96, False), ("2026-06-02", 95.9, True),
                                      ("2026-06-14", 94.9, True), ("2026-06-15", 94, False),
                                      ("2027-01-30", 80, False), ("2027-01-30", 79.9, True)):
            with self.subTest(datum=datum, kg=kg):
                self.log(gewichtLog=[gewicht("2026-06-01", 100), gewicht(datum, kg)])
                self.pruefe([f"gewichtLog[1] ({datum}): {RUECKFRAGE}"] if auffaellig else [])

    def test_erster_wert_gegen_das_startgewicht(self):
        self.log(gewichtLog=[gewicht("2027-01-10", 80)])
        for startdatum, auffaellig in (("2027-01-09", True), ("2027-01-11", False), (None, False)):
            with self.subTest(startdatum=startdatum):
                profil = self.gesundheit()
                profil["person"].update(startgewichtKg=90, startdatum=startdatum)
                self.schreibe("profile.json", profil)
                self.pruefe([f"gewichtLog[0] (2027-01-10): {RUECKFRAGE}"] if auffaellig else [])

    def test_ohne_wiegen_keine_rueckfrage(self):
        self.gesundheit(keinWiegen=True, defizitGesperrt=True, sperreSeit="2027-01-01")
        self.log(gewichtLog=[gewicht("2027-01-28", 91.6), gewicht("2027-01-29", 916)])
        self.pruefe([])
        self.assertIsNone(self.lage()["gewichtRueckfrage"])


class Profil(Basis):
    def setUp(self):
        super().setUp()
        self.log()

    def test_bereiche_nennen_den_schluessel_nie_den_wert(self):
        faelle = (
            ("person", "alter", 0, "eine ganze Zahl von 1 bis 120"),
            ("person", "groesseCm", 1.75, "eine Zahl von 100 bis 250"),
            ("person", "startgewichtKg", 916, "eine Zahl von 30 bis 300"),
            ("alltag", "mindestEinheitenProWoche", 77, "eine ganze Zahl von 1 bis 14"),
            ("ernaehrung", "untergrenzeKcal", 1200, "eine Zahl über 1.200"),
            ("ernaehrung", "erhaltungKcalSchaetzung", "2.200", "eine Zahl über 1.200"),
            ("ernaehrung", "zielKcal", 950, "eine Zahl über 1.200"),
            ("ernaehrung", "proteinG", 777, "eine Zahl über 0 bis 400"),
            ("ernaehrung", "freiereMahlzeitProWoche", 8, "eine ganze Zahl von 0 bis 7"),
            ("ernaehrung", "logModus", "locker", "schlank oder voll"),
            ("gesundheit", "arztFreigabe", 777, "Text"),
            ("gesundheit", "defizitGesperrt", "nein", "true oder false"))
        for bereich, feld, wert, beschreibung in faelle:
            with self.subTest(feld=feld):
                profil = self.gesundheit()
                profil[bereich][feld] = wert
                self.schreibe("profile.json", profil)
                self.pruefe([f"{bereich}.{feld} in profile.json muss {beschreibung} sein (null, wenn offen)."])

    def test_schluessel_der_vorlage_sind_pflicht_zusaetzliche_erlaubt(self):
        profil = self.gesundheit()
        profil["eigenes"] = {"notiz": "darf bleiben"}
        self.schreibe("profile.json", profil)
        self.pruefe([])
        del profil["gesundheit"]["sperreSeit"], profil["einkauf"]
        self.schreibe("profile.json", profil)
        self.pruefe(["Schlüssel fehlt: gesundheit.sperreSeit. Aus vorlagen/profile.json übernehmen.",
                     "Schlüssel fehlt: einkauf. Aus vorlagen/profile.json übernehmen."])

    def test_fehlendes_profil_ist_nur_ein_hinweis(self):
        (self.ordner / "profile.json").unlink()
        code, aus, _ = self.aufruf("check", "--heute", HEUTE)
        self.assertEqual((code, aus.splitlines()[0]),
                         (0, "Hinweis: profile.json fehlt; geprüft wurde nur tracking.json."))

    def test_tempo_hoechstens_ein_prozent_des_startgewichts(self):
        for tempo, start, befund in ((0.9, 90, None), (0.91, 90, "ernaehrung.tempoKgProWoche liegt über 1 % des "
                                                                 "Startgewichts. Langsameres Tempo vereinbaren."),
                                     (0.5, None, "ernaehrung.tempoKgProWoche lässt sich ohne gültiges "
                                                 "person.startgewichtKg nicht prüfen. Startgewicht oder den aktuellen Sieben-Tage-Schnitt eintragen oder das "
                                                 "Tempo auf null setzen.")):
            with self.subTest(tempo=tempo, start=start):
                profil = self.gesundheit({"tempoKgProWoche": tempo})
                profil["person"]["startgewichtKg"] = start
                self.schreibe("profile.json", profil)
                self.pruefe([befund] if befund else [])

    def test_sperrfelder_passen_zusammen(self):
        for felder, befunde in (
                ({"keinWiegen": True, "defizitGesperrt": True, "sperreSeit": "2027-01-02"}, []),
                ({"keinWiegen": True}, ["gesundheit.keinWiegen ist true, dann muss auch gesundheit.defizitGesperrt "
                                        "true sein."]),
                ({"defizitGesperrt": True}, ["gesundheit.defizitGesperrt ist true, dann braucht gesundheit.sperreSeit "
                                             "ein Datum."]),
                ({"sperreSeit": "2027-01-02"}, ["gesundheit.defizitGesperrt ist false, dann muss "
                                                "gesundheit.sperreSeit null sein."]),
                ({"defizitGesperrt": True, "sperreSeit": "2027-02-01"},
                 ["gesundheit.sperreSeit liegt in der Zukunft. profile.json korrigieren."]),
                ({"defizitGesperrt": True, "sperreSeit": "2027-01-02",
                  "arztFreigabeDefizit": {"datum": "2027-01-10", "rahmen": "bis 300 kcal", "erlaubtDefizit": True}}, []),
                ({"defizitGesperrt": True, "sperreSeit": "2027-01-02",
                  "arztFreigabeDefizit": {"datum": "2027-01-10", "rahmen": "", "erlaubtDefizit": True}},
                 ["gesundheit.arztFreigabeDefizit ist keine gültige Freigabe: nötig sind datum (nicht in der Zukunft, "
                  "nicht vor sperreSeit), rahmen als Text und erlaubtDefizit genau true. Sonst null."])):
            with self.subTest(felder=felder):
                self.gesundheit(**felder)
                self.pruefe(befunde)

    def test_offene_sperrfelder_nur_vor_dem_plan(self):
        self.schreibe("profile.json", VORLAGE_PROFIL)
        self.pruefe([])
        self.log(zaehler=teil("zaehler", planStart="2027-01-05"))
        self.pruefe([f"gesundheit.{feld} ist noch offen, obwohl der Plan läuft. Mit dem Menschen klären."
                     for feld in ("keinWiegen", "defizitGesperrt")])


class ZielGegenGrenze(Basis):
    UNTER = "ernaehrung.zielKcal liegt unter ernaehrung.untergrenzeKcal. Ziel oder Untergrenze klären."

    def test_check_gegen_die_untergrenze(self):
        self.log()
        self.profil(**ZIEL)
        self.pruefe([])
        self.profil(**dict(ZIEL, zielKcal=1799))
        self.pruefe([self.UNTER])
        self.profil(zielKcal=1950)
        self.pruefe(["ernaehrung.zielKcal steht ohne gültige ernaehrung.untergrenzeKcal da. Zuerst die Untergrenze "
                     "festlegen."])

    def test_pause_ohne_sperre_laesst_das_defizitziel_stehen(self):
        self.log(phase=teil("phase", aktuell="B", B={
            "start": "2026-11-02", "ziel": "", "erhaltungspausen": [{"von": "2027-01-25", "bis": None}]}))
        self.profil(**ZIEL)
        self.pruefe([])
        self.assertIs(self.lage()["erhaltungspause"], True)

    def test_sperre_verlangt_die_erhaltung(self):
        self.log()
        self.gesundheit(ZIEL, defizitGesperrt=True, sperreSeit="2027-01-20")
        self.pruefe(["ernaehrung.zielKcal liegt unter der Erhaltung (oder sie fehlt), obwohl das Defizit gesperrt ist. "
                     "zielKcal und tempoKgProWoche auf null setzen, bis Erhaltung geplant wird."])
        self.gesundheit(dict(ZIEL, zielKcal=None), defizitGesperrt=True, sperreSeit="2027-01-20")
        self.pruefe([])

    def test_plan_summe_und_tag_summe(self):
        self.log(essenLog=[essen("2027-01-10", "mahlzeit", 500, 30, "Etikett")])
        self.schreibe("essensplan/2027-KW01.md", woche())
        for ziel, code, befunde in ((1799, 1, [self.UNTER]), (1900, 0, [])):
            with self.subTest(ziel=ziel):
                self.profil(**dict(ZIEL, zielKcal=ziel))
                code_plan, aus, _ = self.aufruf("plan-summe", "essensplan/2027-KW01.md")
                self.assertEqual((code_plan, aus.splitlines()[:1] == [self.UNTER]), (code, bool(befunde)), aus)
                code_tag, aus, _ = self.aufruf("tag-summe", "--datum", "2027-01-10")
                summe = json.loads(aus)
                self.assertEqual((code_tag, summe["befunde"], summe["zielKcal"]),
                                 (code, befunde, None if befunde else 1900))

    def test_tag_in_der_pause_meldet_kein_ziel(self):
        self.log(essenLog=[essen("2027-01-10", "mahlzeit", 500, 30, "Etikett")], phase=teil("phase", aktuell="B", B={
            "start": "2026-11-02", "ziel": "", "erhaltungspausen": [{"von": "2027-01-04", "bis": "2027-01-10"}]}))
        self.profil(**dict(ZIEL, zielKcal=1500))
        code, aus, _ = self.aufruf("tag-summe", "--datum", "2027-01-10")
        self.assertEqual((code, json.loads(aus)["befunde"], json.loads(aus)["zielKcal"]), (0, [], 2450))


class PlanUeberDemZiel(Basis):
    def plan(self, montag, ziel=1900, **ernaehrung):
        """Woche mit 1.900 kcal je Tag; der Montag hat montag kcal."""
        self.log()
        self.profil(**dict(dict(ZIEL, zielKcal=ziel), **ernaehrung))
        text = woche({"Montag": tag("Montag", [("Reis", "1.200", "30"), ("Quark", montag - 1200, "50")],
                                    (montag, "80"))})
        self.schreibe("essensplan/2027-KW01.md", text)
        code, aus, fehler = self.aufruf("plan-summe", "essensplan/2027-KW01.md")
        self.assertEqual(fehler, "")
        return code, aus.splitlines()

    def test_tag_mehr_als_15_prozent_darueber(self):
        self.assertEqual(self.plan(2185)[0], 0)  # genau 15 %
        code, zeilen = self.plan(2186)
        self.assertEqual(code, 1)
        self.assertEqual(zeilen[0], "Montag: gerechnet 2.186 kcal, 80 g Protein | Summenzeile 2.186 kcal, 80 g | mehr "
                                    "als 15 % über dem Tagesziel 1.900 kcal (geprüft gegen Untergrenze 1.800 kcal)")

    def test_mittel_mehr_als_5_prozent_darueber(self):
        # 1.900 kcal bei Ziel 1.810 sind 4,97 %, bei Ziel 1.809 5,03 %
        self.assertEqual(self.plan(1900, ziel=1810)[0], 0)
        code, zeilen = self.plan(1900, ziel=1809)
        self.assertEqual((code, zeilen[-2]), (1, "Das Tagesmittel liegt mehr als 5 % über dem Mittel der Tagesziele. "
                                                 "Mengen verkleinern; wer mehr essen will, ändert das Ziel "
                                                 "(Beschluss)."))

    def test_ohne_ziel_nur_ein_hinweis(self):
        code, zeilen = self.plan(2600, ziel=None)
        self.assertEqual((code, zeilen[-2]), (0, "Hinweis: ernaehrung.zielKcal fehlt; ob der Plan über dem Ziel liegt, "
                                                 "wurde nicht geprüft."))

    def test_erhaltungswoche_misst_gegen_die_erhaltung(self):
        self.profil(**dict(ZIEL, erhaltungKcalSchaetzung=1900))
        self.log(phase=teil("phase", aktuell="B", B={
            "start": "2026-11-02", "ziel": "", "erhaltungspausen": [{"von": "2027-01-04", "bis": "2027-01-10"}]}))
        self.schreibe("essensplan/2027-KW01.md", woche())
        self.assertEqual(self.aufruf("plan-summe", "essensplan/2027-KW01.md")[0], 0)
        self.schreibe("essensplan/2027-KW01.md", woche({"Montag": tag(
            "Montag", [("Reis", "1.200", "30"), ("Quark", "1.000", "50")], ("2.200", "80"))}))
        code, aus, _ = self.aufruf("plan-summe", "essensplan/2027-KW01.md")
        self.assertEqual(code, 1)
        self.assertIn("mehr als 15 % über dem Tagesziel 1.900 kcal (geprüft gegen Erhaltung 1.900 kcal)", aus)


class Einkaufsliste(Basis):
    def test_pflicht_mit_mindestens_einer_zeile(self):
        self.log()
        self.profil(**dict(ZIEL, zielKcal=1900))
        voll = woche()
        ohne = voll[:voll.index("## Einkaufsliste")]
        for text, code in ((voll, 0), (ohne, 1), (ohne + "## Einkaufsliste\n\n", 1),
                           (ohne + "## Einkaufsliste\n\nAlles wie immer.\n", 1),
                           (ohne + "## Einkaufsliste\n\n- \u200b\n", 1)):
            with self.subTest(text=text[len(ohne):]):
                self.schreibe("essensplan/2027-KW01.md", text)
                self.assertEqual(self.aufruf("plan-summe", "essensplan/2027-KW01.md")[0], code)


class EinheitenUndIds(Basis):
    def test_test_mit_einer_station_ist_ein_mini(self):
        self.log(trainingLog=[dict(training("2027-01-10", "Test", None), uebungen=[uebung("liegestuetz")])])
        self.pruefe(["trainingLog[0] (2027-01-10): gezählte Einheit braucht mindestens zwei verschiedene Übungen "
                     "(id nichtleerer Text, kein Warmup); sonst als Mini loggen."])
        self.assertIsNone(self.lage()["letzteGezaehlteEinheit"])
        self.log(trainingLog=[dict(training("2027-01-10", "Mini", None), uebungen=[uebung("liegestuetz")])])
        self.pruefe([])

    def test_zweite_einheit_am_selben_tag(self):
        zaehler = teil("zaehler", gezaehlteEinheiten=2)
        self.log(trainingLog=[training("2027-01-10"), training("2027-01-10", basis="B")], zaehler=zaehler)
        self.pruefe(["trainingLog[1] (2027-01-10): zweite gezählte Einheit an diesem Datum. Rückfrage: waren es "
                     "wirklich zwei? Doppelten Eintrag streichen oder bestaetigt: true setzen."])
        self.log(trainingLog=[training("2027-01-10"), dict(training("2027-01-10", basis="B"), bestaetigt=True)],
                 zaehler=zaehler)
        self.pruefe([])
        self.log(trainingLog=[training("2027-01-10"), training("2027-01-10", "Mini", None)],
                 zaehler=teil("zaehler", gezaehlteEinheiten=1))
        self.pruefe([])

    def test_unbekannte_ids_an_jeder_stelle_ohne_ihren_text(self):
        fremd = "kniebeuge88kg"
        self.log(trainingLog=[dict(training("2027-01-10"), uebungen=[uebung(u) for u in ("rudern", "kniebeuge", fremd)])],
                 zaehler=teil("zaehler", gezaehlteEinheiten=1),
                 beschwerdeLog=[beschwerde(betrifft=["kniebeuge", fremd])],
                 uebungen={fremd: {"stufe": "normal", "bewertung": None}},
                 bestwerte={"stand": None, "werte": {fremd: {"wert": 3, "einheit": "Wdh", "datum": "2027-01-10"}}},
                 offeneAnsage={"datum": "2027-01-31", "basis": "A", "laenge": "Kurz",
                               "uebungen": [{"id": fremd, "stufe": "normal", "soll": "2×8"}]})
        self.pruefe([f"{ort} {UNBEKANNT}" for ort in (
            "trainingLog[0] (2027-01-10).uebungen[2]: id", "beschwerdeLog[0] (2027-01-10): betrifft[1]",
            "uebungen[0]: id", "bestwerte.werte[0]: id", "offeneAnsage.uebungen[0]: id")])

    def test_eigene_und_fruehere_ids_aus_plan_md(self):
        self.log(trainingLog=[dict(training("2027-01-10"), uebungen=[uebung(u) for u in ("boxsprung", "alteUebung")])],
                 zaehler=teil("zaehler", gezaehlteEinheiten=1),
                 beschwerdeLog=[beschwerde(betrifft=["warmupSeil"])],
                 bestwerte={"stand": None, "werte": {"sprungTest": {"wert": 3, "einheit": "Wdh",
                                                                    "datum": "2027-01-10"}}})
        self.assertEqual(self.aufruf("check", "--heute", HEUTE)[0], 1)
        plan = ("# Plan\n\n| Bereich | id | Stufenleiter |\n|---|---|---|\n| Beine | `boxsprung` | niedrig → hoch |\n\n"
                "| Nr. | Station | Test-ID in `bestwerte.werte` |\n|---|---|---|\n| 1 | Sprung | `sprungTest` |\n\n"
                "**Warmup-ids** (damit eine Beschwerde sie nennen kann): `warmupSeil`.\n\n"
                "**Frühere ids** (nicht mehr im Pool): `alteUebung`.\n")
        self.schreibe("PLAN.md", plan)
        self.pruefe([])
        # ein Codewort außerhalb dieser Stellen macht keine id bekannt
        self.schreibe("PLAN.md", plan.replace("**Frühere ids** (nicht mehr im Pool)", "Gestrichen"))
        self.pruefe([f"trainingLog[0] (2027-01-10).uebungen[1]: id {UNBEKANNT}"])


class Zukunft(Basis):
    def test_daten_nach_dem_stichtag(self):
        morgen = "2027-02-01"
        self.log(lastUpdated=morgen, gewichtLog=[gewicht(morgen, 80)],
                 beschwerdeLog=[beschwerde(status="vorbei", vorbeiAm=morgen, verlauf=[verlauf(morgen)])],
                 uebungen={"kniebeuge": {"stufe": "normal", "bewertung": None, "letztesDatum": morgen}},
                 bestwerte={"stand": None, "werte": {"plank": {"wert": 40, "einheit": "s", "datum": morgen}}},
                 meilensteine=[{"id": "klimmzug1", "ziel": "Erster", "erreichtAm": morgen}],
                 zaehler=teil("zaehler", einstiegstest=morgen, gezaehlteEinheiten=1),
                 trainingLog=[training(morgen, "Test", None)])
        profil = self.gesundheit()
        profil["person"]["startdatum"] = morgen
        self.schreibe("profile.json", profil)
        orte = ("gewichtLog[0] (2027-02-01): datum", "trainingLog[0] (2027-02-01): datum",
                "beschwerdeLog[0] (2027-01-10): vorbeiAm",
                "beschwerdeLog[0] (2027-01-10).verlauf[0]: datum", "lastUpdated", "uebungen.kniebeuge: letztesDatum",
                "bestwerte.werte.plank: datum", "meilensteine[0]: erreichtAm", "zaehler.einstiegstest",
                "person.startdatum in profile.json")
        self.pruefe([f"{ort} liegt in der Zukunft. Datum korrigieren." for ort in orte])
        self.pruefe([], heute=morgen)

    def test_geplantes_darf_in_der_zukunft_liegen(self):
        self.log(offeneAnsage={"datum": "2027-02-02", "basis": "A", "laenge": "Kurz",
                               "uebungen": [{"id": "rudern", "stufe": "normal", "soll": "2×8"}]},
                 beschwerdeLog=[beschwerde(nachfragenAm="2027-02-03")],
                 phase=teil("phase", B={"start": "2027-02-08", "ziel": "",
                                        "erhaltungspausen": [{"von": "2027-04-05", "bis": "2027-04-11"}]}))
        self.pruefe([])


class BestwerteUndMeilensteine(Basis):
    def test_null_klimmzuege_sind_ein_ergebnis(self):
        self.log(bestwerte={"stand": "Einstiegstest", "werte": {
            "klimmzug": {"wert": 0, "einheit": "Wdh", "datum": "2027-01-10"}}})
        self.pruefe([])

    def test_kaputte_bestwerte(self):
        self.log(bestwerte={"stand": 5, "werte": {"plank": 40, "klimmzug": {"wert": -1, "einheit": "Stück"}}})
        self.pruefe(["bestwerte.stand muss Text oder null sein.", "bestwerte.werte.plank: kein Objekt.",
                     "bestwerte.werte.klimmzug: wert muss eine Zahl ab 0 sein.",
                     "bestwerte.werte.klimmzug: einheit hat keinen erlaubten Wert. Erlaubt: Wdh, s, kg.",
                     "bestwerte.werte.klimmzug: datum ist kein gültiges Datum JJJJ-MM-TT."])

    def test_kaputte_meilensteine_und_schema(self):
        self.log(schemaVersion="9.9", meilensteine=[
            {"id": "a", "ziel": "Erster", "erreichtAm": None}, {"id": "a", "ziel": " ", "erreichtAm": "bald"}, "b"])
        self.pruefe(["schemaVersion in tracking.json gleicht nicht der Vorlage. Aus vorlagen/tracking.json übernehmen.",
                     "meilensteine[1]: ziel muss nichtleerer Text sein.",
                     "meilensteine[1]: diese id gibt es schon. Jeder Meilenstein steht einmal da.",
                     "meilensteine[1]: erreichtAm ist weder null noch ein gültiges Datum JJJJ-MM-TT.",
                     "meilensteine[2]: kein Objekt."])


class PlanZustaende(Basis):
    def test_einheit_vor_dem_planstart(self):
        einheiten = [training("2027-01-04"), training("2027-01-10")]
        self.log(trainingLog=einheiten, zaehler=teil("zaehler", planStart="2027-01-05", gezaehlteEinheiten=1))
        self.pruefe(["trainingLog[0] (2027-01-04): gezählte Einheit vor zaehler.planStart. planStart ist der Tag der "
                     "ersten Bestätigung und wird bei einem Umbau nicht neu gesetzt."])
        self.log(trainingLog=einheiten, zaehler=teil("zaehler", planStart="2027-01-04", gezaehlteEinheiten=2))
        self.pruefe([])

    def test_essensplan_vor_beginn_von_phase_b(self):
        self.schreibe("essensplan/2027-KW01.md", woche())  # Sonntag ist der 10.01.2027
        for start, befunde in (("2027-01-10", []), ("2027-01-11", [
                "essensplan/2027-KW01.md liegt ganz vor phase.B.start. phase.B.start ist der erste Tag des ersten "
                "Essensplans mit Zahlen und bleibt danach unverändert."])):
            with self.subTest(start=start):
                self.log(phase=teil("phase", aktuell="B", B={"start": start, "ziel": "", "erhaltungspausen": []}))
                self.pruefe(befunde)

    def test_nur_die_letzte_pause_ist_offen(self):
        def pausen(*paare):
            self.log(phase=teil("phase", aktuell="B", B={
                "start": "2026-10-05", "ziel": "", "erhaltungspausen": [{"von": v, "bis": b} for v, b in paare]}))
        pausen(("2026-12-07", "2026-12-13"), ("2027-01-25", None))
        self.pruefe([])
        pausen(("2026-12-07", None), ("2027-01-25", "2027-01-31"))
        self.pruefe(["phase.B.erhaltungspausen[0] (2026-12-07): offene Pause (bis: null), obwohl eine spätere folgt. "
                     "bis eintragen."])
        pausen(("2026-12-07", None), ("2027-01-25", None))
        self.pruefe(["phase.B.erhaltungspausen: 2 Pausen sind offen (bis: null). Nur die letzte darf offen sein; bei "
                     "den anderen bis eintragen."])

    def test_einrichtung_offen_bis_alles_da_ist(self):
        (self.ordner / "profile.json").unlink()
        self.log()
        self.assertEqual(self.lage()["einrichtungOffen"], [
            "profile.json fehlt", "PLAN.md fehlt", "beschluesse.md fehlt",
            "Der Plan ist noch nicht bestätigt (zaehler.planStart ist null)"])
        self.gesundheit()
        self.schreibe("beschluesse.md", "# Beschlüsse\n")
        self.schreibe("PLAN.md", "# Plan für {{NAME}}\n\n(Nicht ohne Stange) Klimmzug\n")
        self.log(zaehler=teil("zaehler", planStart="2027-01-05"))
        reste = ["PLAN.md enthält keinen Übungspool (Tabelle mit der Spalte id und mindestens einer Übung)",
                 "PLAN.md enthält noch Platzhalter ({{…}})",
                 "PLAN.md enthält noch Markierungen der Vorlage (z. B. „(Nicht ohne Stange)“)"]
        self.assertEqual(self.lage()["einrichtungOffen"], reste)
        self.pruefe([f"{rest}, obwohl der Plan läuft. PLAN.md fertig ausfüllen." for rest in reste])
        for leer in ("", "\ufeff\n", "# Plan\n\nKlimmzug\n"):
            self.schreibe("PLAN.md", leer)
            self.assertEqual(self.lage()["einrichtungOffen"], reste[:1])
        self.schreibe("PLAN.md", "# Plan\n\n| Bereich | id |\n|---|---|\n| Zug | `klimmzug` |\n")
        self.assertEqual(self.lage()["einrichtungOffen"], [])
        self.pruefe([])

    def test_wiederanlauf_nach_monaten_pause_ohne_wiegen(self):
        # letzte Einheit und letztes Gewicht im August, dann im Januar weiter: nichts davon ist ein Befund
        self.log(trainingLog=[training("2026-08-03"), training("2027-01-29", "Kurz", "B")],
                 gewichtLog=[gewicht("2026-08-03", 90.0), gewicht("2027-01-29", 97.5)],
                 zaehler=teil("zaehler", planStart="2026-08-01", gezaehlteEinheiten=2))
        self.pruefe([])


class BeschwerdenMitVerlauf(Basis):
    def test_vollstaendiger_eintrag_und_geklaert_ohne_ausfall(self):
        voll = beschwerde(art="zerrung", staerke=4, ausloeser="Sprung", nachfragenAm="2027-01-20",
                          verlauf=[verlauf("2027-01-12"), verlauf("2027-01-14", staerke=None, geholfen="Pause")],
                          vermutung={"text": "Überlastung", "dafuer": "nach dem Sprung", "unklar": "Seite"})
        self.log(beschwerdeLog=[voll, beschwerde(datum="2027-01-11", betrifft=["keine"]),
                                beschwerde(datum="2027-01-12", betrifft=[], status="vorbei", vorbeiAm="2027-01-13")])
        self.pruefe([])
        self.assertEqual(self.lage()["beschwerdenNachfragen"], [{"datum": "2027-01-10", "nachfragenAm": "2027-01-20"}])
        self.assertEqual(self.lage("2027-01-19")["beschwerdenNachfragen"], [])

    def test_ungeklaerte_und_kaputte_angaben(self):
        ort = "beschwerdeLog[0] (2027-01-10)"
        for felder, befunde in (
                ({"betrifft": []}, [f"{ort}: betrifft ist leer. Klären, welche Übungen bis zur Entwarnung ausfallen; "
                                    "fällt keine aus, [\"keine\"] eintragen."]),
                ({"betrifft": ["keine", "rudern"]}, [f"{ort}: betrifft nennt „keine“ neben anderen ids. „keine“ steht "
                                                     "nur allein."]),
                ({"art": "aua", "staerke": 11, "ausloeser": 5, "nachfragenAm": "bald"},
                 [f"{ort}: art hat keinen erlaubten Wert. Erlaubt: muskelkater, zerrung, schmerz, sonstiges.",
                  f"{ort}: staerke muss eine Zahl von 0 bis 10 oder null sein.",
                  f"{ort}: ausloeser muss Text oder null sein.",
                  f"{ort}: nachfragenAm ist weder null noch ein gültiges Datum."]),
                ({"vermutung": {"text": "Überlastung", "dafuer": " ", "unklar": "Seite"}},
                 [f"{ort}: vermutung braucht text, dafuer und unklar, alle drei als nichtleeren Text; ohne Vermutung "
                  "null."]),
                ({"verlauf": [verlauf("2027-01-09"), {"datum": "2027-01-12", "staerke": -1, "notiz": 5,
                                                      "geholfen": 1}]},
                 [f"{ort}.verlauf[0]: datum liegt vor dem Beginn der Beschwerde oder vor dem Verlaufseintrag davor.",
                  f"{ort}.verlauf[1]: Pflichtfeld verschlimmert fehlt.",
                  f"{ort}.verlauf[1]: staerke muss eine Zahl von 0 bis 10 oder null sein.",
                  f"{ort}.verlauf[1]: notiz muss Text sein.",
                  f"{ort}.verlauf[1]: geholfen muss Text oder null sein."])):
            with self.subTest(felder=list(felder)):
                self.log(beschwerdeLog=[beschwerde(**felder)])
                self.pruefe(befunde)


if __name__ == "__main__":
    unittest.main()
