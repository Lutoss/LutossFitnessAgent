#!/usr/bin/env python3
"""Werkzeug des LutossFitnessAgent: check, lage, plan-summe, tag-summe, uebersicht.

Spezifikation: Formatbeschreibung des Kits, Abschnitte "Einträge in tracking.json",
"Essensplan-Datei", "Werkzeug", "Festlegungen 0.2" (F1 bis F16) und
"Festlegungen 0.2.1" (G1 bis G10, gehen vor). Nur Standardbibliothek, Python 3.9+.
Exit-Codes: 0 in Ordnung, 1 Befund, 2 Bedienfehler oder Datei fehlt.
"""

import sys

sys.dont_write_bytecode = True  # H8: kein __pycache__ im Kit-Ordner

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
BEWERTUNGEN = ("gern", "neutral", "ungern", None)
STATUS = ("offen", "vorbei")
ARTEN = ("abweichung", "mahlzeit")
PHASEN = ("A", "B")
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
# Zahlenfelder: wenn gesetzt, endliche Zahl über 0 (kg immer); in essenLog ab 0 (G8)
ZAHLFELDER = ("kg", "tailleCm", "kcal", "proteinG", "minuten")
AB_NULL = ("kcal", "proteinG")
# Textfelder (G8): wenn vorhanden, Zeichenkette
TEXTFELDER = ("was", "notiz", "aenderung")


class Bedienfehler(Exception):
    """Fehler, der mit Exit-Code 2 endet."""


# ---------------------------------------------------------------- Hilfen

def json_laden(text):
    """json.loads mit exakten Kommazahlen (H8: Decimal) und allen erwartbaren Fehlern als ValueError
    (G10: lange Zahlen, Rekursion)."""
    try:
        return json.loads(text, parse_float=Decimal)
    except RecursionError:
        raise ValueError("zu tief verschachtelt")


def json_text(daten):
    """JSON-Ausgabe; Decimal erscheint mit genau den geschriebenen Stellen, ohne Exponent (H8)."""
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
    """H7: Text mit mindestens einem Zeichen, das weder Leerraum noch unsichtbar (Kategorie Cf) ist."""
    return isinstance(text, str) and any(not (z.isspace() or unicodedata.category(z) == "Cf") for z in text)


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
    """profile.json oder None, wenn es fehlt. Falsche Typen sind ein Bedienfehler (F7)."""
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
    """H5: verschiedene Übungs-ids, die nichtleerer Text und kein Warmup sind."""
    ids = set()
    for uebung in liste(eintrag, "uebungen"):
        uid = uebung.get("id") if isinstance(uebung, dict) else None
        if isinstance(uid, str) and uid.strip() and not uid.strip().lower().startswith("warmup"):
            ids.add(uid.strip())
    return ids


def zaehlt(eintrag):
    """H5: Test mit mindestens einer, Kurz/Standard/Lang mit mindestens zwei verschiedenen Übungen
    (id nichtleerer Text, kein Warmup)."""
    if not isinstance(eintrag, dict) or eintrag.get("laenge") not in GEZAEHLT:
        return False
    return len(zaehlbare_ids(eintrag)) >= (1 if eintrag.get("laenge") == "Test" else 2)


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


def lies_tracking_fuer_auswertung(ordner):
    daten = lies_json(ordner / "tracking.json", "tracking.json")
    if not isinstance(daten, dict):
        raise Bedienfehler("tracking.json ist kein JSON-Objekt. Erst check ausführen.")
    return daten


def kein_wiegen(profil):
    """G2/G3: alles außer genau false zählt als true; ohne Profil gilt der geschützte Modus."""
    return abschnitt(profil, "gesundheit").get("keinWiegen") is not False


def freigabe_ab(gesundheit, heute):
    """G2, H3, H7: Datum, ab dem eine gültige Freigabe wirkt, sonst None.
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
    """G2: gesperrt bei keinWiegen; sonst wenn defizitGesperrt nicht genau false ist
    und am Stichtag keine gültige Freigabe wirkt."""
    if kein_wiegen(profil):
        return True
    gesundheit = abschnitt(profil, "gesundheit")
    if gesundheit.get("defizitGesperrt") is False:
        return False
    return freigabe_ab(gesundheit, heute) is None


def pausen_lesen(daten):
    """Erhaltungspausen als Liste (von, bis oder None) und ob eine davon defekt ist (H3)."""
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
    """H3: eine Grenze je Datum für plan-summe, tag-summe und uebersicht.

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


# ---------------------------------------------------------------- check

def vorlage_vergleich(vorlage, daten, pfad=""):
    """Pflichtschlüssel und Grundtypen (Objekt, Liste) aus der Vorlage."""
    befunde = []
    for schluessel, wert in vorlage.items():
        name = f"{pfad}.{schluessel}" if pfad else schluessel
        if schluessel not in daten:
            befunde.append(f"Schlüssel fehlt: {name}. Aus vorlagen/tracking.json übernehmen.")
            continue
        if isinstance(wert, dict):
            if not isinstance(daten[schluessel], dict):
                befunde.append(f"{name} ist kein Objekt. Form aus vorlagen/tracking.json übernehmen.")
            elif wert:
                befunde.extend(vorlage_vergleich(wert, daten[schluessel], name))
        elif isinstance(wert, list) and not isinstance(daten[schluessel], list):
            befunde.append(f"{name} ist keine Liste. Form aus vorlagen/tracking.json übernehmen.")
    return befunde


def pruefe_basis(befunde, ort, laenge, basis):
    if laenge not in LAENGEN:
        befunde.append(f"{ort}: laenge hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(LAENGEN)}.")
        return
    if laenge in OHNE_BASIS:
        if basis is not None:
            befunde.append(f"{ort}: basis muss bei Test und Mini null sein.")
    elif basis not in PHASEN:
        befunde.append(f"{ort}: basis muss bei Kurz, Standard und Lang A oder B sein.")


def pruefe_uebungsliste(befunde, ort, uebungen, textfelder):
    for i, uebung in enumerate(uebungen):
        if not isinstance(uebung, dict):
            befunde.append(f"{ort}.uebungen[{i}]: kein Objekt.")
            continue
        for feld in ("id",) + textfelder:
            if feld not in uebung:
                befunde.append(f"{ort}.uebungen[{i}]: Pflichtfeld {feld} fehlt.")
            elif feld == "id" and not sichtbar(uebung[feld]):
                befunde.append(f"{ort}.uebungen[{i}]: id muss nichtleerer Text sein.")
            elif feld != "id" and not isinstance(uebung[feld], str):
                befunde.append(f"{ort}.uebungen[{i}]: {feld} muss Text sein.")


def pruefe_eintrag(befunde, log, ort, eintrag):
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
            # 0 ist ein gültiger Wert (Wasser, Saft); unbekannt bleibt null (G8).
            if not endlich(wert) or wert < 0:
                befunde.append(f"{ort}: {feld} muss eine Zahl ab 0 sein (keine Zeichenkette, kein NaN).")
        elif not endlich(wert) or wert <= 0:
            befunde.append(f"{ort}: {feld} muss eine Zahl über 0 sein (keine Zeichenkette, kein NaN).")
    if log == "trainingLog":
        pruefe_basis(befunde, ort, eintrag.get("laenge"), eintrag.get("basis"))
        if "uebungen" in eintrag:
            if not isinstance(eintrag["uebungen"], list):
                befunde.append(f"{ort}: uebungen ist keine Liste.")
            else:
                pruefe_uebungsliste(befunde, ort, eintrag["uebungen"], ("stufe", "ergebnis"))
                laenge = eintrag.get("laenge")
                if laenge in GEZAEHLT and not zaehlt(eintrag):
                    if laenge == "Test":
                        befunde.append(f"{ort}: Test braucht mindestens eine Übung (id nichtleerer Text, "
                                       "kein Warmup).")
                    else:
                        befunde.append(f"{ort}: gezählte Einheit braucht mindestens zwei verschiedene Übungen "
                                       "(id nichtleerer Text, kein Warmup); sonst als Mini loggen.")
    elif log == "essenLog":
        if "art" in eintrag and eintrag["art"] not in ARTEN:
            befunde.append(f"{ort}: art hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(ARTEN)}.")
    elif log == "beschwerdeLog":
        if "status" in eintrag and eintrag["status"] not in STATUS:
            befunde.append(f"{ort}: status hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(STATUS)}.")
        if "betrifft" in eintrag and not isinstance(eintrag["betrifft"], list):
            befunde.append(f"{ort}: betrifft ist keine Liste.")
        vorbei = eintrag.get("vorbeiAm")
        if vorbei is not None and als_datum(vorbei) is None:
            befunde.append(f"{ort}: vorbeiAm ist weder null noch ein gültiges Datum.")
        elif vorbei is not None and als_datum(eintrag.get("datum")) and als_datum(vorbei) < als_datum(eintrag["datum"]):
            befunde.append(f"{ort}: vorbeiAm liegt vor datum.")
    elif log == "laborLog":
        for feld, null_erlaubt in (("wert", False), ("einheit", True), ("referenz", True)):
            if feld in eintrag and not (isinstance(eintrag[feld], str) or (null_erlaubt and eintrag[feld] is None)):
                befunde.append(f"{ort}: {feld} muss Text sein.")
        ergebnis = eintrag.get("ergebnis")
        if "ergebnis" in eintrag and not (isinstance(ergebnis, str) or endlich(ergebnis)):
            befunde.append(f"{ort}: ergebnis muss Text oder Zahl sein.")


def pruefe_logs(befunde, daten, logs):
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
                if log == "gewichtLog":
                    if datum in gesehen:
                        befunde.append(f"{ort}: zweiter Eintrag für dieses Datum. Je Datum ein Wert; "
                                       "eine Korrektur ersetzt den ersten Eintrag.")
                    gesehen.add(datum)
            pruefe_eintrag(befunde, log, ort, eintrag)


def pruefe_offene_ansage(befunde, ansage):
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
            pruefe_uebungsliste(befunde, "offeneAnsage", uebungen, ("stufe", "soll"))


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


def pruefe_zaehler(befunde, zaehler, training):
    if not isinstance(zaehler, dict):
        return
    for feld in ("planStart", "einstiegstest"):
        if zaehler.get(feld) is not None and als_datum(zaehler.get(feld)) is None:
            befunde.append(f"zaehler.{feld} ist weder null noch ein gültiges Datum.")
    if "gezaehlteEinheiten" not in zaehler:
        return
    stand = zaehler["gezaehlteEinheiten"]
    if isinstance(stand, bool) or not isinstance(stand, int):
        befunde.append("zaehler.gezaehlteEinheiten ist keine ganze Zahl.")
        return
    soll = len(gezaehlte_eintraege(training, ab=als_datum(zaehler.get("planStart"))))
    if stand != soll:
        befunde.append(
            f"zaehler.gezaehlteEinheiten stimmt nicht mit trainingLog überein: laut Log {soll}. Zähler korrigieren."
        )


def befehl_check(ordner):
    vorlage = lies_json(VORLAGEN / "tracking.json", "vorlagen/tracking.json")
    pfad = ordner / "tracking.json"
    if not pfad.is_file():
        raise Bedienfehler(f"tracking.json fehlt in {ordner}. Vorlage aus vorlagen/ kopieren oder --ordner angeben.")
    lies_profil(ordner)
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

    befunde = vorlage_vergleich(vorlage, daten)
    logs = [k for k, v in daten.items() if k.endswith("Log") and isinstance(v, list)]
    pruefe_logs(befunde, daten, logs)
    letzte = daten.get("lastUpdated")
    if letzte is not None and als_datum(letzte) is None:
        befunde.append("lastUpdated ist weder null noch ein gültiges Datum JJJJ-MM-TT.")
    elif any(daten[log] for log in logs) and letzte is None:
        befunde.append("lastUpdated ist nicht gesetzt, obwohl Logs Einträge haben.")
    if "naechsteBasis" in daten and daten["naechsteBasis"] not in PHASEN:
        befunde.append(f"naechsteBasis hat keinen erlaubten Wert. Erlaubt: {erlaubt_text(PHASEN)}.")
    uebungen = daten.get("uebungen")
    if isinstance(uebungen, dict):
        for uid, uebung in uebungen.items():
            if not isinstance(uebung, dict):
                befunde.append(f"uebungen.{uid}: kein Objekt.")
                continue
            if uebung.get("bewertung") not in BEWERTUNGEN:
                befunde.append(f"uebungen.{uid}: bewertung hat keinen erlaubten Wert. "
                               f"Erlaubt: {erlaubt_text(BEWERTUNGEN)}.")
            if "stufe" in uebung and not isinstance(uebung["stufe"], str):
                befunde.append(f"uebungen.{uid}: stufe muss Text sein.")
            for feld in ("letztesErgebnis", "naechsterSchritt", "notiz", "bereich"):
                if uebung.get(feld) is not None and not isinstance(uebung[feld], str):
                    befunde.append(f"uebungen.{uid}: {feld} muss Text oder null sein.")
            if uebung.get("letztesDatum") is not None and als_datum(uebung["letztesDatum"]) is None:
                befunde.append(f"uebungen.{uid}: letztesDatum ist weder null noch ein gültiges Datum.")
    if "notiz" in daten and not isinstance(daten["notiz"], str):
        befunde.append("notiz muss Text sein.")
    pruefe_offene_ansage(befunde, daten.get("offeneAnsage"))
    pruefe_phase(befunde, daten.get("phase"))
    pruefe_zaehler(befunde, daten.get("zaehler"), liste(daten, "trainingLog"))

    if befunde:
        for befund in befunde:
            print(befund)
        return 1
    anzahl = ", ".join(f"{log} {len(daten[log])}" for log in logs)
    print(f"tracking.json in Ordnung ({anzahl})")
    return 0


# ---------------------------------------------------------------- lage

def gewichte_je_tag(gewicht_log, bis):
    """Erster gültiger Eintrag je Tag bis einschließlich bis (F6): {datum: kg}."""
    je_tag = {}
    for eintrag in gewicht_log:
        if not isinstance(eintrag, dict):
            continue
        datum = als_datum(eintrag.get("datum"))
        kg = eintrag.get("kg")
        if datum is None or datum > bis or datum in je_tag or not endlich(kg) or kg <= 0:
            continue
        je_tag[datum] = float(kg)  # endlich() stellt sicher, dass float(kg) endlich ist
    return je_tag


def schnitt(je_tag, von, bis):
    werte = [kg for datum, kg in je_tag.items() if von <= datum <= bis]
    if len(werte) < 3:
        return None, len(werte)
    try:
        mittel = math.fsum(werte) / len(werte)
    except OverflowError:  # H8: extreme Werte wie 1e308
        return None, len(werte)
    return (round(mittel, 2) if math.isfinite(mittel) else None), len(werte)


def kw_name(montag):
    jahr, woche = montag.isocalendar()[0], montag.isocalendar()[1]
    return f"{jahr}-KW{woche:02d}"


def phase_am(phase, heute):
    """G7: B, sobald phase.B.start gültig und nicht nach dem Stichtag ist, sonst A."""
    teil_b = phase.get("B") if isinstance(phase, dict) else None
    start_b = als_datum(teil_b.get("start")) if isinstance(teil_b, dict) else None
    return "B" if start_b is not None and start_b <= heute else "A"


def pause_am(daten, heute):
    return any(von <= heute and (bis is None or bis >= heute) for von, bis in erhaltungspausen(daten))


def befehl_lage(ordner, heute_text):
    heute = datum_argument(heute_text, "--heute")
    daten = lies_tracking_fuer_auswertung(ordner)
    ergebnis = lage_berechnen(daten, lies_profil(ordner), heute)
    print(json.dumps(ergebnis, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


def lage_berechnen(daten, profil, heute):
    """Lage zum Stichtag (F8, G3, G7); auch Grundlage von uebersicht."""
    alltag = abschnitt(profil, "alltag")
    mindestziel = alltag.get("mindestEinheitenProWoche")
    if isinstance(mindestziel, bool) or not isinstance(mindestziel, int) or not 0 <= mindestziel <= 14:
        mindestziel = 2  # fehlt oder unplausibel: Vorgabe aus der Formatbeschreibung
    ohne_wiegen = kein_wiegen(profil)

    training = liste(daten, "trainingLog")
    bisher = gezaehlte_eintraege(training, bis=heute)
    letzte = max(bisher) if bisher else None
    montag = heute - dt.timedelta(days=heute.weekday())

    je_tag = {} if ohne_wiegen else gewichte_je_tag(liste(daten, "gewichtLog"), heute)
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

    tempo = round(schnitt_jetzt * 0.01, 2) if schnitt_jetzt is not None else None
    ansage = daten.get("offeneAnsage")
    ansage_datum = als_datum(ansage.get("datum")) if isinstance(ansage, dict) else None
    return {
        "heute": heute.isoformat(),
        "keinWiegen": ohne_wiegen,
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
        "einheitenProWoche": einheiten_pro_woche,
        "einheitenInDenLetzten28Tagen": len(gezaehlte_eintraege(training, ab=heute - dt.timedelta(days=27), bis=heute)),
        "offeneAnsageVom": ansage_datum.isoformat() if ansage_datum and ansage_datum <= heute else None,
        "phase": phase_am(daten.get("phase"), heute),
        "erhaltungspause": pause_am(daten, heute),
    }


# ---------------------------------------------------------------- Zahlen und Untergrenze

RE_GRUPPIERT = re.compile(r"(\d{1,3}(?:[.\u00a0\u202f]\d{3})+)(?:,(\d+))?")
RE_EINFACH = re.compile(r"(\d+)(?:,(\d+))?")
RE_DEZIMALPUNKT = re.compile(r"(\d+)\.(\d{1,2}|\d{4,})")
RECHENZEICHEN = set("*+-/x×X")


def ohne_fett(zelle):
    """Nur ein äußeres, paariges **…** wird entfernt (G4)."""
    zelle = zelle.strip()
    if len(zelle) >= 4 and zelle.startswith("**") and zelle.endswith("**"):
        return zelle[2:-2].strip()
    return zelle


def deutsche_zahl(text):
    """Strenge deutsche Zahl als Decimal (F5, G4, G5). Gibt (wert, fehler) zurück;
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
    """Deutsche Anzeige mit genau den Stellen der Zahl, ohne Rundung (H8: nie über eine Grenze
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
    """H3: Montag und Sonntag der Woche aus dem Dateinamen JJJJ-KWnn.md (2000 bis 2100), sonst None."""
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
    """H2: NFKC, jeder Leerraum (auch geschützt, schmal, breitenlos) zu einem Leerzeichen,
    * und _ entfernt, klein geschrieben."""
    text = unicodedata.normalize("NFKC", zelle)
    text = "".join(" " if z.isspace() or unicodedata.category(z) in ("Cf", "Zs") else z for z in text)
    text = text.replace("*", "").replace("_", "")
    return " ".join(text.split()).lower()


def plan_lesen(text, woche):
    """H1: Plandatei als Positivliste lesen.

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
            # H1 f: Text und Listenzeilen ohne |; sie gehen in keine Rechnung ein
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
    """Befunde zu gesundheit.sperreSeit und gesundheit.trainingsRahmen (G2, G3, G13)."""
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

    # Grenze je Tag (H3): dieselbe Funktion wie tag-summe und uebersicht.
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
    for tag in abschnitte:
        erg = rechne_tag(tag)
        urteile = erg["urteile"]
        freie_gesamt += erg["freie"]
        art, grenze, _ = tag["grenze"]
        name = "Erhaltung" if art == "erhaltung" else "Untergrenze"
        geprueft = erg["zahlfehler"] is False  # Grenze nur bei vollständig lesbaren Zahlen (G5)
        unter = False
        if geprueft:
            if erg["kcal"] <= 0:
                urteile.append("Tag ohne kcal")
            elif erg["kcal_grenze"] < grenze:
                urteile.append(f"unter {name} {deutsch(grenze)} kcal")
                unter = True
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
    # H3: dieselbe Grenze wie plan-summe; während Sperre oder Pause sind Ziel und Untergrenze die Erhaltung.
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
        ziel = als_dezimal(ernaehrung.get("zielKcal"))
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
        "proteinZielG": als_dezimal(ernaehrung.get("proteinG")),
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
    decimal.getcontext().prec = 800  # genug Stellen für jede endliche JSON-Zahl (G10)
    gemeinsam = argparse.ArgumentParser(add_help=False)
    gemeinsam.add_argument("--ordner", default=argparse.SUPPRESS,
                           help="Arbeitsordner mit tracking.json und profile.json (Vorgabe: aktueller Ordner)")
    parser = argparse.ArgumentParser(prog="fitness.py", description="Werkzeug des LutossFitnessAgent",
                                     parents=[gemeinsam])
    unter = parser.add_subparsers(dest="befehl", metavar="{check,lage,plan-summe,tag-summe,uebersicht}")
    unter.add_parser("check", parents=[gemeinsam], help="tracking.json prüfen")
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
            return befehl_check(ordner)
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
    except UnicodeEncodeError:  # H8: einzelnes Surrogat in einer Datei
        print("tracking.json oder profile.json enthält ein ungültiges Zeichen (einzelnes Surrogat, \\ud800 bis "
              "\\udfff). Datei reparieren, dann erneut aufrufen.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
