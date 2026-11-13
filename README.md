# opcode-studio4-macosX – Opcode Studio 4 unter macOS

Der Name grenzt dieses Projekt von der **Original-Software für Mac OS 9** ab: Es ist eine Neuentwicklung für aktuelles macOS, keine Kopie.

*English summary: see [README.en.md](README.en.md).*

> ## ⚠️ Nutzung auf eigene Gefahr
> Diese Software wird **„wie besehen“ ohne jede Gewähr** bereitgestellt. **Du benutzt sie auf eigene Verantwortung.**
> Sie schreibt in dein Gerät (Einstellungen können verloren gehen), sendet MIDI an angeschlossene Geräte (laute Töne,
> überschriebene Synthesizer-Speicher, mögliche Gehör- und Lautsprecherschäden) und kann Geräte durch MIDI-Schleifen oder
> Meldungsfluten blockieren. Der lokale Webserver hat kein Passwort und ist nicht sicherheitsgeprüft.
> **Autor und Mitwirkende haften, soweit gesetzlich zulässig, nicht für Schäden.**
> Vollständiger Text und Risikoliste: **[docs/HAFTUNG.md](docs/HAFTUNG.md)** – bitte vor dem ersten Einsatz lesen:
> Lautstärke herunterdrehen, Einstellungen sichern, keine Kabelschleife Ausgang → gleichnamiger Eingang ohne Clk-Mute.

Das **Opcode Studio 4** (8 × 8 MIDI-Interface mit SMPTE, 1992) hängt an einer seriellen Schnittstelle und
wurde von Opcode nur mit Treibern für klassisches Mac OS geliefert. Dieses Projekt macht es unter einem
aktuellen macOS wieder benutzbar:

- **Firmware-Lader und Treiber** für den USB-Seriell-Adapter **Keyspan USA-28X/XB** (läuft ohne Kernel-Erweiterung, über
  libusb/pyusb): `load_firmware.py`, `keyspan.py`, Autostart beim Einstecken (`autoload.py`).
- **Das Protokoll des Studio 4** (aus dem eigenen Original-Treiber abgelesen und am Gerät bestätigt): Zustand lesen,
  Routing, Muting und Channelizing schreiben. Siehe [docs/PROTOKOLL.md](docs/PROTOKOLL.md).
- **Eine Web-App** (`studio_patches/`, Flask) im Stil der alten Software:
  - **Routing-Matrix** 8 × 8 mit Auswahlrahmen (rechte Maustaste), Muting (je Ereignisart oder komplett „ALL“),
    Channelizing und einem **Clk-Knopf** je Port.
  - **Studio-Patches-Editor**: Patches aus Quellen, Modulen (Transposer, Splitter, Filter, Modifier …) und Zielen.
  - **macOS-MIDI-Anbindung:** die acht Ports erscheinen als virtuelle Quellen und Ziele „Studio 4 In/Out 1–8“ in Logic und
    anderen Programmen.
  - Zustand vom Gerät lesen, ans Gerät senden, **Panic** und **Reset**.

**Status:** Forschungs- und Bastelprojekt, an **genau einem Aufbau** getestet (macOS 15.5 Intel, Studio 4, USA-28XB). Ob es auf Apple Silicon oder anderen macOS-Versionen läuft, ist **ungetestet** (siehe [Kompatibilität](docs/KOMPATIBILITAET.md)).
Was funktioniert und was offen ist, steht im [Testprotokoll](docs/TESTPROTOKOLL.md). Es gibt **keine Garantie**;
Einstellungen im Gerät werden überschrieben (die App sichert den alten Zustand vorher).

## Wichtig: Clock-Schleifen
Ein einzelnes Clock-Byte an einen Ausgang, dessen Kabel an den gleichnamigen Eingang zurückführt, kreist im Gerät endlos
(über 1 600 Meldungen pro Sekunde). Dagegen hilft das Muting von „Beat Clock“ am Port, in der Matrix der Knopf **Clk**.
Details in [docs/PROTOKOLL.md](docs/PROTOKOLL.md#4-verhalten-das-man-kennen-muss).

## Dokumentation
- **[Bedienungsanleitung](docs/BEDIENUNG.md)** – Inbetriebnahme, Matrix, Muting, Patches, Dateien, Fehlerbehebung
- **[Technische Voraussetzungen](docs/VORAUSSETZUNGEN.md)** – Hardware, macOS, Software, Berechtigungen
- **[Kompatibilität](docs/KOMPATIBILITAET.md)** – was getestet ist (genau ein Aufbau) und was nur vermutet wird; Systemprüfung mit `tools/check_system.py`
- [Protokoll](docs/PROTOKOLL.md), [Testprotokoll](docs/TESTPROTOKOLL.md), [Haftung](docs/HAFTUNG.md), [Rechtliches](docs/RECHTLICHES.md)

## Installation
```bash
brew install libusb
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# Firmware des Adapters (nicht im Repository, siehe docs/RECHTLICHES.md):
curl -L -o usa28xb.fw https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/keyspan/usa28xb.fw
```
Danach prüfen, ob dein System passt: `.venv/bin/python tools/check_system.py`

Verkabelung: Studio 4 Anschluss A an Port 1 des Adapters; am Gerät **1 MHz**, **MIDI** (nicht Thru) und **1-8**.

## Benutzen
```bash
.venv/bin/python load_firmware.py          # einmal pro Einstecken (oder: ./install_autoload.sh für den Autostart)
.venv/bin/python -m studio_patches.app     # Oberfläche unter http://127.0.0.1:5129
./tools/make_app.sh                        # optional: Startprogramm „OMS Studio 4“ für den Schreibtisch
```
In der App oben **Verbinden**, dann **Vom Gerät lesen**. Programme sehen die Ports als „Studio 4 In/Out 1–8“, solange die App läuft.

## Grafiken der Original-Software
Das Repository enthält **keine** Programme oder Grafiken von Opcode. Die Modulsymbole der Patch-Oberfläche lassen sich
aus der **eigenen** Kopie des Studio Patches Editors erzeugen:
```bash
.venv/bin/python tools/extract_assets.py "/Pfad/zu/Studio Patches Editor"
```
Ohne diese Symbole funktioniert alles, nur ohne Bilder auf den Modulkacheln. Siehe [docs/RECHTLICHES.md](docs/RECHTLICHES.md).

## Aufbau
| Pfad | Inhalt |
|---|---|
| `keyspan.py`, `load_firmware.py`, `autoload.py` | Adapter: Firmware laden, Treiber, Autostart |
| `studio4_probe.py` | erste Abfrage am Gerät (nur lesend) |
| `studio_patches/` | Web-App: `device.py` (Gerät, macOS-MIDI), `studio4_state.py` (Zustandsmodell), `engine.py` (Patch-Verarbeitung) |
| `docs/` | Protokoll, Testprotokoll, Rechtliches |
| `examples/` | Beispiel-Dokumente (eins zu eins, alle auf alle, alles leer) – in der App über „Öffnen…“ laden |
| `tests/` | Messdaten vom Gerät für die Tests |

## Autor und KI-Unterstützung
Idee, Ziel, Gerät, Tests am Aufbau und alle Entscheidungen: **Achim Froehlich**.
Der **größte Teil des Codes, der Werkzeuge und der Dokumentation wurde von einer KI geschrieben**: **Claude** (Anthropic, über das
Werkzeug Claude Code), im Dialog mit dem Autor. Der Autor hat die Ergebnisse am Gerät ausprobiert und gesteuert; der Quelltext wurde **nicht
vollständig Zeile für Zeile von einem Menschen geprüft**. Fehler sind möglich (siehe [Haftung](docs/HAFTUNG.md)). Die Protokollbeschreibung
stammt aus dem Auslesen des Originaltreibers und aus Messungen am Gerät; die Beobachtungen sind im [Testprotokoll](docs/TESTPROTOKOLL.md) belegt.

## Lizenz, Herkunft und Haftung
- **`keyspan.py`** ist teilweise aus dem Linux-Treiber übertragen und steht deshalb unter **GPL-2.0-or-later** (Urheberrechtsvermerke in der Datei, Lizenztext in `LICENSES/`, Herkunft in [NOTICE.md](NOTICE.md)).
- Für **alle übrigen Dateien ist noch keine Lizenz festgelegt** (© 2026 Achim Froehlich, alle Rechte vorbehalten). Weil das Projekt `keyspan.py` einbindet, muss die Lizenzfrage **vor einer Veröffentlichung** geklärt werden ([docs/RECHTLICHES.md](docs/RECHTLICHES.md)).
- Die **Keyspan-Firmware** gehört nicht zum Projekt und darf nicht mit ihm weitergegeben werden ([NOTICE.md](NOTICE.md)).
- **Marken:** Opcode, Studio 4, Keyspan, Apple, macOS u. a. sind Marken ihrer Inhaber; dieses Projekt steht in keiner Verbindung zu ihnen.
- Der Haftungsausschluss in [docs/HAFTUNG.md](docs/HAFTUNG.md) gilt unabhängig von der Lizenz.
Keyspan oder Apple; die Namen dienen nur der Beschreibung.
