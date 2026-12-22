# Fragen für den Arzttermin

Die KI füllt diese Liste vor dem Termin gemeinsam mit dir aus: Platzhalter in `{{GROSSBUCHSTABEN}}` ersetzt sie durch deine Angaben, Zeilen, die nicht passen, streicht sie. Zeilen, die mit „(Nicht im Modus ohne Wiegen)“ beginnen, entfallen im Modus ohne Wiegen und Zählen immer; sonst entfernt die KI nur diese Markierung. Die ausgefüllte Fassung legt die KI als `arzt-checkliste.md` im Arbeitsordner an (von Git ausgeschlossen); diese Vorlage bleibt unverändert.

Stand: {{DATUM}}

Zweck: eine Gesprächsliste, damit im Termin nichts untergeht. Welche Werte sinnvoll sind und was die Kasse zahlt, klärst du mit der Praxis; die Diagnose stellt sie. Willst du ihr auch den Verlauf einer Beschwerde oder deine Trainings- und Messwerte zeigen, schreibt die KI dir dazu eine Zusammenfassung (Vorlage `arzt-zusammenfassung.md`). Für das Training muss keiner dieser Werte vorher vorliegen.

## 1. Beim Anruf klären

- Ob der **Gesundheits-Check-up** für dich geht: Er gilt für gesetzlich Versicherte in Deutschland; Altersgrenzen und Abstände bei der Kasse nachsehen. Ob Blutfette und Blutzucker dazugehören, hängt von Alter und Risikoprofil ab.
- Welche weiteren Werte die Praxis für sinnvoll hält, **welche davon Selbstzahler sind und was sie kosten**.
- Ob du **nüchtern** kommen sollst und ob du Präparate am Tag der Blutabnahme weglassen sollst. Das hängt davon ab, was untersucht wird.

## 2. Mitbringen

- Die Etiketten oder Fotos deiner Präparate, dazu wie viel du wirklich nimmst, wie oft und seit wann: {{PRAEPARATE}}
- Impfpass.
- Was in der Familie an Krankheiten bekannt ist (Herz, Diabetes, Schilddrüse): {{FAMILIE}}
- Wann die letzte harte Trainingseinheit war: Leber- und Muskelwerte können nach ungewohnt hartem Krafttraining eine Woche und länger erhöht sein. Letzte harte Einheit: {{LETZTE_HARTE_EINHEIT}}

## 3. Dem Arzt sagen

- Vorhaben: {{VORHABEN}}
- Beschwerden, falls aktuell: {{BESCHWERDEN}}

Je Präparat, das du nimmst, eine Zeile mit der Menge, die du wirklich nimmst. Belege und Grenzwerte: `wiki/supplements.md`.

- **Kreatin** ({{DOSIS_KREATIN}}). Kreatin kann den Kreatinin-Wert erhöhen. Frage: „Wie ordnen Sie meinen Nierenwert damit ein, und ist Cystatin C sinnvoll?“
- **Omega-3** ({{DOSIS_OMEGA3}}). Das BfR empfiehlt höchstens 1,5 g EPA und DHA am Tag aus allen Quellen. Frage: „Passt meine Menge für mich, auch mit Blick auf mein Herz?“
- **Vitamin D** ({{DOSIS_VITAMIN_D}}), gegebenenfalls mit K2. Frage: „Ist eine Messung des Vitamin-D-Spiegels bei meiner Dosis sinnvoll?“
- **Zink, Magnesium, Vitamin B6** ({{DOSIS_ZINK_MAGNESIUM_B6}}). Die europäischen Höchstmengen sind 25 mg Zink und 12 mg B6 (jeweils Essen und Präparat zusammen) und 250 mg Magnesium; diese Grenze gilt für leicht lösliche Magnesiumsalze und Magnesiumoxid in Präparaten, angereicherten Lebensmitteln und Wasser, deshalb das Etikett mit der Magnesiumform mitbringen. Frage: „Wie sehen Sie diese Dosis, und sollte man Zink und Kupfer messen?“
- {{WEITERES_PRAEPARAT}}

## 4. Werte, nach denen du fragen kannst

Nicht alle gehören zum Check-up. Frag, welche die Praxis bei dir für sinnvoll hält.

| Wert | Anlass bei dir |
|---|---|
| Blutzucker (nüchtern, HbA1c) und Blutfette | {{ANLASS}} |
| Leberwerte (GOT, GPT, GGT) | {{ANLASS}} |
| Nierenwerte (Kreatinin, eGFR, ggf. Cystatin C) | {{ANLASS}} |
| Blutbild, Ferritin, Vitamin B12, Folsäure | Ausgangslage |
| TSH | {{ANLASS}} |
| Zink, ggf. Kupfer; Vitamin D (25-OH) | {{ANLASS}} |
| Blutdruck und Ruhepuls | Grundlage |
| Urinstatus | {{ANLASS}} |

## 5. Ansprechen, wenn Zeit ist

- {{WEITERE_FRAGEN}}

## 6. Selbsttests

Für diesen Zweck ist die Praxis die bessere Wahl: Sie wählt die passenden Werte aus, nimmt das Blut standardisiert ab und bespricht den Befund mit dir. Bluttests zum Bestellen können je nach Wert und Verfahren brauchbar sein; ob jemand den Befund mit dir bespricht, hängt vom Angebot ab, und die Auswahl der Werte bliebe bei dir. Was du selbst sinnvoll messen kannst:

- Blutdruck und Ruhepuls, falls ein Gerät im Haus ist.
- (Nicht im Modus ohne Wiegen) Gewicht morgens und Taille einmal im Monat.

## 7. Danach

Den Befund mitnehmen (Ausdruck oder PDF) und der KI die Werte sagen. Sie trägt sie ein, erklärt sie dir, sagt, was sie fürs Training, Essen und deine Supplements heißen können und was sie nicht weiß, und schlägt Änderungen am Plan vor. Was die Praxis sagt, geht vor.
