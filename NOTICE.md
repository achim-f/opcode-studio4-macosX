# Hinweise zu Drittmaterial, Marken und Abhängigkeiten

**OMS STUDIO4** (`opcode-studio4-macosX`) – Copyright (C) 2026 Achim Froehlich – Lizenz: **GPL-2.0-or-later** (siehe [LICENSE](LICENSE)).

Dieses Projekt enthält **abgeleitete Teile** aus zwei fremden Quellen und verweist auf weitere. Die folgenden Angaben sind
Pflichtangaben bzw. ehrliche Herkunftsnachweise. Sie ersetzen keine Rechtsberatung (siehe [docs/RECHTLICHES.md](docs/RECHTLICHES.md)).

## 1. Teile von `keyspan.py` stammen aus dem Linux-Treiber
`keyspan.py` ist eine **Übertragung nach Python** (Nachrichtenformat, Endpunkttabelle, Baudratenberechnung) aus dem Linux-Kernel-Treiber
`drivers/usb/serial/keyspan.c` und der zugehörigen Definitionsdatei `keyspan_usa26msg.h` (Quelle: <https://github.com/torvalds/linux>,
Pfad `drivers/usb/serial/`). Es handelt sich um **abgeleitete Werke**; ein bloßer Verweis genügt dafür nicht.

**a) `keyspan.c`** – `SPDX-License-Identifier: GPL-2.0+` (GPL-2.0-or-later)
- Copyright (C) 2000–2001 Hugh Blemings
- Copyright (C) 2002 Greg Kroah-Hartman
- Der Treiber nennt außerdem die Unterstützung von InnoSys, Inc. und Keyspan, Inc. und baut auf dem Keyspan-PDA-Treiber von Brian Warner auf.

Folge: Für `keyspan.py` gelten die Bedingungen der **GNU General Public License, Version 2 oder (nach Wahl) später**. Der Lizenztext liegt in
[`LICENSES/GPL-2.0-or-later.txt`](LICENSES/GPL-2.0-or-later.txt). Wer `keyspan.py` weitergibt, muss diese Datei samt Quelltext und diesen Hinweisen
weitergeben und sie unter denselben Bedingungen anbieten.

**b) `keyspan_usa26msg.h`** – `SPDX-License-Identifier: BSD-3-Clause`

```
Copyright (C) 1998-2000 InnoSys Incorporated.  All Rights Reserved
	This file is available under a BSD-style copyright

	Keyspan USB Async Message Formats for the USA28X

	Redistribution and use in source and binary forms, with or without
	modification, are permitted provided that the following conditions are
	met:

	1. Redistributions of source code must retain this licence text
   	without modification, this list of conditions, and the following
   	disclaimer.  The following copyright notice must appear immediately at
   	the beginning of all source files:

        	Copyright (C) 1998-2000 InnoSys Incorporated.  All Rights Reserved

        	This file is available under a BSD-style copyright

	2. The name of InnoSys Incorporated may not be used to endorse or promote
   	products derived from this software without specific prior written
   	permission.

	THIS SOFTWARE IS PROVIDED BY INNOSYS CORP. ``AS IS'' AND ANY EXPRESS OR
	IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES
	OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN
	NO EVENT SHALL THE AUTHOR OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT,
	INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
	(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
	SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
	CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
	LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
	OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF
	SUCH DAMAGE.
```

Die Urheberrechtsangabe steht deshalb am Anfang von `keyspan.py`. Der Name von InnoSys Incorporated darf nicht zur Werbung für abgeleitete Produkte benutzt werden.

## 2. Keyspan-Firmware (nicht im Repository enthalten)
Die Firmware `usa28xb.fw` wird **nicht mitgeliefert**. Sie stammt aus dem Archiv `linux-firmware`
(<https://gitlab.com/kernel-firmware/linux-firmware>, Eintrag „keyspan“ in der Datei `WHENCE`: *„Redistributable. See LICENCE.keyspan for details“*).
Der Lizenztext der Firmware lautet (Stand der Datei `LICENSES/LICENCE.keyspan` im Archiv, abgerufen am 13.11.2026):

```
Copyright (C) 1999-2001
Keyspan, A division of InnoSys Incorporated ("Keyspan")

as an unpublished work. This notice does not imply unrestricted or
public access to the source code from which this firmware image is
derived.  Except as noted below this firmware image may not be
reproduced, used, sold or transferred to any third party without
Keyspan's prior written consent.  All Rights Reserved.

Permission is hereby granted for the distribution of this firmware
image as part of a Linux or other Open Source operating system kernel
in text or binary form as required.

This firmware may not be modified and may only be used with
Keyspan hardware.  Distribution and/or Modification of the
keyspan.c driver which includes this firmware, in whole or in
part, requires the inclusion of this statement.
```

Bedeutung für dieses Projekt: Das Projekt **verteilt die Firmware nicht**, bündelt sie nicht und lädt sie nicht selbst herunter. Der Nutzer holt sie sich aus dem
genannten Archiv und lädt sie **unverändert** in einen **Keyspan-Adapter**. Die Weitergabe der Firmware außerhalb eines Open-Source-Betriebssystem-Kerns
oder durch dieses Projekt wäre ohne schriftliche Zustimmung von Keyspan nach diesem Text nicht erlaubt.

## 3. Marken
**Opcode**, **Studio 4**, **OMS**, **Keyspan**, **Apple**, **macOS**, **Logic Pro**, **Mac OS** und weitere genannte Namen sind Marken oder Bezeichnungen ihrer jeweiligen Inhaber.
Sie werden hier nur zur **Beschreibung der Kompatibilität** genannt. Dieses Projekt steht in **keiner Verbindung** zu diesen Firmen und wird von ihnen weder unterstützt
noch geprüft. Der Projektname „opcode-studio4-macosX“ beschreibt, für welches Gerät und welches System das Projekt gedacht ist.

## 4. Abhängigkeiten (nicht enthalten, werden bei der Installation geladen)
Maßgeblich ist jeweils die Lizenzdatei des Projekts; die Angaben sind nach bestem Wissen.
| Paket | Lizenz (nach bestem Wissen) |
|---|---|
| `pyusb` | BSD-3-Clause |
| `flask`, `werkzeug` | BSD-3-Clause |
| `python-rtmidi` | MIT |
| `libusb` (Systembibliothek, über Homebrew) | LGPL-2.1-or-later |
| `machfs`, `macresources` (nur `tools/extract_assets.py`) | MIT |
| `capstone` (nur für eigene Analysen) | BSD |

## 5. Nicht enthalten
Opcode-Software, deren Grafiken und Handbücher, Mac-OS-Abbilder, das Projekt `fshstk/patchbay` (GPL-3.0, Studio 128X) – siehe [docs/RECHTLICHES.md](docs/RECHTLICHES.md).
