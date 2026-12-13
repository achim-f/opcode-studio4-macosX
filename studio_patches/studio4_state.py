# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Zustandsmodell des Studio 4: Routing, Channelizing und Muting.

Gesichert (Untersuchung des Original-Treibers zur Interoperabilität, bestätigt am Gerät; siehe docs/PROTOKOLL.md):
  * Befehlsrahmen  F0 00 00 16 02 <cmd> <unit*8+port> <daten> F7
  * vier Tabellen mit 16 Bytes je Port (cmd 04–07), zwei mit 1 Byte je Port
    (cmd 08, 09), Routing mit 3 Bytes je Port (cmd 0A)
  * die fünf Gruppen laut Clear-Dialog: Routings, Input Mutings, Output Mutings,
    Input Channelizing, Output Channelizing
  * Mute-Arten laut Originalgrafik: sechs kanalbezogene und fünf Systemarten

Gesichert (Stand 2026-11-13, Geräteantwort und Untersuchung des Original-Treibers):
  * die Tabellen bilden zwei Seiten: Seite „flag 0“ = Befehle 04 (Channelizing), 06 (Muting
    der sechs Ereignisarten), 08 (Muting der fünf Systemarten); Seite „flag 1“ = 05, 07, 09
  * in der Geräteantwort steht an den Stellen von 04/05 die Identität 0..15 je Port
    (Channelizing „Normal“), an denen von 06/07 überall 0 (nichts stumm)

NICHT gesichert und deshalb in ASSUMED gekapselt:
  * ob „flag 0“ die Eingänge oder die Ausgänge sind
  * die Bitbelegung innerhalb der Muting-Bytes und der Routing-Masken
Solange das nicht am Gerät bestätigt ist, darf encode() nur zur Anzeige und
zum Vergleich mit einem ausgelesenen Gerätezustand benutzt werden.
"""
from __future__ import annotations

PORTS = 8
CHANNEL_TYPES = ("notes", "programs", "aftertouch", "poly_aftertouch", "pitch_bend", "controls")
SYSTEM_TYPES = ("active_sensing", "beat_clock", "timecode", "sysex", "misc_system")

HEADER = bytes.fromhex("f0 00 00 16 02")

# Annahmen – am Gerät zu prüfen.
ASSUMED = {
    # Zuordnung der Seiten zu Ein-/Ausgang ist Deutung; die Gruppierung der Befehle je Seite ist gesichert.
    "cmd": {"in_chan": 0x04, "in_mute": 0x06, "in_sys_mute": 0x08,
            "out_chan": 0x05, "out_mute": 0x07, "out_sys_mute": 0x09, "routing": 0x0A},
    "chan_off": 0x7F,          # Kennwert für „Kanal aus“
}

# Aufbau der Antwort auf „F0 00 00 16 02 30 uu F7“ (gesichert, Geräteantwort 2026-11-13):
# 7 Byte Kopf F0 00 00 16 02 20 uu, dann 0x241 Byte Zustand, dann F7.
STATE_OFFSETS = {"chan_f0": 0x000, "chan_f1": 0x080, "mute_f0": 0x100, "mute_f1": 0x180,
                 "sys_f0": 0x200, "sys_f1": 0x208, "routing": 0x210}
STATE_LENGTH = 0x241


def parse_response(data: bytes) -> dict:
    """Zerlegt eine Zustandsantwort des Studio 4 in ihre Tabellen (Rohwerte, ohne Deutung)."""
    data = bytes(data)
    start = data.find(HEADER + b"\x20")
    if start < 0:
        raise ValueError("kein Zustandskopf F0 00 00 16 02 20 gefunden")
    body = data[start + 7:start + 7 + STATE_LENGTH]
    if len(body) < STATE_LENGTH or data[start + 7 + STATE_LENGTH:start + 8 + STATE_LENGTH] != b"\xf7":
        raise ValueError("Zustandsantwort unvollständig")
    ports = lambda off, n: [list(body[off + i * n:off + (i + 1) * n]) for i in range(PORTS)]
    return {"unit": data[start + 6],
            "chan_f0": ports(0x000, 16), "chan_f1": ports(0x080, 16),
            "mute_f0": ports(0x100, 16), "mute_f1": ports(0x180, 16),
            "sys_f0": list(body[0x200:0x208]), "sys_f1": list(body[0x208:0x210]),
            "routing": ports(0x210, 3), "rest": list(body[0x228:])}


def default_state() -> dict:
    """Werkszustand: jeder Eingang an alle Ausgänge, nichts stumm, Kanäle unverändert."""
    return {
        "routing": [[True] * PORTS for _ in range(PORTS)],            # [Eingang][Ausgang]
        "in_mute": [[[] for _ in range(16)] for _ in range(PORTS)],   # Listen von CHANNEL_TYPES
        "out_mute": [[[] for _ in range(16)] for _ in range(PORTS)],
        "in_sys_mute": [[] for _ in range(PORTS)],                    # Listen von SYSTEM_TYPES
        "out_sys_mute": [[] for _ in range(PORTS)],
        "in_chan": [list(range(1, 17)) for _ in range(PORTS)],        # Zielkanal 1–16 oder None = Off
        "out_chan": [list(range(1, 17)) for _ in range(PORTS)],
        "config": default_config(),
        "smpte": default_smpte(),
    }


def cleared_state() -> dict:
    """Alle Einstellungen gelöscht: nichts geroutet, nichts stumm, Kanäle unverändert („Normal“)."""
    st = default_state()
    st["routing"] = [[False] * PORTS for _ in range(PORTS)]
    return st


def identity_state() -> dict:
    """Eingang n auf Ausgang n (n = 1–8)."""
    st = cleared_state()
    st["routing"] = [[i == o for o in range(PORTS)] for i in range(PORTS)]
    return st


def all_to_all_state() -> dict:
    """Jeder Eingang auf jeden Ausgang."""
    st = cleared_state()
    st["routing"] = [[True] * PORTS for _ in range(PORTS)]
    return st


PRESETS = {"clear": cleared_state, "identity": identity_state, "all": all_to_all_state}


SPEEDS_STUDIO = ("1mhz", "fast")           # DLOG 128: „1 MHz“ / „Fast“
SPEEDS_MAC = (1, 1.33, 2, 4)               # DLOG 128: „Studio 4->Mac Speed“ (nur im Fast-Modus)
FRAME_RATES = ("24", "25", "30 Drop", "30")   # Deutung: übliche SMPTE-Raten; Auswahlliste im Original nicht ausgelesen
LEVELS = range(0, 11)


def default_config() -> dict:
    return {"studio_speed": "1mhz", "mac_speed": 1}


def default_smpte() -> dict:
    """Nur Oberflächenzustand – es wird nichts an das Gerät gesendet."""
    return {
        "reader": {"rate": "30", "format": "SMPTE", "full_msgs": False, "user_bits": [0, 0, 0, 0]},
        "striper": {"start": [1, 0, 0, 0], "stop_enabled": False, "stop": [1, 0, 10, 0], "frame_rate": "30",
                    "midi_format": "MTC", "level": 5, "user_bits": [0, 0, 0, 0], "running": False},
    }


def ensure(state: dict) -> dict:
    """Ergänzt Felder, die in älteren gespeicherten Zuständen fehlen."""
    state.setdefault("config", default_config())
    state.setdefault("smpte", default_smpte())
    return state


def validate_config(cfg: dict) -> dict:
    if cfg.get("studio_speed") not in SPEEDS_STUDIO:
        raise ValueError("Studio-4-Geschwindigkeit muss 1mhz oder fast sein")
    if cfg.get("mac_speed") not in SPEEDS_MAC:
        raise ValueError("Studio4->Mac-Geschwindigkeit muss 1, 1.33, 2 oder 4 sein")
    if cfg["studio_speed"] == "1mhz":
        cfg["mac_speed"] = 1                      # laut Originaltext „For Fast mode only“
    return cfg


def command(cmd: int, index: int, data: bytes) -> bytes:
    """Baut einen Befehl im gesicherten Rahmen."""
    if any(b > 0x7F for b in data):
        raise ValueError("Datenbytes müssen 7 Bit haben")
    return HEADER + bytes([cmd, index]) + bytes(data) + b"\xf7"


# Bitmasken der Ereignisarten (am Gerät bestätigt),
# in der Reihenfolge der Mute-Liste. Gesetztes Bit = stumm. Die Kanal-Bits folgen dem Statusbyte:
# 8x=01, 9x=02, Ax=04, Bx=08, Cx=10, Dx=20, Ex=40.
CHANNEL_MASKS = {"notes": 0x03, "programs": 0x10, "aftertouch": 0x20, "poly_aftertouch": 0x04,
                 "pitch_bend": 0x40, "controls": 0x08}
SYSTEM_MASKS = {"active_sensing": 0x04, "beat_clock": 0x10, "timecode": 0x01, "sysex": 0x02, "misc_system": 0x68}
ROUTING_KEEP = 0x1F        # untere 5 Bit des dritten Routing-Bytes gehören nicht zur Maske


def _mask(names, table) -> int:
    value = 0
    for n in names:
        value |= table[n]
    return value


def _names(value, table) -> list:
    return [n for n, m in table.items() if value & m == m]


def pack_routing(mask16: int, third: int = 0x10) -> bytes:
    """16-Bit-Maske → 3 Bytes, am Gerät bestätigt."""
    return bytes([(mask16 >> 9) & 0x7F, (mask16 >> 2) & 0x7F, (third & ROUTING_KEEP) | ((mask16 << 5) & 0x60)])


def unpack_routing(b) -> int:
    return (b[0] << 9) | (b[1] << 2) | ((b[2] >> 5) & 3)


# Deutung, am Gerät noch zu bestätigen: Seite 0 = Eingänge, Zeile der Routing-Tabelle = Eingang,
# Bit 15 der Maske = Ausgang 1.
SIDES = {"in": "f0", "out": "f1"}


def from_device(parsed: dict) -> dict:
    """Übersetzt eine zerlegte Zustandsantwort in den Zustand der Oberfläche."""
    st = default_state()
    for side, f in SIDES.items():
        st[side + "_chan"] = [[v + 1 if v < 16 else None for v in row] for row in parsed["chan_" + f]]
        st[side + "_mute"] = [[_names(v, CHANNEL_MASKS) for v in row] for row in parsed["mute_" + f]]
        st[side + "_sys_mute"] = [_names(v, SYSTEM_MASKS) for v in parsed["sys_" + f]]
    st["routing"] = [[bool(unpack_routing(row) & (0x8000 >> o)) for o in range(PORTS)] for row in parsed["routing"]]
    st["raw"] = {"routing_third": [row[2] for row in parsed["routing"]], "rest": parsed.get("rest", [])}
    return st


def tables(state: dict) -> dict:
    """Zustand der Oberfläche → Rohtabellen im Format der Geräteantwort."""
    third = (state.get("raw") or {}).get("routing_third") or [0x10] * PORTS
    out = {}
    for side, f in SIDES.items():
        out["chan_" + f] = [[ASSUMED["chan_off"] if ch is None else ch - 1 for ch in row] for row in state[side + "_chan"]]
        out["mute_" + f] = [[_mask(m, CHANNEL_MASKS) for m in row] for row in state[side + "_mute"]]
        out["sys_" + f] = [_mask(m, SYSTEM_MASKS) for m in state[side + "_sys_mute"]]
    out["routing"] = [list(pack_routing(sum(0x8000 >> o for o in range(PORTS) if row[o]), third[i]))
                      for i, row in enumerate(state["routing"])]
    return out


def encode(state: dict, unit: int = 0) -> list[bytes]:
    """Alle Schreibbefehle für den Zustand. Bitbelegung gesichert; Seiten-/Zeilendeutung siehe SIDES."""
    c, t, out = ASSUMED["cmd"], tables(state), []
    for p in range(PORTS):
        i = unit * 8 + p
        out.append(command(c["in_chan"], i, bytes(t["chan_f0"][p])))
        out.append(command(c["out_chan"], i, bytes(t["chan_f1"][p])))
        out.append(command(c["in_mute"], i, bytes(t["mute_f0"][p])))
        out.append(command(c["out_mute"], i, bytes(t["mute_f1"][p])))
        out.append(command(c["in_sys_mute"], i, bytes([t["sys_f0"][p]])))
        out.append(command(c["out_sys_mute"], i, bytes([t["sys_f1"][p]])))
        out.append(command(c["routing"], i, bytes(t["routing"][p])))
    return out


def apply(state: dict, source_port: int, msg: bytes) -> list[tuple[int, bytes]]:
    """Rechnet nach, was das Gerät mit einem Ereignis täte: [(Ausgang 1–8, Bytes), …].

    Dient der Vorschau in der Oberfläche; unabhängig von den Annahmen in encode().
    """
    from .engine import event_type
    p = source_port - 1
    kind = {"control": "controls"}.get(event_type(msg), event_type(msg))
    channel_msg = msg[0] < 0xF0

    def passes(mute, sys_mute, chan, m):
        if m[0] >= 0xF0:
            return None if kind in sys_mute else m
        ch = m[0] & 15
        if kind in mute[ch] or chan[ch] is None:
            return None
        return bytes([(m[0] & 0xF0) | (chan[ch] - 1)]) + m[1:]

    m = passes(state["in_mute"][p], state["in_sys_mute"][p], state["in_chan"][p], msg)
    if m is None:
        return []
    out = []
    for o in range(PORTS):
        if state["routing"][p][o]:
            r = passes(state["out_mute"][o], state["out_sys_mute"][o], state["out_chan"][o], m)
            if r is not None:
                out.append((o + 1, r))
    return out
