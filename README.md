# polyplanner · Lernphase HS26

Persönlicher Lernplaner für die Prüfungssession Winter 2027 (ETH, Maschinenbau), nach dem Vorbild von polyplanner.ch.

## Funktionen
- **Kalender:** Lernphase in Halbtagen planen, Blöcke abhaken und erklären, was man gemacht hat
- **Fächer:** Prüfungsdaten, Hilfsmittel, Countdown
- **Lernstoff:** pro Fach Themen & Stand, Altklausuren, Übungen, Vorlesung, Zusammenfassungen
- **Stärken & Schwächen:** aus Selbsteinschätzung, Altklausuren und abgehakten Blöcken
- **To-Dos** und **Fokus-Timer**
- **Mini-Claude:** ändert den Planer per Chat (nur als Claude-Artefakt)

## Nutzung
`index.html` im Ordner «Lernphase HS26» öffnen; die PDFs werden relativ verlinkt und liegen nicht im Repo.

## Ordner
- `index.html`: fertiger Planer mit Daten
- `tools/template.html`: Vorlage ohne Daten (`/*SEED*/`, `/*OBER*/`)
- `tools/mockdata.py`, `tools/build.py`: Übungs-Mock-Exams für Macro als PDF erzeugen
