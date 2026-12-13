# Kompatibilität – was geprüft ist und was nicht

**Ehrlicher Stand:** Dieses Projekt wurde an **genau einem Aufbau** getestet. Alles andere in dieser Tabelle ist eine
**Erwartung aus dem Quelltext**, keine Messung. Die Autoren (siehe README) können weder andere Rechner noch andere Geräte prüfen.

## Getesteter Aufbau
macOS **15.5 (Sequoia)**, **Intel-Mac (x86_64)**, Python **3.9.6**, libusb 1.0.30 (Homebrew), ein **Opcode Studio 4**,
ein **Keyspan USA-28XB**, Logic Pro (Sichtbarkeit der MIDI-Ports).

## Übersicht
| Bereich | Status | Anmerkung |
|---|---|---|
| macOS 15.5, Intel | **getestet** | |
| macOS 15.x auf **Apple Silicon (M-Serie)** | ungetestet | Der Code enthält nichts Intel-Spezifisches. Mögliche Stolpersteine: Homebrew-libusb liegt unter `/opt/homebrew/lib` und wird von pyusb eventuell nicht gefunden (dann `export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib`); Verfügbarkeit passender Räder von `python-rtmidi`. |
| macOS 11 – 14 | ungetestet | Ältere Systeme können einen alten Keyspan-Treiber (Kernel-Erweiterung) geladen haben, der den Adapter belegt; der muss entladen sein. |
| macOS älter als 11 | nicht geprüft, nicht empfohlen | Python 3.9 und aktuelle Pakete nötig. |
| Windows, Linux | **nicht vorgesehen** | Der Teil für den Keyspan-Adapter ist nahe an Linux-Code, aber die virtuellen MIDI-Ports und der Sichern-Dialog sind auf macOS ausgelegt. |
| Python 3.9 | **getestet** | |
| Python 3.10 – 3.13 | ungetestet, erwartet lauffähig | Der Code nutzt nur Standardbibliothek, pyusb, Flask und python-rtmidi. |
| Browser | im eingebetteten Chrome-basierten Browser geprüft | Safari und Firefox ungetestet. |
| Keyspan **USA-28XB** | **getestet** | |
| Keyspan **USA-28X** | ungetestet | nutzt nach dem Linux-Treiber dasselbe Nachrichtenformat |
| andere Keyspan-Modelle (USA-19, USA-49 …) | **nicht unterstützt** | anderes Nachrichtenformat |
| Opcode **Studio 4** | **getestet** | |
| andere Opcode-Geräte (Studio 3, 5, 64X, 128X …) | **nicht unterstützt** | Das Studio 128X hat laut Fremdprojekt eine andere Gerätekennung und Betriebsart. |
| Betriebsart **Fast** (4 × MIDI) | ungetestet | |
| SMPTE-Funktionen | nur Oberfläche, nichts gesendet | |

## Eigenes System prüfen
```bash
.venv/bin/python tools/check_system.py
```
Das Werkzeug listet auf, ob Python, libusb, `pyusb`, `flask`, `python-rtmidi` und der Adapter gefunden werden, und sagt,
**in welchen Punkten dein System vom getesteten Aufbau abweicht**. Es ändert nichts und sendet nichts an den Adapter.

## Ergebnisse zurückmelden
Hast du das Projekt erfolgreich auf einem anderen macOS, einem Mac mit Apple-Chip (M-Serie) oder mit einem anderen Adapter getestet? **Dann freue ich mich sehr über eine Rückmeldung!** Am einfachsten als Issue mit der Vorlage „Testbericht“, mit:
1. der Ausgabe von `tools/check_system.py`,
2. was funktioniert hat und was nicht,
3. bei Fehlern der Auszug aus `app.log`.
Bitte **keine** persönlichen Daten mitschicken.
