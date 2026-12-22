# Änderungen

Neueste Version oben.

## 0.3.0 (2026-12-22)

**Neue Rolle der KI.** Sie versteht sich als Unterstützung für dich und als Zuarbeit für deine Ärztin oder deinen Arzt.
- Neuer Ablauf `beschwerden`: kurze Rückfragen bei Muskelkater, leichten Zerrungen und kleinen Schmerzen, Tipps mit Quelle, angepasstes Training, späteres Nachfragen, Verlauf im Log.
- Neuer Ablauf `befunde`: Die KI erklärt Blutwerte und ärztliche Befunde mit Quelle, sagt, was sie für Training, Essen und Supplements heißen können, und passt den Plan an, bis der Befund aufgehoben ist. Ärztliche Vorgaben gehen vor, auch befristete. Neue Wiki-Seite `befunde-und-blutwerte.md`.
- Notfallzeichen ergänzt (Druck oder Enge in der Brust, plötzliche einseitige Ausfälle); danach ruht das Training bis zur ärztlichen Klärung, ebenso nach einem Blutdruck über 180/110 mmHg und anderen akuten Werten.
- Bei einer Nierenkrankheit setzt das Kit Proteinziele aus, bis die Praxis sie geklärt hat.
- Vermutungen sind erlaubt, gekennzeichnet und begründet; Fakten und Vermutungen stehen getrennt.
- Zusammenfassung für den Arzttermin auf Wunsch (`vorlagen/arzt-zusammenfassung.md`).
- Neue Wiki-Seite `kleine-beschwerden.md`. Drei Aussagen zu Studien auf den anderen Seiten berichtigt.

**Neue Abläufe**
- Eine abgebrochene Einrichtung geht an derselben Stelle weiter.
- Essensplan für die Folgewoche; der Beginn der Phase und eine laufende Pause bleiben dabei, wie sie sind.
- Trainingsplan später umbauen, ohne den Fortschritt zu verlieren; Rückkehr aus dem Schutz nach ärztlicher Freigabe.

**Schärfere Prüfung**
- `check` prüft jetzt auch `profile.json`, Gewichtssprünge, unbekannte Übungs-ids, doppelte Einheiten, Daten in der Zukunft, Bestwerte und Meilensteine. Ein ungewöhnlicher, aber echter Wert bleibt eintragbar: Die KI fragt nach und setzt `"bestaetigt": true`.
- `plan-summe` meldet Pläne deutlich über dem Ziel und eine fehlende Einkaufsliste.
- Die Übersicht zeigt im Modus ohne Wiegen nur noch geprüfte Angaben und bei einer offenen Beschwerde keinen nächsten Schritt für betroffene Übungen; nach der Entwarnung schlägt sie erst einen leichteren Wiedereinstieg vor.
- Unter 18, in Schwangerschaft und Stillzeit bleibt das Essen ohne Zahlen, bis eine ärztliche Vorgabe vorliegt; das steht jetzt im Profil (`essenOhneZahlen`) und gilt für alle Befehle.

**Einstieg**
- Beispielordner einer erfundenen Person mit Bild der Übersicht, Beispieldialog in der README, Angaben zu Aufwand und Zuschnitt.
- Die KI findet den Python-Befehl selbst; der Weg über das ZIP geht ohne Git; die Frage nach dem Cloud-Ordner kommt auf beiden Wegen.
- Automatische Tests auf GitHub.

**Wenn du schon ein Log hast:** Lass nach dem Wechsel einmal `check` laufen. Neue Befunde sind möglich:
- Ein Einstiegstest mit nur einer Übung zählt nicht mehr als Einheit, sondern als Mini.
- Eine offene Beschwerde braucht in `betrifft` die ausgesetzten Übungen oder `["keine"]`.
- Übungen, die nicht mehr im Plan stehen, gehören in `PLAN.md` in die Zeile `**Frühere ids**`.
- Bei gesperrtem Defizit darf `zielKcal` nicht unter der Erhaltung liegen; die KI setzt das Feld auf `null`.
- In `profile.json` fehlt `gesundheit.befunde` (leere Liste, `[]`) und `gesundheit.essenOhneZahlen`; dort trägt die KI `false` ein, unter 18, in Schwangerschaft oder Stillzeit `true`. Neu sind auch `gesundheit.essenZahlenAb` (`null`) und `gesundheit.proteinzielAusgesetzt` (`false`, bei einer Nierenkrankheit `true`).
- In `PLAN.md` ist der Abschnitt „Was wegen Befunden gilt“ neu; die KI ergänzt ihn beim nächsten Umbau.
- Eigene Warmup-ids beginnen mit `warmup`, und `zaehler.einstiegstest` braucht einen Test mit mindestens zwei Übungen am selben Tag.

## 0.2.2 (2026-12-21)

Erste öffentliche Fassung: acht Abläufe, Werkzeug mit fünf Befehlen, Wiki mit Quellen, Plugin für Claude Code.
