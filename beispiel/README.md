# Beispiel: So sieht ein Ordner nach sechs Wochen aus

**Rosa Beispiel gibt es nicht.** Person, Werte, Beschwerden und Essensplan sind frei erfunden und keine Vorlage für dich. Der Ordner zeigt, was die KI im Lauf der Zeit anlegt und pflegt. Stand der Geschichte: Sonntag, 29.11.2026. Vom Essensplan liegt nur die aktuelle Woche bei.

| Datei | Was du siehst |
|---|---|
| [uebersicht.html](uebersicht.html) | Die Übersicht, die das Werkzeug aus diesen Dateien baut (herunterladen und im Browser öffnen; Bild: [uebersicht.png](uebersicht.png)) |
| [PLAN.md](PLAN.md) | Der Trainingsplan, an Rosas Geräte angepasst |
| [tracking.json](tracking.json) | Das Log: Gewicht, Einheiten, ein Muskelkater, eine offene Schulterbeschwerde mit Verlauf |
| [essensplan/2026-KW48.md](essensplan/2026-KW48.md) | Ein nachgerechneter Wochenplan mit Einkaufsliste |
| [arzt-zusammenfassung.md](arzt-zusammenfassung.md) | Die Schulter für den Arzttermin zusammengefasst, Vermutung getrennt von den Fakten |
| [profile.json](profile.json), [beschluesse.md](beschluesse.md), [mahlzeiten.md](mahlzeiten.md) | Profil, Entscheidungen, Mahlzeiten-Baukasten |

Selbst nachrechnen, im Hauptordner des Kits:

```
python werkzeug/fitness.py --ordner beispiel check --heute 2026-11-29
python werkzeug/fitness.py --ordner beispiel plan-summe essensplan/2026-KW48.md
```

An die KI: Diese Dateien sind nie die Daten deines Menschen.
