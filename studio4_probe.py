#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Erster Test am Gerät: fragt den Zustand des Studio 4 ab.

Sendet den aus dem Originaltreiber abgelesenen Befehl „Zustand anfordern“
(F0 00 00 16 02 30 00 F7) und zeigt, was zurückkommt. Der Originaltreiber
erwartet darauf eine Antwort von 584 Bytes. Es wird nichts am Gerät verändert.

    .venv/bin/python studio4_probe.py            # beide Adapter-Ports, 31250 Baud
    .venv/bin/python studio4_probe.py -p 0 -b 31250
"""
import argparse
import time

from keyspan import Keyspan

REQUEST = bytes.fromhex("f0 00 00 16 02 30 00 f7")
VARIANTS = (("ohne Vorspann", b""), ("mit F5 7F davor", b"\xf5\x7f"))


def hexdump(data: bytes, width: int = 24):
    for i in range(0, len(data), width):
        print("    " + data[i:i + width].hex(" "))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("-p", "--port", type=int, choices=(0, 1), help="nur diesen Adapter-Port")
    ap.add_argument("-b", "--baud", type=int, default=31250)
    ap.add_argument("-w", "--wait", type=float, default=1.5, help="Sekunden auf Antwort warten")
    args = ap.parse_args()
    ports = (args.port,) if args.port is not None else (0, 1)
    found = False
    with Keyspan() as ks:
        for idx in ports:
            port = ks.open(idx, baud=args.baud)
            time.sleep(0.3)
            idle = port.read()
            print(f"Port {idx}, {port.actual_baud:.0f} Baud – vorab empfangen: "
                  f"{len(idle)} Bytes, HSKi={port.status.get('hskia_cts')}")
            if idle:
                hexdump(idle[:96])
            for label, prefix in VARIANTS:
                port.write(prefix + REQUEST)
                time.sleep(args.wait)
                reply = port.read()
                print(f"  Anfrage {label}: {len(reply)} Bytes Antwort, Empfangsfehler {port.errors}")
                if reply:
                    found = True
                    hexdump(reply)
            port.close()
    print("Antwort erhalten." if found else
          "Keine Antwort. Kabel, Port (A/B), Schalter 1 MHz und Stromversorgung prüfen.")


if __name__ == "__main__":
    main()
