#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Minimaler QuickDraw-PICT-Dekoder (Version 1 und 2) für die Opcode-Ressourcen.

Zeichnet Bitmaps/Pixmaps (BitsRect, PackBitsRect, DirectBits), Rechtecke, Linien
und merkt sich Texte. Reicht für die Bilder in OMS Setup, Studio Patches Editor
und im Studio-4-Treiber; kein vollständiger PICT-Interpreter.
"""
import struct
import zlib


def png(w, h, rgba):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def unpackbits(data, o, n_out):
    out = bytearray()
    while len(out) < n_out:
        c = data[o]; o += 1
        if c < 128:
            out += data[o:o + c + 1]; o += c + 1
        elif c > 128:
            out += bytes([data[o]]) * (257 - c); o += 1
    return bytes(out[:n_out]), o


class Pict:
    def __init__(self, data: bytes):
        self.b = data
        t, l, bt, r = struct.unpack_from(">hhhh", data, 2)
        self.ox, self.oy, self.w, self.h = l, t, max(1, r - l), max(1, bt - t)
        self.px = bytearray(b"\xff\xff\xff\xff" * (self.w * self.h))
        self.fg, self.bg = (0, 0, 0), (255, 255, 255)
        self.pen = (0, 0)
        self.texts, self.unknown = [], []
        self.v2 = data[10:14] == b"\x00\x11\x02\xff"
        self.o = 14 if self.v2 else 12
        self.run()

    # -- Zeichnen ----------------------------------------------------------
    def dot(self, x, y, c):
        x -= self.ox; y -= self.oy
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            self.px[i:i + 4] = bytes(c) + b"\xff"

    def fill(self, rect, c, frame=False):
        t, l, b, r = rect
        for y in range(t, b):
            for x in range(l, r):
                if not frame or y in (t, b - 1) or x in (l, r - 1):
                    self.dot(x, y, c)

    def line(self, a, b):
        (y0, x0), (y1, x1) = a, b
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.dot(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), self.fg)

    # -- Lesen -------------------------------------------------------------
    def u8(self):
        v = self.b[self.o]; self.o += 1; return v

    def u16(self):
        v = struct.unpack_from(">H", self.b, self.o)[0]; self.o += 2; return v

    def s16(self):
        v = struct.unpack_from(">h", self.b, self.o)[0]; self.o += 2; return v

    def rect(self):
        v = struct.unpack_from(">hhhh", self.b, self.o); self.o += 8; return v

    def rgb(self):
        v = struct.unpack_from(">HHH", self.b, self.o); self.o += 6; return tuple(c >> 8 for c in v)

    def bits(self, op):
        b = self.b
        direct = op == 0x9A
        if direct:
            self.o += 4
        row_bytes = self.u16(); pixmap = bool(row_bytes & 0x8000); row_bytes &= 0x3FFF
        top, left, bottom, right = self.rect()
        psize, cmp_count, clut = 1, 1, {0: (255, 255, 255), 1: (0, 0, 0)}
        if pixmap:
            _, pack_type = struct.unpack_from(">HH", b, self.o)
            psize, cmp_count = struct.unpack_from(">H", b, self.o + 18)[0], struct.unpack_from(">H", b, self.o + 20)[0]
            self.o += 36
            if not direct:
                flags, n = struct.unpack_from(">HH", b, self.o + 4); self.o += 8; clut = {}
                for i in range(n + 1):
                    v, r, g, bl = struct.unpack_from(">HHHH", b, self.o); self.o += 8
                    clut[i if flags & 0x8000 else v] = (r >> 8, g >> 8, bl >> 8)
        src = self.rect(); dst = self.rect(); self.o += 2
        if op in (0x91, 0x99, 0x9B):
            self.o += struct.unpack_from(">H", b, self.o)[0]
        h, w = bottom - top, right - left
        for y in range(h):
            if row_bytes < 8 or op in (0x90, 0x91):
                row = b[self.o:self.o + row_bytes]; self.o += row_bytes
            else:
                n = self.u16() if row_bytes > 250 else self.u8()
                if direct and psize == 16:
                    row, _ = unpackbits_words(b, self.o, row_bytes)
                else:
                    row, _ = unpackbits(b, self.o, row_bytes)
                self.o += n
            for x in range(w):
                if direct and psize == 32:
                    c = (row[w * (cmp_count - 3) + x], row[w * (cmp_count - 2) + x], row[w * (cmp_count - 1) + x])
                elif direct and psize == 16:
                    v = (row[2 * x] << 8) | row[2 * x + 1]
                    c = tuple(((v >> s) & 31) * 255 // 31 for s in (10, 5, 0))
                elif psize == 8:
                    c = clut.get(row[x], (0, 0, 0))
                elif psize == 4:
                    c = clut.get((row[x // 2] >> (4 if x % 2 == 0 else 0)) & 15, (0, 0, 0))
                elif psize == 2:
                    c = clut.get((row[x // 4] >> (6 - 2 * (x % 4))) & 3, (0, 0, 0))
                else:
                    bit = (row[x // 8] >> (7 - x % 8)) & 1
                    c = clut.get(bit, (0, 0, 0)) if pixmap else (self.fg if bit else self.bg)
                sx, sy = left + x, top + y
                if src[1] <= sx < src[3] and src[0] <= sy < src[2]:
                    self.dot(dst[1] + sx - src[1], dst[0] + sy - src[0], c)

    def run(self):
        b = self.b
        last_rect = (0, 0, 0, 0)
        while self.o < len(b):
            if self.v2:
                self.o += self.o & 1
                if self.o + 2 > len(b):
                    break
                op = self.u16()
            else:
                op = self.u8()
            if op == 0xFF or op == 0x00FF:
                break
            if op == 0x00 or op == 0x1E:
                pass
            elif op in (0x01,):
                n = self.u16(); self.o += n - 2
            elif op in (0x03, 0x05, 0x08, 0x0D, 0x15, 0x16, 0xA0, 0x23):
                if op == 0x23:
                    dh, dv = struct.unpack_from(">bb", b, self.o); new = (self.pen[0] + dv, self.pen[1] + dh)
                    self.line(self.pen, new); self.pen = new
                self.o += 2
            elif op == 0x04 or op == 0x11:
                self.o += 1
            elif op in (0x02, 0x09, 0x0A, 0x10):
                self.o += 8
            elif op in (0x06, 0x07, 0x0B, 0x0C, 0x0E, 0x0F, 0x21):
                if op == 0x21:
                    new = (self.s16(), self.s16()); self.line(self.pen, new); self.pen = new
                elif op == 0x0E:
                    self.o += 4
                elif op == 0x0F:
                    self.o += 4
                else:
                    self.o += 4
            elif op == 0x1A:
                self.fg = self.rgb()
            elif op == 0x1B:
                self.bg = self.rgb()
            elif op in (0x1C,):
                pass
            elif op in (0x1D, 0x1F):
                self.o += 6
            elif op == 0x20:
                a = (self.s16(), self.s16()); c = (self.s16(), self.s16()); self.line(a, c); self.pen = c
            elif op == 0x22:
                a = (self.s16(), self.s16()); dh, dv = struct.unpack_from(">bb", b, self.o); self.o += 2
                c = (a[0] + dv, a[1] + dh); self.line(a, c); self.pen = c
            elif op == 0x28:
                v, h = self.s16(), self.s16(); n = self.u8()
                self.texts.append((h, v, b[self.o:self.o + n].decode("mac_roman"))); self.o += n; self.pen = (v, h)
            elif op in (0x29, 0x2A):
                d = self.u8(); n = self.u8()
                self.pen = (self.pen[0] + (d if op == 0x2A else 0), self.pen[1] + (d if op == 0x29 else 0))
                self.texts.append((self.pen[1], self.pen[0], b[self.o:self.o + n].decode("mac_roman"))); self.o += n
            elif op == 0x2B:
                dh, dv = self.u8(), self.u8(); n = self.u8(); self.pen = (self.pen[0] + dv, self.pen[1] + dh)
                self.texts.append((self.pen[1], self.pen[0], b[self.o:self.o + n].decode("mac_roman"))); self.o += n
            elif op in (0x2C, 0x2E, 0x24, 0x25, 0x26, 0x27, 0x2F):
                self.o += self.u16()
            elif 0x30 <= op <= 0x37 or 0x40 <= op <= 0x47 or 0x50 <= op <= 0x57:
                r = self.rect(); last_rect = r
                kind = op & 7
                if op < 0x40:
                    if kind == 0: self.fill(r, self.fg, frame=True)
                    elif kind == 1: self.fill(r, self.fg)
                    elif kind == 2: self.fill(r, self.bg)
            elif 0x38 <= op <= 0x3F or 0x48 <= op <= 0x4F or 0x58 <= op <= 0x5F:
                if op == 0x38: self.fill(last_rect, self.fg, frame=True)
                elif op == 0x39: self.fill(last_rect, self.fg)
            elif 0x60 <= op <= 0x67:
                self.o += 12
            elif 0x68 <= op <= 0x6F:
                self.o += 4
            elif 0x70 <= op <= 0x77 or 0x80 <= op <= 0x87:
                self.o += self.u16()
            elif 0x78 <= op <= 0x7F or 0x88 <= op <= 0x8F:
                pass
            elif op in (0x90, 0x91, 0x98, 0x99, 0x9A, 0x9B):
                self.bits(op)
            elif op == 0xA1:
                self.o += 2; self.o += self.u16()
            elif op == 0x0C00:
                self.o += 24
            elif op == 0x02FF or op == 0x0011:
                pass
            else:
                self.unknown.append((hex(op), self.o)); break

    def to_png(self):
        return png(self.w, self.h, self.px)


def unpackbits_words(data, o, n_out):
    out = bytearray()
    while len(out) < n_out:
        c = data[o]; o += 1
        if c < 128:
            out += data[o:o + 2 * (c + 1)]; o += 2 * (c + 1)
        elif c > 128:
            out += data[o:o + 2] * (257 - c); o += 2
    return bytes(out[:n_out]), o
