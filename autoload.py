#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Hintergrunddienst: erkennt den Keyspan-Adapter beim Einstecken, fragt per
Dialog nach und lädt dann die Firmware.

Läuft als LaunchAgent (siehe install_autoload.sh). Der Dienst fragt den USB-Bus
alle 1,5 s ab. Bei "Abbrechen" wird bis zum nächsten Einstecken nicht erneut
gefragt.
"""
import subprocess
import sys
import time
from pathlib import Path

import usb.core

from load_firmware import PID_PRE, VENDOR, flash, parse_records

PID_READY = 0x0110
FIRMWARE = Path(__file__).with_name("usa28xb.fw")
TITLE = "Opcode Studio 4"
POLL_SECONDS = 1.5


def log(msg: str):
    print(f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {msg}", flush=True)


def ask() -> bool:
    script = (
        'display dialog "Keyspan-Adapter erkannt.\\n\\nFirmware und Treiber für das '
        'Opcode Studio 4 jetzt laden?" with title "%s" '
        'buttons {"Abbrechen", "OK"} default button "OK" cancel button "Abbrechen" '
        'with icon note giving up after 60' % TITLE
    )
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    return r.returncode == 0 and "button returned:OK" in r.stdout


def notify(text: str):
    subprocess.run(["osascript", "-e",
                    f'display notification "{text}" with title "{TITLE}"'],
                   capture_output=True)


def wait_ready(timeout: float = 10.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if usb.core.find(idVendor=VENDOR, idProduct=PID_READY) is not None:
            return True
        time.sleep(0.3)
    return False


def main():
    records = list(parse_records(FIRMWARE.read_bytes()))
    log(f"Dienst gestartet, {len(records)} Firmware-Records bereit")
    declined = False
    while True:
        try:
            dev = usb.core.find(idVendor=VENDOR, idProduct=PID_PRE)
            if dev is None:
                declined = False
            elif not declined:
                log("Adapter ohne Firmware erkannt")
                if ask():
                    # Gerät neu suchen: während des Dialogs kann es abgezogen worden sein
                    dev = usb.core.find(idVendor=VENDOR, idProduct=PID_PRE)
                    if dev is None:
                        log("Adapter wurde vor dem Laden entfernt")
                    else:
                        flash(dev, records)
                        if wait_ready():
                            log("Firmware geladen, Adapter bereit (06cd:0110)")
                            notify("Adapter ist bereit.")
                        else:
                            log("Firmware geschrieben, aber Adapter meldet sich nicht neu")
                            notify("Firmware geladen, aber der Adapter meldet sich nicht.")
                else:
                    declined = True
                    log("Laden abgelehnt oder Dialog abgelaufen")
        except Exception as e:  # Dienst soll bei USB-Fehlern weiterlaufen
            log(f"Fehler: {e}")
            time.sleep(3)
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    sys.exit(main())
