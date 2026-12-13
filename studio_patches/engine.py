# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""MIDI-Verarbeitung nach dem Vorbild von Opcode Studio Patches 2.3.8.

Ein Patch besteht aus Verbindungen. Jede Verbindung beginnt an einer MIDI-Quelle
und läuft durch eine Kette von Modulen bis zu einem oder mehreren Zielen:

    {"source": "Keyboard",
     "chain": {"type": "transposer", "semitones": 12,
               "next": {"type": "destination", "device": "Synth", "channel": 2}}}

Splitter haben statt "next" eine Liste "outputs"; jeder Ausgang trägt seine
Bedingung und eine eigene Fortsetzung "next".

Modultypen (Namen wie im Original, STR# 1027):
    event_filter       Event Type Filter
    note_splitter      Note Range Splitter
    velocity_splitter  Velocity Splitter
    splitter           Splitter
    channel_splitter   Channel Splitter/Modifier
    transposer         Transposer (auch mit Transpose-Map)
    velocity_mod, mono_at_mod, poly_at_mod, control_mod, pitch_bend_mod
    control_mapper     Control Number Mapper
    program_mapper     Program Change Mapper
    destination        MIDI Destination

Dokument-Erweiterungen (Fenster des Studio Patches Editors):
    virtual_instruments  [{"name", "chain"}]  benannte Kette; ein Destination-Modul mit diesem
                         Namen als "device" läuft durch die Kette weiter (die Kette endet in
                         echten Zielen)
    virtual_controllers  [{"name", "source", "chain"}]  benannte Kette hinter einer Quelle; ihr
                         offenes Ende ist der Ausgang, Verbindungen können den Namen als
                         "source" benutzen
    program_sources      [{"source", "change_patches", "channel", "mode": "none"|"map"|"extend",
                           "map": {"<Programm>": <Patch>}}]
                         none = Programmnummer ist Patchnummer; map = Tabelle; extend = Bank-
                         Select (Controller 0) × 128 + Programm [Deutung des Originalschalters]
    chain                {"steps": [Patchnummern], "position": Index, "advance": {"source",
                          "control", "channel"}, "enable": {"source", "control"},
                          "only_when_enabled": bool, "patch_change_sets_step": bool}
"""
from __future__ import annotations

EVENT_TYPES = ("active_sensing", "beat_clock", "timecode", "notes", "programs", "aftertouch",
               "poly_aftertouch", "pitch_bend", "sysex", "misc_system", "control")
MOD_OPS = ("add", "scale", "invert", "max", "min", "set", "filter")


def event_type(msg: bytes) -> str:
    s = msg[0]
    if s < 0xF0:
        return {0x80: "notes", 0x90: "notes", 0xA0: "poly_aftertouch", 0xB0: "control",
                0xC0: "programs", 0xD0: "aftertouch", 0xE0: "pitch_bend"}[s & 0xF0]
    if s == 0xF0:
        return "sysex"
    if s == 0xF1:
        return "timecode"
    if s in (0xF8, 0xFA, 0xFB, 0xFC):
        return "beat_clock"
    if s == 0xFE:
        return "active_sensing"
    return "misc_system"


def _clamp(v: float) -> int:
    return max(0, min(127, int(round(v))))


def modify(value: int, spec: dict):
    """Wendet eine Modifier-Einstellung auf einen Wert 0–127 an. None = Ereignis entfällt."""
    if spec.get("map"):
        return _clamp(spec["map"][value])
    op, amount = spec.get("op", "add"), spec.get("value", 0)
    if op == "add":
        return _clamp(value + amount)
    if op == "scale":
        return _clamp(value * amount / 100)
    if op == "invert":
        return 127 - value
    if op == "max":
        return min(value, _clamp(amount))
    if op == "min":
        return max(value, _clamp(amount))
    if op == "set":
        return _clamp(amount)
    if op == "filter":
        return None
    raise ValueError(f"unbekannte Operation {op!r}")


class Engine:
    """Führt den aktuellen Patch eines Patch-Dokuments aus."""

    def __init__(self, document: dict | None = None):
        self.document = document or {"patches": []}
        self.current = None                 # Patchnummer
        self._held = {}                     # (id(node), ch, note) -> Zustand für Note-Offs
        self.patch_changes_enabled = True   # Zustand des „Enable Patch Changes“-Controllers
        self.on_select = None               # Rückruf nach einem Patchwechsel: on_select(nummer)
        self._bank = {}                     # (Quelle, Kanal) -> letzter Bank-Select (CC 0)

    # -- Patchwechsel ------------------------------------------------------
    def patch(self, number=None):
        number = self.current if number is None else number
        return next((p for p in self.document.get("patches", []) if p["number"] == number), None)

    def select(self, number: int):
        """Wechselt den Patch. Liefert die zu sendenden Ereignisse (End-/Start-Sequenz)."""
        out = []
        old = self.patch()
        if old:
            out += self._sequence(old.get("end", []))
        self.current = number
        self._held.clear()
        chain = self.document.get("chain")
        if chain and chain.get("patch_change_sets_step") and number in chain.get("steps", []):
            steps = chain["steps"]
            if steps[chain.get("position", 0) % len(steps)] != number:
                chain["position"] = steps.index(number)
        new = self.patch()
        if new:
            out += self._sequence(new.get("start", []))
        if self.on_select:
            self.on_select(number)
        return out

    @staticmethod
    def _sequence(events):
        out = []
        for ev in events:
            dev, ch = ev["device"], (ev.get("channel", 1) - 1) & 15
            kind = ev["type"]
            if kind == "program":
                out.append((dev, bytes([0xC0 | ch, ev["value"] & 127])))
            elif kind == "control":
                out.append((dev, bytes([0xB0 | ch, ev["control"] & 127, ev["value"] & 127])))
            elif kind == "aftertouch":
                out.append((dev, bytes([0xD0 | ch, ev["value"] & 127])))
            elif kind == "pitch_bend":
                v = ev["value"] + 8192
                out.append((dev, bytes([0xE0 | ch, v & 127, (v >> 7) & 127])))
            elif kind == "sysex":
                try:
                    data = bytes.fromhex(ev["hex"])
                except ValueError:
                    continue                                  # ungültiger Hex-Text: Ereignis überspringen
                if data[:1] == b"\xf0" and data[-1:] == b"\xf7":
                    out.append((dev, data))
            elif kind == "all_notes_off":
                out += [(dev, bytes([0xB0 | c, 123, 0])) for c in range(16)]
        return out

    # -- Verarbeitung ------------------------------------------------------
    def _program_target(self, src, source, msg):
        """Patchnummer, auf die ein Program Change der Quelle zeigt (oder None)."""
        if not src.get("change_patches") or (msg[0] & 0xF0) != 0xC0:
            return None
        if src.get("channel") and (msg[0] & 15) + 1 != src["channel"]:
            return None
        mode, prog = src.get("mode", "none"), msg[1]
        if mode == "map":
            target = (src.get("map") or {}).get(str(prog))
            return None if target is None else int(target)
        if mode == "extend":
            return self._bank.get((source, msg[0] & 15), 0) * 128 + prog
        return prog

    def _chain_event(self, source, msg):
        """Patch Chain: Enable-Controller und Weiterschalten. Liefert Ausgabe oder None."""
        chain = self.document.get("chain")
        if not chain or not chain.get("steps") or (msg[0] & 0xF0) != 0xB0 or msg[0] >= 0xF0:
            return None
        en = chain.get("enable")
        if chain.get("only_when_enabled") and en and en.get("source") == source and en.get("control") == msg[1]:
            self.patch_changes_enabled = msg[2] >= 64
            return []
        adv = chain.get("advance")
        if adv and adv.get("source") == source and adv.get("control") == msg[1] \
                and (not adv.get("channel") or adv["channel"] == (msg[0] & 15) + 1):
            if msg[2] < 64 or (chain.get("only_when_enabled") and not self.patch_changes_enabled):
                return []                                     # Loslassen / gesperrt: verschluckt, schaltet nicht
            steps = chain["steps"]
            pos = (chain.get("position", 0) + 1) % len(steps)
            chain["position"] = pos
            return self.select(steps[pos])
        return None

    def process(self, source: str, msg: bytes):
        """Verarbeitet ein Ereignis einer Quelle; liefert [(Ziel, Bytes), …]."""
        msg = bytes(msg)
        out = []
        if msg[0] < 0xF0 and (msg[0] & 0xF0) == 0xB0 and msg[1] == 0:
            self._bank[(source, msg[0] & 15)] = msg[2]
        for src in self.document.get("program_sources", []):
            if src.get("source") == source:
                target = self._program_target(src, source, msg)
                if target is not None and self.patch(target) is not None:
                    return self.select(target)
        r = self._chain_event(source, msg)
        if r is not None:
            return r
        self._dispatch(source, msg, out, 0)
        return out

    def _dispatch(self, source, msg, out, depth):
        """Schickt ein Ereignis einer Quelle in die Verbindungen des aktuellen Patches und
        in die virtuellen Controller, die an dieser Quelle hängen."""
        if depth > 4:
            return
        patch = self.patch()
        if patch:
            for conn in patch.get("connections", []):
                if conn.get("source") == source and not conn.get("muted"):
                    self._run(conn.get("chain"), msg, out)
        for vc in self.document.get("virtual_controllers", []):
            if vc.get("source") == source:
                results = []
                self._run(vc.get("chain"), msg, [], emit=results.append)
                for r in results:
                    self._dispatch(vc["name"], r, out, depth + 1)

    def _run(self, node, msg, out, emit=None, depth=0):
        """Führt eine Kette aus. emit: Aufnehmer für das offene Ende (virtuelle Controller)."""
        while node is not None and msg is not None:
            kind = node["type"]
            if kind == "destination":
                ch = node.get("channel")
                if ch and msg[0] < 0xF0:
                    msg = bytes([(msg[0] & 0xF0) | ((ch - 1) & 15)]) + msg[1:]
                vi = next((v for v in self.document.get("virtual_instruments", [])
                           if v["name"] == node.get("device")), None)
                if vi is not None:
                    if depth < 4:
                        self._run(vi.get("chain"), msg, out, depth=depth + 1)
                    return
                out.append((node["device"], msg))
                return
            if kind in ("splitter", "note_splitter", "velocity_splitter", "channel_splitter"):
                for i, o in enumerate(node.get("outputs", [])):
                    m = self._split(node, i, o, msg)
                    if m is not None:
                        self._run(o.get("next"), m, out, emit, depth)
                return
            msg = getattr(self, "_" + kind)(node, msg)
            node = node.get("next")
        if emit is not None and msg is not None:
            emit(msg)

    # -- Splitter ------------------------------------------------------------
    def _split(self, node, index, o, msg):
        kind, status = node["type"], msg[0] & 0xF0
        is_note = msg[0] < 0xF0 and status in (0x80, 0x90)
        if kind == "splitter":
            return msg
        if kind == "channel_splitter":
            if msg[0] >= 0xF0:
                return msg if o.get("sys", True) else None
            if (msg[0] & 15) + 1 not in o.get("channels", list(range(1, 17))):
                return None
            ch = o.get("channel")
            return bytes([status | ((ch - 1) & 15)]) + msg[1:] if ch else msg
        if not is_note:
            return msg
        key = (id(node), index, msg[0] & 15, msg[1])
        if status == 0x80 or msg[2] == 0:                 # Note-Off folgt dem Note-On
            return msg if self._held.pop(key, None) else None
        value = msg[1] if kind == "note_splitter" else msg[2]
        lo, hi = o.get("low", 0), o.get("high", 127)
        if lo <= value <= hi:
            self._held[key] = True
            return msg
        return None

    # -- Module --------------------------------------------------------------
    def _event_filter(self, node, msg):
        mode = node.get("mode", "all")
        if mode == "all":
            return msg
        kind = event_type(msg)
        hit = kind in node.get("types", [])
        if kind == "control" and msg[1] in node.get("controls", []):
            hit = True
        return msg if hit == (mode == "only") else None

    def _transposer(self, node, msg):
        if msg[0] >= 0xF0 or (msg[0] & 0xF0) not in (0x80, 0x90, 0xA0):
            return msg
        table = node.get("map")
        note = table[msg[1]] if table else msg[1] + node.get("semitones", 0)
        if not 0 <= note <= 127:
            return None
        return bytes([msg[0], note]) + msg[2:]

    def _value_mod(self, node, msg, status, index, only_note_on=False):
        if msg[0] >= 0xF0 or (msg[0] & 0xF0) != status:
            return msg
        if only_note_on and msg[2] == 0:
            return msg
        v = modify(msg[index], node)
        if v is None:
            return None
        if only_note_on:
            v = max(1, v)                               # Velocity 0 wäre ein Note-Off
        return msg[:index] + bytes([v]) + msg[index + 1:]

    def _velocity_mod(self, node, msg):
        return self._value_mod(node, msg, 0x90, 2, only_note_on=True)

    def _mono_at_mod(self, node, msg):
        return self._value_mod(node, msg, 0xD0, 1)

    def _poly_at_mod(self, node, msg):
        return self._value_mod(node, msg, 0xA0, 2)

    def _control_mod(self, node, msg):
        if msg[0] < 0xF0 and (msg[0] & 0xF0) == 0xB0 and msg[1] == node.get("control", 7):
            return self._value_mod(node, msg, 0xB0, 2)
        return msg

    def _pitch_bend_mod(self, node, msg):
        # Vereinfachung gegenüber dem Original: gerechnet wird mit den oberen 7 Bit.
        if msg[0] >= 0xF0 or (msg[0] & 0xF0) != 0xE0:
            return msg
        v = modify(msg[2], node)
        if v is None:
            return None
        return bytes([msg[0], msg[1] if v == msg[2] else 0, v])

    def _control_mapper(self, node, msg):
        if msg[0] < 0xF0 and (msg[0] & 0xF0) == 0xB0 and msg[1] == node.get("from", 1):
            return bytes([msg[0], node.get("to", 1), msg[2]])
        return msg

    def _program_mapper(self, node, msg):
        if msg[0] < 0xF0 and (msg[0] & 0xF0) == 0xC0:
            table = node.get("map") or {}
            new = table.get(str(msg[1]), msg[1])
            return bytes([msg[0], int(new) & 127])
        return msg
