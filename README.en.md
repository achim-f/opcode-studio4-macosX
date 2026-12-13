[Deutsch](README.md) · **English** · [Français](README.fr.md)

# OMS STUDIO4 – Too good to throw away!

**A Python web editor replacing the Mac OS 9 driver of the Opcode Studio 4** – for current macOS, without a kernel
extension, without classic Mac OS, without an emulator.

Repository: `opcode-studio4-macosX`. The name sets the project apart from the **original software for Mac OS 9**: it is a new
development for current macOS, not a copy.

> ## ⚠️ No warranty – use at your own risk – no responsibility whatsoever
> This software is provided **"as is", without any warranty**. You use it **solely at your own risk and responsibility**.
> To the extent permitted by law, the author and contributors **accept no responsibility or liability whatsoever** for
> damage of any kind.
>
> The software writes to your device (settings can be lost), sends MIDI to connected gear (loud sounds, overwritten
> synthesizer memory, possible hearing and speaker damage) and can lock up devices through MIDI loops or message floods.
> The local web server has no password and has not been security-audited.
>
> **If you do not accept these terms, you must not use the software and must quit the program.** The app shows the notice
> on first launch. Without consent it cannot be used, and **"App beenden"** (quit app) closes the program.
>
> Full text and list of risks: **[docs/HAFTUNG.md](docs/HAFTUNG.md)** (German, English version at the end). Before first use:
> turn the volume down, back up your settings, no cable loop from an output to the same-numbered input without Clk mute.

The **Opcode Studio 4** (8 × 8 MIDI interface with SMPTE, 1992) connects to the Mac serial port and was shipped by Opcode
with drivers for classic Mac OS only. Without an old computer it would be electronic waste. This project makes it usable
again on current macOS:

- **Firmware loader and driver** for the USB-serial adapter **Keyspan USA-28XB** (no kernel extension, via libusb/pyusb):
  `load_firmware.py`, `keyspan.py`, automatic start when plugged in (`autoload.py`).
- **The Studio 4 protocol** (read from the author's own original driver for interoperability and confirmed on the device):
  read the state, write routing, muting and channelizing. See [docs/PROTOKOLL.md](docs/PROTOKOLL.md) (German).
- **A web app** (`studio_patches/`, Flask) in the style of the old software:
  - **Routing matrix** 8 × 8 with rubber-band selection (right mouse button), muting (per event type or completely "ALL"),
    channelizing and a **Clk button** per port.
  - **Studio Patches editor**: patches built from sources, modules (transposer, splitter, filter, modifier …) and destinations.
  - **macOS MIDI:** the eight ports appear as virtual sources and destinations "Studio 4 In/Out 1–8" in Logic and other
    programs.
  - Read the state from the device, send it to the device, **Panic** and **Reset**.

The user interface is in German. The [English manual](docs/en/MANUAL.md) gives each German label with its meaning.

## Tested system (certified by the author)
The author certifies that the project was tested on **13 November 2026** on the following setup and worked there as
described in the [test log](docs/TESTPROTOKOLL.md) (German):

| Part | Tested version |
|---|---|
| Operating system | **macOS 15.5 (Sequoia)** |
| Computer | **Intel Mac (x86_64)** |
| Python | 3.9.6 (system Python of the Command Line Tools) |
| libusb | 1.0.30 (Homebrew) |
| Python packages | pyusb 1.3.1, flask 3.1.3, python-rtmidi 1.5.8 |
| USB-serial adapter | **Keyspan USA-28XB** |
| MIDI interface | **Opcode Studio 4** (switches 1 MHz, MIDI, 1-8) |
| Music software | Logic Pro (visibility of the MIDI ports) |

This certification applies **only to this one setup**. It is **not an assurance** of properties and **not a warranty**.
**Apple Silicon and other macOS versions are untested** (see [compatibility](docs/KOMPATIBILITAET.md), German). Use
`tools/check_system.py` to see where your system differs from the tested setup. Tested successfully on another system?
See [Feedback welcome](#feedback-welcome).

## Required USB-serial adapter
| | |
|---|---|
| **Type** | **Keyspan USA-28XB** "USB Twin Serial Adapter" (2 × Mac serial, mini-DIN-8 / RS-422) |
| **USB ID** | `06cd:0113` without firmware, `06cd:0110` after the firmware is loaded |
| **How to recognise it** | label "P/N: USA-28X B" on the underside |
| **Expected to work, untested** | Keyspan USA-28X (same message format according to the Linux driver) |
| **Not suitable** | Keyspan USA-28 (beige first model: different clock, no exact 31,250 baud, different message format), USA-28XA, USA-19, USA-49 and adapters from other makers |
| **Manufacturer drivers** | are **not** needed and must not claim the adapter |

**Copyright and trademarks of the adapter:** "Keyspan" and the product names are trademarks of Keyspan, a division of
InnoSys Incorporated (according to the author's research now sold through Tripp Lite/Eaton), or of their successors. They are
named only to describe the compatible adapter. The **adapter firmware** is
**Copyright (C) 1999–2001 Keyspan, a division of InnoSys Incorporated ("Keyspan"), All Rights Reserved**. It is **not part
of this project** and is not included. Each user downloads it from the `linux-firmware` archive and, according to the Keyspan
licence, may use it **only unmodified and only with Keyspan hardware** (full wording in [NOTICE.md](NOTICE.md)). The message
format comes from `keyspan_usa26msg.h`, **Copyright (C) 1998–2000 InnoSys Incorporated, BSD licence**.
This project has **no affiliation** with Keyspan, InnoSys, Tripp Lite or Eaton.

## Installation
```bash
brew install libusb
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
curl -L -o usa28xb.fw https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/keyspan/usa28xb.fw
.venv/bin/python tools/check_system.py
```
The `curl` command downloads the adapter firmware (not in the repository, see above). `check_system.py` checks whether your
system fits.

Wiring: Studio 4 port A to port 1 of the adapter; on the device **1 MHz**, **MIDI** (not Thru) and **1-8**.

## Usage
```bash
.venv/bin/python load_firmware.py
.venv/bin/python -m studio_patches.app
./tools/make_app.sh
```
1. `load_firmware.py` once each time the adapter is plugged in (or `./install_autoload.sh` for automatic loading).
2. `studio_patches.app` starts the interface at `http://127.0.0.1:5129`. On first launch read and accept the risk notice,
   otherwise **App beenden** (quit). Consent is stored in `einstellungen.json` in the project folder, so the notice appears
   only on first launch. Until you accept, the app accesses neither the Studio 4 nor MIDI.
3. `make_app.sh` optionally creates a launcher "OMS Studio 4".

In the app click **Verbinden** (connect) at the top, then **Vom Gerät lesen** (read from device). Programs see the ports as
"Studio 4 In/Out 1–8" while the app is running. The app also starts without a Studio 4 connected; the interface can then be
used without the device.

## Privacy
No cookies, no login, no usage statistics, no internet connections made by the app. Everything stays on your computer.
For users in the EU (GDPR): the author does **not request, collect, process or use any personal data**. Details:
[manual, section 10](docs/en/MANUAL.md#10-privacy-and-cookies).

## Important: clock loops
A single clock byte sent to an output whose cable leads back to the same-numbered input circulates endlessly inside the
device (more than 1,600 messages per second). Muting "Beat Clock" on that port prevents it; in the matrix this is the
**Clk** button. Details in [docs/PROTOKOLL.md](docs/PROTOKOLL.md#4-verhalten-das-man-kennen-muss) (German).

## Feedback welcome
Have you tested OMS STUDIO4 successfully on **another macOS version**, **another platform** (for example a Mac with an Apple
M-series chip) or with **another adapter**? **I would be very glad to hear from you!**
The easiest way is an **issue** in the GitHub repository using the template **"Testbericht / Test report / Rapport de test"**.
Helpful details:
1. the output of `.venv/bin/python tools/check_system.py`,
2. Mac model, macOS version, adapter and device,
3. what worked and what did not; for errors an excerpt from `app.log`.

Please do **not include personal data**. With your permission, successful tests are added to the
[compatibility list](docs/KOMPATIBILITAET.md).

## Artwork of the original software
The repository contains **no** programs or artwork by Opcode. The module icons of the patch interface can be generated from
**your own** copy of Studio Patches Editor:
```bash
.venv/bin/python tools/extract_assets.py "/path/to/Studio Patches Editor"
```
Everything works without these icons, only without pictures on the module tiles. See
[docs/RECHTLICHES.md](docs/RECHTLICHES.md) (German).

## Documentation
- **[Manual (English)](docs/en/MANUAL.md)** · [Bedienungsanleitung (Deutsch)](docs/BEDIENUNG.md) · [Manuel (français)](docs/fr/MANUEL.md)
- German only: [technical requirements](docs/VORAUSSETZUNGEN.md), [compatibility](docs/KOMPATIBILITAET.md),
  [protocol](docs/PROTOKOLL.md), [test log](docs/TESTPROTOKOLL.md), [legal notes](docs/RECHTLICHES.md);
  [disclaimer](docs/HAFTUNG.md) in German, English and French

## Layout
| Path | Content |
|---|---|
| `keyspan.py`, `load_firmware.py`, `autoload.py` | adapter: load firmware, driver, automatic start |
| `studio4_probe.py` | first query of the device (read only) |
| `studio_patches/` | web app: `device.py` (device, macOS MIDI), `studio4_state.py` (state model), `engine.py` (patch processing) |
| `docs/` | protocol, test log, legal notes, manuals |
| `examples/` | example documents (one to one, all to all, all empty) – load them in the app via "Öffnen…" (open) |
| `tests/` | measurement data from the device for the tests |

## Licence
**Copyright (C) 2026 Achim Froehlich.**

This program is free software. You can redistribute it and/or modify it under the terms of the **GNU General Public
License, version 2 or (at your option) any later version** (`GPL-2.0-or-later`). The licence text is in [`LICENSE`](LICENSE).

This program is distributed in the hope that it will be useful, but **WITHOUT ANY WARRANTY**, without even the implied
warranty of **MERCHANTABILITY** or **FITNESS FOR A PARTICULAR PURPOSE** (GPL sections 11 and 12). In addition, the
disclaimer in [docs/HAFTUNG.md](docs/HAFTUNG.md) applies.

## Redistribution
You may copy, modify and redistribute the project, also in modified form, as long as you comply with the GPL. In particular:

1. **Provide the source code** or make it available, under the same licence `GPL-2.0-or-later`.
2. **Include unchanged:** `LICENSE`, `LICENSES/`, [`NOTICE.md`](NOTICE.md), [`docs/HAFTUNG.md`](docs/HAFTUNG.md) and all
   copyright notices in the files, especially the InnoSys and Linux notice at the top of `keyspan.py`.
3. **Mark your changes:** if you change files, note this with the date in the changed files.
4. **Do not include:** the Keyspan firmware `usa28xb.fw`, Opcode software, its artwork (including that generated with
   `tools/extract_assets.py`), manuals and Mac OS images. This project has no permission for that.
5. **No promotion with other people's names:** according to the BSD licence, the name InnoSys Incorporated may not be used to
   promote derived products. Opcode, Keyspan and Apple must not be named as if they supported or reviewed the project.
6. **Pass on the disclaimer:** whoever redistributes the project also does so **without warranty**.

## Sources and copyrights used
| Source | Rights holder | Licence | Use in the project |
|---|---|---|---|
| Linux driver `drivers/usb/serial/keyspan.c` | (C) 2000–2001 Hugh Blemings, (C) 2002 Greg Kroah-Hartman; support from InnoSys, Inc. and Keyspan, Inc.; based on the Keyspan PDA driver by Brian Warner | GPL-2.0-or-later | message format, endpoints, clock and baud rate calculation translated to Python in `keyspan.py` |
| `drivers/usb/serial/keyspan_usa26msg.h` | (C) 1998–2000 InnoSys Incorporated | BSD-3-Clause | structure of the control messages in `keyspan.py` |
| EZ-USB loading procedure (manufacturer manual), Linux `ezusb.c` | Cypress (Anchor Chips) / Linux kernel authors | documentation / GPL-2.0 | firmware loading procedure in `load_firmware.py`; the Linux code was used for comparison |
| Keyspan firmware `usa28xb.fw` from `linux-firmware` | (C) 1999–2001 Keyspan, a division of InnoSys Incorporated | Keyspan licence (redistribution only within OS kernels) | **not included**; users download it themselves |
| Opcode Studio 4, OMS, Studio 4 driver, Studio Patches Editor, manual | Opcode Systems, Inc. or its successor (Gibson) | proprietary | **not included**; examined only for interoperability, results in `docs/PROTOKOLL.md` |
| `pyusb`, `flask`/`werkzeug` | respective projects | BSD-3-Clause | dependencies, installed during setup |
| `python-rtmidi` | respective project | MIT | dependency |
| `libusb` | respective project | LGPL-2.1-or-later | system library via Homebrew |
| `machfs`, `macresources` | respective projects | MIT | only for `tools/extract_assets.py` |

Full texts and details: [NOTICE.md](NOTICE.md) and [docs/RECHTLICHES.md](docs/RECHTLICHES.md) (German).

**Trademarks:** Opcode, Studio 4, OMS, Keyspan, Apple, Mac, macOS, Mac OS and Logic Pro are trademarks of their respective
owners. They are used only to describe compatibility. This project has **no affiliation** with Opcode, Gibson, Keyspan,
InnoSys, Tripp Lite, Eaton or Apple and is neither supported nor reviewed by them.

## Author and AI assistance
Idea, goals, device, tests on the setup and all decisions: **Achim Froehlich**.
**Most of the code, the tools and the documentation were written by an AI**: **Claude** (Anthropic), in dialogue with the
author. The author tried the results on the device and directed the work; the source code has **not been fully reviewed line
by line by a human**. Errors are possible (see [disclaimer](docs/HAFTUNG.md)).
