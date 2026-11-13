#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
#
# Copyright (C) 1998-2000 InnoSys Incorporated.  All Rights Reserved
#
# This file is available under a BSD-style copyright
#
# (Dieser Vermerk steht hier gemäß der BSD-Bedingungen von keyspan_usa26msg.h; Volltext in NOTICE.md.)
#
# Abgeleitet aus dem Linux-Kernel-Treiber drivers/usb/serial/keyspan.c (GPL-2.0-or-later):
#   Copyright (C) 2000-2001 Hugh Blemings, Copyright (C) 2002 Greg Kroah-Hartman.
# Python-Übertragung und Anpassung an macOS/pyusb: 2026, Achim Froehlich (mit KI-Unterstützung, siehe README).
# Für diese Datei gelten die Bedingungen der GNU GPL Version 2 oder später (LICENSES/GPL-2.0-or-later.txt).
"""Userspace-Treiber für den Keyspan USA-28X/XB (USA26-Nachrichtenformat) über pyusb.

Herkunft (Einzelheiten und Lizenztexte: NOTICE.md):
  * Nachrichtenformat: keyspan_usa26msg.h (InnoSys, BSD-3-Clause)
  * Endpunkttabelle, Takt und Baudratenberechnung: Linux keyspan.c (GPL-2.0-or-later)
Die Firmware muss vorher mit load_firmware.py geladen sein (Adapter meldet sich dann als 06cd:0110).

Als Bibliothek:
    from keyspan import Keyspan
    with Keyspan() as ks:
        port = ks.open(0, baud=31250)
        port.write(b"\\x90\\x3c\\x40")
        data = port.read(timeout=1.0)

Als Werkzeug:
    .venv/bin/python keyspan.py selftest            # interner Loopback, ohne Kabel
    .venv/bin/python keyspan.py monitor -p 0 -b 31250
    .venv/bin/python keyspan.py send -p 0 -b 31250 90 3c 40
"""
import argparse
import queue
import sys
import threading
import time

import usb.core
import usb.util

VENDOR = 0x06CD
PRODUCT = 0x0110            # USA-28X / USA-28XB mit geladener Firmware
BAUDCLK = 12_000_000        # KEYSPAN_USA28X_BAUDCLK (aus keyspan.c)

# Endpunkte je Port (usa28x_device_details, aus keyspan.c)
EP_INDAT = (0x81, 0x83)
EP_OUTDAT = (0x01, 0x03)    # jeweils abwechselnd mit +1 (outdat_endp_flip)
EP_INACK = (0x85, 0x86)
EP_OUTCONT = (0x05, 0x06)
EP_INSTAT = 0x87

RXERROR_OVERRUN, RXERROR_PARITY, RXERROR_FRAMING, RXERROR_BREAK = 0x02, 0x04, 0x08, 0x10

# Reihenfolge der 32 Felder von keyspan_usa26_portControlMessage (keyspan_usa26msg.h, BSD-3-Clause)
CONTROL_FIELDS = (
    "setClocking", "baudLo", "baudHi", "externalClock_txClocking", "rxClocking",
    "setLcr", "lcr",
    "setFlowControl", "ctsFlowControl", "xonFlowControl", "xonChar", "xoffChar",
    "setTxTriState_setRts", "txTriState_rts", "setHskoa_setDtr", "hskoa_dtr",
    "setPrescaler", "prescaler",
    "forwardingLength", "reportHskiaChanges_dsrFlowControl", "txAckThreshold", "loopbackMode",
    "_txOn", "_txOff", "txFlush", "txBreak", "rxOn", "rxOff", "rxFlush", "rxForward",
    "returnStatus", "resetDataToggle",
)
STATUS_FIELDS = ("port", "hskia_cts", "gpia_dcd", "dsr", "ri", "_txOff", "_txXoff",
                 "rxEnabled", "controlResponse")


def calc_baud(baud: int, baudclk: int = BAUDCLK):
    """Nach keyspan_usa19w_calc_baud (keyspan.c, GPL-2.0-or-later): liefert (Teiler, Prescaler, tatsächliche Baudrate)."""
    b16 = baud * 16
    if b16 <= 0:
        raise ValueError("ungültige Baudrate")
    best, smallest = 0, None
    for i in range(8, 0x100):
        clk = baudclk * 8 // i
        div = clk // b16
        if div == 0:
            continue
        diff = abs(clk // div - b16)
        if smallest is None or diff < smallest:
            best, smallest = i, diff
    if not best:
        raise ValueError(f"Baudrate {baud} nicht einstellbar")
    div = (baudclk * 8 // best) // b16
    if div > 0xFFFF:
        raise ValueError(f"Baudrate {baud} zu niedrig")
    return div, best, baudclk * 8 / best / div / 16


class Port:
    def __init__(self, ks: "Keyspan", index: int):
        self.ks, self.index = ks, index
        self.rx = queue.Queue()
        self.errors = 0             # Zähler für Overrun/Parity/Framing
        self.status = {}
        self.actual_baud = None
        self._status_event = threading.Event()
        self._expect_rx = None      # erwarteter rxEnabled-Wert der nächsten Bestätigung
        self._flip = 0
        self._wlock = threading.Lock()
        self._settings = {}
        self._open = False
        self._started = False       # Lese-Threads laufen

    # -- Konfiguration ---------------------------------------------------
    def _send_setup(self, mode: str, **override):
        s = self._settings
        m = dict.fromkeys(CONTROL_FIELDS, 0)
        if mode == "open":
            div, prescaler, self.actual_baud = calc_baud(s["baud"])
            m.update(setClocking=0xFF, baudLo=div & 0xFF, baudHi=div >> 8,
                     setPrescaler=0xFF, prescaler=prescaler)
        lcr = {5: 0, 6: 1, 7: 2, 8: 3}[s["databits"]]
        lcr |= 0x04 if s["stopbits"] == 2 else 0
        lcr |= {"N": 0x00, "O": 0x08, "E": 0x18}[s["parity"]]
        m.update(setLcr=0xFF, lcr=lcr,
                 setFlowControl=0xFF, ctsFlowControl=int(s["cts_flow"]),
                 xonChar=17, xoffChar=19,
                 forwardingLength=s["forwarding_length"],
                 loopbackMode=int(s["loopback"]),
                 setTxTriState_setRts=0xFF, txTriState_rts=int(s["rts"]),
                 setHskoa_setDtr=0xFF, hskoa_dtr=int(s["dtr"]),
                 returnStatus=1)
        if mode == "open":
            m.update(_txOn=1, rxOn=1, rxFlush=1, resetDataToggle=0xFF)
        elif mode == "close":
            m.update(_txOff=1, rxOff=1, rxFlush=1)
        else:
            m.update(_txOn=1)
        m.update(override)
        # Nur eine Bestätigung mit passendem Empfängerzustand zählt, damit eine
        # liegengebliebene Statusmeldung (z. B. vom letzten Schließen) nicht als
        # Bestätigung durchgeht.
        self._expect_rx = {"open": 1, "close": 0}.get(mode)
        self._status_event.clear()
        self.ks.dev.write(EP_OUTCONT[self.index], bytes(m[f] for f in CONTROL_FIELDS), 1000)
        return self._status_event.wait(1.0)

    def set_lines(self, rts=None, dtr=None):
        """RTS (TX-Treiber aktiv) und DTR (HSKo-Ausgang) setzen."""
        if rts is not None:
            self._settings["rts"] = rts
        if dtr is not None:
            self._settings["dtr"] = dtr
        return self._send_setup("update")

    # -- Daten -----------------------------------------------------------
    def write(self, data: bytes):
        """Sendet Daten; blockiert, bis der Adapter alles angenommen hat."""
        with self._wlock:
            for off in range(0, len(data), 63):
                ep = EP_OUTDAT[self.index] + self._flip
                self._flip ^= 1
                # Erstes Byte jedes Pakets ist ein Steuerbyte (0 = nur Daten)
                self.ks.dev.write(ep, b"\x00" + bytes(data[off:off + 63]), 2000)

    def read(self, timeout: float = 0.0) -> bytes:
        """Liefert alle bisher empfangenen Bytes; wartet höchstens `timeout` auf die ersten."""
        chunks = []
        try:
            chunks.append(self.rx.get(timeout=timeout) if timeout else self.rx.get_nowait())
            while True:
                chunks.append(self.rx.get_nowait())
        except queue.Empty:
            pass
        return b"".join(chunks)

    def _handle_rx(self, pkt: bytes):
        if not pkt:
            return
        if pkt[0] & 0x80:           # jedes Byte hat ein eigenes Statusbyte
            out = bytearray()
            for i in range(0, len(pkt) - 1, 2):
                if pkt[i] & (RXERROR_OVERRUN | RXERROR_PARITY | RXERROR_FRAMING):
                    self.errors += 1
                out.append(pkt[i + 1])
            data = bytes(out)
        else:
            if pkt[0] & RXERROR_OVERRUN:
                self.errors += 1
            data = bytes(pkt[1:])
        if data:
            self.rx.put(data)

    def close(self):
        if self._open:
            self._open = False
            try:
                self._send_setup("close")
            except usb.core.USBError:
                pass


class Keyspan:
    def __init__(self):
        dev = usb.core.find(idVendor=VENDOR, idProduct=PRODUCT)
        if dev is None:
            raise RuntimeError("Kein Keyspan-Adapter 06cd:0110 gefunden – "
                               "zuerst load_firmware.py ausführen.")
        self.dev = dev
        dev.set_configuration(1)
        usb.util.claim_interface(dev, 0)
        self.ports = [Port(self, 0), Port(self, 1)]
        self._stop = threading.Event()
        self._threads = []
        self._spawn(EP_INSTAT, self._handle_status)

    def _spawn(self, ep, handler):
        t = threading.Thread(target=self._reader, args=(ep, handler), daemon=True)
        t.start()
        self._threads.append(t)

    def _reader(self, ep, handler):
        while not self._stop.is_set():
            try:
                pkt = self.dev.read(ep, 64, 100)
            except usb.core.USBTimeoutError:
                continue
            except usb.core.USBError as e:
                if not self._stop.is_set():
                    print(f"USB-Fehler auf Endpunkt 0x{ep:02x}: {e}", file=sys.stderr)
                return
            handler(bytes(pkt))

    def _handle_status(self, pkt: bytes):
        if len(pkt) != 9 or pkt[0] >= len(self.ports):
            return
        port = self.ports[pkt[0]]
        port.status = dict(zip(STATUS_FIELDS, pkt))
        if port.status["controlResponse"] and port._expect_rx in (None, port.status["rxEnabled"]):
            port._status_event.set()

    def open(self, index: int, baud: int = 31250, databits: int = 8, parity: str = "N",
             stopbits: int = 1, cts_flow: bool = False, rts: bool = True, dtr: bool = True,
             loopback: bool = False, forwarding_length: int = 1) -> Port:
        """Öffnet Port 0 oder 1. forwarding_length=1 liefert jedes Byte sofort (gut für MIDI)."""
        port = self.ports[index]
        port._settings = dict(baud=baud, databits=databits, parity=parity, stopbits=stopbits,
                              cts_flow=cts_flow, rts=rts, dtr=dtr, loopback=loopback,
                              forwarding_length=forwarding_length)
        if not port._started:
            port._started = True
            self._spawn(EP_INDAT[index], port._handle_rx)
            self._spawn(EP_INACK[index], lambda pkt: None)
        port._open = True
        self._synchronize(port)
        return port

    def _synchronize(self, port: Port):
        """Öffnet den Port und gleicht Host und Adapter mit zwei Prüfbytes ab.

        Zwei Dinge können nach dem Öffnen auseinanderlaufen:
        * Data-Toggle des Empfangs-Endpunkts: Der Adapter setzt seinen beim Öffnen
          zurück, macOS behält den des Hosts. Dann verwirft der Host das erste
          Empfangspaket. (Linux löst das mit clear_halt; das bringt die Firmware
          unter macOS gelegentlich zum Hängen.)
        * Wechsel der beiden Sende-Endpunkte: Der Adapter nimmt Pakete streng
          abwechselnd an. Liegt noch ein altes Paket im Puffer, ist er einen Schritt
          voraus.
        Die Prüfbytes laufen im internen Loopback bei abgeschaltetem Sendetreiber
        und sind zusätzlich MIDI-neutral (0xFD undefiniert, 0xFE Active Sensing).
        """
        index = port.index
        byte_time = 10 / port._settings["baud"]
        if not port._send_setup("open", loopbackMode=1, txTriState_rts=0):
            raise RuntimeError(f"Port {index}: Adapter hat die Konfiguration nicht bestätigt")
        time.sleep(max(0.02, 70 * byte_time))   # evtl. altes Paket im Puffer abfließen lassen
        port.read()
        port._flip = 0

        def collect(wanted: int, wait: float, tail: float) -> bytes:
            got, deadline, seen = b"", time.time() + wait, False
            while time.time() < deadline:
                got += port.read(timeout=0.01)
                if not seen and wanted in got:  # danach nur noch kurz auf Nachzügler warten
                    deadline = min(deadline, time.time() + tail)
                    seen = True
            return got

        wait, tail = max(0.15, 20 * byte_time), max(0.03, 4 * byte_time)
        self.dev.write(EP_OUTDAT[index], b"\x00\xfd", 500)
        collect(0xFD, wait, 0)                  # darf fehlen: gleicht den Toggle ab
        self.dev.write(EP_OUTDAT[index] + 1, b"\x00\xfe", 500)
        second = collect(0xFE, wait, tail)
        if 0xFE not in second:
            raise RuntimeError(f"Port {index}: Abgleich mit dem Adapter fehlgeschlagen")
        # Kommt das erste Prüfbyte erst jetzt, war der Adapter einen Schritt voraus.
        port._flip = 1 if 0xFD in second else 0
        if not port._send_setup("update"):
            raise RuntimeError(f"Port {index}: Adapter hat die Konfiguration nicht bestätigt")
        port.read()

    def close(self):
        for p in self.ports:
            p.close()
        self._stop.set()
        for t in self._threads:
            t.join(1.0)
        usb.util.dispose_resources(self.dev)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


# -- Kommandozeile ---------------------------------------------------------
def _selftest(args):
    payload = bytes(range(256)) * 2
    ok = True
    with Keyspan() as ks:
        for idx in (0, 1):
            port = ks.open(idx, baud=args.baud, loopback=True)
            port.write(payload)
            got, deadline = b"", time.time() + 3
            while len(got) < len(payload) and time.time() < deadline:
                got += port.read(timeout=0.2)
            good = got == payload
            ok &= good
            print(f"Port {idx}: {port.actual_baud:.0f} Baud, Loopback "
                  f"{len(got)}/{len(payload)} Bytes, {'OK' if good else 'FEHLER'}, "
                  f"RX-Fehler {port.errors}, Status {port.status}")
    return 0 if ok else 1


def _monitor(args):
    with Keyspan() as ks:
        port = ks.open(args.port, baud=args.baud)
        print(f"Port {args.port} offen mit {port.actual_baud:.0f} Baud, Status {port.status}. "
              "Abbruch mit Ctrl-C.")
        try:
            while True:
                data = port.read(timeout=0.5)
                if data:
                    print(f"{time.strftime('%H:%M:%S')}  {data.hex(' ')}", flush=True)
        except KeyboardInterrupt:
            pass
    return 0


def _send(args):
    data = bytes(int(b, 16) for b in args.bytes)
    with Keyspan() as ks:
        port = ks.open(args.port, baud=args.baud)
        port.write(data)
        time.sleep(args.wait)
        reply = port.read()
        print(f"gesendet: {data.hex(' ')}")
        print(f"empfangen: {reply.hex(' ') or '(nichts)'}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("selftest", _selftest), ("monitor", _monitor), ("send", _send)):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument("-b", "--baud", type=int, default=31250)
        if name != "selftest":
            p.add_argument("-p", "--port", type=int, default=0, choices=(0, 1))
        if name == "send":
            p.add_argument("-w", "--wait", type=float, default=0.5,
                           help="Sekunden auf Antwort warten")
            p.add_argument("bytes", nargs="+", help="Hex-Bytes, z. B. 90 3c 40")
    args = ap.parse_args()
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
