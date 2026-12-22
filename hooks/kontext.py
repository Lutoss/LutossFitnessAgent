#!/usr/bin/env python3
"""SessionStart-Hook des Plugins: gibt dem Agenten die Regeln des Kits mit.

Läuft nur, wenn das Kit als Plugin installiert ist. Ein Arbeitsordner gilt nur als
betreut, wenn tracking.json ein JSON-Objekt mit schemaVersion als Text und gewichtLog
als Liste ist oder profile.json ein Objekt mit gesundheit und ernaehrung als Objekten.
Dann bekommt der Agent die AGENTS.md des Kits als Kontext; in jedem anderen Ordner,
bei kaputter Hook-Eingabe und bei unlesbarer AGENTS.md nur einen Satz, wie das Kit
eingerichtet wird. So landen die Regeln nicht in fremden Projekten.

Gibt nie Inhalte von tracking.json oder profile.json aus. Bei jedem Fehler fällt
der Hook auf den kurzen Hinweis zurück, immer als gültiges JSON mit Exit 0.
Nur Standardbibliothek, Python 3.9+.
"""
import json
import os
import sys
from pathlib import Path

# Zeichen des ganzen Kontexts; darüber nur der Verweis auf die Datei. Claude Code kappt additionalContext bei
# 10.000 Zeichen (code.claude.com/docs/en/hooks); 200 Zeichen Abstand, damit nie mitten in den Regeln Schluss ist.
GRENZE = 9800
MAX_BYTES = 5_000_000    # größere Dateien werden nicht gelesen und gelten nicht als Kit-Datei
# Datei und Typ jedes Merkmals
MERKMALE = {"tracking.json": (("schemaVersion", str), ("gewichtLog", list)),
            "profile.json": (("gesundheit", dict), ("ernaehrung", dict))}


def arbeitsordner():
    """Arbeitsordner aus der Hook-Eingabe (stdin). Leere Eingabe: der aktuelle Ordner.
    Kaputte Eingabe (kein JSON, kein Objekt, cwd kein nichtleerer Text): None."""
    try:
        roh = sys.stdin.read(1_000_000) if sys.stdin and not sys.stdin.isatty() else ""
    except Exception:
        return None
    if not roh.strip():
        return Path(os.getcwd())
    try:
        daten = json.loads(roh)
    except (Exception, RecursionError):
        return None
    if not isinstance(daten, dict):
        return None
    if "cwd" not in daten:
        return Path(os.getcwd())
    cwd = daten["cwd"]
    return Path(cwd) if isinstance(cwd, str) and cwd else None


def ist_kit_datei(pfad: Path, merkmale) -> bool:
    """True nur bei einem JSON-Objekt mit allen Merkmalen im richtigen Typ; jeder Fehler heißt False."""
    try:
        if not pfad.is_file() or pfad.stat().st_size > MAX_BYTES:
            return False
        daten = json.loads(pfad.read_text(encoding="utf-8-sig"))
        return isinstance(daten, dict) and all(isinstance(daten.get(k), typ) for k, typ in merkmale)
    except (Exception, RecursionError):
        return False


def betreut(ordner: Path) -> bool:
    return any(ist_kit_datei(ordner / name, merkmale) for name, merkmale in MERKMALE.items())


def kurzer_hinweis(kit_text: str) -> str:
    return ("Das Plugin fitness-agent ist installiert. In diesem Ordner liegt kein "
            "Fitness-Profil des Kits. Will der Mensch es hier einrichten, lies zuerst "
            f"{kit_text}/AGENTS.md und folge dem Ablauf start. Sonst ist nichts zu tun.")


def kontext(kit: Path, ordner) -> str:
    kit_text = str(kit).replace("\\", "/")
    if ordner is None or not betreut(ordner):
        return kurzer_hinweis(kit_text)
    try:
        regeln = (kit / "AGENTS.md").read_text(encoding="utf-8")
    except Exception:
        return kurzer_hinweis(kit_text)  # unlesbare AGENTS.md
    kopf = (
        "Dieser Ordner wird vom Plugin fitness-agent betreut. "
        f"Kit-Ordner: {kit_text} (dort liegen wiki/, werkzeug/, vorlagen/, skills/). "
        "Die persönlichen Dateien liegen im Arbeitsordner. Das Werkzeug rufst du aus "
        f'dem Arbeitsordner auf: python "{kit_text}/werkzeug/fitness.py" <Befehl>.\n\n'
    )
    text = kopf + "Es gelten die folgenden Regeln des Kits (AGENTS.md):\n\n" + regeln
    return text if len(text) <= GRENZE else kopf + f"Lies {kit_text}/AGENTS.md vollständig, bevor du antwortest."


def ausgeben(text: str) -> None:
    ausgabe = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
    # nur ASCII: gültig unabhängig von der Kodierung der Konsole
    sys.stdout.write(json.dumps(ausgabe, ensure_ascii=True) + "\n")
    sys.stdout.flush()


def main() -> int:
    kit = Path(__file__).resolve().parent.parent
    try:
        text = kontext(kit, arbeitsordner())
    except BaseException:  # auch RecursionError, MemoryError, KeyboardInterrupt: nie ohne Antwort enden
        text = kurzer_hinweis(str(kit).replace("\\", "/"))
    try:
        ausgeben(text)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
