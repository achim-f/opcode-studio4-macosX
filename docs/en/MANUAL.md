[Deutsch](../BEDIENUNG.md) · **English** · [Français](../fr/MANUEL.md)

# OMS STUDIO4 – Too good to throw away!
## User manual

**A Python web editor replacing the Mac OS 9 driver of the Opcode Studio 4.**

> **No warranty – use at your own risk – no responsibility whatsoever.** The software is provided "as is" without any
> warranty. To the extent permitted by law, the author and contributors accept no responsibility or liability whatsoever.
> **If you do not accept this, you must not use the software and must quit the program.** Full text:
> [disclaimer](../HAFTUNG.md) (German, English version at the end).

Read the [technical requirements](../VORAUSSETZUNGEN.md) (German) and the [disclaimer](../HAFTUNG.md) first.

**About the interface language:** the app's interface is in German. In this manual every German label is shown in **bold**,
followed by its meaning in brackets, for example **Verbinden** (connect).

## 0. What you need
| Part | What | Note |
|---|---|---|
| MIDI interface | **Opcode Studio 4** | switches **1 MHz**, **MIDI**, **1-8** |
| USB-serial adapter | **Keyspan USA-28XB** "USB Twin Serial Adapter" (label "P/N: USA-28X B", USB ID `06cd:0113`) | USA-28X untested; **not** suitable: beige USA-28, USA-28XA, USA-19, USA-49, adapters from other makers |
| Adapter firmware | `usa28xb.fw` from the `linux-firmware` archive | © 1999–2001 Keyspan, a division of InnoSys Incorporated; **not** included in the project, you download it yourself (command in the README), only unmodified and only with Keyspan hardware |
| Computer | Mac with macOS | **tested and certified by the author: macOS 15.5 (Sequoia) on an Intel Mac** (13 Nov 2026); Apple Silicon and other versions untested |

The certification applies only to this one setup and is not a warranty. Details: [requirements](../VORAUSSETZUNGEN.md),
[compatibility](../KOMPATIBILITAET.md), [test log](../TESTPROTOKOLL.md) (all German).

## 1. First start
1. **Wiring:** Studio 4 (port **A**) to port 1 of the Keyspan adapter; on the Studio 4 **1 MHz**, **MIDI**, **1-8**; switch the device on.
2. **Install:** see the [README](../../README.en.md) (libusb, Python environment, download the firmware).
3. **Plug in the adapter, load the firmware:** `.venv/bin/python load_firmware.py` (or automatic start with `./install_autoload.sh`:
   when you plug in the adapter, a dialog "Firmware und Treiber jetzt laden?" (load firmware and driver now?) appears with OK/Cancel).
4. **Start the app:** `.venv/bin/python -m studio_patches.app`, or double-click the launcher "OMS Studio 4" (`tools/make_app.sh`).
   The interface opens at `http://127.0.0.1:5129`.
5. **Accept the risk notice:** on first launch the **risk notice** appears (see [section 1a](#1a-consent-to-the-risk-notice)).
   Tick the box and click **Fortfahren** (continue), or **App beenden** (quit app). Only after consent does the app register
   the MIDI ports and connect to the Studio 4.
6. **Connect:** after consent (and on every later start) the app connects by itself; otherwise click **Verbinden** (connect)
   at the top. The lamp turns green. Then click **Vom Gerät lesen** (read from device) so that the window shows the real state.

The app also starts without a Studio 4 connected. The lamp then shows "nicht verbunden" (not connected); matrix, patches and
files can be used, only the device commands report "Zuerst mit dem Studio 4 verbinden" (connect to the Studio 4 first).

**Only one window:** double-clicking the launcher does not open a second window. If the interface is already open, it
**reloads** and the browser is brought to the front. If you still open the address in a second window, that window is
**locked** ("Bereits in einem anderen Fenster geöffnet", already open in another window); with **Hier weiterarbeiten**
(continue here) you take over and the other window is locked. For this the windows report to the app every two seconds;
after a window is closed, its place is free again immediately. Please close windows once that were opened before this
feature was introduced.

## 1a. Consent to the risk notice
- **When:** the notice appears **only on first launch**. After that the app starts without asking, also in another browser or
  after clearing the browser data.
- **Where it is stored:** consent is stored in the settings file **`einstellungen.json` in the project folder**, as the entry
  `"zustimmung"` (consent) with the version of the notice and the date, for example
  `{"version": "2026-12-13", "datum": "2026-12-13 20:18:59"}`. It stays on your computer and is not sent anywhere.
- **Asked again:** if the notice text is changed substantially in a new version of the software, the app asks **once more**.
- **Withdraw:** quit the app, delete the entry `"zustimmung"` in `einstellungen.json` (or the whole file; then the remembered
  save folder is lost too) and restart the app. The notice then appears again.
- **If you decline:** **App beenden** (quit app) closes the program completely. Without consent the interface cannot be used.
- **Nothing happens on the device before consent:** no macOS MIDI ports, no connection to the Studio 4, no matrix is set, no
  files are saved. The app answers such commands with "Zuerst den Risikohinweis annehmen" (accept the risk notice first).
- **Applies to the app only:** `load_firmware.py` and the automatic start (`autoload.py`) only load the firmware into the
  adapter and send nothing to the Studio 4. The automatic start asks first in a dialog.

## 2. The top bar (on both pages)
| Element | Effect |
|---|---|
| **Studio Patches** / **Studio 4** | switches the page |
| Menu **Gerät** (device; Studio 4 page) | Configure…, SMPTE Reader, Stripe SMPTE – currently **interface only, nothing is sent to the device** |
| **Öffnen…** (open) | loads a file (document, Studio 4 state or device backup) |
| **Sichern als…** (save as) | shows the macOS save dialog; file name = name of the selected patch; the folder is remembered |
| Lamp and text | green = connected, red = error; shows counters and "macOS-MIDI aktiv" (macOS MIDI active) |
| **Verbinden / Trennen** (connect / disconnect) | connection to the Studio 4 (computer mode on/off) |
| **Vom Gerät lesen** (read from device) | copies routing, muting and channelizing from the device into the window |
| **An Gerät senden** (send to device) | writes the state from the window into the device; the old state is backed up first, then read back and compared |
| **Panic** | immediately sends All Sound Off, All Notes Off and sustain off on all channels of the eight ports |
| **Reset…** | Panic **and** set the device to "all empty" (routing, muting, channelizing cleared), restart computer mode; backup first |
| **Patches live** | sends incoming MIDI through the current patch |
| **Monitor** | log of all messages, test notes per output, "Gerätezustand lesen" (read device state), "Vom Gerät übernehmen" (take over from device) |
| **Beenden** (quit) | quits the app: switches the device back, unregisters the MIDI ports |

## 3. Page "Studio 4": routing, channelizing and muting
The **matrix** shows the eight inputs on the left (rows) and the eight outputs at the top (columns). An arrow means: input n
is passed on to output m.

**Using the cells**
- **Left click** toggles a cell.
- **Hold the right mouse button and drag** to draw a selection rectangle; with **Shift** the new selection is added to the
  previous one. A right click selects one cell.
- **Shift-left click** only selects a cell without toggling it.
- A click on a **number** selects the whole row or column.
- Then in the bar below the matrix: **Setzen** (set), **Ausschalten** (switch off) or **Umschalten** (toggle) (keys: Return = set,
  Backspace/Delete = switch off, Esc = clear selection, Cmd/Ctrl+A = all).
- **Clear…** opens the "Clear all" dialog (routings, input/output mutings, input/output channelizing; "Clear Everything"
  empties everything).

**Buttons on every input and output**
- **M** opens the **muting** window of the port: at the top **ALL** (all events, port completely "dead"), below that the
  channels (Shift-click selects several, "Alle" = all) and the event types Notes, Program Changes, Aftertouch, Poly
  Aftertouch, Pitch Bend, Controls as well as Active Sensing, Beat Clock, Timecode, System Exclusive, Misc. System.
- **Ch** opens the **channelizing** window: enter a target channel for each channel (empty = off); "Normal" resets everything.
- **Clk** mutes the port's **clock** (including Start, Continue and Stop); **orange = clock is muted**. Shift-click applies to
  all inputs or outputs. *A controller does not need clock, a sequencer does.* Clk on a port whose output is cabled back to
  the same-numbered input prevents the clock loop.
- **Colour:** a filled button = something is set on the port (stays when switching); a ring = the window for this port is
  open; red = port completely muted (number struck through, cells dimmed).

**Vorschau** (preview, on the right): calculates what the device would do with an event; sends nothing.

**Important:** changes in the window only take effect on the device after **An Gerät senden** (send to device).

## 4. Page "Studio Patches"
- **Patch list (left):** number, name, ◊ = current patch (a click in the first column makes a patch current). **New Patch**,
  **Clear** (deletes the selected patch).
- **Edit Patch (middle):** every connection runs from a **MIDI source** through modules to one or more **destinations**. Choose
  a module in the palette, then click a dashed **+**; a click on a module shows its settings. Modules: Event Type Filter, Note
  Range / Velocity / Channel Splitter, Splitter, Transposer, Velocity / Aftertouch / Poly-Aftertouch / Pitch-Bend / Control
  Value Modifier, Control Number Mapper, Program Change Mapper, MIDI Destination.
- **Test:** sends notes, controllers or your own hex bytes through the current patch and shows what would arrive at which
  destination.
- The menus **Patch** and **Windows** also offer start/end sequence, Program Change Sources, Patch Chain, virtual controllers
  and instruments (these windows were added during an overnight extension and have only been checked to a limited extent).
- **Patches live:** incoming MIDI goes through the current patch and back to the device. Program changes from an input
  number chosen as source switch the patch.
- **Bar "Routing im Gerät" (routing in the device):** shows the matrix routing (muted ports struck through) and updates
  itself. **Als Patch übernehmen** (take over as patch) creates a new patch from it; **Gewählten Patch als Geräte-Routing**
  (selected patch as device routing) sets the matrix according to the patch (processing the device cannot do asks first).
  The checkbox **beim Patchwechsel auch ins Gerät schreiben** (also write to the device on patch change; off by default)
  writes the routing into the Studio 4 on every patch change.
- **Matrix follows the patch:** on a patch change and when the app starts, the matrix in the Studio 4 window is set from the
  **plain connections** of the patch (source → splitter → destination without processing). Connections with modules are
  processed by the computer; they do not go into the matrix so that they do not arrive twice.
- Ports that are muted in the device carry a red label in the patch ("Eingang im Gerät stumm", input muted in the device;
  "Ausgang stumm", output muted).

## 5. Files and backups
| File | Content |
|---|---|
| `patches/Studio Patches.json` | working document (saved continuously) |
| `*.studio4.json` (via **Sichern als…**, save as) | complete document: patches, devices, Studio 4 state |
| `patches/geraetezustand-vor-…json` | automatic backup of the device state before "An Gerät senden" (send to device), a routing change or reset |
| `einstellungen.json` | settings file: consent to the risk notice (version, date) and remembered folder of the save dialog |
| `app.log` | output of the app, only when it runs via the launcher (for troubleshooting) |
| `examples/` | three examples: one to one, all to all, all empty |

**Öffnen…** (open) recognises three kinds of file: a complete document, a Studio 4 state and a device backup
(`geraetezustand-…json`). The device backup only replaces the settings in the Studio 4 window; it reaches the device only
with **An Gerät senden** (send to device).

## 6. Working with macOS MIDI and Logic
- While the app is running there are **sources "Studio 4 In 1–8"** (data from the MIDI inputs) and **destinations
  "Studio 4 Out 1–8"** (data to the outputs).
- **Logic Pro:** records from all sources. For output, create a track of the type **External MIDI**; set the **MIDI
  destination** (in the instrument settings) to "Studio 4 Out n". The ports do **not** appear in Audio MIDI Setup because they
  are virtual.
- A **Panic from the music program** (about 18,000 messages) keeps the line busy for about 30 seconds. Better use the app's
  **Panic button**.
- Route clock output of the music program only to ports whose output is not cabled back to the same-numbered input, or mute
  Clk there.

## 7. Typical tasks
1. **Controller without clock:** matrix: at the input where the controller is connected, click **Clk** (orange) →
   **An Gerät senden** (send to device).
2. **Switch a port off completely:** **M** on the port → tick **ALL** → **An Gerät senden**.
3. **Set up routing:** select cells with the rectangle → **Setzen** (set) → **An Gerät senden** → check in the bar
   "Routing im Gerät".
4. **Everything back to the start:** confirm **Reset…** (the old state is backed up) or open
   `examples/Studio4-3-Alles-leer.studio4.json` and send it.
5. **Restore an old device state:** **Öffnen…** (open) → `geraetezustand-vor-…json` → **An Gerät senden**.

## 8. Troubleshooting
| Problem | Possible cause and remedy |
|---|---|
| "Kein Adapter 06cd:0110 gefunden" (no adapter found) | firmware not loaded: `load_firmware.py`; plug the adapter in again; is the adapter claimed by another program? |
| "keine Zustandsantwort vom Studio 4" (no state reply from the Studio 4) | check the switches (**MIDI**, **1 MHz**, **1-8**), cable on port **A**, device on; **Verbinden** (connect) again (the app tries once by itself) |
| Device no longer responds, LEDs racing | MIDI loop or flood: switch the device off and on; check cable OUT n → IN n; mute Clk there |
| Ports not in Logic | is the app running? Restart Logic after starting the app; choose the port in the **instrument settings** (not in the sidebar) |
| Save dialog not visible | may be behind the browser; allow the automation permission for "System Events" |
| Second window is locked | intended: only one window; click **Hier weiterarbeiten** (continue here) or close the other window |
| Risk notice appears on every start | `einstellungen.json` not writable (check the permissions of the project folder) or a new version of the notice (then only once) |
| Everything locked, message "Zuerst den Risikohinweis annehmen" (accept the risk notice first) | reload the page and accept the notice, or quit the app |
| Page does not load | is the app running? Look at `app.log` in the project folder; is port 5129 in use? |
| Adapter hangs | plug it in again and reload the firmware |

## 9. Known limitations
- Which side of the device are the **inputs** and which the **outputs** is an assumption (patterns tested symmetrically so far).
- **Fast mode, SMPTE, Configure** exist only as interface and send nothing.
- Without the Opcode artwork (see README) the module tiles have no pictures.
- No automatic emergency brake for loops.

## 9a. Feedback welcome
Have you tested OMS STUDIO4 successfully on **another macOS version**, **another platform** (for example a Mac with an Apple
M-series chip) or with **another adapter**? **I would be very glad to hear from you!**
The easiest way is an **issue** in the GitHub repository using the template **"Testbericht / Test report / Rapport de test"**.
Helpful details:
1. the output of `.venv/bin/python tools/check_system.py`,
2. Mac model, macOS version, adapter and device,
3. what worked and what did not; for errors an excerpt from `app.log`.

Please do **not include personal data**. With your permission, successful tests are added to the
[compatibility list](../KOMPATIBILITAET.md).

## 10. Privacy and cookies
- **No cookies.** The app sets no cookies and uses no login.
- **Browser storage:** only for the "only one window" feature does the page store a random window ID in the browser's session
  storage (`sessionStorage`). It contains nothing about you and is deleted when the window is closed. Earlier versions stored
  the consent in the browser (`localStorage`, key `oms4_risiko`). This entry is no longer used and can be deleted via the
  browser data.
- **Nothing goes online:** the interface runs only on your computer (`127.0.0.1:5129`). The app loads no external content (no
  fonts, scripts or images from the internet), sends no usage statistics, does not check for updates and does not open any
  internet connection by itself. Only the download of the adapter firmware in the README goes online, and you run it yourself.
- **Local files:** what the app saves (`einstellungen.json`, `patches/`, backups, `app.log`) stays in your project folder.
- **For users in the EU (GDPR):** the author does **not request, collect, process or use any personal data**. He receives no
  data at all from the app. If you voluntarily send feedback (for example as an issue on GitHub), the privacy policy of that
  platform applies; please do not include personal data. This is not legal advice.

## 11. Licence and redistribution
OMS STUDIO4 is **Copyright (C) 2026 Achim Froehlich** and is licensed under the **GNU General Public License, version 2 or
later** (`GPL-2.0-or-later`, text in `LICENSE`), **without any warranty**. Redistribute only with the source code, `LICENSE`,
`LICENSES/`, `NOTICE.md`, `docs/HAFTUNG.md` and all copyright notices; **without** the Keyspan firmware and **without**
Opcode software or artwork. The sources and copyrights used are listed in the
[README](../../README.en.md#sources-and-copyrights-used) and in [NOTICE.md](../../NOTICE.md).
