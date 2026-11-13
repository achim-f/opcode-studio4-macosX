# opcode-studio4-macosX – Opcode Studio 4 on modern macOS

> ## ⚠️ Use at your own risk
> This software is provided **"as is", without any warranty**. **You use it entirely at your own risk.** It writes to your device
> (settings can be lost), sends MIDI to connected gear (loud sounds, overwritten synth memory, possible hearing or speaker
> damage) and can lock up devices through MIDI loops or message floods. The local web server has no password and has not been
> security-audited. **To the extent permitted by law, the author and contributors are not liable for any damage.**
> Full text: **[docs/HAFTUNG.md](docs/HAFTUNG.md)** (German, English at the end). Turn the volume down and back up your settings first.

The **Opcode Studio 4** (8×8 serial MIDI interface with SMPTE) shipped with drivers for classic Mac OS only. This project
makes it usable again on a current macOS:

- a userspace **driver and firmware loader for the Keyspan USA-28X/XB** USB-serial adapter (libusb/pyusb, no kext),
- the device's **command protocol**, read from the original driver and confirmed on hardware
  ([docs/PROTOKOLL.md](docs/PROTOKOLL.md), German): read state, write routing, muting and channelizing,
- a local **web app** with an 8×8 routing matrix (rubber-band selection, per-port mute / channelizing / clock mute),
  a patch editor, and **virtual CoreMIDI ports** "Studio 4 In/Out 1–8" for DAWs.

Status: research project, tested on **a single setup** (macOS 15.5 Intel, Studio 4, USA-28XB). Apple Silicon and other macOS versions are **untested**; run `tools/check_system.py` and see [docs/KOMPATIBILITAET.md](docs/KOMPATIBILITAET.md). No warranty. See
[docs/TESTPROTOKOLL.md](docs/TESTPROTOKOLL.md). **Beware of clock loops:** a single clock byte on an output cabled back to the
same-numbered input circulates inside the device; muting "Beat Clock" on that port stops it.

No Opcode software or artwork is included; see [docs/RECHTLICHES.md](docs/RECHTLICHES.md). No affiliation with Opcode, Gibson,
Keyspan or Apple. `keyspan.py` is partly translated from the Linux driver and is therefore under **GPL-2.0-or-later** (see NOTICE.md); no licence has been chosen yet for the other files (© 2026 Achim Froehlich, all rights reserved) – this must be resolved before publishing (docs/RECHTLICHES.md). The Keyspan firmware is not part of this project and must not be redistributed with it.

Documentation (German): [user manual](docs/BEDIENUNG.md), [technical requirements](docs/VORAUSSETZUNGEN.md), [protocol](docs/PROTOKOLL.md), [test log](docs/TESTPROTOKOLL.md).

## Author and AI assistance
Idea, goals, hardware, testing and all decisions: **Achim Froehlich**. Most of the code, tools and documentation were **written by an AI
(Claude by Anthropic, via Claude Code)** in dialogue with the author, who tested the results on the device. The source has **not been
fully reviewed line by line by a human**; errors are possible (see [docs/HAFTUNG.md](docs/HAFTUNG.md)).
