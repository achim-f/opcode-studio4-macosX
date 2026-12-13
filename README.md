**Deutsch** · [English](README.en.md) · [Français](README.fr.md)

# OMS STUDIO4 – Zu schade zum Wegwerfen!

**Python-Webeditor als Ersatz für den OS-9-Treiber des Opcode Studio 4** – für aktuelles macOS, ohne Kernel-Erweiterung,
ohne klassisches Mac OS, ohne Emulator.

Repository: `opcode-studio4-macosX`. Der Name grenzt das Projekt von der **Original-Software für Mac OS 9** ab: Es ist eine
Neuentwicklung für aktuelles macOS, keine Kopie.

> ## ⚠️ Keine Garantie – Nutzung auf eigene Gefahr – ohne jede Verantwortung
> Diese Software wird **„wie besehen“ ohne jegliche Gewähr** bereitgestellt. Du benutzt sie **ausschließlich auf eigene
> Gefahr und eigene Verantwortung**. Autor und Mitwirkende **übernehmen keinerlei Verantwortung und Haftung** für Schäden
> jeder Art, soweit das gesetzlich zulässig ist.
>
> Die Software schreibt in dein Gerät (Einstellungen können verloren gehen), sendet MIDI an angeschlossene Geräte (laute
> Töne, überschriebene Synthesizer-Speicher, mögliche Gehör- und Lautsprecherschäden) und kann Geräte durch MIDI-Schleifen
> oder Meldungsfluten blockieren. Der lokale Webserver hat kein Passwort und ist nicht sicherheitsgeprüft.
>
> **Wer diese Bedingungen nicht annimmt, darf die Software nicht benutzen und muss das Programm beenden.** Die App zeigt den
> Hinweis beim ersten Öffnen an. Ohne Zustimmung lässt sie sich nicht bedienen, und **„App beenden“** beendet das Programm.
>
> Vollständiger Text und Risikoliste: **[docs/HAFTUNG.md](docs/HAFTUNG.md)**. Vor dem ersten Einsatz: Lautstärke
> herunterdrehen, Einstellungen sichern, keine Kabelschleife Ausgang → gleichnamiger Eingang ohne Clk-Mute.

Das **Opcode Studio 4** (8 × 8 MIDI-Interface mit SMPTE, 1992) hängt an der seriellen Mac-Schnittstelle und wurde von
Opcode nur mit Treibern für klassisches Mac OS geliefert. Ohne alten Rechner wäre es Elektroschrott. Dieses Projekt macht es
unter einem aktuellen macOS wieder benutzbar:

- **Firmware-Lader und Treiber** für den USB-Seriell-Adapter **Keyspan USA-28XB** (ohne Kernel-Erweiterung, über
  libusb/pyusb): `load_firmware.py`, `keyspan.py`, Autostart beim Einstecken (`autoload.py`).
- **Das Protokoll des Studio 4** (zur Interoperabilität aus dem eigenen Original-Treiber abgelesen und am Gerät bestätigt):
  Zustand lesen, Routing, Muting und Channelizing schreiben. Siehe [docs/PROTOKOLL.md](docs/PROTOKOLL.md).
- **Eine Web-App** (`studio_patches/`, Flask) im Stil der alten Software:
  - **Routing-Matrix** 8 × 8 mit Auswahlrahmen (rechte Maustaste), Muting (je Ereignisart oder komplett „ALL“),
    Channelizing und einem **Clk-Knopf** je Port.
  - **Studio-Patches-Editor**: Patches aus Quellen, Modulen (Transposer, Splitter, Filter, Modifier …) und Zielen.
  - **macOS-MIDI-Anbindung:** die acht Ports erscheinen als virtuelle Quellen und Ziele „Studio 4 In/Out 1–8“ in Logic und
    anderen Programmen.
  - Zustand vom Gerät lesen, ans Gerät senden, **Panic** und **Reset**.

## Getestetes System (Bescheinigung)
Der Autor bescheinigt, dass das Projekt am **13.11.2026** an folgendem Aufbau getestet wurde und dort wie im
[Testprotokoll](docs/TESTPROTOKOLL.md) beschrieben funktioniert hat:

| Teil | Getesteter Stand |
|---|---|
| Betriebssystem | **macOS 15.5 (Sequoia)** |
| Rechner | **Intel-Mac (x86_64)** |
| Python | 3.9.6 (System-Python der Command Line Tools) |
| libusb | 1.0.30 (Homebrew) |
| Python-Pakete | pyusb 1.3.1, flask 3.1.3, python-rtmidi 1.5.8 |
| USB-Seriell-Adapter | **Keyspan USA-28XB** |
| MIDI-Interface | **Opcode Studio 4** (Schalter 1 MHz, MIDI, 1-8) |
| Musikprogramm | Logic Pro (Sichtbarkeit der MIDI-Ports) |

Diese Bescheinigung gilt **nur für diesen einen Aufbau**. Sie ist **keine Zusicherung** von Eigenschaften und **keine
Garantie**. **Apple Silicon und andere macOS-Versionen sind ungetestet** (siehe [Kompatibilität](docs/KOMPATIBILITAET.md)).
Mit `tools/check_system.py` prüfst du, wo dein System vom getesteten Aufbau abweicht. Erfolgreich auf einem anderen System getestet? Siehe [Rückmeldungen willkommen](#rückmeldungen-willkommen).

## Benötigter USB-Seriell-Adapter
| | |
|---|---|
| **Typ** | **Keyspan USA-28XB** „USB Twin Serial Adapter“ (2 × Mac-Seriell, Mini-DIN-8 / RS-422) |
| **USB-Kennung** | `06cd:0113` ohne Firmware, `06cd:0110` nach dem Laden der Firmware |
| **Erkennbar an** | Aufdruck „P/N: USA-28X B“ auf der Unterseite |
| **Ebenfalls erwartet, ungetestet** | Keyspan USA-28X (gleiches Nachrichtenformat laut Linux-Treiber) |
| **Nicht geeignet** | Keyspan USA-28 (beiges Erstmodell: anderer Takt, keine exakten 31 250 Baud, anderes Nachrichtenformat), USA-28XA, USA-19, USA-49 und Adapter anderer Hersteller |
| **Herstellerseitige Treiber** | werden **nicht** benötigt und dürfen den Adapter nicht belegen |

**Copyright und Marken des Adapters:** „Keyspan“ und die Produktbezeichnungen sind Marken der Keyspan, A division of
InnoSys Incorporated (heute nach eigener Recherche über Tripp Lite/Eaton vertrieben) bzw. ihrer Rechtsnachfolger. Sie werden
nur genannt, um den kompatiblen Adapter zu beschreiben. Die **Adapter-Firmware** ist
**Copyright (C) 1999–2001 Keyspan, A division of InnoSys Incorporated („Keyspan“), All Rights Reserved**. Sie ist **nicht
Teil dieses Projekts** und wird nicht mitgeliefert. Jeder lädt sie selbst aus dem Archiv `linux-firmware` und darf sie laut
Keyspan-Lizenz **nur unverändert und nur mit Keyspan-Hardware** verwenden (Wortlaut in [NOTICE.md](NOTICE.md)). Das
Nachrichtenformat stammt aus `keyspan_usa26msg.h`, **Copyright (C) 1998–2000 InnoSys Incorporated, BSD-Lizenz**.
Dieses Projekt steht in **keiner Verbindung** zu Keyspan, InnoSys, Tripp Lite oder Eaton.

## Installation
```bash
brew install libusb
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
curl -L -o usa28xb.fw https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/keyspan/usa28xb.fw
.venv/bin/python tools/check_system.py
```
Der `curl`-Befehl lädt die Adapter-Firmware (nicht im Repository, siehe oben). `check_system.py` prüft, ob dein System passt.

Verkabelung: Studio 4 Anschluss A an Port 1 des Adapters; am Gerät **1 MHz**, **MIDI** (nicht Thru) und **1-8**.

## Benutzen
```bash
.venv/bin/python load_firmware.py
.venv/bin/python -m studio_patches.app
./tools/make_app.sh
```
1. `load_firmware.py` einmal pro Einstecken des Adapters (oder `./install_autoload.sh` für den Autostart).
2. `studio_patches.app` startet die Oberfläche unter `http://127.0.0.1:5129`. Beim ersten Öffnen den Risikohinweis lesen
   und annehmen, sonst **App beenden**. Die Zustimmung wird in `einstellungen.json` im Projektordner gespeichert; der Hinweis
   erscheint daher nur beim ersten Öffnen. Bis zur Zustimmung greift die App weder auf das Studio 4 noch auf MIDI zu.
3. `make_app.sh` legt optional ein Startprogramm „OMS Studio 4“ an.

In der App oben **Verbinden**, dann **Vom Gerät lesen**. Programme sehen die Ports als „Studio 4 In/Out 1–8“, solange die
App läuft. Ohne angeschlossenes Studio 4 startet die App trotzdem; die Oberfläche lässt sich dann ohne Gerät bedienen.

## Datenschutz
Keine Cookies, keine Anmeldung, keine Nutzungsstatistik, keine Internetverbindung durch die App. Alles bleibt auf deinem Rechner.
Für Nutzer in der EU: Der Autor fragt **keinerlei personenbezogene Daten** ab, erhebt, verarbeitet oder verwendet keine. Einzelheiten:
[Bedienungsanleitung, Abschnitt 10](docs/BEDIENUNG.md#10-datenschutz-und-cookies).

## Wichtig: Clock-Schleifen
Ein einzelnes Clock-Byte an einen Ausgang, dessen Kabel an den gleichnamigen Eingang zurückführt, kreist im Gerät endlos
(über 1 600 Meldungen pro Sekunde). Dagegen hilft das Muting von „Beat Clock“ am Port, in der Matrix der Knopf **Clk**.
Details in [docs/PROTOKOLL.md](docs/PROTOKOLL.md#4-verhalten-das-man-kennen-muss).

## Rückmeldungen willkommen
Hast du OMS STUDIO4 erfolgreich auf einem **anderen macOS**, einer **anderen Plattform** (zum Beispiel einem Mac mit Apple-Chip
der M-Serie) oder mit einem **anderen Adapter** getestet? **Dann freue ich mich sehr über eine Rückmeldung!**
Am einfachsten als **Issue** im GitHub-Repository mit der Vorlage **„Testbericht / Test report / Rapport de test“**. Hilfreich sind:
1. die Ausgabe von `.venv/bin/python tools/check_system.py`,
2. Mac-Modell, macOS-Version, Adapter und Gerät,
3. was funktioniert hat und was nicht, bei Fehlern ein Auszug aus `app.log`.

Bitte **keine persönlichen Daten** mitschicken. Erfolgreiche Tests kommen mit deinem Einverständnis in die [Kompatibilitätsliste](docs/KOMPATIBILITAET.md).

## Grafiken der Original-Software
Das Repository enthält **keine** Programme oder Grafiken von Opcode. Die Modulsymbole der Patch-Oberfläche lassen sich
aus der **eigenen** Kopie des Studio Patches Editors erzeugen:
```bash
.venv/bin/python tools/extract_assets.py "/Pfad/zu/Studio Patches Editor"
```
Ohne diese Symbole funktioniert alles, nur ohne Bilder auf den Modulkacheln. Siehe [docs/RECHTLICHES.md](docs/RECHTLICHES.md).

## Dokumentation
- **[Bedienungsanleitung](docs/BEDIENUNG.md)** – Inbetriebnahme, Matrix, Muting, Patches, Dateien, Fehlerbehebung · [Manual (English)](docs/en/MANUAL.md) · [Manuel (français)](docs/fr/MANUEL.md)
- **[Technische Voraussetzungen](docs/VORAUSSETZUNGEN.md)** – Hardware, macOS, Software, Berechtigungen
- **[Kompatibilität](docs/KOMPATIBILITAET.md)** – was getestet ist (genau ein Aufbau) und was nur vermutet wird
- [Protokoll](docs/PROTOKOLL.md), [Testprotokoll](docs/TESTPROTOKOLL.md), [Haftung](docs/HAFTUNG.md), [Rechtliches](docs/RECHTLICHES.md)

## Aufbau
| Pfad | Inhalt |
|---|---|
| `keyspan.py`, `load_firmware.py`, `autoload.py` | Adapter: Firmware laden, Treiber, Autostart |
| `studio4_probe.py` | erste Abfrage am Gerät (nur lesend) |
| `studio_patches/` | Web-App: `device.py` (Gerät, macOS-MIDI), `studio4_state.py` (Zustandsmodell), `engine.py` (Patch-Verarbeitung) |
| `docs/` | Protokoll, Testprotokoll, Rechtliches |
| `examples/` | Beispiel-Dokumente (eins zu eins, alle auf alle, alles leer) – in der App über „Öffnen…“ laden |
| `tests/` | Messdaten vom Gerät für die Tests |

## Lizenz
**Copyright (C) 2026 Achim Froehlich.**

Dieses Programm ist freie Software. Du kannst es unter den Bedingungen der **GNU General Public License, Version 2 oder
(nach deiner Wahl) jeder späteren Version** (`GPL-2.0-or-later`) weitergeben und/oder verändern. Der Lizenztext liegt in
[`LICENSE`](LICENSE).

Das Programm wird in der Hoffnung verbreitet, dass es nützlich ist, aber **OHNE JEDE GEWÄHRLEISTUNG**, sogar ohne die
stillschweigende Gewährleistung der **MARKTREIFE** oder der **EIGNUNG FÜR EINEN BESTIMMTEN ZWECK** (GPL Abschnitte 11 und 12).
Zusätzlich gilt der Haftungsausschluss in [docs/HAFTUNG.md](docs/HAFTUNG.md).

## Hinweise zur Weitergabe
Du darfst das Projekt kopieren, verändern und weitergeben, auch verändert, solange du die GPL einhältst. Insbesondere:

1. **Quelltext mitgeben** oder verfügbar machen, unter derselben Lizenz `GPL-2.0-or-later`.
2. **Unverändert beilegen:** `LICENSE`, `LICENSES/`, [`NOTICE.md`](NOTICE.md), [`docs/HAFTUNG.md`](docs/HAFTUNG.md) und alle
   Urheberrechtsvermerke in den Dateien, besonders den InnoSys- und Linux-Vermerk am Anfang von `keyspan.py`.
3. **Änderungen kennzeichnen:** Wer Dateien ändert, vermerkt das mit Datum in den geänderten Dateien.
4. **Nicht mitgeben:** die Keyspan-Firmware `usa28xb.fw`, Opcode-Software, deren Grafiken (auch die mit
   `tools/extract_assets.py` erzeugten), Handbücher und Mac-OS-Abbilder. Dafür hat dieses Projekt keine Erlaubnis.
5. **Keine Werbung mit fremden Namen:** Der Name InnoSys Incorporated darf laut BSD-Lizenz nicht zur Werbung für abgeleitete
   Produkte benutzt werden. Opcode, Keyspan und Apple dürfen nicht so genannt werden, als unterstützten oder prüften sie das Projekt.
6. **Haftungsausschluss mitgeben:** Wer das Projekt weitergibt, gibt es ebenfalls **ohne Gewähr** weiter.

## Verwendete Quellen und Copyrights
| Quelle | Rechteinhaber | Lizenz | Verwendung im Projekt |
|---|---|---|---|
| Linux-Treiber `drivers/usb/serial/keyspan.c` | (C) 2000–2001 Hugh Blemings, (C) 2002 Greg Kroah-Hartman; Unterstützung InnoSys, Inc. und Keyspan, Inc.; Grundlage Keyspan-PDA-Treiber von Brian Warner | GPL-2.0-or-later | Nachrichtenformat, Endpunkte, Takt und Baudratenberechnung nach Python übertragen in `keyspan.py` |
| `drivers/usb/serial/keyspan_usa26msg.h` | (C) 1998–2000 InnoSys Incorporated | BSD-3-Clause | Aufbau der Steuermeldungen in `keyspan.py` |
| EZ-USB-Ladeverfahren (Hersteller-Handbuch), Linux `ezusb.c` | Cypress (Anchor Chips) / Linux-Kernel-Autoren | Dokumentation / GPL-2.0 | Ladeverfahren der Firmware in `load_firmware.py`; der Linux-Code diente zum Vergleich |
| Keyspan-Firmware `usa28xb.fw` aus `linux-firmware` | (C) 1999–2001 Keyspan, A division of InnoSys Incorporated | Keyspan-Lizenz (Weitergabe nur in OS-Kernen) | **nicht enthalten**; der Nutzer lädt sie selbst |
| Opcode Studio 4, OMS, Studio-4-Treiber, Studio Patches Editor, Handbuch | Opcode Systems, Inc. bzw. Rechtsnachfolger (Gibson) | proprietär | **nicht enthalten**; nur zur Interoperabilität untersucht, Ergebnisse in `docs/PROTOKOLL.md` |
| `pyusb`, `flask`/`werkzeug` | jeweilige Projekte | BSD-3-Clause | Abhängigkeiten, werden bei der Installation geladen |
| `python-rtmidi` | jeweiliges Projekt | MIT | Abhängigkeit |
| `libusb` | jeweiliges Projekt | LGPL-2.1-or-later | Systembibliothek über Homebrew |
| `machfs`, `macresources` | jeweilige Projekte | MIT | nur für `tools/extract_assets.py` |

Volltexte und Einzelheiten: [NOTICE.md](NOTICE.md) und [docs/RECHTLICHES.md](docs/RECHTLICHES.md).

**Marken:** Opcode, Studio 4, OMS, Keyspan, Apple, Mac, macOS, Mac OS und Logic Pro sind Marken ihrer jeweiligen Inhaber.
Sie dienen nur der Beschreibung der Kompatibilität. Dieses Projekt steht in **keiner Verbindung** zu Opcode, Gibson,
Keyspan, InnoSys, Tripp Lite, Eaton oder Apple und wird von ihnen weder unterstützt noch geprüft.

## Autor und KI-Unterstützung
Idee, Ziel, Gerät, Tests am Aufbau und alle Entscheidungen: **Achim Froehlich**.
Der **größte Teil des Codes, der Werkzeuge und der Dokumentation wurde von einer KI geschrieben**: **Claude** (Anthropic), im
Dialog mit dem Autor. Der Autor hat die Ergebnisse am Gerät ausprobiert und gesteuert; der Quelltext wurde **nicht
vollständig Zeile für Zeile von einem Menschen geprüft**. Fehler sind möglich (siehe [Haftung](docs/HAFTUNG.md)).
