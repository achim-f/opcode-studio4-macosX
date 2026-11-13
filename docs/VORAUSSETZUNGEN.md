# Technische Voraussetzungen

Alles unten ist **getestet** mit dem angegebenen Stand. Abweichungen können funktionieren, sind aber **nicht geprüft**. Eine Übersicht mit Einschätzung für andere Systeme steht in der [Kompatibilität](KOMPATIBILITAET.md); `tools/check_system.py` prüft dein System.

## Hardware
| Teil | Getestet | Hinweise |
|---|---|---|
| MIDI-Interface | **Opcode Studio 4** | Schalter: **1 MHz** (nicht Fast), **MIDI** (nicht Thru), **1-8**. Betriebsart „Fast“ ungetestet. |
| USB-Seriell-Adapter | **Keyspan USA-28XB** (USB-ID `06cd:0113`, nach der Firmware `06cd:0110`) | Der USA-28X nutzt laut Linux-Treiber dieselben Nachrichten, ist hier aber nicht getestet. Andere Keyspan-Modelle: nicht unterstützt. |
| Serielles Kabel | Mac-Seriellkabel zwischen Studio 4 (Anschluss **A**) und Adapter-Port **1** | Der genaue Kabeltyp des Testaufbaus ist nicht dokumentiert. Nur Kabel verwenden, die für die Mac-Schnittstelle des Studio 4 gedacht sind. |
| Rechner | Intel-Mac (`x86_64`) | Apple Silicon: **ungetestet**. |
| MIDI-Kabel | Standard-MIDI-Kabel | Für Tests ein Kabel von OUT n auf IN n (siehe Warnung zu Clock-Schleifen in der [Haftung](HAFTUNG.md)). |

## Betriebssystem und Software
| Teil | Getestet | Pflicht? |
|---|---|---|
| macOS | **15.5 (Sequoia)** | ja |
| Python | **3.9.6** (System-Python der Command Line Tools) | ja, 3.9 oder neuer |
| libusb | **1.0.30** (`brew install libusb`) | ja |
| Python-Pakete | `pyusb` 1.3.1, `flask` 3.1.3, `python-rtmidi` 1.5.8 (siehe `requirements.txt`) | ja |
| Browser | aktueller Chrome-basierter Browser; Safari/Firefox nicht gezielt getestet | ja (Oberfläche) |
| `machfs`, `macresources` | 1.3 / 1.2 | nur für `tools/extract_assets.py` |
| `capstone` | 5.0.9 | nur für eigene Analysen, nicht für den Betrieb |
| Adapter-Firmware | `usa28xb.fw` aus dem linux-firmware-Archiv | ja (Download-Befehl im README) |
| Logic Pro / andere DAW | Logic Pro (Port-Sichtbarkeit geprüft) | nein, jedes CoreMIDI-Programm |

**Nicht nötig:** Opcode-Software, klassisches Mac OS, ein Emulator, Kernel-Erweiterungen, Administratorrechte
(USB-Zugriff über libusb lief ohne `sudo`).

## Berechtigungen und Ports
- Die Web-Oberfläche lauscht nur auf **`127.0.0.1:5129`** (kein Netzwerkzugriff von außen vorgesehen).
- Der Sichern-Dialog („Sichern als…“) wird über AppleScript (`osascript`, „System Events“) angezeigt. macOS kann beim ersten Mal
  nach einer **Automations-Berechtigung** fragen.
- Der **Autostart** (`install_autoload.sh`) legt einen LaunchAgent unter `~/Library/LaunchAgents` an und lässt sich mit
  `./install_autoload.sh uninstall` wieder entfernen.

## Wichtige Einschränkungen
- Der Adapter darf **nur von einem Programm** gleichzeitig benutzt werden (App oder `keyspan.py`/`studio4_probe.py`, nicht beide).
  Alte Keyspan-Treiber oder -Programme dürfen den Adapter nicht belegen.
- Die Firmware liegt nur im Arbeitsspeicher des Adapters und muss **nach jedem Einstecken** neu geladen werden
  (der Autostart übernimmt das nach einer Rückfrage).
- Die virtuellen MIDI-Ports „Studio 4 In/Out 1–8“ **gibt es nur, solange die App läuft**.
- Die acht MIDI-Ports teilen sich die serielle Leitung (31 250 Baud, etwa 570 Meldungen pro Sekunde insgesamt).
