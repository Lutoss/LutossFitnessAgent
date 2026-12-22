"""Befehl uebersicht des LutossFitnessAgent: eine geschlossene HTML-Seite.

Wird von fitness.py geladen und rechnet mit dessen Funktionen. Alles, was aus den
Dateien kommt, wird HTML-maskiert; im Modus ohne Wiegen kommt nur auf die Seite, was
eine Positivliste erlaubt. Keine externen Ressourcen, kein JavaScript.
Alles Datierte wird auf den Stichtag gefiltert. Geschrieben wird nur
uebersicht.html im Arbeitsordner, über eine temporäre Datei daneben.
"""

import datetime as dt
import html
import os
import re
import tempfile
from pathlib import Path

import fitness as F

GEWICHT_TAGE = 84   # zwölf Wochen
EINHEIT_WOCHEN = 8
KG_MAX = 1000.0     # darüber zeichnet das Diagramm nicht
LEER = '<p class="leer">Noch keine Einträge</p>'
PROTEIN_AUSGESETZT = "ausgesetzt, mit der Praxis klären"
OHNE_ZAHLEN = "Essen ohne Zahlen: Ideen für Mahlzeiten auf Zuruf."
RAHMEN_KLAEREN = '<p class="hinweis">Erst den erlaubten Rahmen klären.</p>'
# im Modus ohne Wiegen nur diese Meilensteine, mit festem Text, ohne Bezug zu Gewicht, Maßen oder Essen
NEUTRALE_MEILENSTEINE = {
    "einstiegstest": "Einstiegstest gemacht",
    "achtIn28Tagen": "Acht gezählte Einheiten in 28 Tagen",
    "klimmzug1": "Erster freier Klimmzug",
    "klimmzug3": "Drei freie Klimmzüge",
    "klimmzug5": "Fünf freie Klimmzüge",
}
IM_LOG = "steht im Log"
AUSGESETZT = "ausgesetzt bis zur Entwarnung"
RUHT = "ruht"
WEGEN_BEFUND = "fällt wegen eines Befunds aus"
BEGRENZT = "begrenzt wegen eines Befunds, Einzelheiten im Plan"
LEICHTER = "leichter, bis es abgeklungen ist"
WIEDEREINSTIEG = "Wiedereinstieg: leichter oder mit Probesatz"
RAHMEN_GILT = '<p class="hinweis">Es gilt ein Trainingsrahmen: Angesagt wird nur, was hineinpasst.</p>'
ERST_KLAEREN = '<p class="hinweis">Erst klären, welche Übungen wegen einer Beschwerde oder eines Befunds ausfallen.</p>'
ZIEL_UNTER_GRENZE = "Ziel klären: Es liegt unter der Grenze."
ZIEL_OHNE_GRENZE = "Ziel klären: Es fehlt eine gültige Untergrenze."
ARZT_HINWEIS = ("Bei starken, neuen oder anhaltenden Beschwerden hilft die Arztpraxis weiter; eine Zusammenfassung "
                "für den Termin schreibt dir die KI.")

# ---- Positivliste für den Modus ohne Wiegen: Wörter der Stufenleitern in der Planvorlage
STUFEN_WOERTER = set("""
    dead hang hängen stehen scapula pull ups up band klimmzug klimmzüge dickes dickem dickstes dickstem dünnes dünnem
    dünnstes dünnstem mittleres mittlerem negativ freier freie frei einzelwiederholungen kb kettlebell rudern einarmig
    einarmiges mit ohne ablassen langsamer langsam pause oben unten im am an auf der dem den die und oder bis à je
    seite liegestütz liegestütze hände füße knie erhöht normal overhead press drücken goblet squat split reverse lunge
    kniebeuge leicht leichte leichter leichtes schwer schwere schwerer schweres romanian deadlift einbeinig einbeiniger
    swing seitheben face apart aparts bauchlage i y t w hanging leg raise raises becken einrollen gestreckte
    gestreckten beine beinen crunch kniender plank long lever hollow hold dead bug side suitcase carry hammer curl
    trizepsdrücken trizeps probesatz stuhl stange tischkante boden wand stufe unterste rumpf halten armkreisen
    schulterblatt mini sauber saubere knee schnelle dicksten dünnste stark starkes starkem mittel
""".split())
# eine Last steht nur hinter einem Gerät oder einer Übung mit Kettlebell, nie allein
RE_LAST = re.compile(r"(?<![\w,.])(?:Kettlebell|KB|Goblet Squat|Split Squat|Reverse Lunge|Romanian Deadlift|Rudern|"
                     r"Overhead Press|Swing|Hammer Curl|Suitcase Carry) ([0-9]{1,2}) kg(?!\w)")
LAST_MAX = 48
RE_HALTEZEIT = re.compile(r"(?<![\w,.])[0-9]{1,2} (?:s|Sekunden)(?!\w)")
WDH = r"(?:[0-4]?[0-9]|50)"          # Wiederholungen je Satz
SEK = r"(?:[0-2]?[0-9]?[0-9]|300) ?(?:s|Sekunden)"
ZUSATZ = r"(?: (?:à|je) [0-9]{1,2} ?s)?(?: je Seite)?"
# Sätze, Wiederholungen und Sekunden: 3×10, 3 × 8-10, 3×20 s, 3×2 à 5 s, 3×8 je Seite, 10/9/8, 12 Wdh, 45 s
RE_DOSIS = re.compile(
    r"(?<![\w,.×/-])(?:"
    rf"(?:10|[1-9]) ?[×x] ?(?:{SEK}|{WDH}(?:[-–]{WDH})?(?: ?(?:s|Wdh))?){ZUSATZ}"
    rf"|{WDH}(?:/{WDH})+(?: ?(?:s|Wdh))?(?: je Seite)?"
    rf"|{WDH} (?:Wdh|Wiederholungen)(?: je Seite)?"
    rf"|{SEK}(?: je Seite)?"
    r")(?![\w×/-]|[.,][0-9])")


def stufe_erlaubt(text):
    """True, wenn text nur aus Wörtern der Planvorlage, Kettlebell-Gewichten bis 48 kg und Haltezeiten besteht."""
    if any(int(last) > LAST_MAX for last in RE_LAST.findall(text)):
        return False
    rest = RE_HALTEZEIT.sub(" ", RE_LAST.sub(" ", text)).replace("ohne Gewicht", " ")
    return all(wort.lower() in STUFEN_WOERTER for wort in re.split(r"[\s,;:()/+·→–-]+", rest) if wort)


def neutrale_stufe(wert):
    """Modus ohne Wiegen: die Stufe, wenn die Positivliste sie erlaubt, sonst „steht im Log“."""
    if wert is None or wert == "":
        return ""
    return m(wert) if isinstance(wert, str) and stufe_erlaubt(wert) else IM_LOG


def neutrale_dosis(wert):
    """Modus ohne Wiegen: Sätze, Wiederholungen und Sekunden, auch mit einer erlaubten Stufe, sonst „steht im Log“."""
    if wert is None or wert == "":
        return ""
    if not isinstance(wert, str):
        return IM_LOG
    rest, anzahl = RE_DOSIS.subn(" , ", wert)
    return m(wert) if anzahl and stufe_erlaubt(rest) else IM_LOG


def neutraler_name(uid):
    """Fester Name zu einer id der Planvorlage, nie die id selbst."""
    return m(F.UEBUNG_NAMEN.get(uid) or F.WARMUP_NAMEN.get(uid) or "weitere Übung") if isinstance(uid, str) \
        else "weitere Übung"


def aus_liste(wert, erlaubt):
    """wert, wenn er in der festen Liste steht, sonst leer."""
    return m(wert) if isinstance(wert, str) and wert in erlaubt else ""


def m(wert):
    """HTML-maskiert, None wird leer."""
    return "" if wert is None else html.escape(str(wert), quote=True)


def tt_mm(datum):
    return f"{datum.day:02d}.{datum.month:02d}."


def datum_text(roh):
    datum = F.als_datum(roh)
    return tt_mm(datum) + str(datum.year) if datum else m(roh)


def zahl_text(wert):
    if F.endlich(wert) and wert >= 0:
        return F.deutsch(wert)
    return m(wert)


def karte(titel, inhalt):
    return f'<section class="karte"><h2>{titel}</h2>{inhalt}</section>'


def tabelle(koepfe, zeilen):
    kopf = "".join(f"<th>{k}</th>" for k in koepfe)
    return f'<div class="scroll"><table><thead><tr>{kopf}</tr></thead><tbody>{"".join(zeilen)}</tbody></table></div>'


def bis_stichtag(roh, heute):
    """Datum aus roh, wenn es gültig ist und nicht nach dem Stichtag liegt, sonst None."""
    datum = F.als_datum(roh)
    return datum if datum is not None and datum <= heute else None


# ---------------------------------------------------------------- Diagramme

def gewicht_svg(je_tag, heute):
    start = heute - dt.timedelta(days=GEWICHT_TAGE - 1)
    punkte = sorted((d, kg) for d, kg in je_tag.items() if start <= d <= heute)
    if len(punkte) < 3:
        return (f'<p class="leer">Noch zu wenige Gewichtswerte für ein Diagramm '
                f'({len(punkte)} von 3 in den letzten zwölf Wochen).</p>')
    if any(kg >= KG_MAX for _, kg in punkte):
        return '<p class="leer">Gewichtswerte außerhalb des darstellbaren Bereichs; Log prüfen.</p>'
    schnitte = []
    for i in range(GEWICHT_TAGE):
        tag = start + dt.timedelta(days=i)
        wert, _ = F.schnitt(je_tag, tag - dt.timedelta(days=6), tag)
        schnitte.append((tag, wert))
    alle = [kg for _, kg in punkte] + [w for _, w in schnitte if w is not None]
    tief, hoch = min(alle), max(alle)
    rand = max(0.5, (hoch - tief) * 0.1)
    tief, hoch = tief - rand, hoch + rand
    if not hoch - tief > 0:
        return '<p class="leer">Gewichtswerte lassen sich nicht darstellen; Log prüfen.</p>'
    breite, hoehe, li, re, ob, un = 640, 260, 52, 14, 12, 34

    def x(tag):
        return li + (tag - start).days / (GEWICHT_TAGE - 1) * (breite - li - re)

    def y(kg):
        return ob + (hoch - kg) / (hoch - tief) * (hoehe - ob - un)

    teile = [f'<svg viewBox="0 0 {breite} {hoehe}" style="width:100%;height:auto" role="img" '
             f'aria-label="Gewichtsverlauf der letzten zwölf Wochen">']
    for k in range(5):
        wert = tief + (hoch - tief) * k / 4
        yy = y(wert)
        teile.append(f'<line class="raster" x1="{li}" y1="{yy:.1f}" x2="{breite - re}" y2="{yy:.1f}"/>')
        teile.append(f'<text class="achse" x="{li - 6}" y="{yy + 4:.1f}" text-anchor="end">'
                     f'{F.deutsch(round(wert, 1))}</text>')
    for k in range(5):
        tag = start + dt.timedelta(days=round(k * (GEWICHT_TAGE - 1) / 4))
        anker = "start" if k == 0 else ("end" if k == 4 else "middle")
        teile.append(f'<text class="achse" x="{x(tag):.1f}" y="{hoehe - 10}" text-anchor="{anker}">{tt_mm(tag)}</text>')
    teile.append(f'<text class="achse" x="4" y="{hoehe - 10}" text-anchor="start">kg</text>')
    linie = []
    for tag, wert in schnitte + [(None, None)]:
        if wert is not None:
            linie.append(f"{x(tag):.1f},{y(wert):.1f}")
        elif linie:
            teile.append(f'<polyline class="schnitt" points="{" ".join(linie)}"/>')
            linie = []
    for tag, kg in punkte:
        teile.append(f'<circle class="punkt" cx="{x(tag):.1f}" cy="{y(kg):.1f}" r="3.2">'
                     f'<title>{tt_mm(tag)}: {F.deutsch(kg)} kg</title></circle>')
    teile.append("</svg>")
    teile.append('<p class="legende"><span class="marke punktmarke"></span> Tageswert '
                 '<span class="marke linienmarke"></span> Sieben-Tage-Schnitt</p>')
    return "".join(teile)


def einheiten_svg(training, heute, mindestziel):
    montag = heute - dt.timedelta(days=heute.weekday())
    wochen = []
    for k in range(EINHEIT_WOCHEN - 1, -1, -1):
        wo = montag - dt.timedelta(days=7 * k)
        ende = min(wo + dt.timedelta(days=6), heute)
        wochen.append((wo, len(F.gezaehlte_eintraege(training, ab=wo, bis=ende))))
    if not F.gezaehlte_eintraege(training, bis=heute):
        return LEER
    oben = max([n for _, n in wochen] + [mindestziel, 1])
    breite, hoehe, li, re, ob, un = 640, 220, 36, 14, 18, 34
    spalte = (breite - li - re) / EINHEIT_WOCHEN

    def y(n):
        return ob + (oben - n) / oben * (hoehe - ob - un)

    teile = [f'<svg viewBox="0 0 {breite} {hoehe}" style="width:100%;height:auto" role="img" '
             f'aria-label="Gezählte Einheiten je Woche">']
    for n in range(oben + 1):
        teile.append(f'<line class="raster" x1="{li}" y1="{y(n):.1f}" x2="{breite - re}" y2="{y(n):.1f}"/>')
        teile.append(f'<text class="achse" x="{li - 6}" y="{y(n) + 4:.1f}" text-anchor="end">{n}</text>')
    for i, (wo, n) in enumerate(wochen):
        x0 = li + i * spalte + spalte * 0.2
        teile.append(f'<rect class="balken" x="{x0:.1f}" y="{y(n):.1f}" width="{spalte * 0.6:.1f}" '
                     f'height="{y(0) - y(n):.1f}" rx="3"><title>{F.kw_name(wo)}: {n}</title></rect>')
        teile.append(f'<text class="achse" x="{x0 + spalte * 0.3:.1f}" y="{hoehe - 10}" text-anchor="middle">'
                     f'KW {wo.isocalendar()[1]:02d}</text>')
    teile.append(f'<line class="ziel" x1="{li}" y1="{y(mindestziel):.1f}" x2="{breite - re}" '
                 f'y2="{y(mindestziel):.1f}"/>')
    teile.append(f'<text class="zieltext" x="{breite - re}" y="{y(mindestziel) - 5:.1f}" text-anchor="end">'
                 f'Mindestziel {mindestziel}</text>')
    teile.append("</svg>")
    return "".join(teile)


# ---------------------------------------------------------------- Abschnitte

def rueckfrage(lage):
    """Satz zu auffälligen Gewichten, die nicht mitgerechnet sind."""
    anzahl = len(lage["gewichtRueckfrage"] or [])
    if not anzahl:
        return ""
    return (f'<p class="hinweis">{anzahl} {"Gewichtswert wartet" if anzahl == 1 else "Gewichtswerte warten"} auf eine '
            f'Rückfrage und {"ist" if anzahl == 1 else "sind"} nicht eingerechnet.</p>')


def abschnitt_lage(lage):
    tage = lage["tageSeitLetzterEinheit"]
    felder = [("Tage seit der letzten Einheit",
               f'<div class="zahl">{tage}</div>' if tage is not None else LEER),
              ("Einheiten diese Woche",
               f'<div class="zahl">{lage["einheitenDieseWoche"]} von {lage["mindestzielProWoche"]}</div>')]
    if not lage["keinWiegen"]:
        schnitt = lage["siebenTageSchnittKg"]
        felder.append(("Sieben-Tage-Schnitt", (f'<div class="zahl">{F.deutsch(schnitt)} kg</div>' if schnitt is not None
                       else f'<p class="leer">Noch zu wenige Werte ({lage["anzahlWerteSiebenTage"]} von 3)</p>')
                       + rueckfrage(lage)))
    inhalt = "".join(f'<div class="kennzahl"><div class="etikett">{t}</div>{w}</div>' for t, w in felder)
    return karte("Lage", f'<div class="kennzahlen">{inhalt}</div>')


def rahmen_fehlt(profil, heute):
    """Trainingsrahmen nötig (Defizit gesperrt oder keinWiegen) und ohne sichtbaren Text."""
    rahmen = F.abschnitt(profil, "gesundheit").get("trainingsRahmen")
    return not F.sichtbar(rahmen) and F.defizit_gesperrt(profil, heute)


class Aussetzungen:
    """Welche Übungen wegen Beschwerden ausgesetzt sind, leichter laufen oder wieder einsteigen.

    Ist bei einer offenen Beschwerde nicht sicher, welche Übung betroffen ist, sind es alle; eine Übung mit
    unbekannter id gilt als ausgesetzt, sobald überhaupt eine ausfällt."""

    def __init__(self, ordner, daten, profil, heute):
        uebungen, warmup, _ = F.bekannte_ids(ordner)
        self.bekannt = uebungen | warmup
        log = daten.get("beschwerdeLog")
        self.unklar = log is not None and not isinstance(log, list)
        self.ids = set()
        self.leichter = {}   # id: spätestes datum einer offenen Beschwerde, wegen der sie leichter läuft
        self.vorbei = {}     # id: [(datum, vorbeiAm)] nach einer Entwarnung oder dem Ende eines Befunds
        self.meiden, self.begrenzt = set(), set()
        self.staende = daten.get("uebungen") if isinstance(daten.get("uebungen"), dict) else {}
        gesundheit = F.abschnitt(profil, "gesundheit")
        self.unklar |= not isinstance(gesundheit.get("befunde", []), list)
        for befund in F.liste(gesundheit, "befunde"):
            meiden, begrenzt = (befund.get(k) if isinstance(befund, dict) else None for k in ("meiden", "begrenzt"))
            lesbar = all(isinstance(x, list) and all(isinstance(i, str) and i in self.bekannt for i in x)
                         for x in (meiden, begrenzt))
            if F.befund_gilt(befund, heute):
                self.unklar |= not lesbar
                if lesbar:
                    self.meiden |= set(meiden)
                    self.begrenzt |= set(begrenzt)
            elif lesbar and F.als_datum(befund.get("giltBis")) is not None and F.als_datum(befund["giltBis"]) < heute:
                for uid in meiden:
                    self.vorbei.setdefault(uid, []).append(
                        (None, F.als_datum(befund["giltBis"]) + dt.timedelta(days=1)))
        for beschwerde in F.liste(daten, "beschwerdeLog"):
            ids = F.betroffene(beschwerde, self.bekannt)
            if not F.beschwerde_offen(beschwerde, heute):
                beginn = F.als_datum(beschwerde.get("datum"))
                if beginn is None or beginn <= heute:
                    for uid in ids or ():
                        self.vorbei.setdefault(uid, []).append((beginn, F.als_datum(beschwerde["vorbeiAm"])))
                continue
            for uid in F.liste(beschwerde, "leichter"):
                if isinstance(uid, str):
                    beginn = F.als_datum(beschwerde.get("datum")) or heute
                    self.leichter[uid] = max(beginn, self.leichter.get(uid, beginn))
            if ids is None:
                self.unklar = True
            else:
                self.ids |= ids

    def trifft(self, uid, ids):
        """True, wenn ids die Übung nennt oder etwas nennt, während die Übung unbekannt ist."""
        namen = self.namen(uid)
        return bool(namen & ids or ids and not namen & self.bekannt)

    def namen(self, uid):
        """Eine Test-id zählt immer auch als ihre Übung, z. B. gobletSquat als kniebeuge."""
        return {uid, F.TEST_ZU_UEBUNG.get(uid, uid)}

    def faellt_aus(self, uid):
        """Text, wenn die Übung gar nicht läuft, sonst None. Eine ruhende Übung bleibt es auch nach einer Entwarnung."""
        if self.unklar or self.trifft(uid, self.ids):
            return AUSGESETZT
        if self.trifft(uid, self.meiden):
            return WEGEN_BEFUND
        for name in self.namen(uid):
            stand = self.staende.get(name)
            schritt = stand.get("naechsterSchritt") if isinstance(stand, dict) else None
            if isinstance(schritt, str) and re.match(r"\W*ruht\b", schritt, re.IGNORECASE):
                return RUHT
        return None

    def statt_schritt(self, uid, letztes):
        """Text statt des nächsten Schritts oder None; letztes ist das Datum der letzten Ausführung."""
        aus = self.faellt_aus(uid)
        if aus:
            return aus
        namen = self.namen(uid)
        if namen & set(self.leichter):
            return LEICHTER
        if any(letztes is None or letztes < vorbei or letztes == beginn
               for name in namen for beginn, vorbei in self.vorbei.get(name, ())):
            return WIEDEREINSTIEG
        return BEGRENZT if namen & self.begrenzt else None

    def statt_ansage(self, uid, ansage):
        """Text statt Stufe und Soll einer Ansage oder None; eine jüngere Ansage kennt die Beschwerde schon."""
        aus = self.faellt_aus(uid)
        if aus:
            return aus
        namen = self.namen(uid)
        if any(ansage <= self.leichter[name] for name in namen & set(self.leichter)):
            return LEICHTER
        if any(ansage < vorbei for name in namen for _, vorbei in self.vorbei.get(name, ())):
            return WIEDEREINSTIEG
        return BEGRENZT if namen & self.begrenzt else None


def abschnitt_naechste(daten, profil, ausgesetzt, heute, kein_wiegen):
    teile = []
    zaehler = daten.get("zaehler") if isinstance(daten.get("zaehler"), dict) else {}
    if rahmen_fehlt(profil, heute):
        # ohne Rahmen keine Ansage, keine Stufen, Sollwerte oder nächsten Schritte
        return karte("Nächste Basis der Rotation", RAHMEN_KLAEREN)
    if bis_stichtag(zaehler.get("einstiegstest"), heute) is None:
        teile.append('<p class="hinweis">Der Einstiegstest steht noch aus.</p>')
    else:
        basis = daten.get("naechsteBasis")
        if basis in F.PHASEN:
            teile.append(f'<div class="zahl">Basis {m(basis)}</div>')
    ansage = daten.get("offeneAnsage")
    datum = bis_stichtag(ansage.get("datum"), heute) if isinstance(ansage, dict) else None
    if datum:
        kopf = " · ".join(x for x in (aus_liste(ansage.get("laenge"), F.LAENGEN),
                                      aus_liste(ansage.get("basis"), F.PHASEN)) if x)
        teile.append(f'<p>Offene Ansage vom {tt_mm(datum)}{": " + kopf if kopf else ""}</p>')
        if ausgesetzt.unklar:
            teile.append(ERST_KLAEREN)
        zeilen = []
        for u in F.liste(ansage, "uebungen"):
            if not isinstance(u, dict):
                continue
            uid = u.get("id") if isinstance(u.get("id"), str) else None
            name = neutraler_name(uid) if kein_wiegen else m(u.get("id"))
            ersatz = ausgesetzt.statt_ansage(uid, datum)
            if ersatz:
                zeilen.append(f'<tr><td>{name}</td><td colspan="2">{ersatz}</td></tr>')
                continue
            stufe = neutrale_stufe(u.get("stufe")) if kein_wiegen else m(u.get("stufe"))
            soll = neutrale_dosis(u.get("soll")) if kein_wiegen else m(u.get("soll"))
            zeilen.append(f"<tr><td>{name}</td><td>{stufe}</td><td>{soll}</td></tr>")
        if zeilen:
            teile.append(tabelle(("Übung", "Stufe", "Soll"), zeilen))
    return karte("Nächste Basis der Rotation", "".join(teile) or LEER)


def abschnitt_uebungen(daten, profil, ausgesetzt, heute, kein_wiegen):
    if rahmen_fehlt(profil, heute):
        return karte("Übungen", RAHMEN_KLAEREN)
    uebungen = daten.get("uebungen") if isinstance(daten.get("uebungen"), dict) else {}
    zeilen = []
    for uid, u in uebungen.items():
        if not isinstance(u, dict):
            continue
        datum = F.als_datum(u.get("letztesDatum"))
        if datum is not None and datum > heute:
            continue  # Stand nach dem Stichtag erscheint nicht
        if kein_wiegen:
            name, stufe = neutraler_name(uid), neutrale_stufe(u.get("stufe"))
            letzt, schritt = neutrale_dosis(u.get("letztesErgebnis")), neutrale_dosis(u.get("naechsterSchritt"))
        else:
            name, stufe = m(u.get("bereich") or uid), m(u.get("stufe"))
            letzt, schritt = m(u.get("letztesErgebnis")), m(u.get("naechsterSchritt"))
        schritt = ausgesetzt.statt_schritt(uid, datum) or schritt
        if datum is not None:
            letzt += f' <span class="leise">({tt_mm(datum)})</span>'
        zeilen.append(f"<tr><td>{name}</td><td>{stufe}</td><td>{letzt}</td><td>{schritt}</td></tr>")
    if not zeilen:
        return karte("Übungen", LEER)
    rahmen = RAHMEN_GILT if F.sichtbar(F.abschnitt(profil, "gesundheit").get("trainingsRahmen")) else ""
    return karte("Übungen", rahmen + (ERST_KLAEREN if ausgesetzt.unklar else "")
                 + tabelle(("Bereich", "Stufe", "Letztes Ergebnis", "Nächster Schritt"), zeilen))


def abschnitt_essen(ordner, daten, profil, lage, heute):
    if lage["essenOhneZahlen"]:
        return karte("Essen", f"<p>{OHNE_ZAHLEN}</p>")
    ernaehrung = F.abschnitt(profil, "ernaehrung")
    # dieselbe Grenze wie plan-summe und tag-summe; bei Erhaltung sind Ziel und Untergrenze die Erhaltung
    grenzen = F.Grenzen(profil, daten, heute)
    art, grenze, grund = grenzen.am(heute)
    if art == "erhaltung":
        ziel = f"{F.deutsch(grenze)} kcal (Erhaltung)" if grenze is not None else None
        untergrenze = f"{F.deutsch(grenze)} kcal (Erhaltung)" if grenze is not None else None
    else:
        ziel = f'{zahl_text(ernaehrung.get("zielKcal"))} kcal' if ernaehrung.get("zielKcal") is not None else None
        if F.ziel_befund(profil, grenzen):
            ziel = ZIEL_OHNE_GRENZE if grenzen.profil_untergrenze is None else ZIEL_UNTER_GRENZE
        untergrenze = f"{F.deutsch(grenze)} kcal" if grenze is not None else None
    protein = F.protein_ziel(profil)
    if F.abschnitt(profil, "gesundheit").get("proteinzielAusgesetzt") is True:
        protein_text = PROTEIN_AUSGESETZT
    else:
        protein_text = f"{zahl_text(protein)} g" if F.endlich(protein) else None
    werte = [("Phase", m(lage["phase"])), ("Ziel", ziel), ("Protein", protein_text),
             ("Untergrenze", untergrenze)]
    teile = ['<dl class="werte">' + "".join(f"<dt>{t}</dt><dd>{w if w else 'noch nicht festgelegt'}</dd>"
                                            for t, w in werte) + "</dl>"]
    if grund == "sperre":
        teile.append('<p class="hinweis">Defizit gesperrt: geplant wird nur Erhaltung.</p>')
    elif grund == "pause":
        teile.append('<p class="hinweis">Erhaltungspause: geplant wird Erhaltung.</p>')
    kw = F.kw_name(heute - dt.timedelta(days=heute.weekday()))
    plan = Path("essensplan") / f"{kw}.md"
    if (ordner / plan).is_file():
        teile.append(f'<p>Plan dieser Woche: <a href="{m(plan.as_posix())}">{m(plan.as_posix())}</a></p>')
    else:
        teile.append(f'<p class="leise">Für {m(kw)} gibt es noch keine Plandatei.</p>')
    return karte("Essen", "".join(teile))


def neutraler_bestwert(tid, eintrag):
    """Modus ohne Wiegen: Name und Wert nur zu bekannten Tests, nur ganze Wiederholungen und Sekunden."""
    if tid not in F.TEST_NAMEN:
        return "weitere Übung", IM_LOG
    wert, einheit = eintrag.get("wert"), eintrag.get("einheit")
    if einheit not in ("Wdh", "s") or not F.ganze_zahl(0, 50 if einheit == "Wdh" else 300)(wert):
        return m(F.TEST_NAMEN[tid]), IM_LOG
    return m(F.TEST_NAMEN[tid]), f"{wert} {einheit}"


def abschnitt_meilensteine(daten, heute, kein_wiegen):
    teile = []
    punkte = []
    for ms in F.liste(daten, "meilensteine"):
        if isinstance(ms, dict):
            if kein_wiegen:
                # keine Freitexte, nur feste Texte für trainingsbezogene Schlüssel
                text = NEUTRALE_MEILENSTEINE.get(ms.get("id")) if isinstance(ms.get("id"), str) else None
                if text is None:
                    continue
            else:
                text = m(ms.get("ziel") or ms.get("id"))
            erreicht = bis_stichtag(ms.get("erreichtAm"), heute)
            status = f"erreicht am {datum_text(ms.get('erreichtAm'))}" if erreicht else "offen"
            punkte.append(f'<li class="{"erreicht" if erreicht else ""}">{text}'
                          f' <span class="leise">({status})</span></li>')
    if punkte:
        teile.append(f'<h3>Meilensteine</h3><ul>{"".join(punkte)}</ul>')
    bestwerte = daten.get("bestwerte") if isinstance(daten.get("bestwerte"), dict) else {}
    werte = bestwerte.get("werte") if isinstance(bestwerte.get("werte"), dict) else {}
    zeilen = []
    for tid, w in werte.items():
        datum = F.als_datum(w.get("datum")) if isinstance(w, dict) else None
        if not isinstance(w, dict) or (datum is not None and datum > heute):
            continue
        if kein_wiegen:
            name, wert, wann = neutraler_bestwert(tid, w) + (datum_text(w["datum"]) if datum else "",)
        else:
            name, wert = m(tid), f'{zahl_text(w.get("wert"))} {m(w.get("einheit"))}'
            wann = datum_text(w.get("datum"))
        zeilen.append(f"<tr><td>{name}</td><td>{wert}</td><td>{wann}</td></tr>")
    if zeilen:
        teile.append("<h3>Bestwerte</h3>" + tabelle(("Test", "Wert", "Datum"), zeilen))
    return karte("Meilensteine und Bestwerte", "".join(teile) or LEER)


def abschnitt_beschwerden(daten, ausgesetzt, heute, kein_wiegen):
    punkte = []
    for b in F.offene_beschwerden(daten, heute):
        b = b if isinstance(b, dict) else {}
        datum = F.als_datum(b.get("datum"))
        wann = datum_text(b["datum"]) if datum else "ohne gültiges Datum"
        ids = [x for x in F.liste(b, "betrifft") if x != F.KEINE_UEBUNG]
        if ids == [F.ALLE_UEBUNGEN]:
            punkte.append(f'<li><strong>{wann}</strong> Training ruht, bis es ärztlich geklärt ist.</li>')
            continue
        if kein_wiegen:
            # nie mit den Worten aus dem Log
            namen = list(dict.fromkeys(neutraler_name(x) for x in ids))
            punkte.append(f'<li><strong>{wann}</strong>{" " + ", ".join(namen) if namen else ""}</li>')
            continue
        betrifft = ", ".join(m(x) for x in ids)
        punkte.append(f'<li><strong>{wann}</strong> {m(b.get("was"))}'
                      f'{" <span class=leise>(" + betrifft + ")</span>" if betrifft else ""}</li>')
    if not punkte:
        return karte("Offene Beschwerden", ERST_KLAEREN if ausgesetzt.unklar else LEER)
    return karte("Offene Beschwerden", (ERST_KLAEREN if ausgesetzt.unklar else "") + f'<ul>{"".join(punkte)}</ul>'
                 + ("<p>Einzelheiten stehen im Log.</p>" if kein_wiegen else ""))


STIL = """
:root{--bg:#f5f6f8;--karte:#fff;--text:#1c222b;--leise:#5e6773;--linie:#dde1e6;--akzent:#0b7a6b}
@media (prefers-color-scheme:dark){:root{--bg:#13161b;--karte:#1d2229;--text:#e7e9ec;--leise:#9ca5b0;
--linie:#343b45;--akzent:#4cc2ae}}
*{box-sizing:border-box}
html,body{overflow-x:hidden}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,
"Helvetica Neue",Arial,sans-serif;overflow-wrap:anywhere}
main{max-width:860px;margin:0 auto;padding:20px 14px 40px}
h1{font-size:1.5rem;margin:0 0 4px}
h2{font-size:1.05rem;margin:0 0 12px;color:var(--akzent)}
h3{font-size:.95rem;margin:14px 0 6px}
.karte{background:var(--karte);border:1px solid var(--linie);border-radius:12px;padding:16px 18px;margin:0 0 16px;
min-width:0;overflow:hidden}
.kennzahlen{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.etikett{color:var(--leise);font-size:.85rem}
.zahl{font-size:2rem;font-weight:650;line-height:1.2;font-variant-numeric:tabular-nums}
.leer,.leise{color:var(--leise)}
.hinweis{border-left:3px solid var(--akzent);padding-left:10px}
.scroll{overflow-x:auto;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--linie);vertical-align:top;
overflow-wrap:anywhere;word-break:break-word}
th{color:var(--leise);font-weight:600}
dl.werte{display:grid;grid-template-columns:max-content minmax(0,1fr);gap:4px 16px;margin:0 0 8px}
dt{color:var(--leise)}dd{margin:0}
ul{margin:0;padding-left:20px}li.erreicht{color:var(--akzent)}
a{color:var(--akzent)}
svg{display:block;max-width:100%}
svg .raster{stroke:var(--linie);stroke-width:1}
svg .achse{fill:var(--leise);font-size:12px}
svg .punkt{fill:var(--leise);opacity:.75}
svg .schnitt{fill:none;stroke:var(--akzent);stroke-width:2.5;stroke-linejoin:round}
svg .balken{fill:var(--akzent)}
svg .ziel{stroke:var(--text);stroke-width:1.5;stroke-dasharray:6 4}
svg .zieltext{fill:var(--text);font-size:12px}
.legende{color:var(--leise);font-size:.85rem;margin:6px 0 0}
.marke{display:inline-block;vertical-align:middle;margin:0 4px 0 10px}
.punktmarke{width:8px;height:8px;border-radius:50%;background:var(--leise)}
.linienmarke{width:18px;height:3px;background:var(--akzent)}
footer{color:var(--leise);font-size:.85rem;text-align:center;margin-top:8px}
"""


def seite_bauen(ordner, daten, profil, heute):
    lage = F.lage_berechnen(ordner, daten, profil, heute)
    kein_wiegen = lage["keinWiegen"]
    ausgesetzt = Aussetzungen(ordner, daten, profil, heute)
    teile = [abschnitt_lage(lage)]
    if not kein_wiegen:
        je_tag, _ = F.gewichte(profil, F.liste(daten, "gewichtLog"), heute)
        teile.append(karte("Gewicht, letzte zwölf Wochen", gewicht_svg(je_tag, heute) if je_tag
                           else rueckfrage(lage) or LEER))
    teile.append(karte("Einheiten je Woche", einheiten_svg(F.liste(daten, "trainingLog"), heute,
                                                           lage["mindestzielProWoche"])))
    teile.append(abschnitt_naechste(daten, profil, ausgesetzt, heute, kein_wiegen))
    teile.append(abschnitt_uebungen(daten, profil, ausgesetzt, heute, kein_wiegen))
    teile.append(abschnitt_essen(ordner, daten, profil, lage, heute))
    teile.append(abschnitt_meilensteine(daten, heute, kein_wiegen))
    teile.append(abschnitt_beschwerden(daten, ausgesetzt, heute, kein_wiegen))
    stand = m(daten["lastUpdated"]) if F.als_datum(daten.get("lastUpdated")) else "noch nicht gesetzt"
    if heute < dt.date.today():
        stand += " · Rückblick: Stufen, Rotation und Profil zeigen den heutigen Stand, nicht den am Stichtag"
    return ("<!DOCTYPE html>\n<html lang=\"de\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>Übersicht {tt_mm(heute)}{heute.year}</title><style>{STIL}</style></head><body><main>"
            f"<h1>Übersicht</h1><p class=\"leise\">Stichtag {tt_mm(heute)}{heute.year}</p>"
            + "".join(teile)
            + f"<footer>Stand der Daten: {stand} · {ARZT_HINWEIS}</footer></main></body></html>\n")


def befehl_uebersicht(ordner, heute_text):
    heute = F.datum_argument(heute_text, "--heute")
    daten = F.lies_tracking_fuer_auswertung(ordner)
    profil = F.lies_profil(ordner)
    seite = seite_bauen(ordner, daten, profil, heute)
    try:
        inhalt = seite.encode("utf-8")
    except UnicodeEncodeError:  # einzelnes Surrogat, vor dem Schreiben zurückweisen
        raise F.Bedienfehler("tracking.json oder profile.json enthält ein ungültiges Zeichen (einzelnes Surrogat). "
                             "Datei reparieren, dann erneut aufrufen.")
    ziel = ordner / "uebersicht.html"
    temp = None
    try:
        with tempfile.NamedTemporaryFile("wb", dir=ordner, prefix=".uebersicht-", suffix=".tmp",
                                         delete=False) as datei:
            temp = datei.name
            datei.write(inhalt)
        os.replace(temp, ziel)
        temp = None
    except OSError:
        raise F.Bedienfehler(f"{ziel} lässt sich nicht schreiben. Rechte im Arbeitsordner prüfen.")
    finally:
        if temp and os.path.exists(temp):
            try:
                os.unlink(temp)  # nur die eigene Zwischendatei, in jedem Fehlerfall
            except OSError:
                pass
    print(ziel.resolve())
    return 0
