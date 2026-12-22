# Zusammenfassung für den Arzttermin

<!-- Vorlage. Der Ablauf `beschwerden` füllt sie aus dem Log, legt sie als `privat/arzt-zusammenfassung-JJJJ-MM-TT.md` ab, ersetzt jeden {{PLATZHALTER}} (was fehlt, heißt „nicht erfasst“), streicht Zeilen und Abschnitte, die nicht zum Anlass passen, und entfernt diesen Kommentar. „(Nicht im Modus ohne Wiegen)“: in diesem Modus fällt die Zeile weg, sonst nur die Markierung. „(Nur im Modus ohne Wiegen)“ umgekehrt. Höchstens zwei Seiten. -->

**Stand:** {{DATUM}} | **Zeitraum:** {{VON}} bis {{BIS}} | **Person:** {{NAME_UND_ALTER}}

Geschrieben von einem KI-Fitness-Agenten aus dem Log, das er mit dieser Person führt. Alle Werte sind selbst gemessen oder selbst berichtet, wenn nichts anderes dabeisteht.

(Nur im Modus ohne Wiegen) Zahlen zu Gewicht und Essen sind auf Wunsch nicht enthalten.

## 1. Anlass

{{ANLASS_IN_EIN_BIS_ZWEI_SAETZEN}}

## 2. Verlauf der Beschwerde (Angaben der Person)

- **Beginn und Auslöser:** {{BEGINN_UND_AUSLOESER}}
- **Was geholfen hat:** {{GEHOLFEN}}
- **Was es verschlimmert hat:** {{VERSCHLIMMERT}}
- **Warnzeichen, nach denen gefragt wurde:** {{WARNZEICHEN_JA_NEIN}}

| Datum | Stärke 0 bis 10 | Angabe |
|---|---|---|
| {{DATUM_1}} | {{STAERKE_1}} | {{ANGABE_1}} |

## 3. Training im Zeitraum

- **Umfang:** {{EINHEITEN_UND_LAENGE}}
- **Übungen, die die Stelle belasten, mit letzter Last:** {{BETROFFENE_UEBUNGEN}}
- **Letzte Einheit:** {{LETZTE_HARTE_EINHEIT}} (Muskel- und Leberwerte können danach erhöht sein)
- **Seit der Beschwerde ausgesetzt:** {{AUSGESETZT}}

## 4. Messwerte

- (Nicht im Modus ohne Wiegen) **Gewicht, Sieben-Tage-Schnitt:** {{GEWICHT_SCHNITT_UND_TREND}}
- (Nicht im Modus ohne Wiegen) **Taille:** {{TAILLE}}
- (Nicht im Modus ohne Wiegen) **Essen:** {{ESSEN_ZIEL_UND_SEIT_WANN}}
- **Blutdruck und Ruhepuls:** {{BLUTDRUCK_PULS}}
- **Blutwerte mit Datum und Referenzbereich des Labors:** {{BLUTWERTE}}
- **Laufende ärztliche Befunde und Vorgaben, und was im Training deshalb anders ist:** {{BEFUNDE_UND_FOLGEN}}

## 5. Vorgeschichte, Medikamente, Supplements (Angaben der Person)

- **Bekannte Erkrankungen und Verletzungen:** {{VORGESCHICHTE}}
- **Medikamente:** {{MEDIKAMENTE}}
- **Supplements mit Menge und seit wann:** {{SUPPLEMENTS}}

## 6. Vermutungen der KI, ungeprüft

| Vermutung | Was dafür spricht | Was unklar ist |
|---|---|---|
| {{VERMUTUNG}} | {{DAFUER}} | {{UNKLAR}} |

## 7. Fragen an die Praxis

1. {{FRAGE_1}}
