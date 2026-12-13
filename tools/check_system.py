#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Systemprüfung: Erfüllt dieser Rechner die Voraussetzungen, und gehört er zu den getesteten Aufbauten?

    python tools/check_system.py

Die Ausgabe darf bei Rückmeldungen (Issues) mitgeschickt werden; sie enthält keine persönlichen Daten.
Das Programm ändert nichts und sendet nichts an den Adapter.
"""
import importlib
import platform
import shutil
import socket
import sys
from pathlib import Path

TESTED = {"macos": "15.5", "arch": "x86_64", "python": "3.9.6"}
rows = []


def add(status, name, detail=""):
    rows.append((status, name, detail))


def module(name, pip, required=True):
    try:
        m = importlib.import_module(name)
        try:
            from importlib.metadata import version
            ver = version(pip)
        except Exception:
            ver = "vorhanden"
        add("OK", f"Python-Paket {pip}", ver)
        return m
    except Exception as e:
        add("FEHLT" if required else "optional", f"Python-Paket {pip}", f"nicht importierbar ({type(e).__name__}); pip install {pip}")
        return None


mac = platform.mac_ver()[0]
arch = platform.machine()
py = platform.python_version()
add("INFO", "Betriebssystem", f"{platform.system()} {mac or platform.release()}")
add("INFO", "Architektur", arch)
add("OK" if sys.version_info >= (3, 9) else "FEHLT", "Python", f"{py} (benötigt: 3.9 oder neuer)")
verdict = []
if platform.system() != "Darwin":
    verdict.append("kein macOS: nicht vorgesehen")
else:
    if not mac.startswith(TESTED["macos"].split(".")[0] + "."):
        verdict.append(f"macOS {mac} ist ungetestet (getestet: {TESTED['macos']})")
    if arch != TESTED["arch"]:
        verdict.append(f"Architektur {arch} ist ungetestet (getestet: {TESTED['arch']})")
    if py.split(".")[:2] != TESTED["python"].split(".")[:2]:
        verdict.append(f"Python {py} ist ungetestet (getestet: {TESTED['python']})")

usb = module("usb", "pyusb")
module("flask", "flask")
module("rtmidi", "python-rtmidi")
module("machfs", "machfs", required=False)
module("macresources", "macresources", required=False)

backend = None
if usb:
    try:
        import usb.backend.libusb1 as lb
        backend = lb.get_backend()
    except Exception:
        backend = None
    if backend is None:
        hint = "brew install libusb"
        if arch == "arm64":
            hint += "; auf Apple Silicon evtl. zusätzlich: export DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib"
        add("FEHLT", "libusb", f"nicht gefunden ({hint})")
    else:
        add("OK", "libusb", "gefunden")
        try:
            import usb.core
            found = {d.idProduct for d in usb.core.find(find_all=True, idVendor=0x06CD, backend=backend)}
            if 0x0110 in found:
                add("OK", "Keyspan-Adapter", "06cd:0110 – Firmware geladen, bereit")
            elif 0x0113 in found:
                add("INFO", "Keyspan-Adapter", "06cd:0113 – ohne Firmware (load_firmware.py ausführen)")
            elif found:
                add("INFO", "Keyspan-Adapter", "anderes Keyspan-Gerät: " + ", ".join(f"06cd:{p:04x}" for p in sorted(found)) + " (nicht unterstützt)")
            else:
                add("INFO", "Keyspan-Adapter", "nicht gefunden (eingesteckt?)")
        except Exception as e:
            add("INFO", "Keyspan-Adapter", f"Abfrage nicht möglich ({type(e).__name__})")

add("OK" if shutil.which("osascript") else "FEHLT", "osascript (Sichern-Dialog)", shutil.which("osascript") or "nicht gefunden")
fw = Path(__file__).resolve().parent.parent / "usa28xb.fw"
add("OK" if fw.exists() else "INFO", "Firmware usa28xb.fw", "vorhanden" if fw.exists() else "fehlt (Download-Befehl im README)")
s = socket.socket()
s.settimeout(0.5)
busy = s.connect_ex(("127.0.0.1", 5129)) == 0
s.close()
add("INFO", "Port 5129", "belegt (läuft die App schon?)" if busy else "frei")

w = max(len(r[1]) for r in rows)
for status, name, detail in rows:
    print(f"{status:<9} {name:<{w}}  {detail}")
print()
missing = [r for r in rows if r[0] == "FEHLT"]
if missing:
    print("Ergebnis: Es fehlen Voraussetzungen (siehe FEHLT).")
if verdict:
    print("Hinweis: " + "; ".join(verdict) + ".")
    print("Das heißt nicht, dass es nicht läuft – es ist nur nicht geprüft. Ergebnisse bitte zurückmelden (docs/KOMPATIBILITAET.md).")
elif not missing:
    print("Ergebnis: entspricht dem getesteten Aufbau.")
sys.exit(0)
