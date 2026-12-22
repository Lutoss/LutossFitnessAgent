"""Tests zum Stand des Kits: eine Version an allen Stellen, der Beispielordner besteht die Prüfungen, und die
bekannten ids gleichen der Planvorlage."""

import json
import re
import unittest

from test_fitness import WERKZEUG, Ordner, aufruf, uebung

KIT = WERKZEUG.parent.parent
BEISPIEL = KIT / "beispiel"
STICHTAG = "2026-11-29"


class Version(unittest.TestCase):
    def test_ueberall_dieselbe(self):
        version = (KIT / "VERSION").read_text(encoding="utf-8").strip()
        plugin = json.loads((KIT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        eintrag = re.search(r"^## (.*)$", (KIT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M).group(1)
        self.assertRegex(eintrag, r"^\d+\.\d+\.\d+ \(\d{4}-\d{2}-\d{2}\)$")
        self.assertEqual((plugin, eintrag.split(" ")[0]), (version, version))


class Beispielordner(unittest.TestCase):
    def test_check_und_lage(self):
        code, aus, fehler = aufruf("--ordner", str(BEISPIEL), "check", "--heute", STICHTAG)
        self.assertEqual((code, fehler), (0, ""), aus)
        code, aus, _ = aufruf("--ordner", str(BEISPIEL), "lage", "--heute", STICHTAG)
        self.assertEqual((code, json.loads(aus)["einrichtungOffen"]), (0, []))

    def test_jeder_essensplan(self):
        plaene = sorted((BEISPIEL / "essensplan").glob("*.md"))
        self.assertTrue(plaene)
        for plan in plaene:
            with self.subTest(plan=plan.name):
                code, aus, fehler = aufruf("--ordner", str(BEISPIEL), "plan-summe", str(plan))
                self.assertEqual((code, fehler), (0, ""), aus)


class IdsDerPlanvorlage(Ordner):
    """Die feste Liste im Werkzeug und vorlagen/PLAN.md nennen dieselben ids."""
    UEBUNGEN = {"klimmzug", "rudern", "liegestuetz", "overheadPress", "kniebeuge", "hueftbeuge", "swing", "seitheben",
                "facePull", "rumpfHaengend", "rumpfCrunch", "rumpfHalten", "curl", "trizeps", "haengen"}
    WARMUP = {"warmupArmkreisen", "warmupBandPullApart", "warmupSchulterblattLiegestuetz", "warmupGobletSquat"}
    TESTS = {"klimmzug", "negativ", "liegestuetz", "gobletSquat", "kneeRaise", "plank", "deadHang"}

    def test_vorlage_nennt_genau_diese_ids(self):
        uebungen, warmup, tests, spalte = set(), set(), set(), None
        for zeile in (KIT / "vorlagen" / "PLAN.md").read_text(encoding="utf-8").splitlines():
            zellen = [z.strip() for z in zeile.strip().strip("|").split("|")] if zeile.startswith("|") else []
            if zeile.startswith("**Warmup-ids**"):
                warmup.update(re.findall(r"`(\w+)`", zeile))
            if not zellen:
                spalte = None
            elif spalte is None:
                spalte = next(((i, uebungen if z == "id" else tests) for i, z in enumerate(zellen)
                               if z == "id" or z.startswith("Test-ID in ")), (0, set()))
            else:
                spalte[1].update(re.findall(r"`(\w+)`", zellen[spalte[0]]))
        # haengen (das Hängen der Mini) steht in der Vorlage nur im Text, nicht im Übungspool
        self.assertEqual((uebungen | {"haengen"}, warmup, tests), (self.UEBUNGEN, self.WARMUP, self.TESTS))

    def test_werkzeug_kennt_genau_diese_ids(self):
        def befunde(ids, laenge):
            self.gesundheit()
            self.tracking(lastUpdated="2027-01-10", trainingLog=[{
                "datum": "2027-01-10", "basis": None, "laenge": laenge, "minuten": None, "notiz": "",
                "uebungen": [uebung(x) for x in ids]}])
            aus = self.aufruf("check", "--heute", "2027-01-31")[1]
            return {ids[int(i)] for i in re.findall(r"uebungen\[(\d+)\]: id ist nicht bekannt", aus)}
        alle = sorted(self.UEBUNGEN | self.WARMUP | self.TESTS)
        self.assertEqual(befunde(alle, "Mini"), self.TESTS - self.UEBUNGEN)
        self.assertEqual(befunde(alle + ["erfunden"], "Test"), {"erfunden"})


if __name__ == "__main__":
    unittest.main()
