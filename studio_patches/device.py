# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Verbindung zum Studio 4 über den Keyspan-Adapter und zu macOS-MIDI.

Protokoll (am Gerät bestätigt, 2026-11-13):
  * `F0 00 00 16 02 40 01 F7` schaltet das Gerät in den Rechnerbetrieb, `… 40 00 F7` zurück.
    Im Rechnerbetrieb werden eingehende Daten mit `F5 <Kabel>` markiert; ohne ihn laufen
    sie unmarkiert durch.
  * `F5 <Kabel>` wählt den Port (1–8, bei zwei Geräten bis 16) für die folgenden Daten,
    beim Senden wie beim Empfangen. Werte über 0x11 setzen das Kabel auf 0 zurück.
  * `F0 00 00 16 02 30 uu F7` fordert den Zustand an; Antwort `F0 00 00 16 02 20 uu … F7`.

Der Zustand des Geräts wird hier nur gelesen. Schreibbefehle für Routing, Muting und
Channelizing gibt es absichtlich noch nicht (Bitbelegung ungeklärt).
"""
from __future__ import annotations

import collections
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from . import studio4_state  # noqa: E402

MODE_ON = bytes.fromhex("f0 00 00 16 02 40 01 f7")
MODE_OFF = bytes.fromhex("f0 00 00 16 02 40 00 f7")
STATE_REQUEST = bytes.fromhex("f0 00 00 16 02 30 00 f7")
STATE_HEADER = bytes.fromhex("f0 00 00 16 02 20")
# Länge eines Ereignisses nach Statusbyte (MIDI-Standard)
LENGTHS = {0x80: 3, 0x90: 3, 0xA0: 3, 0xB0: 3, 0xC0: 2, 0xD0: 2, 0xE0: 3,
           0xF1: 2, 0xF2: 3, 0xF3: 2, 0xF4: 1, 0xF5: 2, 0xF6: 1}


class Parser:
    """Zerlegt den Bytestrom des Studio 4 in Ereignisse je Kabel."""

    def __init__(self, on_event):
        self.on_event = on_event            # on_event(kabel, bytes)
        self.cable = 0
        self.buf = bytearray()
        self.need = 0
        self.status = 0                     # Running Status

    def feed(self, data: bytes):
        for b in data:
            if b >= 0xF8:                   # Echtzeit, darf überall dazwischen stehen
                self.on_event(self.cable, bytes([b]))
            elif self.buf[:1] == b"\xf0":   # innerhalb einer SysEx
                if b == 0xF7:
                    self.buf.append(b); self._emit()
                elif b >= 0x80:             # abgebrochene SysEx, neues Statusbyte
                    self.buf.clear(); self._status(b)
                else:
                    self.buf.append(b)
            elif b >= 0x80:
                self._status(b)
            else:
                if not self.buf:
                    if not self.status:
                        continue            # Datenbyte ohne Status: verwerfen
                    self.buf.append(self.status); self.need = LENGTHS[self.status & 0xF0]
                self.buf.append(b)
                if len(self.buf) >= self.need:
                    self._emit()

    def _status(self, b):
        self.buf.clear()
        if b == 0xF0:
            self.buf.append(b); self.status = 0
            return
        if b == 0xF7:
            return
        self.need = LENGTHS.get(b if b >= 0xF0 else b & 0xF0, 1)
        self.status = b if b < 0xF0 else 0
        self.buf.append(b)
        if self.need == 1:
            self._emit()

    def _emit(self):
        msg = bytes(self.buf); self.buf.clear()
        if msg[0] == 0xF5:
            self.cable = msg[1] if msg[1] <= 0x11 else 0
        else:
            self.on_event(self.cable, msg)


class Link:
    """Hält die Verbindung, verteilt eingehende Ereignisse und führt ein Protokoll."""

    def __init__(self, on_midi=None):
        self.on_midi = on_midi              # on_midi(kabel, bytes) für Daten von den MIDI-Eingängen
        self.ks = self.port = None
        self.error = None
        self.log = collections.deque(maxlen=300)
        self.seq = 0
        self.counters = {"rx": 0, "tx": 0}
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._state_event = threading.Event()
        self._state_raw = None
        self._tx_cable = None
        self.virtual = VirtualPorts(self)

    @property
    def connected(self):
        return self.port is not None

    def _note(self, direction, cable, msg: bytes):
        self.seq += 1
        text = msg.hex(" ") if len(msg) <= 24 else msg[:20].hex(" ") + f" … ({len(msg)} Bytes)"
        self.log.append({"seq": self.seq, "t": time.strftime("%H:%M:%S"), "dir": direction, "cable": cable, "hex": text})

    def connect(self, adapter_port: int = 0, baud: int = 31250):
        if self.connected:
            return
        from keyspan import Keyspan
        try:
            self.ks = Keyspan()
            self.port = self.ks.open(adapter_port, baud=baud)
        except Exception as e:
            self.error = str(e)
            self._teardown()
            raise
        self.error = None
        self._stop = threading.Event()
        self._tx_cable = None
        parser = Parser(self._incoming)
        threading.Thread(target=self._rx_loop, args=(self.port, parser, self._stop), daemon=True).start()
        self._write(MODE_ON)
        self._note("->", 0, MODE_ON)
        if not self.virtual.active:
            self.virtual.open()

    def disconnect(self):
        if not self.connected:
            return
        try:
            self._write(MODE_OFF)
            self._note("->", 0, MODE_OFF)
            time.sleep(0.05)
        except Exception:
            pass
        self._teardown()

    def _teardown(self):
        self._stop.set()        # die macOS-MIDI-Ports bleiben bestehen, solange die App läuft
        ks, self.ks, self.port = self.ks, None, None
        if ks is not None:
            try:
                ks.close()
            except Exception:
                pass

    def _rx_loop(self, port, parser, stop):
        while not stop.is_set():
            try:
                data = port.read(timeout=0.1)
            except Exception as e:
                self.error = f"Empfang abgebrochen: {e}"
                return
            if data:
                parser.feed(data)

    def _incoming(self, cable, msg):
        if msg[:1] == b"\xfe":
            return                                      # Active Sensing nicht protokollieren
        self.counters["rx"] += 1
        if msg.startswith(STATE_HEADER):
            self._state_raw = msg; self._state_event.set()
            self._note("<-", 0, msg)
            return
        self._note("<-", cable, msg)
        if cable >= 1:
            self.virtual.from_device(cable, msg)
            if self.on_midi:
                try:
                    self.on_midi(cable, msg)
                except Exception as e:                  # Verarbeitung darf den Empfang nicht stoppen
                    self.error = f"Verarbeitung: {e}"

    def _write(self, data: bytes):
        with self._lock:
            self.port.write(data)

    def send(self, cable: int, msg: bytes, note=True):
        """Sendet ein Ereignis an einen MIDI-Ausgang (Kabel 1–8)."""
        if not self.connected:
            raise RuntimeError("nicht verbunden")
        if not 1 <= cable <= 16:
            raise ValueError("Kabel muss zwischen 1 und 16 liegen")
        with self._lock:
            self.port.write(bytes([0xF5, cable]) + bytes(msg))
        self.counters["tx"] += 1
        if note:
            self._note("->", cable, bytes(msg))

    def write_frame(self, frame: bytes):
        """Sendet einen Befehl direkt an das Gerät (ohne Kabelmarkierung)."""
        if not self.connected:
            raise RuntimeError("nicht verbunden")
        if frame[:5] != bytes.fromhex("f0 00 00 16 02") or frame[-1:] != b"\xf7":
            raise ValueError("kein Studio-4-Befehl")
        self._write(frame)
        self._note("->", 0, frame)

    def panic(self, cables=range(1, 9)) -> int:
        cables = list(cables)
        """All Sound Off, All Notes Off und Sustain aus auf allen 16 Kanälen der Ports. Liefert die Zahl der Meldungen."""
        if not self.connected:
            raise RuntimeError("nicht verbunden")
        n = 0
        for cable in cables:
            for ch in range(16):
                for cc in (123, 120, 64):
                    self.send(cable, bytes([0xB0 | ch, cc, 0]), note=False)
                    n += 1
        self.seq += 1
        self.log.append({"seq": self.seq, "t": time.strftime("%H:%M:%S"), "dir": "->", "cable": 0,
                         "hex": f"PANIC: {n} Meldungen (All Sound Off, All Notes Off, Sustain aus) an Port " + ", ".join(map(str, cables))})
        return n

    def reset_mode(self):
        """Rechnerbetrieb des Geräts aus- und wieder einschalten (setzt die Kabelzuordnung zurück)."""
        self.write_frame(MODE_OFF)
        time.sleep(0.15)
        self.write_frame(MODE_ON)
        time.sleep(0.3)

    def read_state(self, timeout: float = 2.0) -> dict:
        if not self.connected:
            raise RuntimeError("nicht verbunden")
        self._state_event.clear()
        self._write(STATE_REQUEST)
        self._note("->", 0, STATE_REQUEST)
        if not self._state_event.wait(timeout):
            raise TimeoutError("keine Zustandsantwort vom Studio 4 (Schalter MIDI/Thru und 1 MHz prüfen)")
        return studio4_state.parse_response(self._state_raw)

    def status(self, since: int = 0) -> dict:
        return {"connected": self.connected, "error": self.error, "counters": self.counters,
                "virtual": self.virtual.active, "seq": self.seq,
                "log": [e for e in self.log if e["seq"] > since]}


class VirtualPorts:
    """Meldet die acht Ports des Studio 4 als MIDI-Quellen und -Ziele in macOS an."""

    def __init__(self, link: Link, count: int = 8):
        self.link, self.count = link, count
        self.outs, self.ins = {}, {}
        self.active = False
        self.error = None

    def open(self):
        try:
            import rtmidi
        except ImportError as e:
            self.error = f"python-rtmidi fehlt: {e}"
            return
        try:
            for n in range(1, self.count + 1):
                out = rtmidi.MidiOut(); out.open_virtual_port(f"Studio 4 In {n}")       # Quelle für Programme
                self.outs[n] = out
                inp = rtmidi.MidiIn(); inp.ignore_types(sysex=False, timing=False, active_sense=True)
                inp.open_virtual_port(f"Studio 4 Out {n}")                              # Ziel für Programme
                inp.set_callback(self._from_app, n)
                self.ins[n] = inp
            self.active = True
        except Exception as e:
            self.error = str(e)
            self.close()

    def close(self):
        for p in list(self.outs.values()) + list(self.ins.values()):
            try:
                p.close_port()
            except Exception:
                pass
            p.delete() if hasattr(p, "delete") else None
        self.outs, self.ins, self.active = {}, {}, False

    def from_device(self, cable, msg):
        out = self.outs.get(cable)
        if out is not None:
            out.send_message(list(msg))

    def _from_app(self, event, cable):
        msg, _ = event
        if not self.link.connected:
            return                                      # ohne Verbindung zum Gerät verwerfen
        try:
            self.link.send(cable, bytes(msg))
        except Exception as e:
            self.link.error = f"Senden von macOS-MIDI: {e}"
