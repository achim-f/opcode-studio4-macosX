# Testprotokoll (13.11.2026, macOS 15.5, Opcode Studio 4, Keyspan USA-28XB)

Automatische Tests: `python -m unittest studio_patches.test_engine` (22 Tests, laufen ohne Gerät; ein Test
vergleicht die Übersetzung mit einer echten Geräteantwort aus `tests/fixtures/`).

## Am Gerät beobachtet
| Zeit | Test | Ergebnis |
|---|---|---|
| 09:51 | App verbinden, Zustand lesen (585 Byte), Testnote an Ausgang 1 senden | ok, Note ging als `F5 01 90 3C 50` ans Gerät |
| 10:58 | Kabel OUT 5 → IN 5: Note, Program Change, Controller | kommen unverändert mit Markierung „Port 5“ zurück, auch als macOS-MIDI-Quelle „Studio 4 In 5“ |
| 10:5x | ein `F8` an Port 5 mit leerem Routing | Schleife im Gerät, über 1 600 Meldungen/s; nur das Ziehen des Kabels beendet sie |
| 11:03 | Routing „Eingang 5 auf 1, 3, 8“ schreiben | Zurücklesen stimmt |
| 11:11 | alle Einstellungen löschen (56 Befehle) | Zurücklesen stimmt |
| 13:03 | Panic aus Logic (≈ 18 500 Meldungen) | belegt die Leitung etwa 30 s; Messung: ≈ 570 Meldungen/s |
| 13:13 | 15 Ereignisarten an den **vollständig stummen** Port 5, dazu 14 kreuz und quer auf andere Ports | nichts zurück; Port 5 dunkel (LEDs), Port 3 leuchtet |
| 13:16–13:18 | 24 Ereignisse langsam (1,5 s) auf Port 5, dann auf Port 3 | Port 5 dunkel, Port 3 funktioniert (LEDs) |
| 13:20 | `F8` einmal und 24-mal, `FA`, `FB`, `FC` an den stummen Port 5 | keine Schleife, kein Rückfluss |
| 13:27 | Port 5 nur **Beat Clock** stumm; 12 s Clock auf allen 8 Ports (60 Hz je Port) und 4 s Hochlast (250 Hz) auf Port 5 | keine Schleife, kein Rückfluss; „funktioniert“ (Nutzer) |

## Nicht getestet
- Weiterleitung zwischen verschiedenen Ports (es steckte nur das Kabel 5→5).
- Muting nur am Eingang oder nur am Ausgang.
- Betriebsart Fast, SMPTE, Speichern von Programmen im Gerät.

## Nachtrag 13.12.2026 (ohne Gerät)
Geprüft in einer Linux-Testumgebung **ohne** Studio 4 und ohne Adapter, nicht auf dem bescheinigten macOS-Aufbau:
- 22 automatische Tests bestanden, darunter der neue Test zur Zustimmung (vorher kein Geräte-, MIDI- oder Dateizugriff; danach gespeichert und Start).
- App startet ohne Gerät, meldet „Studio 4 noch nicht verbunden“; Seiten und Stylesheet werden ausgeliefert.
- Ohne Zustimmung: Gerätebefehle werden mit „Zuerst den Risikohinweis annehmen“ abgelehnt. Nach der Zustimmung steht sie in
  `einstellungen.json`; beim nächsten Start verbindet die App ohne erneute Frage.
- Behoben: fehlerhafte CSS-Regel für aktive Matrix-Zellen.
