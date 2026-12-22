#!/usr/bin/env python3
"""Werkzeug des LutossFitnessAgent: check, lage, plan-summe, tag-summe, uebersicht.

Prüft und rechnet mit den Dateien im Arbeitsordner; was es prüft und was nicht, steht in
werkzeug/README.md. Nur Standardbibliothek, Python 3.9+.
Exit-Codes: 0 in Ordnung, 1 Befund, 2 Bedienfehler oder Datei fehlt.
"""

import sys

sys.dont_write_bytecode = True  # kein __pycache__ im Kit-Ordner

import argparse
import datetime as dt
import decimal
import json
import math
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

VORLAGEN = Path(__file__).resolve().parent.parent / "vorlagen"

GEZAEHLT = ("Test", "Kurz", "Standard", "Lang")
LAENGEN = GEZAEHLT + ("Mini",)
OHNE_BASIS = ("Test", "Mini")
MINDEST_UEBUNGEN = 2   # so viele verschiedene Übungen braucht jede gezählte Einheit
MINDESTZIEL_VORGABE = 2
BEWERTUNGEN = ("gern", "neutral", "ungern", None)
STATUS = ("offen", "vorbei")
ARTEN = ("abweichung", "mahlzeit")
BEFUND_FELDER = ("datum", "was", "vorgabe", "auswertung", "folge", "meiden", "begrenzt", "giltAb", "giltBis")
PHASEN = ("A", "B")
BESCHWERDE_ARTEN = ("muskelkater", "zerrung", "schmerz", "sonstiges")
KEINE_UEBUNG = "keine"  # in beschwerdeLog.betrifft: geklärt, keine Übung fällt aus
ALLE_UEBUNGEN = "alle"  # in beschwerdeLog.betrifft: Trainingsstopp, z. B. nach einem Notfallzeichen
BESTWERT_EINHEITEN = ("Wdh", "s", "kg")
# Gewichtssprung: erlaubte Abweichung vom Bezugswert in Prozent, je volle Woche Abstand mehr, mit Obergrenze
KG_MIN, KG_MAX = Decimal(30), Decimal(300)
SPRUNG_PROZENT, SPRUNG_JE_WOCHE, SPRUNG_MAX = 4, 1, 20
# Plan über dem Ziel: erlaubt sind je Tag 15 %, im Tagesmittel der Datei 5 %
TAG_UEBER_ZIEL, MITTEL_UEBER_ZIEL = Decimal("1.15"), Decimal("1.05")
# Übungen, Warmup-Teile und Tests der Planvorlage mit festen Namen für Seiten ohne Freitext
UEBUNG_NAMEN = {
    "klimmzug": "Zug nach oben", "rudern": "Zug zum Körper", "liegestuetz": "Drücken nach vorn",
    "overheadPress": "Drücken nach oben", "kniebeuge": "Beine, Knie", "hueftbeuge": "Beine, Hüfte",
    "swing": "Swing", "seitheben": "Seitheben", "facePull": "Face Pull", "rumpfHaengend": "Rumpf hängend",
    "rumpfCrunch": "Rumpf Crunch", "rumpfHalten": "Rumpf halten", "curl": "Curl", "trizeps": "Trizeps",
    "haengen": "Hängen",
}
WARMUP_NAMEN = {
    "warmupArmkreisen": "Warmup: Armkreisen", "warmupBandPullApart": "Warmup: Band Pull-Apart",
    "warmupSchulterblattLiegestuetz": "Warmup: Schulterblatt-Liegestütz",
    "warmupGobletSquat": "Warmup: Goblet Squat",
}
TEST_NAMEN = {
    "klimmzug": "Klimmzug", "negativ": "Negativ-Klimmzug", "liegestuetz": "Liegestütz",
    "gobletSquat": "Goblet Squat", "kneeRaise": "Hanging Knee Raise", "plank": "Plank", "deadHang": "Dead Hang",
}
# Test-ID zu Übungs-ID wie in der Planvorlage; gleichnamige stehen nicht da
TEST_ZU_UEBUNG = {"negativ": "klimmzug", "gobletSquat": "kniebeuge", "kneeRaise": "rumpfHaengend",
                  "plank": "rumpfHalten", "deadHang": "haengen"}
PLAN_MARKIERUNGEN = ("(Nicht im Modus", "(Nur im Modus", "(Nicht ohne Stange)", "(Ohne Stange)")
TAGE = ["montag", "dienstag", "mittwoch", "donnerstag", "freitag", "samstag", "sonntag"]
ALTER_MARKER = "freiere mahlzeit: ohne nachrechnen"
FREIE_ZEILE = "freiere mahlzeit"
FREIE_KAPPUNG = Decimal(800)
DATUM_MIN = dt.date(2000, 1, 1)
DATUM_MAX = dt.date(2100, 12, 31)
UNTERGRENZE_MIN = Decimal(1200)
TOLERANZ = Decimal("0.5")
PLAN_SPALTEN = ("zutat", "menge", "kcal", "protein g", "quelle")
OHNE_ZAEHLEN = "Modus ohne Wiegen und Zählen: Das Kit rechnet hier keine Pläne und Tage."
OHNE_VORGABE = ("Essen ohne Zahlen (gesundheit.essenOhneZahlen, oder unter 18): Das Kit rechnet hier keine Pläne und "
                "Tage, bis eine ärztliche Vorgabe mit Zahlen vorliegt.")
VOR_DEN_ZAHLEN = ("Vor gesundheit.essenZahlenAb galt Essen ohne Zahlen: Das Kit rechnet Tage zwischen "
                  "gesundheit.sperreSeit und diesem Datum nicht nach.")
LEERE_BUCHSTABEN = "\u115f\u1160\u3164\uffa0"  # gelten als Buchstaben, sind aber unsichtbar

# Pflichtfelder je Log-Eintrag laut Formatblock
PFLICHT = {
    "gewichtLog": ("datum", "kg", "notiz"),
    "messLog": ("datum", "notiz"),
    "trainingLog": ("datum", "basis", "laenge", "minuten", "uebungen", "notiz"),
    "aktivitaetLog": ("datum", "was", "notiz"),
    "essenLog": ("datum", "art", "was", "kcal", "proteinG", "quelle"),
    "supplementLog": ("datum", "aenderung"),
    "beschwerdeLog": ("datum", "was", "betrifft", "status", "vorbeiAm"),
    "laborLog": ("datum", "wert", "ergebnis", "einheit", "referenz"),
}
# Zahlenfelder: wenn gesetzt, endliche Zahl über 0 (kg immer); in essenLog ab 0
ZAHLFELDER = ("kg", "tailleCm", "kcal", "proteinG", "minuten")
AB_NULL = ("kcal", "proteinG")
# Textfelder: wenn vorhanden, Zeichenkette
TEXTFELDER = ("was", "notiz", "aenderung")


class Bedienfehler(Exception):
    """Fehler, der mit Exit-Code 2 endet."""


# ---------------------------------------------------------------- Hilfen

def json_laden(text):
    """json.loads mit exakten Kommazahlen (Decimal) und allen erwartbaren Fehlern als ValueError
    (lange Zahlen, Rekursion)."""
    try:
        return json.loads(text, parse_float=Decimal)
    except RecursionError:
        raise ValueError("zu tief verschachtelt")


def json_text(daten):
    """JSON-Ausgabe; Decimal erscheint mit genau den geschriebenen Stellen, ohne Exponent."""
    zahlen = []

    def ersetzen(wert):
        if isinstance(wert, Decimal):
            zahlen.append(format(wert.normalize() if wert == wert.to_integral_value() else wert, "f"))
            return f"\u0000ZAHL{len(zahlen) - 1}\u0000"
        if isinstance(wert, dict):
            return {k: ersetzen(v) for k, v in wert.items()}
        if isinstance(wert, list):
            return [ersetzen(v) for v in wert]
        return wert

    text = json.dumps(ersetzen(daten), ensure_ascii=False, indent=2, allow_nan=False)
    for i, zahl in enumerate(zahlen):
        text = text.replace(f'"\\u0000ZAHL{i}\\u0000"', zahl)
    return text


def sichtbar(text):
    """Text mit mindestens einem Buchstaben oder einer Ziffer."""
    return isinstance(text, str) and any(z.isalnum() and z not in LEERE_BUCHSTABEN for z in text)


def lies_json(pfad, name):
    if not pfad.is_file():
        raise Bedienfehler(f"{name} fehlt in {pfad.parent}. Ordner prüfen oder --ordner angeben.")
    try:
        return json_laden(pfad.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        raise Bedienfehler(f"{name} ist nicht als UTF-8 lesbar. Datei als UTF-8 speichern.")
    except ValueError as fehler:
        raise Bedienfehler(
            f"{name} lässt sich nicht lesen (Zeile {getattr(fehler, 'lineno', '?')}). "
            "Datei reparieren, dann erneut aufrufen."
        )
    except OSError:
        raise Bedienfehler(f"{name} lässt sich nicht öffnen. Rechte prüfen.")


def lies_profil(ordner):
    """profile.json oder None, wenn es fehlt. Falsche Typen sind ein Bedienfehler."""
    pfad = ordner / "profile.json"
    if not pfad.is_file():
        return None
    profil = lies_json(pfad, "profile.json")
    if not isinstance(profil, dict):
        raise Bedienfehler("profile.json ist kein JSON-Objekt. Aus vorlagen/profile.json neu aufbauen.")
    for teil in ("alltag", "ernaehrung", "gesundheit"):
        if teil in profil and not isinstance(profil[teil], dict):
            raise Bedienfehler(
                f"profile.json: {teil} ist kein Objekt. Abschnitt aus vorlagen/profile.json übernehmen."
            )
    return profil


def abschnitt(profil, name):
    if isinstance(profil, dict) and isinstance(profil.get(name), dict):
        return profil[name]
    return {}


def endlich(wert):
    """True bei einer endlichen Zahl (int, float oder Decimal aus dem JSON, kein bool),
    die sich auch als float darstellen lässt."""
    if isinstance(wert, bool) or not isinstance(wert, (int, float, Decimal)):
        return False
    try:
        return math.isfinite(float(wert))
    except (OverflowError, ValueError):
        return False


def als_dezimal(wert):
    """JSON-Zahl exakt als Decimal (float über seine kürzeste Schreibweise), sonst None."""
    if not endlich(wert):
        return None
    if isinstance(wert, Decimal):
        return wert
    return Decimal(repr(wert)) if isinstance(wert, float) else Decimal(wert)


def als_datum(text):
    """Gültiges JJJJ-MM-TT zwischen 2000-01-01 und 2100-12-31, sonst None."""
    if not isinstance(text, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return None
    try:
        datum = dt.date.fromisoformat(text)
    except ValueError:
        return None
    return datum if DATUM_MIN <= datum <= DATUM_MAX else None


def datum_argument(text, schalter):
    if text is None:
        return dt.date.today()
    datum = als_datum(text)
    if datum is None:
        raise Bedienfehler(f"{schalter} braucht ein Datum JJJJ-MM-TT zwischen 2000-01-01 und 2100-12-31.")
    return datum


def liste(daten, schluessel):
    wert = daten.get(schluessel) if isinstance(daten, dict) else None
    return wert if isinstance(wert, list) else []


def zaehlbare_ids(eintrag):
    """verschiedene Übungs-ids, die nichtleerer Text und kein Warmup sind."""
    ids = set()
    for uebung in liste(eintrag, "uebungen"):
        uid = uebung.get("id") if isinstance(uebung, dict) else None
        if isinstance(uid, str) and uid.strip() and not uid.strip().lower().startswith("warmup"):
            ids.add(uid.strip())
    return ids


def zaehlt(eintrag):
    """Test, Kurz, Standard und Lang zählen mit mindestens zwei verschiedenen Übungen
    (id nichtleerer Text, kein Warmup)."""
    if not isinstance(eintrag, dict) or eintrag.get("laenge") not in GEZAEHLT:
        return False
    return len(zaehlbare_ids(eintrag)) >= MINDEST_UEBUNGEN


def gezaehlte_eintraege(training, ab=None, bis=None):
    """Daten der gezählten Einträge im Bereich (eine Zählfunktion für check, lage und uebersicht)."""
    ergebnis = []
    for eintrag in training:
        if not zaehlt(eintrag):
            continue
        datum = als_datum(eintrag.get("datum"))
        if datum is None or (ab is not None and datum < ab) or (bis is not None and datum > bis):
            continue
        ergebnis.append(datum)
    return ergebnis


def erlaubt_text(erlaubt):
    return ", ".join("null" if e is None else e for e in erlaubt)


def bekannte_ids(ordner):
    """(Übungen, Warmup-Teile, Tests): die ids der Planvorlage und dazu, was PLAN.md im Arbeitsordner nennt.

    Gelesen werden Codewörter in Tabellenspalten mit dem Kopf „id“ (Übungen) oder „Test-ID in …“ (Tests)
    und in Zeilen, die mit **Warmup-ids** oder **Frühere ids** beginnen."""
    uebungen, warmup, tests = plan_ids(lies_plan(ordner)[0] or "")
    return uebungen | set(UEBUNG_NAMEN), warmup | set(WARMUP_NAMEN), tests | set(TEST_NAMEN)


def plan_ids(text):
    """(Übungen, Warmup-Teile, Tests), die nur der Text von PLAN.md nennt."""
    uebungen, warmup, tests = set(), set(), set()
    spalten = None
    for zeile in text.splitlines():
        zeile = zeile.strip()
        if not zeile.startswith("|"):
            spalten = None
            if zeile.startswith("**Warmup-ids**"):
                warmup.update(codewoerter(zeile))
            elif zeile.startswith("**Frühere ids**"):
                frueher = codewoerter(zeile)
                uebungen.update(frueher)
                tests.update(frueher)
            continue
        teile = zellen(zeile)
        if spalten is None:  # Kopfzeile einer Tabelle
            koepfe = [" ".join(z.replace("*", "").replace("`", "").split()).lower() for z in teile]
            spalten = [(i, uebungen if k == "id" else tests) for i, k in enumerate(koepfe)
                       if k == "id" or k.startswith("test-id in ")]
            continue
        for i, ziel in spalten:
            if i < len(teile):
                ziel.update(codewoerter(teile[i]))
    uebungen -= {KEINE_UEBUNG, ALLE_UEBUNGEN}  # reserviert für betrifft
    return uebungen, warmup, tests


def codewoerter(text):
    return re.findall(r"`([^`\s]+)`", text)


def lies_plan(ordner):
    """(Text oder None, Fehlersatz oder None) von PLAN.md im Arbeitsordner."""
    pfad = ordner / "PLAN.md"
    if not pfad.is_file():
        return None, "PLAN.md fehlt"
    try:
        return pfad.read_text(encoding="utf-8-sig"), None
    except (OSError, UnicodeDecodeError):
        return None, "PLAN.md ist nicht als UTF-8 lesbar"


def plan_reste(text):
    """Was an PLAN.md noch nicht fertig ist: kein Übungspool, Platzhalter, Markierungen der Vorlage."""
    reste = []
    pool = "\n".join(z for z in text.splitlines() if not z.strip().startswith("**Frühere ids**"))
    if not plan_ids(pool)[0]:
        reste.append("PLAN.md enthält keinen Übungspool (Tabelle mit der Spalte id und mindestens einer Übung)")
    if "{{" in text:
        reste.append("PLAN.md enthält noch Platzhalter ({{…}})")
    if any(marke in text for marke in PLAN_MARKIERUNGEN):
        reste.append("PLAN.md enthält noch Markierungen der Vorlage (z. B. „(Nicht ohne Stange)“)")
    return reste


def einrichtung_offen(ordner, daten, profil):
    """Was zur fertigen Einrichtung fehlt, in Klartext; leere Liste heißt fertig."""
    offen = [] if profil is not None else ["profile.json fehlt"]
    text, fehler = lies_plan(ordner)
    offen.extend([fehler] if fehler else plan_reste(text))
    if not (ordner / "beschluesse.md").is_file():
        offen.append("beschluesse.md fehlt")
    zaehler = daten.get("zaehler")
    if not isinstance(zaehler, dict) or zaehler.get("planStart") is None:
        offen.append("Der Plan ist noch nicht bestätigt (zaehler.planStart ist null)")
    return offen


def lies_tracking_fuer_auswertung(ordner):
    daten = lies_json(ordner / "tracking.json", "tracking.json")
    if not isinstance(daten, dict):
        raise Bedienfehler("tracking.json ist kein JSON-Objekt. Erst check ausführen.")
    return daten


def kein_wiegen(profil):
    """alles außer genau false zählt als true; ohne Profil gilt der geschützte Modus."""
    return abschnitt(profil, "gesundheit").get("keinWiegen") is not False


def unter_18(profil):
    alter = abschnitt(profil, "person").get("alter")
    return endlich(alter) and 0 < alter < 18


def ohne_zahlen(profil):
    """Essen ohne Zahlen: Modus ohne Wiegen, essenOhneZahlen gesetzt (jeder Wert außer false und null) oder
    unter 18 ohne ausdrückliches false."""
    wert = abschnitt(profil, "gesundheit").get("essenOhneZahlen")
    if kein_wiegen(profil):
        return True
    return unter_18(profil) if wert is None else wert is not False


def vor_den_zahlen(profil, datum):
    """True an Tagen ab sperreSeit, an denen die ärztliche Vorgabe mit Zahlen noch nicht galt."""
    seit, ab = (als_datum(abschnitt(profil, "gesundheit").get(k)) for k in ("sperreSeit", "essenZahlenAb"))
    return seit is not None and ab is not None and seit <= datum < ab


def protein_ziel(profil):
    """ernaehrung.proteinG oder None, solange das Proteinziel ausgesetzt ist (Nierenkrankheit)."""
    if abschnitt(profil, "gesundheit").get("proteinzielAusgesetzt") is True:
        return None
    return abschnitt(profil, "ernaehrung").get("proteinG")


def freigabe_ab(gesundheit, heute):
    """Datum, ab dem eine gültige Freigabe wirkt, sonst None.
    Gültig: { datum, rahmen, erlaubtDefizit: true }, sichtbarer Rahmen, Datum nicht nach heute
    und nicht vor sperreSeit."""
    freigabe = gesundheit.get("arztFreigabeDefizit")
    if not isinstance(freigabe, dict) or freigabe.get("erlaubtDefizit") is not True:
        return None
    datum = als_datum(freigabe.get("datum"))
    if not sichtbar(freigabe.get("rahmen")) or datum is None or datum > heute:
        return None
    sperre_roh = gesundheit.get("sperreSeit")
    if sperre_roh is None:
        return datum
    sperre = als_datum(sperre_roh)
    return datum if sperre is not None and datum >= sperre else None


def defizit_gesperrt(profil, heute):
    """gesperrt bei keinWiegen; sonst wenn defizitGesperrt nicht genau false ist
    und am Stichtag keine gültige Freigabe wirkt."""
    if kein_wiegen(profil):
        return True
    gesundheit = abschnitt(profil, "gesundheit")
    if gesundheit.get("defizitGesperrt") is False:
        return False
    return freigabe_ab(gesundheit, heute) is None


def pausen_lesen(daten):
    """Erhaltungspausen als Liste (von, bis oder None) und ob eine davon defekt ist."""
    phase = daten.get("phase") if isinstance(daten, dict) else None
    teil_b = phase.get("B") if isinstance(phase, dict) else None
    roh = teil_b.get("erhaltungspausen") if isinstance(teil_b, dict) else None
    pausen, defekt = [], roh is not None and not isinstance(roh, list)
    for pause in roh if isinstance(roh, list) else []:
        von = als_datum(pause.get("von")) if isinstance(pause, dict) else None
        bis_roh = pause.get("bis") if isinstance(pause, dict) else None
        bis = als_datum(bis_roh)
        if von is None or (bis_roh is not None and bis is None) or (bis is not None and bis < von):
            defekt = True
            continue
        pausen.append((von, bis))
    return pausen, defekt


def erhaltungspausen(daten):
    """Gültige Pausen als (von, bis oder None)."""
    return pausen_lesen(daten)[0]


def gueltige_sperre(profil, heute):
    """sperreSeit als Datum, wenn gültig und nicht in der Zukunft, sonst None (dann gilt der strenge Fall)."""
    datum = als_datum(abschnitt(profil, "gesundheit").get("sperreSeit"))
    return datum if datum is not None and datum <= heute else None


PAUSE_DEFEKT = ("phase.B.erhaltungspausen hat einen ungültigen Eintrag (von, bis oder Reihenfolge); "
                "bis zur Korrektur gilt jeder Tag als Erhaltung.")


class Grenzen:
    """eine Grenze je Datum für plan-summe, tag-summe und uebersicht.

    Art "erhaltung" an Tagen mit Defizitsperre (ab sperreSeit, vor dem Datum einer Freigabe;
    ohne gültiges sperreSeit alle Tage) oder in einer Erhaltungspause; bei einer defekten
    Pause an allen Tagen. Wert dann max(Erhaltung, Untergrenze). Sonst Art "untergrenze" mit
    der Profil-Untergrenze, die --untergrenze nur anheben kann. Ein fehlender Wert ist None.
    """

    def __init__(self, profil, daten, heute, cli=None):
        gesundheit = abschnitt(profil, "gesundheit")
        ernaehrung = abschnitt(profil, "ernaehrung")
        self.gesperrt = kein_wiegen(profil) or gesundheit.get("defizitGesperrt") is not False
        self.sperre = gueltige_sperre(profil, heute)
        self.freigabe = None if kein_wiegen(profil) else freigabe_ab(gesundheit, heute)
        self.pausen, self.pause_defekt = pausen_lesen(daten)
        erhaltung = als_dezimal(ernaehrung.get("erhaltungKcalSchaetzung"))
        self.erhaltung = erhaltung if erhaltung is not None and erhaltung > UNTERGRENZE_MIN else None
        self.profil_untergrenze, self.befund_untergrenze = profil_untergrenze(ernaehrung)
        werte = [w for w in (self.profil_untergrenze, cli) if w is not None]
        self.untergrenze = max(werte) if werte else None

    def grund(self, datum):
        """'sperre', 'pause' oder None."""
        if self.gesperrt:
            vor_sperre = self.sperre is not None and datum < self.sperre
            freigegeben = self.freigabe is not None and datum >= self.freigabe
            if not vor_sperre and not freigegeben:
                return "sperre"
        if self.pause_defekt:
            return "pause"
        if any(von <= datum and (bis is None or bis >= datum) for von, bis in self.pausen):
            return "pause"
        return None

    def am(self, datum):
        """(art, wert oder None, grund)."""
        grund = self.grund(datum)
        if grund:
            if self.erhaltung is None:
                return "erhaltung", None, grund
            werte = [w for w in (self.erhaltung, self.untergrenze) if w is not None]
            return "erhaltung", max(werte), grund
        return "untergrenze", self.untergrenze, None


def ziel_befund(profil, grenzen, gesperrt=False):
    """Eine Regel für das Kalorienziel in check, plan-summe, tag-summe und uebersicht: Befund oder None.

    Gegen die Untergrenze des Profils; mit gesperrt=True (nur check, Sperre am Stichtag) gegen die
    Erhaltung. Eine Erhaltungspause ohne Sperre ändert am Defizitziel im Profil nichts."""
    roh = abschnitt(profil, "ernaehrung").get("zielKcal")
    if roh is None:
        return None
    ziel = als_dezimal(roh)
    if ziel is None or ziel <= UNTERGRENZE_MIN:
        return "ernaehrung.zielKcal muss eine Zahl über 1.200 sein. Ziel in profile.json klären."
    if gesperrt:
        if grenzen.erhaltung is None or ziel < grenzen.erhaltung:
            return ("ernaehrung.zielKcal liegt unter der Erhaltung (oder sie fehlt), obwohl das Defizit gesperrt "
                    "ist. zielKcal und tempoKgProWoche auf null setzen, bis Erhaltung geplant wird.")
        return None
    if grenzen.profil_untergrenze is None:
        return ("ernaehrung.zielKcal steht ohne gültige ernaehrung.untergrenzeKcal da. Zuerst die Untergrenze "
                "festlegen.")
    if ziel < grenzen.profil_untergrenze:
        return "ernaehrung.zielKcal liegt unter ernaehrung.untergrenzeKcal. Ziel oder Untergrenze klären."
    return None


def beschwerde_offen(eintrag, heute):
    """Offen ist alles, was nicht sicher vorbei ist: vorbei heißt status "vorbei" mit gültigem vorbeiAm bis
    zum Stichtag, nicht vor datum. Nur ein gültiges datum nach dem Stichtag nimmt einen Eintrag aus."""
    if not isinstance(eintrag, dict):
        return True
    datum, vorbei = als_datum(eintrag.get("datum")), als_datum(eintrag.get("vorbeiAm"))
    if datum is not None and datum > heute:
        return False
    return not (eintrag.get("status") == "vorbei" and vorbei is not None and vorbei <= heute
                and (datum is None or vorbei >= datum))


def offene_beschwerden(daten, heute):
    """Offene Beschwerden zum Stichtag, für lage und uebersicht."""
    return [b for b in liste(daten, "beschwerdeLog") if beschwerde_offen(b, heute)]


def befund_gilt(eintrag, heute):
    """True, solange ein Eintrag aus gesundheit.befunde gilt; ein ungültiges Datum beendet ihn nie."""
    if not isinstance(eintrag, dict):
        return True
    ab, bis = als_datum(eintrag.get("giltAb")), als_datum(eintrag.get("giltBis"))
    return not (ab is not None and ab > heute or bis is not None and bis < heute and (ab is None or bis >= ab))


def betroffene(eintrag, bekannt):
    """Menge der ids, die wegen einer Beschwerde ausfallen; leer bei ["keine"]; None heißt: nicht geklärt
    (leer, keine Liste, unbekannte id, „keine“ neben anderen)."""
    ids = eintrag.get("betrifft") if isinstance(eintrag, dict) else None
    if ids == [KEINE_UEBUNG]:
        return set()
    if ids == [ALLE_UEBUNGEN]:
        return set(bekannt)
    if not isinstance(ids, list) or not ids or any(not isinstance(x, str) or x not in bekannt for x in ids):
        return None
    return set(ids)


# ---------------------------------------------------------------- check

def vorlage_vergleich(vorlage, daten, datei, pfad="", null_erlaubt=False):
    """Pflichtschlüssel und Grundtypen (Objekt, Liste) aus der Vorlage; null_erlaubt: null statt Liste gilt."""
    befunde = []
    for schluessel, wert in vorlage.items():
        name = f"{pfad}.{schluessel}" if pfad else schluessel
        if schluessel not in daten:
            befunde.append(f"Schlüssel fehlt: {name}. Aus vorlagen/{datei} übernehmen.")
            continue
        if isinstance(wert, dict):
            if not isinstance(daten[schluessel], dict):
                befunde.append(f"{name} ist kein Objekt. Form aus vorlagen/{datei} übernehmen.")
            elif wert:
                befunde.extend(vorlage_vergleich(wert, daten[schluessel], datei, name, null_erlaubt))
        elif isinstance(wert, list) and not isinstance(daten[schluessel], list):
            if not (null_erlaubt and daten[schluessel] is None):
                befunde.append(f"{name} ist keine Liste. Form aus vorlagen/{datei} übernehmen.")
        elif schluessel == "schemaVersion" and daten[schluessel] != wert:
            befunde.append(f"{name} in {datei} gleicht nicht der Vorlage. Aus vorlagen/{datei} übernehmen.")
    return befunde


def pruefe_datum(befunde, name, roh, heute, null_erlaubt=True):
    """Eine Regel für alle Daten, die nicht nach dem Stichtag liegen dürfen. Gibt das gültige Datum zurück."""
    if roh is None and null_erlaubt:
        return None
    datum = als_datum(roh)
    if datum is None:
        befunde.append(f"{name} ist {'weder null noch ein' if null_erlaubt else 'kein'} gültiges Datum JJJJ-MM-TT.")
    elif datum > heute:
        befunde.append(f"{name} liegt in der Zukunft. Datum korrigieren.")
    return datum


UNBEKANNTE_ID = ("ist nicht bekannt. Schreibweise mit PLAN.md vergleichen; eine neue Übung dort in den "
                 "Übungspool aufnehmen, eine frühere in die Zeile „**Frühere ids**“.")


def pruefe_basis(befunde, ort, laenge, basis):
    if laenge not in LAENGEN:
        befunde.append(f"{ort}: laenge hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(LAENGEN)}.")
        return
    if laenge in OHNE_BASIS:
        if basis is not None:
            befunde.append(f"{ort}: basis muss bei Test und Mini null sein.")
    elif basis not in PHASEN:
        befunde.append(f"{ort}: basis muss bei Kurz, Standard und Lang A oder B sein.")


def pruefe_uebungsliste(befunde, ort, uebungen, textfelder, bekannt):
    for i, uebung in enumerate(uebungen):
        if not isinstance(uebung, dict):
            befunde.append(f"{ort}.uebungen[{i}]: kein Objekt.")
            continue
        for feld in ("id",) + textfelder:
            if feld not in uebung:
                befunde.append(f"{ort}.uebungen[{i}]: Pflichtfeld {feld} fehlt.")
            elif feld == "id" and not sichtbar(uebung[feld]):
                befunde.append(f"{ort}.uebungen[{i}]: id muss nichtleerer Text sein.")
            elif feld == "id" and uebung[feld] not in bekannt:
                befunde.append(f"{ort}.uebungen[{i}]: id {UNBEKANNTE_ID}")
            elif feld != "id" and not isinstance(uebung[feld], str):
                befunde.append(f"{ort}.uebungen[{i}]: {feld} muss Text sein.")


def ids_fuer(laenge, ids):
    """Erlaubte ids einer Einheit; der Einstiegstest darf auch Test-ids nennen."""
    uebungen, warmup, tests = ids
    return uebungen | warmup | (tests if laenge == "Test" else set())


def pruefe_staerke(befunde, ort, wert):
    if wert is not None and not (endlich(wert) and 0 <= wert <= 10):
        befunde.append(f"{ort}: staerke muss eine Zahl von 0 bis 10 oder null sein.")


def pruefe_beschwerde(befunde, ort, eintrag, heute, ids):
    """beschwerdeLog: betroffene Übungen, Entwarnung und die freiwilligen Felder zum Verlauf."""
    datum = als_datum(eintrag.get("datum"))
    if "status" in eintrag and eintrag["status"] not in STATUS:
        befunde.append(f"{ort}: status hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(STATUS)}.")
    if "betrifft" in eintrag:
        betrifft = eintrag["betrifft"]
        bekannt = ids[0] | ids[1]
        if not isinstance(betrifft, list):
            befunde.append(f"{ort}: betrifft ist keine Liste.")
        elif not betrifft:
            if beschwerde_offen(eintrag, heute):
                befunde.append(f"{ort}: betrifft ist leer. Klären, welche Übungen bis zur Entwarnung ausfallen; "
                               "fällt keine aus, [\"keine\"] eintragen.")
        elif len(betrifft) > 1 and any(x in betrifft for x in (KEINE_UEBUNG, ALLE_UEBUNGEN)):
            wort = KEINE_UEBUNG if KEINE_UEBUNG in betrifft else ALLE_UEBUNGEN
            befunde.append(f"{ort}: betrifft nennt „{wort}“ neben anderen ids. „{wort}“ steht nur allein.")
        elif betroffene(eintrag, bekannt) is None:
            for i, uid in enumerate(betrifft):
                if not isinstance(uid, str) or uid not in bekannt:
                    befunde.append(f"{ort}: betrifft[{i}] {UNBEKANNTE_ID}")
    vorbei = pruefe_datum(befunde, f"{ort}: vorbeiAm", eintrag.get("vorbeiAm"), heute)
    if vorbei is not None and datum is not None and vorbei < datum:
        befunde.append(f"{ort}: vorbeiAm liegt vor datum.")
    if "art" in eintrag and eintrag["art"] not in BESCHWERDE_ARTEN:
        befunde.append(f"{ort}: art hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(BESCHWERDE_ARTEN)}.")
    leichter = eintrag.get("leichter")
    if leichter is not None:
        if not isinstance(leichter, list) or any(not isinstance(x, str) or x not in ids[0] | ids[1] for x in leichter):
            befunde.append(f"{ort}: leichter muss eine Liste bekannter ids sein (Schreibweise wie in PLAN.md).")
        elif isinstance(eintrag.get("betrifft"), list) and any(x in eintrag["betrifft"] for x in leichter):
            befunde.append(f"{ort}: leichter und betrifft nennen dieselbe id. Eine Übung fällt aus oder läuft leichter.")
    pruefe_staerke(befunde, ort, eintrag.get("staerke"))
    if eintrag.get("ausloeser") is not None and not isinstance(eintrag["ausloeser"], str):
        befunde.append(f"{ort}: ausloeser muss Text oder null sein.")
    if eintrag.get("nachfragenAm") is not None and als_datum(eintrag["nachfragenAm"]) is None:
        befunde.append(f"{ort}: nachfragenAm ist weder null noch ein gültiges Datum.")
    pruefe_verlauf(befunde, ort, eintrag, datum, heute)
    vermutung = eintrag.get("vermutung")
    if vermutung is not None and not (isinstance(vermutung, dict)
                                      and all(sichtbar(vermutung.get(k)) for k in ("text", "dafuer", "unklar"))):
        befunde.append(f"{ort}: vermutung braucht text, dafuer und unklar, alle drei als nichtleeren Text; "
                       "ohne Vermutung null.")


def pruefe_verlauf(befunde, ort, eintrag, beginn, heute):
    if "verlauf" not in eintrag:
        return
    if not isinstance(eintrag["verlauf"], list):
        befunde.append(f"{ort}: verlauf ist keine Liste.")
        return
    vorher = beginn
    for i, punkt in enumerate(eintrag["verlauf"]):
        stelle = f"{ort}.verlauf[{i}]"
        if not isinstance(punkt, dict):
            befunde.append(f"{stelle}: kein Objekt.")
            continue
        for feld in ("datum", "staerke", "notiz", "geholfen", "verschlimmert"):
            if feld not in punkt:
                befunde.append(f"{stelle}: Pflichtfeld {feld} fehlt.")
        datum = pruefe_datum(befunde, f"{stelle}: datum", punkt.get("datum"), heute, null_erlaubt=False) \
            if "datum" in punkt else None
        if datum is not None:
            if vorher is not None and datum < vorher:
                befunde.append(f"{stelle}: datum liegt vor dem Beginn der Beschwerde oder vor dem Verlaufseintrag "
                               "davor.")
            vorher = datum
        pruefe_staerke(befunde, stelle, punkt.get("staerke"))
        if "notiz" in punkt and not isinstance(punkt["notiz"], str):
            befunde.append(f"{stelle}: notiz muss Text sein.")
        for feld in ("geholfen", "verschlimmert"):
            if punkt.get(feld) is not None and not isinstance(punkt[feld], str):
                befunde.append(f"{stelle}: {feld} muss Text oder null sein.")


def pruefe_eintrag(befunde, log, ort, eintrag, heute, ids):
    for feld in PFLICHT.get(log, ("datum",)):
        if feld not in eintrag:
            befunde.append(f"{ort}: Pflichtfeld {feld} fehlt.")
    for feld in TEXTFELDER:
        if feld in eintrag and not isinstance(eintrag[feld], str):
            befunde.append(f"{ort}: {feld} muss Text sein.")
    for feld in ZAHLFELDER:
        if feld not in eintrag:
            continue
        wert = eintrag[feld]
        if wert is None and feld != "kg":
            continue
        if log == "essenLog" and feld in AB_NULL:
            # 0 ist ein gültiger Wert (Wasser, Saft); unbekannt bleibt null.
            if not endlich(wert) or wert < 0:
                befunde.append(f"{ort}: {feld} muss eine Zahl ab 0 sein (keine Zeichenkette, kein NaN).")
        elif not endlich(wert) or wert <= 0:
            befunde.append(f"{ort}: {feld} muss eine Zahl über 0 sein (keine Zeichenkette, kein NaN).")
    if log in ("gewichtLog", "trainingLog") and "bestaetigt" in eintrag and eintrag["bestaetigt"] is not True:
        befunde.append(f"{ort}: bestaetigt darf nur true sein, und nur nach Rückfrage. Sonst das Feld weglassen.")
    if log == "trainingLog":
        pruefe_basis(befunde, ort, eintrag.get("laenge"), eintrag.get("basis"))
        if "uebungen" in eintrag:
            if not isinstance(eintrag["uebungen"], list):
                befunde.append(f"{ort}: uebungen ist keine Liste.")
            else:
                pruefe_uebungsliste(befunde, ort, eintrag["uebungen"], ("stufe", "ergebnis"),
                                    ids_fuer(eintrag.get("laenge"), ids))
                if eintrag.get("laenge") in GEZAEHLT and not zaehlt(eintrag):
                    befunde.append(f"{ort}: gezählte Einheit braucht mindestens zwei verschiedene Übungen "
                                   "(id nichtleerer Text, kein Warmup); sonst als Mini loggen.")
    elif log == "essenLog":
        if "art" in eintrag and eintrag["art"] not in ARTEN:
            befunde.append(f"{ort}: art hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(ARTEN)}.")
    elif log == "beschwerdeLog":
        pruefe_beschwerde(befunde, ort, eintrag, heute, ids)
    elif log == "laborLog":
        for feld, null_erlaubt in (("wert", False), ("einheit", True), ("referenz", True)):
            if feld in eintrag and not (isinstance(eintrag[feld], str) or (null_erlaubt and eintrag[feld] is None)):
                befunde.append(f"{ort}: {feld} muss Text sein.")
        ergebnis = eintrag.get("ergebnis")
        if "ergebnis" in eintrag and not (isinstance(ergebnis, str) or endlich(ergebnis)):
            befunde.append(f"{ort}: ergebnis muss Text oder Zahl sein.")


def pruefe_logs(befunde, daten, logs, heute, ids):
    for log in logs:
        vorher = None
        gesehen = set()
        for index, eintrag in enumerate(daten[log]):
            if not isinstance(eintrag, dict):
                befunde.append(f"{log}[{index}]: Eintrag ist kein Objekt.")
                continue
            datum = als_datum(eintrag.get("datum"))
            ort = f"{log}[{index}]" + (f" ({datum})" if datum else "")
            if datum is None:
                befunde.append(f"{ort}: datum fehlt oder ist kein gültiges JJJJ-MM-TT (2000 bis 2100).")
            else:
                if vorher is not None and datum < vorher:
                    befunde.append(f"{ort}: nicht chronologisch. {log} nach datum sortieren.")
                vorher = datum
                if datum > heute:
                    befunde.append(f"{ort}: datum liegt in der Zukunft. Datum korrigieren.")
                if log == "trainingLog" and zaehlt(eintrag):
                    if datum in gesehen and eintrag.get("bestaetigt") is not True:
                        befunde.append(f"{ort}: zweite gezählte Einheit an diesem Datum. Rückfrage: waren es wirklich "
                                       "zwei? Doppelten Eintrag streichen oder bestaetigt: true setzen.")
                    gesehen.add(datum)
                if log == "gewichtLog":
                    if datum in gesehen:
                        befunde.append(f"{ort}: zweiter Eintrag für dieses Datum. Je Datum ein Wert; "
                                       "eine Korrektur ersetzt den ersten Eintrag.")
                    gesehen.add(datum)
            pruefe_eintrag(befunde, log, ort, eintrag, heute, ids)


def pruefe_gewichte(befunde, daten, profil):
    """Auffällige Gewichte; im Modus ohne Wiegen nicht, denn die Rückfrage wäre eine Frage nach dem Gewicht."""
    if kein_wiegen(profil):
        return
    for index, datum in sorted(gewichte(profil, liste(daten, "gewichtLog"), DATUM_MAX)[1].items()):
        befunde.append(f"gewichtLog[{index}] ({datum}): Rückfrage: stimmt der Wert? Tippfehler korrigieren oder "
                       "bestaetigt: true setzen; auch der Wert davor kann falsch sein.")


def pruefe_bestwerte(befunde, bestwerte, heute, ids):
    if not isinstance(bestwerte, dict):
        return
    if bestwerte.get("stand") is not None and not isinstance(bestwerte["stand"], str):
        befunde.append("bestwerte.stand muss Text oder null sein.")
    werte = bestwerte.get("werte")
    bekannt = ids[0] | ids[2]
    for i, (tid, wert) in enumerate(werte.items() if isinstance(werte, dict) else ()):
        ort = f"bestwerte.werte.{tid}" if tid in bekannt else f"bestwerte.werte[{i}]"
        if tid not in bekannt:
            befunde.append(f"{ort}: id {UNBEKANNTE_ID}")
        if not isinstance(wert, dict):
            befunde.append(f"{ort}: kein Objekt.")
            continue
        if not endlich(wert.get("wert")) or wert["wert"] < 0:
            befunde.append(f"{ort}: wert muss eine Zahl ab 0 sein.")
        if wert.get("einheit") not in BESTWERT_EINHEITEN:
            befunde.append(f"{ort}: einheit hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(BESTWERT_EINHEITEN)}.")
        pruefe_datum(befunde, f"{ort}: datum", wert.get("datum"), heute, null_erlaubt=False)


def pruefe_meilensteine(befunde, meilensteine, heute):
    gesehen = set()
    for i, ms in enumerate(meilensteine):
        ort = f"meilensteine[{i}]"
        if not isinstance(ms, dict):
            befunde.append(f"{ort}: kein Objekt.")
            continue
        for feld in ("id", "ziel"):
            if not sichtbar(ms.get(feld)):
                befunde.append(f"{ort}: {feld} muss nichtleerer Text sein.")
        if sichtbar(ms.get("id")):
            if ms["id"] in gesehen:
                befunde.append(f"{ort}: diese id gibt es schon. Jeder Meilenstein steht einmal da.")
            gesehen.add(ms["id"])
        if "erreichtAm" not in ms:
            befunde.append(f"{ort}: Pflichtfeld erreichtAm fehlt.")
        pruefe_datum(befunde, f"{ort}: erreichtAm", ms.get("erreichtAm"), heute)


def ganze_zahl(von, bis):
    return lambda w: isinstance(w, int) and not isinstance(w, bool) and von <= w <= bis


def zahl_von(von, bis):
    return lambda w: endlich(w) and von <= w <= bis


def zahl_ueber(grenze, bis=None):
    return lambda w: endlich(w) and w > grenze and (bis is None or w <= bis)


def ist_text(wert):
    return isinstance(wert, str)


def liste_aus(pruefer):
    return lambda w: isinstance(w, list) and all(pruefer(x) for x in w)


UEBER_1200 = (zahl_ueber(UNTERGRENZE_MIN), "eine Zahl über 1.200")
TEXTLISTE = (liste_aus(lambda x: isinstance(x, (str, dict))), "eine Liste aus Texten oder Objekten")
JA_NEIN = (lambda w: isinstance(w, bool), "true oder false")
TEXT = (ist_text, "Text")
# Was in profile.json stehen darf: Pfad, Prüfung, Beschreibung. null heißt überall „offen“ und ist erlaubt.
PROFIL_FELDER = {
    "person.name": TEXT, "person.alter": (ganze_zahl(1, 120), "eine ganze Zahl von 1 bis 120"),
    "person.groesseCm": (zahl_von(100, 250), "eine Zahl von 100 bis 250"), "person.geschlecht": TEXT,
    "person.startgewichtKg": (zahl_von(KG_MIN, KG_MAX), "eine Zahl von 30 bis 300"),
    "gesundheit.hinweise": TEXTLISTE, "gesundheit.defizitGesperrt": JA_NEIN, "gesundheit.keinWiegen": JA_NEIN,
    "gesundheit.sperrgrund": TEXT, "gesundheit.arztFreigabe": TEXT, "gesundheit.proteinzielAusgesetzt": JA_NEIN,
    "ziel.hauptziel": TEXT, "ziel.warum": TEXT, "ziel.nebenziele": TEXTLISTE, "ziel.tempo": TEXT,
    "alltag.zeitProEinheitMin": (liste_aus(zahl_ueber(0)), "eine Liste aus Zahlen über 0"),
    "alltag.mindestEinheitenProWoche": (ganze_zahl(1, 14), "eine ganze Zahl von 1 bis 14"),
    "alltag.wasDazwischenkommt": TEXTLISTE, "alltag.schlafUndEssenszeiten": TEXT, "alltag.bewegungImAlltag": TEXT,
    "geraete.vorhanden": TEXTLISTE, "geraete.wunschliste": TEXTLISTE,
    "training.erfahrung": TEXT, "training.ausDemLetztenVersuchGelernt": TEXT, "training.laeuftVonSelbst": TEXTLISTE,
    "ernaehrung.logModus": (lambda w: w in ("schlank", "voll"), "schlank oder voll"),
    "ernaehrung.kriterien": TEXTLISTE, "ernaehrung.essensfenster": TEXT, "ernaehrung.magIch": TEXTLISTE,
    "ernaehrung.magIchNicht": TEXTLISTE, "ernaehrung.unvertraeglich": TEXTLISTE, "ernaehrung.zubereitung": TEXTLISTE,
    "ernaehrung.untergrenzeKcal": UEBER_1200, "ernaehrung.erhaltungKcalSchaetzung": UEBER_1200,
    "ernaehrung.zielKcal": UEBER_1200, "ernaehrung.proteinG": (zahl_ueber(0, 400), "eine Zahl über 0 bis 400"),
    "ernaehrung.freiereMahlzeitProWoche": (ganze_zahl(0, 7), "eine ganze Zahl von 0 bis 7"),
    "einkauf.plz": TEXT, "einkauf.maerkte": TEXTLISTE,
    "einkauf.filialen": (liste_aus(lambda x: isinstance(x, dict)), "eine Liste aus Objekten"),
    "einkauf.kundenkarten": TEXTLISTE, "einkauf.rhythmus": TEXT,
    "einkauf.budgetProWocheEur": (zahl_ueber(0), "eine Zahl über 0"),
    "supplements.stand": TEXT, "supplements.nimmt": TEXTLISTE,
    "geschichte.planVersionen": (liste_aus(ist_text), "eine Liste aus Texten"),
}


def start_bestaetigt(wert, daten):
    """True, wenn genau dieses Gewicht in gewichtLog mit bestaetigt: true steht."""
    kg = als_dezimal(wert)
    return kg is not None and kg > 0 and any(
        isinstance(e, dict) and e.get("bestaetigt") is True and als_dezimal(e.get("kg")) == kg
        for e in liste(daten, "gewichtLog"))


def pruefe_befunde(befunde, gesundheit, heute, ids):
    """gesundheit.befunde: ärztliche Befunde und Vorgaben, die Übungen ausschließen oder begrenzen."""
    bekannt = ids[0] | ids[1]
    if "befunde" in gesundheit and gesundheit["befunde"] is None:  # andere Formen meldet der Vergleich mit der Vorlage
        befunde.append("gesundheit.befunde muss eine Liste sein ([] heißt: keine Befunde).")
    for i, e in enumerate(liste(gesundheit, "befunde")):
        ort = f"gesundheit.befunde[{i}]"
        if not isinstance(e, dict):
            befunde.append(f"{ort} ist kein Objekt.")
            continue
        fehlt = [k for k in BEFUND_FELDER if k not in e]
        if fehlt:
            befunde.append(f"{ort}: Pflichtfeld fehlt: {', '.join(fehlt)}.")
        for feld in ("was", "folge"):
            if feld in e and not sichtbar(e[feld]):
                befunde.append(f"{ort}: {feld} muss nichtleerer Text sein.")
        if e.get("vorgabe") is not None and not sichtbar(e["vorgabe"]):
            befunde.append(f"{ort}: vorgabe muss nichtleerer Text oder null sein.")
        auswertung = e.get("auswertung")
        if auswertung is not None and not (isinstance(auswertung, dict) and all(
                sichtbar(auswertung.get(k)) for k in ("text", "dafuer", "unklar"))):
            befunde.append(f"{ort}: auswertung braucht text, dafuer und unklar als nichtleeren Text; sonst null.")
        if "datum" in e:
            pruefe_datum(befunde, f"{ort}: datum", e["datum"], heute, null_erlaubt=False)
        ab, bis = als_datum(e.get("giltAb")), als_datum(e.get("giltBis"))
        if "giltAb" in e and ab is None:
            befunde.append(f"{ort}: giltAb ist kein gültiges Datum JJJJ-MM-TT.")
        if e.get("giltBis") is not None and bis is None:
            befunde.append(f"{ort}: giltBis ist weder null noch ein gültiges Datum JJJJ-MM-TT.")
        if ab is not None and bis is not None and bis < ab:
            befunde.append(f"{ort}: giltBis liegt vor giltAb.")
        for feld in ("meiden", "begrenzt"):
            if feld in e and (not isinstance(e[feld], list)
                              or any(not isinstance(x, str) or x not in bekannt for x in e[feld])):
                befunde.append(f"{ort}: {feld} muss eine Liste bekannter ids sein (Schreibweise wie in PLAN.md).")
        if any(x in liste(e, "begrenzt") for x in liste(e, "meiden")):
            befunde.append(f"{ort}: meiden und begrenzt nennen dieselbe id. Eine Übung fällt aus oder läuft begrenzt.")


def pruefe_ohne_zahlen(befunde, profil):
    """Minderjährige, Schwangere, Stillende: keine Zahlen zum Essen ohne ärztliche Vorgabe."""
    gesundheit, ernaehrung = abschnitt(profil, "gesundheit"), abschnitt(profil, "ernaehrung")
    wert = gesundheit.get("essenOhneZahlen")
    if wert not in (True, False, None) or isinstance(wert, (int, float, Decimal)) and not isinstance(wert, bool):
        befunde.append("gesundheit.essenOhneZahlen muss true, false oder null sein.")
    if unter_18(profil) and gesundheit.get("defizitGesperrt") is not True:
        befunde.append("person.alter liegt unter 18, dann muss gesundheit.defizitGesperrt true sein.")
    if wert is False or wert is None and not unter_18(profil):
        return  # der Modus ohne Wiegen allein verlangt kein null
    if wert is None:
        befunde.append("person.alter liegt unter 18, dann muss gesundheit.essenOhneZahlen true sein (false erst mit "
                       "einer ärztlichen Vorgabe mit Zahlen).")
    if gesundheit.get("defizitGesperrt") is not True and not unter_18(profil):
        befunde.append("gesundheit.essenOhneZahlen ist true, dann muss auch gesundheit.defizitGesperrt true sein.")
    for feld in ("erhaltungKcalSchaetzung", "zielKcal", "proteinG", "tempoKgProWoche"):
        if ernaehrung.get(feld) is not None:
            befunde.append(f"ernaehrung.{feld} muss null sein, solange Essen ohne Zahlen gilt "
                           "(gesundheit.essenOhneZahlen).")


def pruefe_profil(befunde, vorlage, profil, daten, heute, ids):
    """profile.json gegen Vorlage, Tabelle und Zusammenhänge. Befunde nennen Schlüssel, nie Werte."""
    befunde.extend(vorlage_vergleich(vorlage, profil, "profile.json", null_erlaubt=True))
    for pfad, (erlaubt, beschreibung) in PROFIL_FELDER.items():
        teil, feld = pfad.split(".")
        wert = abschnitt(profil, teil).get(feld)
        if wert is None or (isinstance(vorlage[teil][feld], list) and not isinstance(wert, list)):
            continue  # offen, oder schon als „keine Liste“ gemeldet
        if pfad == "person.startgewichtKg" and start_bestaetigt(wert, daten):
            continue
        if not erlaubt(wert):
            befunde.append(f"{pfad} in profile.json muss {beschreibung} sein (null, wenn offen).")
    person, gesundheit, ernaehrung = (abschnitt(profil, n) for n in ("person", "gesundheit", "ernaehrung"))
    pruefe_datum(befunde, "lastUpdated in profile.json", profil.get("lastUpdated"), heute)
    pruefe_datum(befunde, "person.startdatum in profile.json", person.get("startdatum"), heute)

    tempo = ernaehrung.get("tempoKgProWoche")
    if tempo is not None:
        start = als_dezimal(person.get("startgewichtKg"))
        if not endlich(tempo) or tempo <= 0:
            befunde.append("ernaehrung.tempoKgProWoche in profile.json muss eine Zahl über 0 sein (null, wenn offen).")
        elif start is None or not (KG_MIN <= start <= KG_MAX or start_bestaetigt(start, daten)):
            befunde.append("ernaehrung.tempoKgProWoche lässt sich ohne gültiges person.startgewichtKg nicht prüfen. "
                           "Startgewicht oder den aktuellen Sieben-Tage-Schnitt eintragen oder das Tempo auf null setzen.")
        elif als_dezimal(tempo) * 100 > start:
            befunde.append("ernaehrung.tempoKgProWoche liegt über 1 % des Startgewichts. Langsameres Tempo "
                           "vereinbaren.")

    befunde.extend(profil_befunde(profil, heute))
    if gesundheit.get("arztFreigabeDefizit") is not None and freigabe_ab(gesundheit, heute) is None:
        befunde.append("gesundheit.arztFreigabeDefizit ist keine gültige Freigabe: nötig sind datum (nicht in der "
                       "Zukunft, nicht vor sperreSeit), rahmen als Text und erlaubtDefizit genau true. Sonst null.")
    ohne, gesperrt, seit = (gesundheit.get(k) for k in ("keinWiegen", "defizitGesperrt", "sperreSeit"))
    if ohne is True and gesperrt is not True:
        befunde.append("gesundheit.keinWiegen ist true, dann muss auch gesundheit.defizitGesperrt true sein.")
    if gesperrt is True and seit is None:
        befunde.append("gesundheit.defizitGesperrt ist true, dann braucht gesundheit.sperreSeit ein Datum.")
    if gesperrt is False and seit is not None:
        befunde.append("gesundheit.defizitGesperrt ist false, dann muss gesundheit.sperreSeit null sein.")
    pruefe_ohne_zahlen(befunde, profil)
    pruefe_datum(befunde, "gesundheit.essenZahlenAb", gesundheit.get("essenZahlenAb"), heute)
    if gesundheit.get("proteinzielAusgesetzt") is True and ernaehrung.get("proteinG") is not None:
        befunde.append("ernaehrung.proteinG muss null sein, solange gesundheit.proteinzielAusgesetzt true ist.")
    pruefe_befunde(befunde, gesundheit, heute, ids)
    zaehler = daten.get("zaehler")
    if isinstance(zaehler, dict) and zaehler.get("planStart") is not None:
        for feld in ("keinWiegen", "defizitGesperrt"):
            if gesundheit.get(feld) is None:
                befunde.append(f"gesundheit.{feld} ist noch offen, obwohl der Plan läuft. Mit dem Menschen klären.")
    if not ohne_zahlen(profil) and UEBER_1200[0](ernaehrung.get("zielKcal")):
        grenzen = Grenzen(profil, daten, heute)
        befund = ziel_befund(profil, grenzen, gesperrt=grenzen.grund(heute) == "sperre")
        if befund:
            befunde.append(befund)


def pruefe_plan_zustand(befunde, ordner, daten):
    """Reste der Vorlage in einem laufenden Plan und Essenspläne vor dem Beginn von Phase B."""
    zaehler, phase = daten.get("zaehler"), daten.get("phase")
    for zeile in (lies_plan(ordner)[0] or "").splitlines():
        if zeile.strip().startswith("**Warmup-ids**") and any(
                not x.lower().startswith("warmup") for x in codewoerter(zeile)):
            befunde.append("PLAN.md: Jede id in der Zeile „**Warmup-ids**“ beginnt mit warmup, sonst zählt sie als "
                           "Übung des Hauptteils.")
    if isinstance(zaehler, dict) and zaehler.get("planStart") is not None:
        text, fehler = lies_plan(ordner)
        if text is not None:
            befunde.extend(f"{rest}, obwohl der Plan läuft. PLAN.md fertig ausfüllen." for rest in plan_reste(text))
        elif fehler != "PLAN.md fehlt":
            befunde.append(f"{fehler}. Datei als UTF-8 speichern.")
    teil_b = phase.get("B") if isinstance(phase, dict) else None
    start = als_datum(teil_b.get("start")) if isinstance(teil_b, dict) else None
    if start is None:
        return
    for pfad in sorted((ordner / "essensplan").glob("*.md")):
        woche = plan_woche(pfad)
        if woche is not None and woche[1] < start:
            befunde.append(f"essensplan/{pfad.name} liegt ganz vor phase.B.start. phase.B.start ist der erste Tag des "
                           "ersten Essensplans mit Zahlen und bleibt danach unverändert.")


def pruefe_offene_ansage(befunde, ansage, ids):
    if ansage is None:
        return
    if not isinstance(ansage, dict):
        befunde.append("offeneAnsage ist weder null noch ein Objekt.")
        return
    for schluessel in ("datum", "basis", "laenge", "uebungen"):
        if schluessel not in ansage:
            befunde.append(f"offeneAnsage: Schlüssel {schluessel} fehlt.")
    if "datum" in ansage and als_datum(ansage["datum"]) is None:
        befunde.append("offeneAnsage: datum ist kein gültiges JJJJ-MM-TT (2000 bis 2100).")
    if "laenge" in ansage:
        pruefe_basis(befunde, "offeneAnsage", ansage["laenge"], ansage.get("basis"))
    if "uebungen" in ansage:
        uebungen = ansage["uebungen"]
        if not isinstance(uebungen, list):
            befunde.append("offeneAnsage: uebungen ist keine Liste.")
        elif not uebungen:
            befunde.append("offeneAnsage: uebungen ist leer. Eine Ansage nennt mindestens eine Übung.")
        else:
            pruefe_uebungsliste(befunde, "offeneAnsage", uebungen, ("stufe", "soll"),
                                ids_fuer(ansage.get("laenge"), ids))


def pruefe_phase(befunde, phase):
    if not isinstance(phase, dict):
        return
    if "aktuell" in phase and phase["aktuell"] not in PHASEN:
        befunde.append(f"phase.aktuell hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(PHASEN)}.")
    for name in PHASEN:
        teil = phase.get(name)
        if isinstance(teil, dict) and teil.get("start") is not None and als_datum(teil.get("start")) is None:
            befunde.append(f"phase.{name}.start ist weder null noch ein gültiges Datum.")
    teil_b = phase.get("B")
    pausen = teil_b.get("erhaltungspausen") if isinstance(teil_b, dict) else None
    gueltig, offen = [], []
    for index, pause in enumerate(pausen if isinstance(pausen, list) else []):
        ort = f"phase.B.erhaltungspausen[{index}]"
        if not isinstance(pause, dict):
            befunde.append(f"{ort}: Eintrag ist kein Objekt.")
            continue
        von = als_datum(pause.get("von"))
        if von is None:
            befunde.append(f"{ort}: von fehlt oder ist kein gültiges JJJJ-MM-TT.")
        bis_roh = pause.get("bis")
        bis = als_datum(bis_roh)
        if bis_roh is not None and bis is None:
            befunde.append(f"{ort}: bis ist weder null noch ein gültiges JJJJ-MM-TT.")
        if von is not None and bis is not None and bis < von:
            befunde.append(f"{ort} ({von}): bis liegt vor von.")
        if von is not None:
            gueltig.append(von)
            if bis_roh is None:
                offen.append((index, von))
    if len(offen) > 1:
        befunde.append(f"phase.B.erhaltungspausen: {len(offen)} Pausen sind offen (bis: null). Nur die letzte darf "
                       "offen sein; bei den anderen bis eintragen.")
    elif offen and offen[0][1] < max(gueltig):
        befunde.append(f"phase.B.erhaltungspausen[{offen[0][0]}] ({offen[0][1]}): offene Pause (bis: null), obwohl "
                       "eine spätere folgt. bis eintragen.")


def pruefe_zaehler(befunde, zaehler, training, heute):
    if not isinstance(zaehler, dict):
        return
    for feld in ("planStart", "einstiegstest"):
        pruefe_datum(befunde, f"zaehler.{feld}", zaehler.get(feld), heute)
    test = als_datum(zaehler.get("einstiegstest"))
    if test is not None and test <= heute and not any(
            zaehlt(e) and e["laenge"] == "Test" and als_datum(e.get("datum")) == test for e in training):
        befunde.append("zaehler.einstiegstest nennt einen Tag ohne gezählten Test in trainingLog (laenge Test, "
                       "mindestens zwei Übungen). Sonst null.")
    start = als_datum(zaehler.get("planStart"))
    for index, eintrag in enumerate(training):
        if start is not None and zaehlt(eintrag):
            datum = als_datum(eintrag.get("datum"))
            if datum is not None and datum < start:
                befunde.append(f"trainingLog[{index}] ({datum}): gezählte Einheit vor zaehler.planStart. planStart ist "
                               "der Tag der ersten Bestätigung und wird bei einem Umbau nicht neu gesetzt.")
    if "gezaehlteEinheiten" not in zaehler:
        return
    stand = zaehler["gezaehlteEinheiten"]
    if isinstance(stand, bool) or not isinstance(stand, int):
        befunde.append("zaehler.gezaehlteEinheiten ist keine ganze Zahl.")
        return
    soll = len(gezaehlte_eintraege(training, ab=start))
    if stand != soll:
        befunde.append(
            f"zaehler.gezaehlteEinheiten stimmt nicht mit trainingLog überein: laut Log {soll}. Zähler korrigieren."
        )


def befehl_check(ordner, heute_text):
    heute = datum_argument(heute_text, "--heute")
    vorlage = lies_json(VORLAGEN / "tracking.json", "vorlagen/tracking.json")
    pfad = ordner / "tracking.json"
    if not pfad.is_file():
        raise Bedienfehler(f"tracking.json fehlt in {ordner}. Vorlage aus vorlagen/ kopieren oder --ordner angeben.")
    profil = lies_profil(ordner)
    try:
        daten = json_laden(pfad.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        print("tracking.json ist nicht als UTF-8 lesbar. Datei als UTF-8 speichern.")
        return 1
    except ValueError as fehler:
        print(f"tracking.json lässt sich nicht parsen (Zeile {getattr(fehler, 'lineno', '?')}). Datei reparieren.")
        return 1
    if not isinstance(daten, dict):
        print("tracking.json ist kein JSON-Objekt. Aus vorlagen/tracking.json neu aufbauen.")
        return 1

    ids = bekannte_ids(ordner)
    befunde = vorlage_vergleich(vorlage, daten, "tracking.json")
    logs = [k for k, v in daten.items() if k.endswith("Log") and isinstance(v, list)]
    pruefe_logs(befunde, daten, logs, heute, ids)
    pruefe_gewichte(befunde, daten, profil)
    letzte = daten.get("lastUpdated")
    pruefe_datum(befunde, "lastUpdated", letzte, heute)
    if letzte is None and any(daten[log] for log in logs):
        befunde.append("lastUpdated ist nicht gesetzt, obwohl Logs Einträge haben.")
    if "naechsteBasis" in daten and daten["naechsteBasis"] not in PHASEN:
        befunde.append(f"naechsteBasis hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(PHASEN)}.")
    uebungen = daten.get("uebungen")
    if isinstance(uebungen, dict):
        for i, (uid, uebung) in enumerate(uebungen.items()):
            bekannt = uid in ids[0] | ids[1]
            ort = f"uebungen.{uid}" if bekannt else f"uebungen[{i}]"
            if not bekannt:
                befunde.append(f"{ort}: id {UNBEKANNTE_ID}")
            if not isinstance(uebung, dict):
                befunde.append(f"{ort}: kein Objekt.")
                continue
            if uebung.get("bewertung") not in BEWERTUNGEN:
                befunde.append(f"{ort}: bewertung hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(BEWERTUNGEN)}.")
            if "stufe" in uebung and not isinstance(uebung["stufe"], str):
                befunde.append(f"{ort}: stufe muss Text sein.")
            for feld in ("letztesErgebnis", "naechsterSchritt", "notiz", "bereich"):
                if uebung.get(feld) is not None and not isinstance(uebung[feld], str):
                    befunde.append(f"{ort}: {feld} muss Text oder null sein.")
            pruefe_datum(befunde, f"{ort}: letztesDatum", uebung.get("letztesDatum"), heute)
    if "notiz" in daten and not isinstance(daten["notiz"], str):
        befunde.append("notiz muss Text sein.")
    pruefe_bestwerte(befunde, daten.get("bestwerte"), heute, ids)
    pruefe_meilensteine(befunde, liste(daten, "meilensteine"), heute)
    pruefe_offene_ansage(befunde, daten.get("offeneAnsage"), ids)
    pruefe_phase(befunde, daten.get("phase"))
    pruefe_zaehler(befunde, daten.get("zaehler"), liste(daten, "trainingLog"), heute)
    pruefe_plan_zustand(befunde, ordner, daten)
    if profil is None:
        print("Hinweis: profile.json fehlt; geprüft wurde nur tracking.json.")
    else:
        pruefe_profil(befunde, lies_json(VORLAGEN / "profile.json", "vorlagen/profile.json"), profil, daten, heute, ids)

    if befunde:
        for befund in befunde:
            print(befund)
        return 1
    anzahl = ", ".join(f"{log} {len(daten[log])}" for log in logs)
    print(f"tracking.json in Ordnung ({anzahl})")
    if profil is not None:
        print("profile.json in Ordnung")
    return 0


# ---------------------------------------------------------------- lage

def gewichte(profil, gewicht_log, bis):
    """Eine Regel für auffällige Gewichte in check, lage und uebersicht.

    Gibt ({datum: kg}, {index: datum der auffälligen Einträge}) bis einschließlich bis zurück; je Datum zählt
    der erste gültige Eintrag. Auffällig ohne bestaetigt: true ist ein Wert außerhalb von 30 bis 300 kg oder
    ein Sprung gegenüber dem letzten verlässlichen Wert davor (anfangs dem Startgewicht)."""
    erste = {}
    for index, eintrag in enumerate(gewicht_log):
        if not isinstance(eintrag, dict):
            continue
        datum, kg = als_datum(eintrag.get("datum")), als_dezimal(eintrag.get("kg"))
        if datum is not None and datum <= bis and datum not in erste and kg is not None and kg > 0:
            erste[datum] = (index, kg, eintrag.get("bestaetigt") is True)
    person = abschnitt(profil, "person")
    start, startdatum = als_dezimal(person.get("startgewichtKg")), als_datum(person.get("startdatum"))
    bezug = (startdatum, start) if startdatum and start is not None and KG_MIN <= start <= KG_MAX else None
    je_tag, auffaellig = {}, {}
    for datum in sorted(erste):
        index, kg, bestaetigt = erste[datum]
        if not bestaetigt and (not KG_MIN <= kg <= KG_MAX or sprung(bezug, datum, kg)):
            auffaellig[index] = datum
            continue
        bezug = (datum, kg)
        je_tag[datum] = float(kg)  # als_dezimal() stellt sicher, dass float(kg) endlich ist
    return je_tag, auffaellig


def sprung(bezug, datum, kg):
    """True, wenn kg stärker vom Bezugswert abweicht, als es der Abstand in vollen Wochen erklärt."""
    if bezug is None or bezug[0] > datum:
        return False
    prozent = min(SPRUNG_PROZENT + SPRUNG_JE_WOCHE * ((datum - bezug[0]).days // 7), SPRUNG_MAX)
    return abs(kg - bezug[1]) * 100 > bezug[1] * prozent


def schnitt(je_tag, von, bis):
    werte = [kg for datum, kg in je_tag.items() if von <= datum <= bis]
    if len(werte) < 3:
        return None, len(werte)
    try:
        mittel = math.fsum(werte) / len(werte)
    except OverflowError:  # extreme Werte wie 1e308
        return None, len(werte)
    return (round(mittel, 2) if math.isfinite(mittel) else None), len(werte)


def kw_name(montag):
    jahr, woche = montag.isocalendar()[0], montag.isocalendar()[1]
    return f"{jahr}-KW{woche:02d}"


def phase_am(phase, heute):
    """B, sobald phase.B.start gültig und nicht nach dem Stichtag ist, sonst A."""
    teil_b = phase.get("B") if isinstance(phase, dict) else None
    start_b = als_datum(teil_b.get("start")) if isinstance(teil_b, dict) else None
    return "B" if start_b is not None and start_b <= heute else "A"


def pause_am(daten, heute):
    return any(von <= heute and (bis is None or bis >= heute) for von, bis in erhaltungspausen(daten))


def befehl_lage(ordner, heute_text):
    heute = datum_argument(heute_text, "--heute")
    daten = lies_tracking_fuer_auswertung(ordner)
    ergebnis = lage_berechnen(ordner, daten, lies_profil(ordner), heute)
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


def lage_berechnen(ordner, daten, profil, heute):
    """Lage zum Stichtag; auch Grundlage von uebersicht."""
    alltag = abschnitt(profil, "alltag")
    mindestziel = alltag.get("mindestEinheitenProWoche")
    if not PROFIL_FELDER["alltag.mindestEinheitenProWoche"][0](mindestziel):
        mindestziel = MINDESTZIEL_VORGABE  # fehlt oder unplausibel
    ohne_wiegen = kein_wiegen(profil)

    training = liste(daten, "trainingLog")
    bisher = gezaehlte_eintraege(training, bis=heute)
    letzte = max(bisher) if bisher else None
    montag = heute - dt.timedelta(days=heute.weekday())

    je_tag, auffaellig = ({}, {}) if ohne_wiegen else gewichte(profil, liste(daten, "gewichtLog"), heute)
    schnitt_jetzt, anzahl = schnitt(je_tag, heute - dt.timedelta(days=6), heute)
    schnitt_davor, _ = schnitt(je_tag, heute - dt.timedelta(days=13), heute - dt.timedelta(days=7))
    letzter_wert = je_tag[max(je_tag)] if je_tag else None

    wochen_schnitte, einheiten_pro_woche = [], []
    for k in range(4, -1, -1):
        wo_montag = montag - dt.timedelta(days=7 * k)
        wo_ende = min(wo_montag + dt.timedelta(days=6), heute)
        wert, zahl = schnitt(je_tag, wo_montag, wo_ende)
        wochen_schnitte.append({"kw": kw_name(wo_montag), "schnittKg": wert, "werte": zahl})
        einheiten_pro_woche.append({"kw": kw_name(wo_montag),
                                    "gezaehlt": len(gezaehlte_eintraege(training, ab=wo_montag, bis=wo_ende))})

    ohne_essenszahlen = ohne_zahlen(profil)
    tempo = round(schnitt_jetzt * 0.01, 2) if schnitt_jetzt is not None and not ohne_essenszahlen else None
    nachfragen = []
    for beschwerde in offene_beschwerden(daten, heute):
        wann = als_datum(beschwerde.get("nachfragenAm")) if isinstance(beschwerde, dict) else None
        if wann is not None and wann <= heute:
            datum = als_datum(beschwerde.get("datum"))
            nachfragen.append({"datum": datum.isoformat() if datum else None, "nachfragenAm": wann.isoformat()})
    ansage = daten.get("offeneAnsage")
    ansage_datum = als_datum(ansage.get("datum")) if isinstance(ansage, dict) else None
    return {
        "heute": heute.isoformat(),
        "keinWiegen": ohne_wiegen,
        "essenOhneZahlen": ohne_essenszahlen,
        "letzteGezaehlteEinheit": letzte.isoformat() if letzte else None,
        "tageSeitLetzterEinheit": (heute - letzte).days if letzte else None,
        "einheitenDieseWoche": len(gezaehlte_eintraege(training, ab=montag, bis=heute)),
        "mindestzielProWoche": mindestziel,
        "siebenTageSchnittKg": None if ohne_wiegen else schnitt_jetzt,
        "anzahlWerteSiebenTage": None if ohne_wiegen else anzahl,
        "letzterWertKg": None if ohne_wiegen else letzter_wert,
        "schnittDerSiebenTageDavorKg": None if ohne_wiegen else schnitt_davor,
        "tempoObergrenzeKgProWoche": None if ohne_wiegen else tempo,
        "wochenSchnitteKg": None if ohne_wiegen else wochen_schnitte,
        "gewichtRueckfrage": None if ohne_wiegen else sorted(d.isoformat() for d in auffaellig.values()),
        "einheitenProWoche": einheiten_pro_woche,
        "einheitenInDenLetzten28Tagen": len(gezaehlte_eintraege(training, ab=heute - dt.timedelta(days=27), bis=heute)),
        "offeneAnsageVom": ansage_datum.isoformat() if ansage_datum and ansage_datum <= heute else None,
        "phase": phase_am(daten.get("phase"), heute),
        "erhaltungspause": pause_am(daten, heute),
        "beschwerdenNachfragen": nachfragen,
        "befundeAktiv": sum(befund_gilt(b, heute) for b in liste(abschnitt(profil, "gesundheit"), "befunde")),
        "einrichtungOffen": einrichtung_offen(ordner, daten, profil),
    }


# ---------------------------------------------------------------- Zahlen und Untergrenze

RE_GRUPPIERT = re.compile(r"(\d{1,3}(?:[.\u00a0\u202f]\d{3})+)(?:,(\d+))?")
RE_EINFACH = re.compile(r"(\d+)(?:,(\d+))?")
RE_DEZIMALPUNKT = re.compile(r"(\d+)\.(\d{1,2}|\d{4,})")
RECHENZEICHEN = set("*+-/x×X")


def ohne_fett(zelle):
    """Nur ein äußeres, paariges **…** wird entfernt."""
    zelle = zelle.strip()
    if len(zelle) >= 4 and zelle.startswith("**") and zelle.endswith("**"):
        return zelle[2:-2].strip()
    return zelle


def deutsche_zahl(text):
    """Strenge deutsche Zahl als Decimal. Gibt (wert, fehler) zurück;
    fehler ist None, "leer", "rechnen", "format" oder "lang"."""
    roh = ohne_fett(text)
    if roh in ("", "-"):
        return None, "leer"
    if any(z in RECHENZEICHEN for z in roh):
        return None, "rechnen"
    for muster in (RE_GRUPPIERT, RE_EINFACH, RE_DEZIMALPUNKT):
        treffer = muster.fullmatch(roh)
        if treffer:
            ganz = re.sub(r"[.\u00a0\u202f]", "", treffer.group(1))
            if len(ganz) > 7:
                return None, "lang"
            nach = treffer.group(2) or "0"
            if len(nach) > 7:
                return None, "lang"
            return Decimal(f"{ganz}.{nach}"), None
    return None, "format"


def deutsch(wert, grenze=None):
    """Deutsche Anzeige mit genau den Stellen der Zahl, ohne Rundung (nie über eine Grenze
    gerundet, nie eine höhere Zahl verschluckt). grenze bleibt für ältere Aufrufer erhalten."""
    if isinstance(wert, Decimal):
        d = wert
    elif isinstance(wert, float):
        d = Decimal(repr(wert))
    else:
        d = Decimal(wert)
    if not d.is_finite():
        return str(d)
    text = format(d, "f")
    vorzeichen = "-" if text.startswith("-") else ""
    ganz, _, nachkomma = text.lstrip("-").partition(".")
    nachkomma = nachkomma.rstrip("0")
    ganz = ganz.lstrip("0") or "0"
    gruppen = []
    while len(ganz) > 3:
        gruppen.insert(0, ganz[-3:])
        ganz = ganz[:-3]
    gruppen.insert(0, ganz)
    return vorzeichen + ".".join(gruppen) + (f",{nachkomma}" if nachkomma else "")


def cli_untergrenze(text):
    if text is None:
        return None
    wert, fehler = deutsche_zahl(text)
    if fehler or wert is None or wert <= UNTERGRENZE_MIN:
        raise Bedienfehler("--untergrenze braucht eine Zahl über 1.200 kcal, z. B. 1.700. "
                           "Darunter plant das Kit nicht (medizinische Betreuung).")
    return wert


def profil_untergrenze(ernaehrung):
    """(wert oder None, befund oder None) aus ernaehrung.untergrenzeKcal."""
    wert = ernaehrung.get("untergrenzeKcal")
    if wert is None:
        return None, None
    d = als_dezimal(wert)
    if d is not None and d > UNTERGRENZE_MIN:
        return d, None
    return None, ("ernaehrung.untergrenzeKcal muss eine Zahl über 1.200 sein; darunter plant das Kit nicht "
                  "(medizinische Betreuung). Wert in profile.json korrigieren.")


# ---------------------------------------------------------------- plan-summe

PLAN_NAME = ("Die Plandatei muss JJJJ-KWnn.md heißen (gültige Kalenderwoche, Jahr 2000 bis 2100), "
             "z. B. essensplan/2027-KW02.md.")
EINZELZEILE_MAX = Decimal(1500)
RE_TAGKOPF = re.compile(r"^## (\S+)(?: (.*?))?\s*$")
RE_KOPF_DATUM = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})?")
RE_STARTWOCHE = re.compile(r"^Startwoche:\s*ab\s+(\S+)\s*$", re.IGNORECASE)
RE_TITEL_KW = re.compile(r"\bKW\s*0*(\d{1,2})\b", re.IGNORECASE)
RE_ENTITY = re.compile(r"&#?[A-Za-z0-9]+;")
RE_SETEXT = re.compile(r"^\s*(=+|-{2,})\s*$")
VERBOTEN = (("\\", "Backslash"), ("`", "Backtick"), ("~~", "Durchstreichung „~~“"), ("\t", "Tabulatorzeichen"))


def zellen(zeile):
    inhalt = zeile.strip()
    if inhalt.startswith("|"):
        inhalt = inhalt[1:]
    if inhalt.endswith("|"):
        inhalt = inhalt[:-1]
    return [z.strip() for z in inhalt.split("|")]


def ist_trennzeile(teile):
    return len(teile) == len(PLAN_SPALTEN) and all(re.fullmatch(r":?-{3,}:?", t) for t in teile)


def datum_gibt_es(tag, monat, jahr):
    if jahr is not None and not 2000 <= jahr <= 2100:
        return False
    try:
        dt.date(jahr if jahr else 2000, monat, tag)  # ohne Jahr: Schaltjahr, damit 29.02. gilt
        return True
    except ValueError:
        return False


def plan_woche(pfad):
    """Montag und Sonntag der Woche aus dem Dateinamen JJJJ-KWnn.md (2000 bis 2100), sonst None."""
    treffer = re.fullmatch(r"(\d{4})-KW(\d{2})\.md", pfad.name)
    if not treffer or not 2000 <= int(treffer.group(1)) <= 2100:
        return None
    try:
        montag = dt.date.fromisocalendar(int(treffer.group(1)), int(treffer.group(2)), 1)
    except ValueError:
        return None
    if montag.isocalendar()[0] != int(treffer.group(1)) or montag + dt.timedelta(days=6) > DATUM_MAX:
        return None
    return montag, montag + dt.timedelta(days=6)


def zutat_normal(zelle):
    """NFKC, jeder Leerraum (auch geschützt, schmal, breitenlos) zu einem Leerzeichen,
    * und _ entfernt, klein geschrieben."""
    text = unicodedata.normalize("NFKC", zelle)
    text = "".join(" " if z.isspace() or unicodedata.category(z) in ("Cf", "Zs") else z for z in text)
    text = text.replace("*", "").replace("_", "")
    return " ".join(text.split()).lower()


def plan_lesen(text, woche):
    """Plandatei als Positivliste lesen.

    Gibt (abschnitte, befunde, ab_datei) zurück. Ein Abschnitt hat tag, index, datum (aus der
    Kalenderwoche), tabelle (Zeilen) und struktur (Befunde des Tages)."""
    befunde, abschnitte = [], []
    zeilen = text.splitlines()
    gemeldet = set()
    for nummer, zeile in enumerate(zeilen, start=1):
        if "<!--" in zeile and "kommentar" not in gemeldet:
            befunde.append("HTML-Kommentar „<!--“ in der Plandatei; Kommentare sind nicht erlaubt.")
            gemeldet.update(("kommentar", "<"))
        elif "<" in zeile and "<" not in gemeldet:
            befunde.append(f"Zeile {nummer}: „<“ (HTML) ist in der Plandatei nicht erlaubt.")
            gemeldet.add("<")
        for zeichen, name in VERBOTEN:
            if zeichen in zeile and zeichen not in gemeldet:
                befunde.append(f"Zeile {nummer}: {name} ist in der Plandatei nicht erlaubt.")
                gemeldet.add(zeichen)
        if RE_ENTITY.search(zeile) and "&" not in gemeldet:
            befunde.append(f"Zeile {nummer}: HTML-Entity (&…;) ist in der Plandatei nicht erlaubt.")
            gemeldet.add("&")

    zustand = "start"   # start, vor, tag, einkauf
    titel_zeile = None
    ab_datei = None
    tag = None
    einkauf_zeilen = 0
    for nummer, zeile in enumerate(zeilen, start=1):
        if not zeile.strip():
            if tag is not None and tag["tabelle_zustand"] == "in":
                tag["tabelle_zustand"] = "nach"
            continue
        if zeile[0].isspace():
            if zeile.strip()[0] in "#|":
                befunde.append(f"Zeile {nummer}: eingerückte Überschrift oder Tabellenzeile ist nicht erlaubt.")
            elif zustand != "einkauf":
                befunde.append(f"Zeile {nummer}: eingerückte Zeile ist nicht erlaubt.")
            continue
        if RE_SETEXT.match(zeile):
            befunde.append(f"Zeile {nummer}: Unterstreichung als Überschrift ist nicht erlaubt; "
                           "Tage stehen als „## Wochentag“.")
            continue
        start = RE_STARTWOCHE.match(zeile)
        if zeile.lower().startswith("startwoche"):
            if zustand == "vor" and titel_zeile == nummer - 1 and ab_datei is None and start \
                    and start.group(1).lower() in TAGE:
                ab_datei = TAGE.index(start.group(1).lower())
            elif zustand == "vor" and titel_zeile == nummer - 1 and ab_datei is None:
                befunde.append("Zeile „Startwoche: ab …“ nennt keinen ausgeschriebenen Wochentag.")
            else:
                befunde.append(f"Zeile {nummer}: „Startwoche: ab …“ steht nur einmal, direkt unter dem Titel.")
            continue
        if zustand == "start":
            zustand = "vor"
            if zeile.startswith("# "):
                titel_zeile = nummer
                kw = RE_TITEL_KW.search(zeile)
                if kw and woche and int(kw.group(1)) != woche[0].isocalendar()[1]:
                    befunde.append(f"Titel nennt KW {int(kw.group(1)):02d}, der Dateiname "
                                   f"KW {woche[0].isocalendar()[1]:02d}.")
                continue
            befunde.append("Die Plandatei beginnt nicht mit dem Titel „# Essensplan KW nn“.")
        kopf = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", zeile)
        if kopf:
            ebene, name = len(kopf.group(1)), kopf.group(2).strip()
            teile = name.split(None, 1)
            erstes = teile[0].lower() if teile else ""
            if ebene == 2 and erstes in TAGE:
                rest = teile[1] if len(teile) > 1 else ""
                kopfdatum = None
                if rest:
                    datum = RE_KOPF_DATUM.fullmatch(rest)
                    if not datum:
                        befunde.append(f"Überschrift „## {name}“: nach dem Wochentag ist nur ein Datum erlaubt "
                                       "(z. B. „## Montag 11.01.“).")
                    else:
                        jahr = int(datum.group(3)) if datum.group(3) else None
                        if not datum_gibt_es(int(datum.group(1)), int(datum.group(2)), jahr):
                            befunde.append(f"Überschrift „## {name}“: dieses Datum gibt es nicht.")
                        else:
                            kopfdatum = (int(datum.group(1)), int(datum.group(2)), jahr)
                if zustand == "einkauf":
                    befunde.append(f"Überschrift „## {name}“ nach der Einkaufsliste; die Tage stehen davor.")
                index = TAGE.index(erstes)
                tag = {"tag": name, "index": index, "kopfdatum": kopfdatum, "tabelle": [], "struktur": [],
                       "tabelle_zustand": "vor", "zeile": nummer,
                       "datum": woche[0] + dt.timedelta(days=index) if woche else None}
                abschnitte.append(tag)
                zustand = "tag"
                continue
            if ebene == 2 and name.lower() == "einkaufsliste" and zustand == "tag" and tag["index"] == 6:
                zustand, tag = "einkauf", None
                continue
            if zustand == "einkauf" and ebene >= 3:
                continue
            if zustand == "vor":
                befunde.append(f"Überschrift „{name}“ vor dem ersten Tag; davor steht nur der Titel.")
            elif zustand == "einkauf":
                befunde.append(f"Überschrift „{name}“ nach der Einkaufsliste ist nicht erlaubt.")
            elif tag is not None and tag["index"] == 6:
                befunde.append(f"Überschrift „{name}“ nach dem Sonntag; dort folgt nur „## Einkaufsliste“.")
            else:
                befunde.append(f"Überschrift „{name}“ zwischen den Tagen; dort sind nur die Tagesüberschriften "
                               "erlaubt.")
            continue
        if zustand == "einkauf":
            # Text und Listenzeilen ohne |; sie gehen in keine Rechnung ein
            if zeile.startswith("- ") and sichtbar(zeile[2:]):
                einkauf_zeilen += 1
            if "|" in zeile and "einkauf|" not in gemeldet:
                befunde.append(f"Zeile {nummer}: unter „## Einkaufsliste“ stehen nur Text und Listenzeilen "
                               "ohne | (keine Tabelle), z. B. „- Haferflocken: 2 × 500 g“.")
                gemeldet.add("einkauf|")
            continue
        if zustand == "vor":
            if "vor" not in gemeldet:
                befunde.append(f"Zeile {nummer} vor dem ersten Tag: dort stehen nur Titel und Startwochen-Zeile.")
                gemeldet.add("vor")
            continue
        # zustand == "tag"
        if zeile.startswith("|"):
            if tag["tabelle_zustand"] in ("vor", "in"):
                tag["tabelle"].append(zeile)
                tag["tabelle_zustand"] = "in"
            elif "zweite" not in tag:
                tag["struktur"].append("Zeile mit | außerhalb der einen Tabelle; je Tag genau eine Tabelle")
                tag["zweite"] = True
            continue
        if tag["tabelle_zustand"] == "in":
            tag["tabelle_zustand"] = "nach"
        if "|" in zeile:
            if "zweite" not in tag:
                tag["struktur"].append("Zeile mit | außerhalb der einen Tabelle; je Tag genau eine Tabelle")
                tag["zweite"] = True
        elif zeile.startswith("Zubereitung:") and tag["tabelle_zustand"] == "nach":
            continue
        elif ALTER_MARKER in zeile.replace("*", "").lower():
            continue  # eigener Befund weiter unten
        else:
            tag["struktur"].append(f"Zeile {nummer}: im Tag stehen nur die Tabelle und darunter „Zubereitung:“")
    if zustand == "start":
        befunde.append("Die Plandatei beginnt nicht mit dem Titel „# Essensplan KW nn“.")
    if not einkauf_zeilen:
        befunde.append("Einkaufsliste fehlt oder ist leer. Nach dem Sonntag steht „## Einkaufsliste“ mit mindestens "
                       "einer Zeile „- Produkt: Menge“.")
    return abschnitte, befunde, ab_datei


ZAHL_FEHLER = {
    "leer": "leere Zelle",
    "rechnen": "Rechenzeichen oder Hervorhebung in der Zahl; nur die fertige Zahl eintragen",
    "format": "keine gültige Zahl (nur Ziffern in deutscher Schreibweise, keine Einheit)",
    "lang": "Zahl mit mehr als sieben Stellen",
}


def rechne_tag(tag):
    """Gibt ein dict mit kcal, prot, kcal_grenze, summe, urteile, freie, gekappt, zahlfehler zurück."""
    erg = {"kcal": Decimal(0), "prot": Decimal(0), "kcal_grenze": Decimal(0), "summe": None,
           "urteile": list(tag["struktur"]), "freie": 0, "gekappt": False, "zahlfehler": True}
    urteile = erg["urteile"]
    tabelle = tag["tabelle"]
    if not tabelle:
        urteile.append("keine Tabelle gefunden")
        return erg
    kopf = [ohne_fett(z).lower() for z in zellen(tabelle[0])]
    if len(kopf) != len(PLAN_SPALTEN) or any(kopf.count(s) != 1 for s in PLAN_SPALTEN):
        urteile.append("Kopfzeile braucht genau einmal Zutat, Menge, kcal, Protein g und Quelle")
        return erg
    sp = {s: kopf.index(s) for s in PLAN_SPALTEN}
    if len(tabelle) < 2 or not ist_trennzeile(zellen(tabelle[1])):
        urteile.append("zweite Tabellenzeile muss die Trennzeile |---|---|---|---|---| mit fünf Spalten sein")
        return erg
    summe_gesehen = nach_summe = zahlfehler = False
    for nummer, zeile in enumerate(tabelle[2:], start=3):
        teile = zellen(zeile)
        erste = ohne_fett(teile[0]).lower() if teile else ""
        ist_summe = erste == "summe"
        ort = "Summenzeile" if ist_summe else f"Tabellenzeile {nummer}"
        if summe_gesehen:
            nach_summe = True
            continue
        if len(teile) != len(kopf):
            urteile.append(f"{ort}: {len(teile)} statt {len(kopf)} Spalten")
            zahlfehler = True
            continue
        if not ist_summe:
            for spalte, name in (("zutat", "Zutat"), ("menge", "Menge"), ("quelle", "Quelle")):
                if not sichtbar(teile[sp[spalte]]):
                    urteile.append(f"{ort}, Spalte {name}: leere Zelle")
        werte = []
        for spalte, name in (("kcal", "kcal"), ("protein g", "Protein g")):
            wert, fehler = deutsche_zahl(teile[sp[spalte]])
            if fehler:
                urteile.append(f"{ort}, Spalte {name}: {ZAHL_FEHLER[fehler]}")
                zahlfehler = True
            werte.append(wert)
        if ist_summe:
            summe_gesehen = True
            if None not in werte:
                erg["summe"] = tuple(werte)
            continue
        if None in werte:
            continue
        erg["kcal"] += werte[0]
        erg["prot"] += werte[1]
        if FREIE_ZEILE in zutat_normal(teile[sp["zutat"]]):
            erg["freie"] += 1
            if werte[0] > FREIE_KAPPUNG:
                erg["gekappt"] = True
            erg["kcal_grenze"] += min(werte[0], FREIE_KAPPUNG)
        else:
            if werte[0] > EINZELZEILE_MAX:
                urteile.append(f"{ort}: über 1.500 kcal in einer Zeile; als Freiere Mahlzeit kennzeichnen "
                               "oder aufteilen")
            erg["kcal_grenze"] += werte[0]
    if nach_summe:
        urteile.append("Zeile nach der Summenzeile; Summe muss die letzte Zeile sein")
    if not summe_gesehen:
        urteile.append("Summenzeile fehlt")
    elif erg["summe"] is not None and not zahlfehler:
        if abs(erg["summe"][0] - erg["kcal"]) > TOLERANZ:
            urteile.append("Summe kcal weicht ab")
        if abs(erg["summe"][1] - erg["prot"]) > TOLERANZ:
            urteile.append("Summe Protein weicht ab")
    erg["zahlfehler"] = zahlfehler
    return erg


def profil_befunde(profil, heute):
    """Befunde zu gesundheit.sperreSeit und gesundheit.trainingsRahmen."""
    gesundheit = abschnitt(profil, "gesundheit")
    befunde = []
    roh = gesundheit.get("sperreSeit")
    if roh is not None:
        datum = als_datum(roh)
        if datum is None:
            befunde.append("gesundheit.sperreSeit ist weder null noch ein gültiges Datum JJJJ-MM-TT. "
                           "profile.json korrigieren.")
        elif datum > heute:
            befunde.append("gesundheit.sperreSeit liegt in der Zukunft. profile.json korrigieren.")
    rahmen = gesundheit.get("trainingsRahmen")
    if rahmen is not None and not isinstance(rahmen, str):
        befunde.append("gesundheit.trainingsRahmen ist weder null noch Text. profile.json korrigieren.")
    return befunde


def tt_mm_jjjj(datum):
    return f"{datum.day:02d}.{datum.month:02d}.{datum.year}"


def befehl_plan_summe(ordner, datei, untergrenze_text, ab_text):
    pfad = Path(datei)
    if not pfad.is_absolute():
        pfad = ordner / pfad
    if not pfad.is_file():
        raise Bedienfehler(f"Essensplan {datei} nicht gefunden. Pfad prüfen.")
    profil = lies_profil(ordner)
    if kein_wiegen(profil):
        raise Bedienfehler(OHNE_ZAEHLEN)
    if ohne_zahlen(profil):
        raise Bedienfehler(OHNE_VORGABE)
    woche = plan_woche(pfad)
    if woche is None:
        raise Bedienfehler(PLAN_NAME)
    heute = dt.date.today()
    ernaehrung = abschnitt(profil, "ernaehrung")
    ab_cli = None
    if ab_text is not None:
        if ab_text.strip().lower() not in TAGE:
            raise Bedienfehler("--ab braucht einen ausgeschriebenen Wochentag, z. B. --ab Mittwoch.")
        ab_cli = TAGE.index(ab_text.strip().lower())
    cli = cli_untergrenze(untergrenze_text)
    erlaubt_frei = ernaehrung.get("freiereMahlzeitProWoche", 1)
    if erlaubt_frei is None:
        erlaubt_frei = 1
    if isinstance(erlaubt_frei, bool) or not isinstance(erlaubt_frei, int) or not 0 <= erlaubt_frei <= 7:
        raise Bedienfehler("ernaehrung.freiereMahlzeitProWoche muss eine ganze Zahl von 0 bis 7 sein. "
                           "profile.json korrigieren.")
    try:
        text = pfad.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise Bedienfehler(f"{datei} ist nicht als UTF-8 lesbar. Datei als UTF-8 speichern.")

    abschnitte, struktur, ab_datei = plan_lesen(text, woche)
    if ab_cli is not None and ab_datei is not None and ab_cli != ab_datei:
        raise Bedienfehler("--ab und die Zeile „Startwoche: ab …“ in der Datei widersprechen sich.")
    ab = ab_cli if ab_cli is not None else (ab_datei or 0)
    if not abschnitte:
        print("Kein Tagesabschnitt gefunden (## Montag bis ## Sonntag). Überschriften prüfen.")
        return 1

    if any(vor_den_zahlen(profil, tag["datum"]) for tag in abschnitte):
        raise Bedienfehler(VOR_DEN_ZAHLEN)

    # Grenze je Tag: dieselbe Funktion wie tag-summe und uebersicht.
    tracking_pfad = ordner / "tracking.json"
    daten = lies_tracking_fuer_auswertung(ordner) if tracking_pfad.is_file() else {}
    grenzen = Grenzen(profil, daten, heute, cli)
    for tag in abschnitte:
        tag["grenze"] = grenzen.am(tag["datum"])
    gruende = [tag["grenze"][2] for tag in abschnitte]
    if any(tag["grenze"][0] == "erhaltung" and tag["grenze"][1] is None for tag in abschnitte):
        grund = ("Defizit gesperrt (gesundheit.keinWiegen oder gesundheit.defizitGesperrt ist nicht false "
                 "und keine gültige arztFreigabeDefizit)" if "sperre" in gruende
                 else "Erhaltungspause in tracking.json")
        raise Bedienfehler(f"{grund}, aber ernaehrung.erhaltungKcalSchaetzung fehlt. "
                           "Erhaltung schätzen und eintragen, dann erneut prüfen.")
    if any(tag["grenze"][1] is None for tag in abschnitte):
        if grenzen.befund_untergrenze:
            print(grenzen.befund_untergrenze)
            return 1
        raise Bedienfehler(
            "Keine Untergrenze: --untergrenze angeben oder ernaehrung.untergrenzeKcal in profile.json setzen."
        )

    vorab = []
    if grenzen.befund_untergrenze:
        vorab.append(grenzen.befund_untergrenze)
    if grenzen.pause_defekt:
        vorab.append(PAUSE_DEFEKT)
    if any(ALTER_MARKER in z.replace("*", "").lower() for z in text.splitlines()):
        vorab.append("Die Zeile „Freiere Mahlzeit: ohne Nachrechnen“ gilt nicht mehr. Freiere Mahlzeit als "
                     "Tabellenzeile „Freiere Mahlzeit …“ mit vorsichtig niedrig geschätzten Werten eintragen.")
    vorab.extend(profil_befunde(profil, heute))
    # Ziel nur an Tagen ohne Sperre und Pause; an den anderen ist die Erhaltung das Ziel.
    ziel = als_dezimal(ernaehrung.get("zielKcal"))
    if any(tag["grenze"][0] == "untergrenze" for tag in abschnitte):
        ziel_unklar = ziel_befund(profil, grenzen)
        if ziel_unklar:
            vorab.append(ziel_unklar)
            ziel = None
    vorab.extend(struktur)
    for tag in abschnitte:
        kopf = tag.get("kopfdatum")
        if kopf:
            soll = tag["datum"]
            if (kopf[0], kopf[1]) != (soll.day, soll.month) or (kopf[2] and kopf[2] != soll.year):
                vorab.append(f"Überschrift „## {tag['tag']}“: Datum passt nicht zur Kalenderwoche im Dateinamen "
                             f"(erwartet {soll.day:02d}.{soll.month:02d}.).")
    erwartet = list(range(ab, 7))
    if [a["index"] for a in abschnitte] != erwartet:
        vorab.append(f"Wochentage: erwartet {TAGE[ab].capitalize()} bis Sonntag je einmal in dieser Reihenfolge, "
                     f"gefunden: {', '.join(a['tag'] for a in abschnitte) or 'keiner'}.")

    if "sperre" in gruende:
        if all(g == "sperre" for g in gruende):
            print("Defizit gesperrt: geprüft wird gegen die Erhaltung")
        elif gruende[0] is None and grenzen.sperre is not None and grenzen.freigabe is None:
            print(f"Defizit gesperrt seit {tt_mm_jjjj(grenzen.sperre)}: Tage ab diesem Datum gegen die Erhaltung, "
                  "davor gegen die Untergrenze")
        elif gruende[-1] is None and grenzen.freigabe is not None:
            print(f"Defizit freigegeben ab {tt_mm_jjjj(grenzen.freigabe)}: Tage davor gegen die Erhaltung, "
                  "ab diesem Datum gegen die Untergrenze")
        else:
            print("Defizit gesperrt an einem Teil der Tage: je Tag steht dahinter, gegen welche Grenze "
                  "geprüft wurde")
    elif "pause" in gruende:
        print("Erhaltungspause: geprüft wird gegen die Erhaltung")
    for zeile in vorab:
        print(zeile)
    befunde = len(vorab)
    freie_gesamt = 0
    kcal_summe = ziel_summe = Decimal(0)
    mittel_pruefbar = True
    for tag in abschnitte:
        erg = rechne_tag(tag)
        urteile = erg["urteile"]
        freie_gesamt += erg["freie"]
        art, grenze, _ = tag["grenze"]
        name = "Erhaltung" if art == "erhaltung" else "Untergrenze"
        geprueft = erg["zahlfehler"] is False  # Grenze nur bei vollständig lesbaren Zahlen
        unter = False
        if geprueft:
            if erg["kcal"] <= 0:
                urteile.append("Tag ohne kcal")
            elif erg["kcal_grenze"] < grenze:
                urteile.append(f"unter {name} {deutsch(grenze)} kcal")
                unter = True
        tagesziel = grenze if art == "erhaltung" else ziel
        if geprueft and tagesziel is not None:
            kcal_summe += erg["kcal"]
            ziel_summe += tagesziel
            if erg["kcal"] > tagesziel * TAG_UEBER_ZIEL:
                urteile.append(f"mehr als 15 % über dem Tagesziel {deutsch(tagesziel)} kcal")
        else:
            mittel_pruefbar = False
        befunde += len(urteile)
        summe = erg["summe"]
        ausgewiesen = f"{deutsch(summe[0])} kcal, {deutsch(summe[1])} g" if summe else "keine"
        urteil = "; ".join(urteile) if urteile else "in Ordnung"
        if geprueft and not unter:
            urteil += f" (geprüft gegen {name} {deutsch(grenze)} kcal)"
        if erg["gekappt"]:
            urteil += " (für die Untergrenze mit 800 kcal gerechnet)"
        print(f"{tag['tag']}: gerechnet {deutsch(erg['kcal'])} kcal, {deutsch(erg['prot'])} g Protein | "
              f"Summenzeile {ausgewiesen} | {urteil}")
    if mittel_pruefbar and kcal_summe > ziel_summe * MITTEL_UEBER_ZIEL:
        print("Das Tagesmittel liegt mehr als 5 % über dem Mittel der Tagesziele. Mengen verkleinern; wer mehr essen "
              "will, ändert das Ziel (Beschluss).")
        befunde += 1
    if ernaehrung.get("zielKcal") is None and any(tag["grenze"][0] == "untergrenze" for tag in abschnitte):
        print("Hinweis: ernaehrung.zielKcal fehlt; ob der Plan über dem Ziel liegt, wurde nicht geprüft.")
    if freie_gesamt > erlaubt_frei:
        print(f"Freiere Mahlzeiten: {freie_gesamt} in der Woche, erlaubt {erlaubt_frei} "
              "(ernaehrung.freiereMahlzeitProWoche).")
        befunde += 1
    tage = f"{len(abschnitte)} Tage geprüft"
    if befunde:
        print(f"{befunde} Befund(e), {tage}. Zeilen und Summen im Essensplan korrigieren.")
        return 1
    print(f"Essensplan in Ordnung, {tage}")
    return 0


# ---------------------------------------------------------------- tag-summe

def befehl_tag_summe(ordner, datum_text):
    datum = datum_argument(datum_text, "--datum")
    daten = lies_tracking_fuer_auswertung(ordner)
    profil = lies_profil(ordner)
    if kein_wiegen(profil):
        raise Bedienfehler(OHNE_ZAEHLEN)
    if ohne_zahlen(profil):
        raise Bedienfehler(OHNE_VORGABE)
    if vor_den_zahlen(profil, datum):
        raise Bedienfehler(VOR_DEN_ZAHLEN)
    ernaehrung = abschnitt(profil, "ernaehrung")

    mahlzeiten = ohne_kcal = ohne_protein = geschaetzt = abweichungen = 0
    kcal = protein = Decimal(0)
    for eintrag in liste(daten, "essenLog"):
        if not isinstance(eintrag, dict) or als_datum(eintrag.get("datum")) != datum:
            continue
        if eintrag.get("art") == "abweichung":
            abweichungen += 1
            continue
        if eintrag.get("art") != "mahlzeit":
            continue
        mahlzeiten += 1
        k = als_dezimal(eintrag.get("kcal"))
        if k is None or k < 0:
            ohne_kcal += 1
        else:
            kcal += k
        p = als_dezimal(eintrag.get("proteinG"))
        if p is None or p < 0:
            ohne_protein += 1
        else:
            protein += p
        if eintrag.get("quelle") == "geschätzt":
            geschaetzt += 1

    log_modus = ernaehrung.get("logModus") if ernaehrung.get("logModus") in ("schlank", "voll") else "schlank"
    hinweise = []
    if log_modus == "schlank":
        hinweise.append("Log-Modus schlank: die Summe umfasst nur die erfassten Mahlzeiten, nicht den ganzen Tag.")
    if ohne_kcal or ohne_protein:
        hinweise.append(f"{ohne_kcal} Mahlzeit(en) ohne kcal, {ohne_protein} ohne Protein: Summe unvollständig.")
    # dieselbe Grenze wie plan-summe; während Sperre oder Pause sind Ziel und Untergrenze die Erhaltung.
    grenzen = Grenzen(profil, daten, dt.date.today())
    art, wert, _ = grenzen.am(datum)
    befunde = [grenzen.befund_untergrenze] if grenzen.befund_untergrenze else []
    if grenzen.pause_defekt:
        befunde.append(PAUSE_DEFEKT)
    if art == "erhaltung":
        if wert is None:
            befunde.append("ernaehrung.erhaltungKcalSchaetzung fehlt; an diesem Tag gilt die Erhaltung. "
                           "Erhaltung schätzen und eintragen.")
        ziel = untergrenze = wert
        hinweise.append("An diesem Tag gilt die Erhaltung (Defizitsperre oder Erhaltungspause).")
    else:
        ziel_unklar = ziel_befund(profil, grenzen)
        if ziel_unklar:
            befunde.append(ziel_unklar)
        ziel = None if ziel_unklar else als_dezimal(ernaehrung.get("zielKcal"))
        untergrenze = grenzen.profil_untergrenze
    ergebnis = {
        "datum": datum.isoformat(),
        "logModus": log_modus,
        "mahlzeiten": mahlzeiten,
        "abweichungen": abweichungen,
        "kcal": kcal,
        "proteinG": protein,
        "ohneKcal": ohne_kcal,
        "ohneProtein": ohne_protein,
        "geschaetzt": geschaetzt,
        "grenzeArt": art,
        "zielKcal": ziel,
        "proteinZielG": als_dezimal(protein_ziel(profil)),
        "untergrenzeKcal": untergrenze,
        "hinweis": " ".join(hinweise) if hinweise else None,
        "befunde": befunde,
    }
    print(json_text(ergebnis))
    return 1 if befunde else 0


# ---------------------------------------------------------------- main

def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    decimal.getcontext().prec = 800  # genug Stellen für jede endliche JSON-Zahl
    gemeinsam = argparse.ArgumentParser(add_help=False)
    gemeinsam.add_argument("--ordner", default=argparse.SUPPRESS,
                           help="Arbeitsordner mit tracking.json und profile.json (Vorgabe: aktueller Ordner)")
    parser = argparse.ArgumentParser(prog="fitness.py", description="Werkzeug des LutossFitnessAgent",
                                     parents=[gemeinsam])
    unter = parser.add_subparsers(dest="befehl", metavar="{check,lage,plan-summe,tag-summe,uebersicht}")
    p_check = unter.add_parser("check", parents=[gemeinsam], help="tracking.json und profile.json prüfen")
    p_check.add_argument("--heute", help="Stichtag JJJJ-MM-TT statt heute")
    p_lage = unter.add_parser("lage", parents=[gemeinsam], help="Lage als JSON ausgeben")
    p_lage.add_argument("--heute", help="Stichtag JJJJ-MM-TT statt heute")
    p_plan = unter.add_parser("plan-summe", parents=[gemeinsam], help="Essensplan nachrechnen")
    p_plan.add_argument("datei", help="Essensplan-Datei, z. B. essensplan/2026-KW52.md")
    p_plan.add_argument("--untergrenze", help="Untergrenze in kcal über 1.200; kann die Profilgrenze nur anheben")
    p_plan.add_argument("--ab", help="Startwoche: erster Wochentag des Plans, ausgeschrieben, z. B. Mittwoch")
    p_tag = unter.add_parser("tag-summe", parents=[gemeinsam], help="Mahlzeiten eines Tages summieren")
    p_tag.add_argument("--datum", help="Datum JJJJ-MM-TT statt heute")
    p_ueb = unter.add_parser("uebersicht", parents=[gemeinsam],
                             help="uebersicht.html in den Arbeitsordner schreiben")
    p_ueb.add_argument("--heute", help="Stichtag JJJJ-MM-TT statt heute")

    args = parser.parse_args(argv)
    if not args.befehl:
        parser.print_usage(sys.stderr)
        print("Befehl fehlt: check, lage, plan-summe, tag-summe oder uebersicht angeben.", file=sys.stderr)
        return 2
    ordner = Path(getattr(args, "ordner", None) or Path.cwd())
    try:
        if not ordner.is_dir():
            raise Bedienfehler(f"Ordner {ordner} gibt es nicht. --ordner prüfen.")
        if args.befehl == "check":
            return befehl_check(ordner, args.heute)
        if args.befehl == "lage":
            return befehl_lage(ordner, args.heute)
        if args.befehl == "tag-summe":
            return befehl_tag_summe(ordner, args.datum)
        if args.befehl == "uebersicht":
            # Das Modul liegt neben dieser Datei; es nutzt dieses Modul statt einer zweiten Kopie.
            sys.modules.setdefault("fitness", sys.modules[__name__])
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import uebersicht
            return uebersicht.befehl_uebersicht(ordner, args.heute)
        return befehl_plan_summe(ordner, args.datei, args.untergrenze, args.ab)
    except Bedienfehler as fehler:
        print(str(fehler), file=sys.stderr)
        return 2
    except UnicodeEncodeError:  # einzelnes Surrogat in einer Datei
        print("tracking.json oder profile.json enthält ein ungültiges Zeichen (einzelnes Surrogat, \\ud800 bis "
              "\\udfff). Datei reparieren, dann erneut aufrufen.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
