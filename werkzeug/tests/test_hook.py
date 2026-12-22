"""Tests für hooks/kontext.py: Aufruf als Unterprozess mit der Hook-Eingabe auf stdin.

Alle Testdaten sind erfunden. Geprüft wird, dass der Hook nur Kit-Ordner als betreut
erkennt, nie Inhalte der persönlichen Dateien ausgibt und immer gültiges JSON mit Exit 0 liefert.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent.parent / "hooks" / "kontext.py"
VORLAGE = json.loads((HOOK.parent.parent / "vorlagen" / "tracking.json").read_text(encoding="utf-8"))
GEHEIM = "ERFUNDENER-WERT-4711"


def hook(eingabe, cwd=None):
    ergebnis = subprocess.run([sys.executable, str(HOOK)], input=eingabe, capture_output=True,
                              text=True, encoding="utf-8", cwd=cwd)
    return ergebnis.returncode, ergebnis.stdout, ergebnis.stderr


class HookTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ordner = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def kontext(self, eingabe=None, cwd=None):
        if eingabe is None:
            eingabe = json.dumps({"cwd": str(self.ordner)})
        code, aus, fehler = hook(eingabe, cwd)
        self.assertEqual((code, fehler), (0, ""))
        daten = json.loads(aus)
        self.assertEqual(daten["hookSpecificOutput"]["hookEventName"], "SessionStart")
        text = daten["hookSpecificOutput"]["additionalContext"]
        self.assertNotIn(GEHEIM, aus)
        self.assertLessEqual(len(text), 9800)
        return text

    def test_fremdes_tracking_ist_nicht_betreut(self):
        for inhalt in ({"version": 2, "notiz": GEHEIM}, [GEHEIM], {"schemaVersion": "1", "eintraege": GEHEIM}):
            with self.subTest(inhalt=str(inhalt)[:20]):
                (self.ordner / "tracking.json").write_text(json.dumps(inhalt), encoding="utf-8")
                self.assertTrue(self.kontext().startswith("Das Plugin fitness-agent ist installiert. In diesem "
                                                          "Ordner liegt kein Fitness-Profil des Kits."))

    def test_tief_verschachteltes_json(self):
        (self.ordner / "tracking.json").write_text("[" * 30000 + "]" * 30000, encoding="utf-8")
        (self.ordner / "profile.json").write_text('{"a":' * 30000 + "1" + "}" * 30000, encoding="utf-8")
        self.assertTrue(self.kontext().startswith("Das Plugin fitness-agent ist installiert."))

    def test_kaputte_und_fremde_dateien(self):
        (self.ordner / "tracking.json").write_bytes(b"\xff\xfe" + GEHEIM.encode() + b"\x00{")
        (self.ordner / "profile.json").mkdir()  # ein Ordner statt einer Datei
        self.assertTrue(self.kontext().startswith("Das Plugin fitness-agent ist installiert."))

    def test_kit_ordner_ist_betreut_ohne_inhalte(self):
        daten = dict(VORLAGE, notiz=GEHEIM)
        (self.ordner / "tracking.json").write_text(json.dumps(daten), encoding="utf-8")
        text = self.kontext()
        self.assertTrue(text.startswith("Dieser Ordner wird vom Plugin fitness-agent betreut."))

    def test_profil_allein_reicht(self):
        (self.ordner / "profile.json").write_text(json.dumps({"gesundheit": {"hinweise": [GEHEIM]},
                                                             "ernaehrung": {}}), encoding="utf-8")
        self.assertTrue(self.kontext().startswith("Dieser Ordner wird vom Plugin fitness-agent betreut."))

    def test_kaputte_eingabe_gibt_den_kurzen_hinweis(self):
        # auch wenn der Prozess in einem betreuten Ordner läuft (Fall defektBetreut der dritten Prüfung)
        (self.ordner / "tracking.json").write_text(json.dumps(dict(VORLAGE, notiz=GEHEIM)), encoding="utf-8")
        for eingabe in ("{", "kein json", "[" * 30000, json.dumps({"cwd": 5}), json.dumps({"cwd": ""}), "[]"):
            with self.subTest(eingabe=eingabe[:10]):
                self.assertTrue(self.kontext(eingabe, cwd=self.ordner).startswith(
                    "Das Plugin fitness-agent ist installiert. In diesem Ordner liegt kein Fitness-Profil des Kits."))
        # Leere Eingabe ist keine kaputte: dann gilt der aktuelle Ordner.
        self.assertTrue(self.kontext("", cwd=self.ordner).startswith(
            "Dieser Ordner wird vom Plugin fitness-agent betreut."))

    def test_merkmale_brauchen_den_richtigen_typ(self):
        # Fälle Kollision und fremdesLog der dritten Prüfung, dazu Zahl statt Text
        faelle = {"Kollision": ("profile.json", {"gesundheit": None, "ernaehrung": GEHEIM}),
                  "fremdesLog": ("tracking.json", {"schemaVersion": "X", "gewichtLog": GEHEIM}),
                  "Version als Zahl": ("tracking.json", {"schemaVersion": 1, "gewichtLog": []}),
                  "Listen statt Objekte": ("profile.json", {"gesundheit": [], "ernaehrung": []})}
        for name, (datei, inhalt) in faelle.items():
            with self.subTest(fall=name):
                for alt in ("tracking.json", "profile.json"):
                    (self.ordner / alt).unlink(missing_ok=True)
                (self.ordner / datei).write_text(json.dumps(inhalt), encoding="utf-8")
                self.assertTrue(self.kontext().startswith("Das Plugin fitness-agent ist installiert. In diesem "
                                                          "Ordner liegt kein Fitness-Profil des Kits."))
        (self.ordner / "profile.json").unlink()
        (self.ordner / "tracking.json").write_text(json.dumps({"schemaVersion": "1.0", "gewichtLog": []}),
                                                   encoding="utf-8")
        self.assertTrue(self.kontext().startswith("Dieser Ordner wird vom Plugin fitness-agent betreut."))

    def test_regeln_passen_auch_bei_langem_kit_pfad(self):
        # Kopie des Hooks und der ausgelieferten AGENTS.md in einem Kit-Ordner mit 150 Zeichen langem Pfad
        basis = self.ordner.resolve() / "kit"
        kit = basis.with_name("kit" + "x" * (150 - len(str(basis))))
        self.assertEqual(len(str(kit)), 150)
        (kit / "hooks").mkdir(parents=True)
        (kit / "hooks" / "kontext.py").write_bytes(HOOK.read_bytes())
        regeln = (HOOK.parent.parent / "AGENTS.md").read_text(encoding="utf-8")
        (kit / "AGENTS.md").write_text(regeln, encoding="utf-8")
        arbeit = self.ordner / "arbeit"
        arbeit.mkdir()
        (arbeit / "tracking.json").write_text(json.dumps(VORLAGE), encoding="utf-8")
        ergebnis = subprocess.run([sys.executable, "-B", str(kit / "hooks" / "kontext.py")],
                                  input=json.dumps({"cwd": str(arbeit)}), capture_output=True, text=True,
                                  encoding="utf-8")
        text = json.loads(ergebnis.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(text.endswith(regeln), "AGENTS.md ist zu lang: Der Hook liefert nur noch den Leseauftrag")

    def test_drei_python_befehle(self):
        einstellung = json.loads((HOOK.parent / "hooks.json").read_text(encoding="utf-8"))
        befehl = einstellung["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assertEqual([teil.split(' "')[0] for teil in befehl.split(" || ")], ["python3", "python", "py -3"])

    def test_unlesbare_agents_md_gibt_den_kurzen_hinweis(self):
        # Kopie des Hooks in einem Kit-Ordner, dessen AGENTS.md ein Ordner ist
        kit = self.ordner / "kit"
        (kit / "hooks").mkdir(parents=True)
        (kit / "hooks" / "kontext.py").write_bytes(HOOK.read_bytes())
        (kit / "AGENTS.md").mkdir()
        arbeit = self.ordner / "arbeit"
        arbeit.mkdir()
        (arbeit / "tracking.json").write_text(json.dumps(VORLAGE), encoding="utf-8")
        ergebnis = subprocess.run([sys.executable, "-B", str(kit / "hooks" / "kontext.py")],
                                  input=json.dumps({"cwd": str(arbeit)}), capture_output=True, text=True,
                                  encoding="utf-8")
        self.assertEqual((ergebnis.returncode, ergebnis.stderr), (0, ""))
        text = json.loads(ergebnis.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertTrue(text.startswith("Das Plugin fitness-agent ist installiert. In diesem Ordner liegt kein "
                                        "Fitness-Profil des Kits."))


if __name__ == "__main__":
    unittest.main()
