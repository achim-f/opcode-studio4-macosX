# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Tests der MIDI-Verarbeitung:  .venv/bin/python -m unittest studio_patches.test_engine"""
import unittest

from studio_patches.engine import Engine, event_type, modify


def dest(device="Synth", channel=None):
    return {"type": "destination", "device": device, "channel": channel}


def engine(chain, **doc):
    e = Engine({"patches": [{"number": 1, "name": "T", "connections": [{"source": "KB", "chain": chain}]}], **doc})
    e.select(1)
    return e


NOTE_ON = bytes([0x90, 60, 100])
NOTE_OFF = bytes([0x80, 60, 0])


class EngineTest(unittest.TestCase):
    def test_event_types(self):
        self.assertEqual(event_type(b"\x90\x3c\x40"), "notes")
        self.assertEqual(event_type(b"\xf8"), "beat_clock")
        self.assertEqual(event_type(b"\xf0\x00\xf7"), "sysex")
        self.assertEqual(event_type(b"\xfe"), "active_sensing")

    def test_modify(self):
        self.assertEqual(modify(100, {"op": "add", "value": 50}), 127)
        self.assertEqual(modify(100, {"op": "scale", "value": 50}), 50)
        self.assertEqual(modify(100, {"op": "invert"}), 27)
        self.assertEqual(modify(100, {"op": "max", "value": 80}), 80)
        self.assertEqual(modify(10, {"op": "min", "value": 30}), 30)
        self.assertEqual(modify(10, {"op": "set", "value": 64}), 64)
        self.assertIsNone(modify(10, {"op": "filter"}))
        self.assertEqual(modify(3, {"map": list(range(127, -1, -1))}), 124)

    def test_direct_and_rechannel(self):
        self.assertEqual(engine(dest()).process("KB", NOTE_ON), [("Synth", NOTE_ON)])
        self.assertEqual(engine(dest(channel=5)).process("KB", NOTE_ON), [("Synth", bytes([0x94, 60, 100]))])
        self.assertEqual(engine(dest()).process("Other", NOTE_ON), [])

    def test_transposer(self):
        e = engine({"type": "transposer", "semitones": 12, "next": dest()})
        self.assertEqual(e.process("KB", NOTE_ON), [("Synth", bytes([0x90, 72, 100]))])
        self.assertEqual(e.process("KB", bytes([0x90, 120, 100])), [])
        self.assertEqual(e.process("KB", bytes([0xB0, 7, 1])), [("Synth", bytes([0xB0, 7, 1]))])

    def test_event_filter(self):
        e = engine({"type": "event_filter", "mode": "except", "types": ["active_sensing", "beat_clock"], "next": dest()})
        self.assertEqual(e.process("KB", b"\xfe"), [])
        self.assertEqual(len(e.process("KB", NOTE_ON)), 1)
        e = engine({"type": "event_filter", "mode": "only", "types": ["notes"], "controls": [64], "next": dest()})
        self.assertEqual(len(e.process("KB", bytes([0xB0, 64, 127]))), 1)
        self.assertEqual(e.process("KB", bytes([0xB0, 7, 127])), [])

    def test_note_splitter_follows_note_off(self):
        chain = {"type": "note_splitter", "outputs": [
            {"low": 0, "high": 59, "next": dest("Bass")},
            {"low": 60, "high": 127, "next": dest("Lead")}]}
        e = engine(chain)
        self.assertEqual(e.process("KB", NOTE_ON), [("Lead", NOTE_ON)])
        self.assertEqual(e.process("KB", NOTE_OFF), [("Lead", NOTE_OFF)])
        self.assertEqual(e.process("KB", bytes([0x90, 40, 90])), [("Bass", bytes([0x90, 40, 90]))])
        self.assertEqual(len(e.process("KB", bytes([0xB0, 1, 5]))), 2)

    def test_velocity_splitter(self):
        chain = {"type": "velocity_splitter", "outputs": [
            {"low": 1, "high": 80, "next": dest("Soft")}, {"low": 81, "high": 127, "next": dest("Hard")}]}
        e = engine(chain)
        self.assertEqual(e.process("KB", NOTE_ON), [("Hard", NOTE_ON)])
        self.assertEqual(e.process("KB", NOTE_OFF), [("Hard", NOTE_OFF)])

    def test_channel_splitter(self):
        chain = {"type": "channel_splitter", "outputs": [
            {"channels": [1], "channel": 10, "sys": False, "next": dest("Drums")},
            {"channels": [2, 3], "next": dest("Rest")}]}
        e = engine(chain)
        self.assertEqual(e.process("KB", NOTE_ON), [("Drums", bytes([0x99, 60, 100]))])
        self.assertEqual(e.process("KB", bytes([0x91, 60, 100])), [("Rest", bytes([0x91, 60, 100]))])
        self.assertEqual(e.process("KB", b"\xf8"), [("Rest", b"\xf8")])

    def test_modifiers_and_mappers(self):
        e = engine({"type": "velocity_mod", "op": "scale", "value": 50, "next": dest()})
        self.assertEqual(e.process("KB", NOTE_ON), [("Synth", bytes([0x90, 60, 50]))])
        self.assertEqual(e.process("KB", bytes([0x90, 60, 0])), [("Synth", bytes([0x90, 60, 0]))])
        e = engine({"type": "control_mod", "control": 7, "op": "max", "value": 100, "next": dest()})
        self.assertEqual(e.process("KB", bytes([0xB0, 7, 127])), [("Synth", bytes([0xB0, 7, 100]))])
        self.assertEqual(e.process("KB", bytes([0xB0, 1, 127])), [("Synth", bytes([0xB0, 1, 127]))])
        e = engine({"type": "control_mapper", "from": 1, "to": 74, "next": dest()})
        self.assertEqual(e.process("KB", bytes([0xB0, 1, 9])), [("Synth", bytes([0xB0, 74, 9]))])
        e = engine({"type": "program_mapper", "map": {"3": 40}, "next": dest()})
        self.assertEqual(e.process("KB", bytes([0xC0, 3])), [("Synth", bytes([0xC0, 40]))])
        e = engine({"type": "mono_at_mod", "op": "filter", "next": dest()})
        self.assertEqual(e.process("KB", bytes([0xD0, 50])), [])

    def test_patch_change_and_sequences(self):
        doc = {"patches": [
            {"number": 1, "name": "A", "connections": [{"source": "KB", "chain": dest("A")}],
             "end": [{"type": "all_notes_off", "device": "A"}]},
            {"number": 2, "name": "B", "connections": [{"source": "KB", "chain": dest("B")}],
             "start": [{"type": "program", "device": "B", "channel": 3, "value": 7}]}],
            "program_sources": [{"source": "Pedal", "change_patches": True}]}
        e = Engine(doc)
        e.select(1)
        out = e.process("Pedal", bytes([0xC0, 2]))
        self.assertEqual(len(out), 17)
        self.assertEqual(out[-1], ("B", bytes([0xC2, 7])))
        self.assertEqual(e.process("KB", NOTE_ON), [("B", NOTE_ON)])

    def test_map_curve_on_modifier_and_transposer(self):
        curve = list(range(127, -1, -1))
        e = engine({"type": "velocity_mod", "map": curve, "next": dest()})
        self.assertEqual(e.process("KB", NOTE_ON), [("Synth", bytes([0x90, 60, 27]))])
        e = engine({"type": "transposer", "map": [min(127, n + 7) for n in range(128)], "next": dest()})
        self.assertEqual(e.process("KB", NOTE_ON), [("Synth", bytes([0x90, 67, 100]))])

    def test_program_change_sources_modes(self):
        def doc(src):
            d = {"patches": [{"number": n, "name": str(n), "connections": []} for n in (1, 2, 5, 130)],
                 "program_sources": [src]}
            e = Engine(d)
            e.select(1)
            return e
        e = doc({"source": "P", "change_patches": True, "mode": "map", "map": {"9": 5}, "channel": 2})
        e.process("P", bytes([0xC0, 9]))                       # falscher Kanal
        self.assertEqual(e.current, 1)
        e.process("P", bytes([0xC1, 9]))
        self.assertEqual(e.current, 5)
        e.process("P", bytes([0xC1, 8]))                       # nicht in der Tabelle
        self.assertEqual(e.current, 5)
        e = doc({"source": "P", "change_patches": True, "mode": "extend"})
        e.process("P", bytes([0xB0, 0, 1]))
        e.process("P", bytes([0xC0, 2]))
        self.assertEqual(e.current, 130)
        e = doc({"source": "P", "change_patches": False})
        e.process("P", bytes([0xC0, 2]))
        self.assertEqual(e.current, 1)

    def test_patch_chain(self):
        d = {"patches": [{"number": n, "name": str(n), "connections": [{"source": "KB", "chain": dest(str(n))}]}
                         for n in (1, 2, 3)],
             "chain": {"steps": [1, 3, 2], "position": 0, "advance": {"source": "Pedal", "control": 64},
                       "enable": {"source": "Pedal", "control": 66}, "only_when_enabled": True,
                       "patch_change_sets_step": True},
             "program_sources": [{"source": "Pgm", "change_patches": True}]}
        e = Engine(d)
        e.select(1)
        e.process("Pedal", bytes([0xB0, 64, 127]))
        self.assertEqual(e.current, 3)
        e.process("Pedal", bytes([0xB0, 64, 0]))               # Loslassen schaltet nicht weiter
        self.assertEqual(e.current, 3)
        e.process("Pedal", bytes([0xB0, 66, 0]))               # Patchwechsel gesperrt
        e.process("Pedal", bytes([0xB0, 64, 127]))
        self.assertEqual(e.current, 3)
        e.process("Pedal", bytes([0xB0, 66, 127]))
        e.process("Pedal", bytes([0xB0, 64, 127]))
        self.assertEqual(e.current, 2)
        e.process("Pedal", bytes([0xB0, 64, 127]))             # Umlauf
        self.assertEqual(e.current, 1)
        e.process("Pgm", bytes([0xC0, 2]))                     # Programmwechsel setzt aktuellen Schritt
        self.assertEqual(d["chain"]["position"], 2)
        e.process("Pedal", bytes([0xB0, 64, 127]))
        self.assertEqual(e.current, 1)

    def test_virtual_instrument_and_controller(self):
        d = {"patches": [{"number": 1, "name": "T", "connections": [
                {"source": "Breath", "chain": dest("Pad")},
                {"source": "KB", "chain": dest("Pad")}]}],
             "virtual_instruments": [{"name": "Pad", "chain": {"type": "transposer", "semitones": -12,
                                                               "next": dest("Synth", 3)}}],
             "virtual_controllers": [{"name": "Breath", "source": "WX",
                                      "chain": {"type": "control_mapper", "from": 2, "to": 11}}]}
        e = Engine(d)
        e.select(1)
        self.assertEqual(e.process("KB", NOTE_ON), [("Synth", bytes([0x92, 48, 100]))])
        self.assertEqual(e.process("WX", bytes([0xB0, 2, 50])), [("Synth", bytes([0xB2, 11, 50]))])
        d["virtual_instruments"][0]["chain"] = {"type": "destination", "device": "Pad"}   # Schleife
        self.assertEqual(e.process("KB", NOTE_ON), [])


class Studio4StateTest(unittest.TestCase):
    def test_frame_and_apply(self):
        from studio_patches import studio4_state as s4
        st = s4.default_state()
        cmds = s4.encode(st)
        self.assertEqual(len(cmds), 8 * 7)
        self.assertTrue(all(c.startswith(bytes.fromhex("f0000016 02")) and c[-1] == 0xF7 for c in cmds))
        self.assertEqual({len(c) for c in cmds}, {24, 9, 11})          # Längen wie im Originaltreiber
        self.assertEqual(len(s4.apply(st, 1, NOTE_ON)), 8)
        st["routing"][0] = [False, True] + [False] * 6
        st["in_chan"][0][0] = 5
        st["out_mute"][1][4] = ["controls"]
        self.assertEqual(s4.apply(st, 1, NOTE_ON), [(2, bytes([0x94, 60, 100]))])
        self.assertEqual(s4.apply(st, 1, bytes([0xB0, 7, 1])), [])
        st["in_sys_mute"][0] = ["beat_clock"]
        self.assertEqual(s4.apply(st, 1, b"\xf8"), [])
        st["in_chan"][0][0] = None
        self.assertEqual(s4.apply(st, 1, NOTE_ON), [])

    def test_parse_probe_response(self):
        import glob, re
        from studio_patches import studio4_state as s4
        files = sorted(glob.glob("tests/fixtures/probe_*.txt") or glob.glob("analyse/studio4_driver/probe_*.txt"))
        if not files:
            self.skipTest("keine Probe-Datei vorhanden")
        text = open(files[-1]).read().split("Anfrage")[1]
        hexes = " ".join(l.strip() for l in text.splitlines()[1:] if re.fullmatch(r"[0-9a-f ]+", l.strip()))
        r = s4.parse_response(bytes.fromhex(hexes))
        self.assertEqual(r["chan_f0"], [list(range(16))] * 8)
        self.assertEqual(r["chan_f1"], [list(range(16))] * 8)
        self.assertEqual(r["mute_f0"], [[0] * 16] * 8)
        with self.assertRaises(ValueError):
            s4.parse_response(b"\xf0\x00")


class Studio4DeviceStateTest(unittest.TestCase):
    """Gegenprobe mit der echten Geräteantwort vom 13.11.2026."""

    def test_roundtrip_with_real_response(self):
        import pathlib, re
        from studio_patches import studio4_state as s4
        root = pathlib.Path(__file__).resolve().parent.parent
        text = next(p for p in (root / "tests/fixtures/probe_2026-11-13.txt", root / "analyse/studio4_driver/probe_2026-11-13.txt") if p.exists()).read_text()
        block = text.split("Anfrage ohne Vorspann")[1].split("Anfrage mit")[0]
        raw = bytes.fromhex("".join(re.findall(r"^    ([0-9a-f ]+)$", block, re.M)))
        parsed = s4.parse_response(raw)
        st = s4.from_device(parsed)
        self.assertEqual(st["in_sys_mute"], [["active_sensing"]] * 8)
        self.assertEqual(st["out_sys_mute"], [[]] * 8)
        self.assertEqual(st["in_chan"][0], list(range(1, 17)))
        self.assertEqual([[o + 1 for o in range(8) if row[o]] for row in st["routing"]],
                         [[2], [1, 3, 8], [2, 3], [], [], [], [], [1, 2]])
        t = s4.tables(st)                                   # zurück in Rohform: muss dem Gerät entsprechen
        for key in ("chan_f0", "chan_f1", "mute_f0", "mute_f1", "sys_f0", "sys_f1", "routing"):
            self.assertEqual(t[key], parsed[key], key)
        self.assertEqual(s4.unpack_routing(s4.pack_routing(0xA5C3)), 0xA5C3)


class Studio4DeadPortTest(unittest.TestCase):
    def test_dead_input_and_output(self):
        from studio_patches import studio4_state as s4
        st = s4.all_to_all_state()
        st["in_mute"][0] = [[n for n in s4.CHANNEL_TYPES] for _ in range(16)]
        st["in_sys_mute"][0] = list(s4.SYSTEM_TYPES)
        t = s4.tables(st)
        self.assertEqual(t["mute_f0"][0], [0x7F] * 16)          # alle sechs Ereignisarten auf allen 16 Kanälen
        self.assertEqual(t["sys_f0"][0], 0x7F)                  # alle fünf Systemarten
        self.assertEqual(s4.apply(st, 1, NOTE_ON), [])           # Eingang 1 ist tot
        self.assertEqual(s4.apply(st, 1, b"\xf8"), [])
        self.assertEqual(len(s4.apply(st, 2, NOTE_ON)), 8)       # Eingang 2 unberührt
        st["out_mute"][3] = [[n for n in s4.CHANNEL_TYPES] for _ in range(16)]
        st["out_sys_mute"][3] = list(s4.SYSTEM_TYPES)
        self.assertEqual(sorted(o for o, _ in s4.apply(st, 2, NOTE_ON)), [1, 2, 3, 5, 6, 7, 8])   # Ausgang 4 ist tot


class Studio4ClockMuteTest(unittest.TestCase):
    def test_clock_mute_only_blocks_clock_messages(self):
        from studio_patches import studio4_state as s4
        st = s4.all_to_all_state()
        st["in_sys_mute"][0] = ["beat_clock"]                       # Eingang 1: nur Clock stumm
        for msg in (b"\xf8", b"\xfa", b"\xfb", b"\xfc"):          # Clock, Start, Continue, Stop
            self.assertEqual(s4.apply(st, 1, msg), [], msg.hex())
        self.assertEqual(len(s4.apply(st, 1, NOTE_ON)), 8)          # Noten laufen weiter
        self.assertEqual(len(s4.apply(st, 1, b"\xf1\x00")), 8)      # Timecode ist keine Clock
        self.assertEqual(len(s4.apply(st, 2, b"\xf8")), 8)          # andere Eingänge unberührt
        st["out_sys_mute"][2] = ["beat_clock"]                      # Ausgang 3: nur Clock stumm
        self.assertEqual(sorted(o for o, _ in s4.apply(st, 2, b"\xf8")), [1, 2, 4, 5, 6, 7, 8])
        self.assertEqual(s4.tables(st)["sys_f0"][0], 0x10)          # Beat-Clock-Bit im Gerät


class LocalOnlyTest(unittest.TestCase):
    def test_foreign_requests_are_rejected(self):
        import os, tempfile
        os.environ["STUDIO_PATCHES_DOC"] = os.path.join(tempfile.mkdtemp(), "t.json")
        from studio_patches import app as A
        from pathlib import Path
        A.SETTINGS_PATH = Path(tempfile.mkdtemp()) / "einstellungen.json"
        A._remember(zustimmung={"version": A.CONSENT_VERSION, "datum": "test"})
        A.apply_doc(A.load_doc()); c = A.app.test_client()
        self.assertEqual(c.get("/api/doc", headers={"Host": "127.0.0.1:5129"}).status_code, 200)
        self.assertEqual(c.get("/api/doc", headers={"Host": "evil.example"}).status_code, 403)               # DNS-Rebinding
        self.assertEqual(c.post("/api/sync-device", json={"on": False}, headers={"Origin": "https://evil.example"}).status_code, 403)
        self.assertEqual(c.post("/api/sync-device", json={"on": False}, headers={"Sec-Fetch-Site": "cross-site"}).status_code, 403)
        self.assertEqual(c.post("/api/sync-device", json={"on": False}, headers={"Origin": "http://127.0.0.1:5129"}).status_code, 200)


class ConsentTest(unittest.TestCase):
    def test_nothing_happens_before_consent(self):
        import os, tempfile, json
        from pathlib import Path
        os.environ["STUDIO_PATCHES_DOC"] = os.path.join(tempfile.mkdtemp(), "t.json")
        from studio_patches import app as A
        A.SETTINGS_PATH = Path(tempfile.mkdtemp()) / "einstellungen.json"
        started = []
        orig = A.start_device
        A.start_device = lambda: started.append(True)
        try:
            A.apply_doc(A.load_doc()); c = A.app.test_client()
            self.assertFalse(c.get("/api/consent").get_json()["accepted"])
            self.assertEqual(c.post("/api/device/connect").status_code, 403)          # kein Gerätezugriff
            self.assertEqual(c.get("/api/device/state").status_code, 403)
            self.assertEqual(c.post("/api/sync-device", json={"on": False}).status_code, 403)
            self.assertEqual(c.get("/api/doc").status_code, 200)                      # Oberfläche darf laden
            self.assertEqual(c.get("/api/device").status_code, 200)                   # Statuslampe
            self.assertEqual(c.post("/api/consent", json={"accept": False}).status_code, 400)
            self.assertEqual(c.post("/api/consent", json={"accept": True}).status_code, 200)
            import time; time.sleep(0.2)
            self.assertTrue(started)                                                   # erst jetzt Gerät/MIDI
            saved = json.loads(A.SETTINGS_PATH.read_text())["zustimmung"]
            self.assertEqual(saved["version"], A.CONSENT_VERSION)                      # in der Einstellungsdatei
            self.assertTrue(c.get("/api/consent").get_json()["accepted"])
            self.assertEqual(c.post("/api/sync-device", json={"on": False}).status_code, 200)
        finally:
            A.start_device = orig


class SingleWindowTest(unittest.TestCase):
    def test_one_window_rules(self):
        import os, tempfile, time
        os.environ["STUDIO_PATCHES_DOC"] = os.path.join(tempfile.mkdtemp(), "t.json")
        from studio_patches import app as A
        A._tabs.update(seen={}, primary=None, token=0)
        c = A.app.test_client()
        post = lambda path, **b: c.post(path, json=b).get_json()
        self.assertFalse(post("/api/open")["existing"])                         # nichts offen -> Startprogramm öffnet ein Fenster
        a = post("/api/ping", tab="A"); self.assertTrue(a["primary"])           # erstes Fenster hat Vorrang
        b = post("/api/ping", tab="B"); self.assertFalse(b["primary"])          # zweites wird gesperrt
        self.assertEqual(b["tabs"], 2)
        self.assertTrue(post("/api/ping", tab="B", take=True)["primary"])       # „Hier weiterarbeiten“
        self.assertFalse(post("/api/ping", tab="A")["primary"])
        t0 = post("/api/ping", tab="B")["token"]
        self.assertTrue(post("/api/open")["existing"])                          # Startprogramm: schon offen -> neu laden
        self.assertEqual(post("/api/ping", tab="B")["token"], t0 + 1)           # Seite bemerkt das und lädt neu
        post("/api/bye", tab="B"); self.assertTrue(post("/api/ping", tab="A")["primary"])   # B geschlossen -> A wieder frei
        post("/api/bye", tab="A")
        self.assertFalse(post("/api/open")["existing"])
        old = A.TAB_TTL; A.TAB_TTL = 0.05                                       # Fenster ohne Meldung verfällt
        post("/api/ping", tab="C"); time.sleep(0.1)
        self.assertFalse(post("/api/open")["existing"]); A.TAB_TTL = old


if __name__ == "__main__":
    unittest.main()
