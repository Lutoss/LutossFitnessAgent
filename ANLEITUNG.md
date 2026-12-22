# Abnehmen mit einer KI als Trainer

Diese Anleitung erklärt, wie das Kit gedacht ist und auf welchen Lehren es beruht. Sie verspricht kein Ergebnis: Die Lehren unten stammen aus einem einzelnen Projekt und sind keine Studie.

## Was die KI hier für dich tut

- Sie **merkt sich alles in Dateien**: dein Ziel, deinen Plan, jede Einheit, jedes Gewicht. Jede neue Unterhaltung beginnt bei ihr leer; die Dateien in diesem Ordner sind ihr Gedächtnis.
- Sie **sagt dir, was heute dran ist**, passend zu deiner Zeit, deinen Geräten und dem, was zuletzt lief.
- Sie **rechnet**: Trend statt Tageswert, Essensplan aus Zutaten, Einkaufsliste.
- Sie **sucht**: Ausführung einer Übung, Quellen zu einer Frage, Angebote der Märkte in deiner Nähe.
- Sie **hilft bei kleinen Beschwerden**: Bei Muskelkater, einer leichten Zerrung oder einem Ziehen fragt sie kurz nach, gibt Tipps, passt das Training an und fragt ein paar Tage später nach. Eine Vermutung sagt sie als Vermutung und mit Gründen.
- Sie **arbeitet deiner Ärztin oder deinem Arzt zu**: Sie sammelt den Verlauf mit Daten, deine Fragen, Trainings- und Messwerte und fasst sie auf Wunsch auf höchstens zwei Seiten zusammen. Die Datei bekommst nur du.
- Sie **widerspricht dir nicht aus Prinzip, aber sie bremst**, wenn du unter deine Untergrenze willst oder schneller abnehmen willst als vereinbart.

Trainieren musst du selbst, Diagnose und Behandlung bleiben bei der Arztpraxis, und die KI irrt sich auch einmal. Deshalb rechnet in diesem Kit ein kleines Programm nach, und im Wiki trägt jede Aussagezeile eine Quelle.

## Das Prinzip

1. **Fett geht über die Bilanz von Wochen weg, nicht an einer bestimmten Stelle.** Das Essen ist der Haupthebel; Krafttraining sorgt dafür, dass dabei Muskeln bleiben. Quellen: [wiki/fettabbau-und-protein.md](wiki/fettabbau-und-protein.md), [wiki/bauchmuskeln.md](wiki/bauchmuskeln.md).
2. **Der Plan muss deine schlechteste Woche überleben.** Lieber zwei kurze Einheiten, die stattfinden, als vier lange, die nach einem Monat einschlafen.
3. **Bewertet wird der Sieben-Tage-Schnitt**, nie die Zahl eines einzelnen Morgens.
4. **Erst messen, dann kürzen.** Du isst zuerst wie gewohnt und wiegst dich täglich. Aus diesem Ausgangswert entstehen die Mengen des Essensplans. Belastet dich das Wiegen oder hattest du eine Essstörung, gilt der Modus ohne Wiegen und Zählen: kein Wiegen, keine Zahlen, Essen als Ideen.
5. **Du entscheidest.** Ziel, Tempo, Untergrenze und jede Änderung am Plan sind deine Entscheidungen; die KI schlägt vor und rechnet vor. Was du entscheidest, steht mit Datum und Grund in `beschluesse.md`.

## So sieht eine Woche aus

| Du schreibst | Die KI |
|---|---|
| `88,4` (morgens) | trägt das Gewicht ein; den Sieben-Tage-Schnitt nennt sie ab drei Werten in sieben Tagen, einen Trend erst, wenn auch die sieben Tage davor einen Schnitt haben |
| `Training, 30 Minuten` | gibt die Einheit: Ablauf, Übungen, feste Zahlen, Pausen |
| `alles geschafft, Liegestütze waren zäh` | loggt, sagt den Stand der Woche und was nächstes Mal schwerer wird |
| `hilfe` an einer Übung | schickt das Video zur Übung und sagt, welche Variante darin die angesagte ist, oder dass das noch offen ist |
| `Plan für nächste Woche` | baut Essensplan und Einkaufsliste, rechnet jeden Tag nach |
| `Angebote` | sucht, was von deiner Liste diese Woche wo günstig ist |
| `statt Reis gab es Pizza` | hält die Abweichung fest, ohne Vortrag |
| `Muskelkater in den Beinen, 3 von 10` | fragt kurz nach, gibt Tipps, lässt die betroffenen Übungen ruhen und fragt zwei Tage später nach |
| `Meine Blutwerte: Ferritin 18 µg/l, Referenz 30 bis 300` | trägt sie ein, erklärt sie mit Quelle, sagt, was sie für Training und Essen heißen können, und was in die Praxis gehört |
| `Ich habe Freitag einen Arzttermin` | stellt deine Fragen zusammen und auf Wunsch eine Zusammenfassung des Verlaufs |
| `Wochencheck` | Einheiten, Trend, Steigerungen, nächster Fokus |

Mehr musst du dir nicht merken. Du darfst alles in eigenen Worten sagen oder diktieren.

## Lehren, auf denen das Kit beruht

Jede Lehre nennt, worauf sie sich stützt: **Erfahrung** (aus der Arbeit mit dem System, kein Beleg aus einer Studie), **Quelle** (steht mit Beleg im Wiki), **Praxis** (Regel des Kits, deren Wirkung nicht nachgewiesen ist).

1. **Pläne scheitern an der Dosis, nicht an den Übungen.** Das Kit setzt deshalb auf ein kleines Mindestziel (Vorgabe: zwei Einheiten pro Woche, in der ersten Sitzung anpassbar) und Längen von 15, 30 oder 45 Minuten. *Erfahrung*
2. **Feste Trainingstage halten selten, freie Wahl ohne Untergrenze läuft auf null.** Daher: Training auf Zuruf, aber die KI nennt bei jedem Kontakt, wie viele Tage die letzte Einheit her ist. *Erfahrung*
3. **Ein volles Ernährungstagebuch schläft ein.** Das Kit loggt im Standard nur Abweichungen vom Essensplan und das Morgengewicht; das volle Tagebuch gibt es auf Wunsch. *Erfahrung*
4. **Ohne Wiegen gibt es keinen Trend.** Eine nackte Zahl am Morgen genügt. *Erfahrung*
5. **Die KI verrechnet sich.** Summen, die eine KI im Kopf bildet, passen nicht verlässlich zu ihren Zutaten; so rutschen Tage unbemerkt unter die Untergrenze. Jeder Plan läuft deshalb durch `werkzeug/fitness.py plan-summe`. *Erfahrung*
6. **Empfehlungen der KI gegen Primärquellen prüfen.** Das Wiki nimmt deshalb nur Aussagen mit gelesener Quelle auf und sagt, wie sicher jede ist. *Erfahrung*
7. **Planen fühlt sich wie Fortschritt an und ist keiner.** Die erste Sitzung mit dem Kit ist deshalb kurz und endet mit zwei Aufgaben: Einstiegstest und morgens wiegen (im Modus ohne Wiegen nur der Einstiegstest). *Erfahrung*
8. **Die Genauigkeit der Rückmeldungen sinkt von selbst.** Das Kit braucht nicht mehr als „alles geschafft“ und Abweichungen in Stichworten. *Erfahrung*
9. **Eine Ansage muss den Ablauf erklären.** Eine Liste von Übungsnamen lässt offen, ob es ein Zirkel ist und wie oft jede Übung dran ist. Jede Ansage beginnt deshalb mit zwei Sätzen zum Ablauf und nennt feste Zahlen statt Spannen. *Erfahrung*
10. **Meilensteine mit Datum verfallen.** Meilensteine stehen ohne Datum im Plan, und Belohnungen hängen an Verhalten (zum Beispiel ein neues Gerät nach acht Einheiten in vier Wochen). *Erfahrung*
11. **Die Geräteliste stimmt nur, wenn du nachsiehst.** Die erste Sitzung fragt deshalb nach dem, was wirklich da ist. *Erfahrung*
12. **Eine einzige Log-Datei, und die wird geprüft.** Es gilt: lesen, prüfen, einordnen, schreiben, prüfen. Schreiben tut die KI; `werkzeug/fitness.py check` prüft die Datei danach, schreibt und sichert aber selbst nichts. *Erfahrung*
13. **Nach einer Pause leichter einsteigen, nicht aufholen.** Eine ausgefallene Woche kostet über Monate wenig ([wiki/training-grundlagen.md](wiki/training-grundlagen.md)); nach mehr als zwei Wochen beginnt die nächste Einheit eine Stufe leichter. *Quelle und Praxis*
14. **Werte vom Arzt schlagen Selbsttests und Vermutungen.** Die KI hält Beschwerden, Blutwerte und Befunde fest, sagt, was sie vermutet und was unklar ist, passt den Plan an und bereitet den Termin vor. Was die Praxis sagt, geht ihrer Vermutung vor. Je mehr du ihr dazu sagst, desto besser passt der Plan; jede Angabe ist freiwillig. *Praxis*

Ob das System in dieser Form über Monate trägt, ist nicht belegt.

## Tipps für den Umgang mit der KI

- **Beschreib deinen echten Alltag**, nicht den, den du gern hättest: wann du isst, was dazwischenkommt, was beim letzten Versuch schiefging.
- **Lass dir vorrechnen.** Frag bei jeder Zahl, woher sie kommt: gemessen, vom Etikett, geschätzt.
- **Fotografier Etiketten**, statt Nährwerte zu schätzen.
- **Sag, was dich nervt.** Eine Übung, die du nicht magst, wird ersetzt, wenn der Plan eine Alternative hat.
- **Melde dich auch nach einer Pause.** Die KI nennt den Stand in einem Satz und macht weiter.
- **Sag früh, wenn etwas zwickt**, und gern mit einer Zahl von 0 bis 10. Daraus entsteht der Verlauf, der in der Praxis hilft.
- **Frag nach der Quelle**, wenn dir etwas seltsam vorkommt.

## Wann es zuerst zur Ärztin oder zum Arzt geht

Wer unter 18 ist, schwanger ist oder stillt, eine Essstörung hat oder hatte, untergewichtig ist oder eine Krankheit hat oder Medikamente nimmt, die Gewicht, Blutzucker oder Herz betreffen, spricht vor einem Kaloriendefizit mit einer Ärztin oder einem Arzt; die KI des Kits baut in diesen Fällen keinen Defizit-Plan, solange keine ärztliche Freigabe ausdrücklich ein Defizit erlaubt, und mit 1.200 kcal am Tag oder weniger plant sie nie, auch nicht mit Freigabe.
