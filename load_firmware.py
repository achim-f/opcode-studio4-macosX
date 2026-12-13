#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Lädt die Keyspan-USA-28XB-Firmware in das RAM des Adapters (EZ-USB AN2131).

Ablauf nach dem im EZ-USB-Handbuch beschriebenen Verfahren (auch vom Linux-Treiber so benutzt, keyspan.c / ezusb.c):
  1. 8051 in Reset halten   (CPUCS 0x7F92 <- 1)
  2. alle Records per Vendor-Request 0xA0 ins RAM schreiben
  3. Reset loslassen        (CPUCS 0x7F92 <- 0)
Danach meldet sich der Adapter mit neuer Product-ID neu am USB an.

Das .fw-Format ist das Linux-ihex-Binärformat. Die Firmware gehört Keyspan (InnoSys) und wird weder mitgeliefert noch
verändert; Lizenzhinweis siehe NOTICE.md.

Aufruf:  .venv/bin/python load_firmware.py [usa28xb.fw]
"""
import struct
import sys
import time
from pathlib import Path

import usb.core

VENDOR = 0x06CD          # Keyspan
PID_PRE = 0x0113         # USA-28XB ohne Firmware
CPUCS = 0x7F92           # Reset-Register des AN2131
REQ_LOAD_INTERNAL = 0xA0


def parse_records(blob: bytes):
    """Linux-ihex-Binärformat: be32 Adresse, be16 Länge, Daten, auf 4 Byte aufgefüllt."""
    pos = 0
    while pos + 6 <= len(blob):
        addr, length = struct.unpack_from(">IH", blob, pos)
        if length == 0:
            return
        data = blob[pos + 6 : pos + 6 + length]
        if len(data) != length:
            raise ValueError(f"Record bei Offset {pos} ist abgeschnitten")
        yield addr, data
        pos += (6 + length + 3) & ~3
    raise ValueError("Kein End-Record gefunden")


def write_ram(dev, addr: int, data: bytes):
    n = dev.ctrl_transfer(0x40, REQ_LOAD_INTERNAL, addr, 0, data, timeout=3000)
    if n != len(data):
        raise IOError(f"Nur {n}/{len(data)} Bytes an 0x{addr:04x} geschrieben")


def flash(dev, records):
    """CPU anhalten, Records ins RAM schreiben, CPU starten."""
    write_ram(dev, CPUCS, b"\x01")
    for addr, data in records:
        write_ram(dev, addr, data)
    write_ram(dev, CPUCS, b"\x00")


def main():
    fw_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("usa28xb.fw")
    records = list(parse_records(fw_path.read_bytes()))
    total = sum(len(d) for _, d in records)
    print(f"{fw_path.name}: {len(records)} Records, {total} Bytes")

    dev = usb.core.find(idVendor=VENDOR, idProduct=PID_PRE)
    if dev is None:
        others = [f"{d.idProduct:04x}" for d in usb.core.find(find_all=True, idVendor=VENDOR)]
        sys.exit(f"Kein Adapter 06cd:{PID_PRE:04x} gefunden. Keyspan-Geräte am Bus: {others or 'keine'}")

    flash(dev, records)
    print("Firmware geschrieben, CPU gestartet. Warte auf Neuanmeldung …")

    for _ in range(20):
        time.sleep(0.5)
        found = [d.idProduct for d in usb.core.find(find_all=True, idVendor=VENDOR)]
        if found and PID_PRE not in found:
            print("Adapter neu angemeldet als " + ", ".join(f"06cd:{p:04x}" for p in found))
            return
    sys.exit("Adapter hat sich nicht mit neuer Product-ID gemeldet.")


if __name__ == "__main__":
    main()
