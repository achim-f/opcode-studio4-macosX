#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Erzeugt die Modulsymbole der Patch-Oberfläche aus DEINER eigenen Kopie des Studio Patches Editors.

    python tools/extract_assets.py "/Pfad/zu/Studio Patches Editor"

Gelesen wird die Resource-Fork (Typ 'cicn'). Akzeptiert werden die Programmdatei selbst (macOS liest die
Resource-Fork über `<Datei>/..namedfork/rsrc`) oder ein Dump der Resource-Fork (`.rsrc`).
Die erzeugten PNG-Dateien gehören Opcode bzw. dem jeweiligen Rechteinhaber und dürfen nicht weitergegeben werden.
"""
import argparse
import pathlib
import struct
import sys
import zlib

import macresources


def png(w, h, rgba):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def cicn(b):
    """Farbsymbol (QuickDraw 'cicn') in RGBA wandeln."""
    top, left, bot, right = struct.unpack_from(">hhhh", b, 6)
    w, h = right - left, bot - top
    row_bytes = struct.unpack_from(">H", b, 4)[0] & 0x3FFF
    psize = struct.unpack_from(">H", b, 32)[0]
    mask_rb, bmap_rb = struct.unpack_from(">H", b, 54)[0], struct.unpack_from(">H", b, 68)[0]
    o = 82
    mask = b[o:o + mask_rb * h]
    o += mask_rb * h + bmap_rb * h
    n = struct.unpack_from(">H", b, o + 6)[0] + 1
    o += 8
    clut = {}
    for i in range(n):
        v, r, g, bl = struct.unpack_from(">HHHH", b, o + 8 * i)
        clut[v if v < 256 else i] = (r >> 8, g >> 8, bl >> 8)
    o += 8 * n
    pix, out = b[o:o + row_bytes * h], bytearray()
    for y in range(h):
        for x in range(w):
            if psize == 8:
                idx = pix[y * row_bytes + x]
            elif psize == 4:
                idx = (pix[y * row_bytes + x // 2] >> (4 if x % 2 == 0 else 0)) & 15
            elif psize == 2:
                idx = (pix[y * row_bytes + x // 4] >> (6 - 2 * (x % 4))) & 3
            else:
                idx = (pix[y * row_bytes + x // 8] >> (7 - x % 8)) & 1
            alpha = 255 if (mask[y * mask_rb + x // 8] >> (7 - x % 8)) & 1 else 0
            out += bytes(clut.get(idx, (0, 0, 0))) + bytes([alpha])
    return w, h, bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("editor", help="Studio Patches Editor (Programmdatei oder .rsrc-Dump)")
    ap.add_argument("-o", "--out", default=str(pathlib.Path(__file__).resolve().parent.parent / "studio_patches/static/icons"))
    args = ap.parse_args()
    src = pathlib.Path(args.editor)
    fork = pathlib.Path(str(src) + "/..namedfork/rsrc")
    data = fork.read_bytes() if fork.exists() and fork.stat().st_size else src.read_bytes()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for r in macresources.parse_file(data):
        if r.type == b"cicn":
            try:
                w, h, px = cicn(bytes(r))
            except Exception as e:
                print(f"cicn {r.id}: übersprungen ({e})", file=sys.stderr)
                continue
            (out / f"cicn_{r.id}.png").write_bytes(png(w, h, px))
            n += 1
    print(f"{n} Symbole nach {out} geschrieben")
    return 0 if n else 1


if __name__ == "__main__":
    sys.exit(main())
