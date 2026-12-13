#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
# Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
"""Studio Patches – Nachbau des Opcode Studio Patches Editors als lokale Web-App.

    .venv/bin/python -m studio_patches.app          # http://127.0.0.1:5129

Das Patch-Dokument liegt als JSON unter patches/. Die MIDI-Verarbeitung macht
studio_patches/engine.py. Solange keine Verbindung zum Studio 4 besteht, lassen
sich Patches über das Testfeld der Oberfläche ausprobieren.
"""
import argparse
import json
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

import re
import subprocess
import threading
import time

from . import studio4_state
from .device import Link
from .engine import Engine

ROOT = Path(__file__).resolve().parent
import os

DOC_PATH = Path(os.environ.get("STUDIO_PATCHES_DOC") or ROOT.parent / "patches" / "Studio Patches.json")
DOC_DIR = DOC_PATH.parent

DEFAULT_DOC = {
    "name": "Studio Patches",
    "devices": [{"name": f"Port {i}", "port": i, "controller": i == 1} for i in range(1, 9)],
    "program_sources": [],
    "current": 1,
    "patches": [{
        "number": 1, "name": "Durchschleifen",
        "connections": [{"source": "Port 1",
                         "chain": {"type": "destination", "device": "Port 2", "channel": None}}],
        "start": [], "end": [],
    }],
}

app = Flask(__name__, static_folder=str(ROOT / "static"), static_url_path="/static")
engine = Engine()
engine_lock = threading.Lock()


def _ports_of(name):
    return [d["port"] for d in engine.document.get("devices", []) if d["name"] == name]


def on_device_midi(cable, msg):
    """MIDI von einem Eingang des Studio 4: durch den aktuellen Patch und zurück ans Gerät."""
    if not engine.document.get("live", True):
        return
    with engine_lock:
        outputs = []
        for d in engine.document.get("devices", []):
            if d.get("port") == cable:
                outputs += engine.process(d["name"], msg)
    for device, m in outputs:
        for port in _ports_of(device):
            link.send(port, m)


link = Link(on_midi=on_device_midi)


def load_doc():
    if DOC_PATH.exists():
        return json.loads(DOC_PATH.read_text())
    return json.loads(json.dumps(DEFAULT_DOC))


def apply_doc(doc):
    engine.document = doc
    engine.current = doc.get("current")
    engine._held.clear()


LOCAL_HOSTS = {"127.0.0.1", "localhost", "[::1]"}


@app.before_request
def only_local():
    """Einfacher Schutz: nur Aufrufe an 127.0.0.1/localhost, und keine Befehle von fremden Webseiten (CSRF, DNS-Rebinding)."""
    host = request.host.rsplit(":", 1)[0] if not request.host.startswith("[") else request.host.split("]")[0] + "]"
    if host not in LOCAL_HOSTS:
        return jsonify(error="Nur lokale Aufrufe erlaubt."), 403
    if request.headers.get("Sec-Fetch-Site") == "cross-site":
        return jsonify(error="Aufruf von einer fremden Webseite abgelehnt."), 403
    origin = request.headers.get("Origin")
    if origin and request.method != "GET":
        from urllib.parse import urlparse
        if urlparse(origin).hostname not in {"127.0.0.1", "localhost", "::1"}:
            return jsonify(error="Befehle von fremden Webseiten sind nicht erlaubt."), 403
    # Ohne angenommenen Risikohinweis: kein Zugriff auf Gerät, MIDI oder Dateien (nur Hinweis, Beenden, Fensterverwaltung).
    if request.path.startswith("/api/") and not consent_ok() and request.path not in CONSENT_FREE:
        if request.method != "GET" or request.path.startswith("/api/device/"):
            return jsonify(error="Zuerst den Risikohinweis annehmen.", consent_required=True), 403


@app.get("/")
def index():
    return send_from_directory(ROOT / "static", "index.html")


@app.get("/api/doc")
def get_doc():
    return jsonify(engine.document)


@app.put("/api/doc")
def put_doc():
    doc = request.get_json(force=True)
    # Der Studio-4-Zustand wird auf einer eigenen Seite bearbeitet und darf beim
    # Sichern des Patch-Dokuments nicht verloren gehen.
    if "studio4" in engine.document:
        doc["studio4"] = engine.document["studio4"]
    if "sync_device" in engine.document:
        doc["sync_device"] = engine.document["sync_device"]
    DOC_DIR.mkdir(exist_ok=True)
    DOC_PATH.write_text(json.dumps(doc, indent=1, ensure_ascii=False))
    apply_doc(doc)
    return jsonify(ok=True)


@app.post("/api/doc/load")
def load_doc_file():
    """Lädt eine Datei: ganzes Dokument, Studio-4-Zustand oder eine Sicherung des Gerätezustands."""
    doc = request.get_json(force=True)
    if not isinstance(doc, dict):
        return jsonify(error="Die Datei enthält kein Dokument."), 400
    if isinstance(doc.get("patches"), list) and isinstance(doc.get("devices"), list):
        kind = "dokument"
        if "studio4" in doc:
            studio4_state.ensure(doc["studio4"])
    else:
        old = engine.document.get("studio4") or {}
        if "chan_f0" in doc and "routing" in doc:                        # Sicherung / Antwort des Geräts
            try:
                state = studio4_state.from_device(doc)
            except Exception as e:
                return jsonify(error=f"Gerätezustand nicht lesbar: {e}"), 400
            kind = "gerätezustand"
        elif "routing" in doc and "in_mute" in doc:                       # Studio-4-Zustand der Oberfläche
            state, kind = doc, "studio4-zustand"
        else:
            return jsonify(error="Die Datei ist kein OMS-Studio-4-Dokument, kein Studio-4-Zustand und keine Sicherung eines Gerätezustands."), 400
        for key in ("config", "smpte"):
            if key in old and key not in state:
                state[key] = old[key]
        doc = dict(engine.document)
        doc["studio4"] = studio4_state.ensure(state)
    DOC_DIR.mkdir(exist_ok=True)
    DOC_PATH.write_text(json.dumps(doc, indent=1, ensure_ascii=False))
    with engine_lock:
        apply_doc(doc)
    return jsonify(ok=True, kind=kind)


SETTINGS_PATH = ROOT.parent / "einstellungen.json"
SAVE_SCRIPT = """on run argv
  set theName to item 1 of argv
  set theDir to item 2 of argv
  tell application "System Events"
    activate
    set f to choose file name with prompt "Dokument sichern als" default name theName default location (POSIX file theDir as alias)
  end tell
  return POSIX path of f
end run"""


def _settings():
    try:
        return json.loads(SETTINGS_PATH.read_text())
    except Exception:
        return {}


def _remember(**values):
    cfg = _settings()
    cfg.update(values)
    SETTINGS_PATH.write_text(json.dumps(cfg, indent=1, ensure_ascii=False))


# ---- Zustimmung zum Risikohinweis: wird in einstellungen.json gespeichert (nur auf diesem Rechner) ----
# Ändert sich der Hinweistext wesentlich, CONSENT_VERSION erhöhen: dann wird erneut gefragt.
CONSENT_VERSION = "2026-12-13"
CONSENT_FREE = {"/api/consent", "/api/quit", "/api/ping", "/api/bye", "/api/open", "/api/device"}
_started = threading.Event()


def consent_ok():
    z = _settings().get("zustimmung") or {}
    return z.get("version") == CONSENT_VERSION


def start_device():
    """Erst nach der Zustimmung: macOS-MIDI-Ports anmelden, Studio 4 verbinden, Matrix nach dem aktuellen Patch setzen."""
    if _started.is_set():
        return
    _started.set()
    link.virtual.open()
    try:
        link.connect()
        print("Studio 4 verbunden")
    except Exception as e:
        print(f"Studio 4 noch nicht verbunden: {e}")
    if engine.current is not None:
        on_patch_selected(engine.current)
        print(f"Matrix nach Patch {engine.current} gesetzt")


@app.get("/api/consent")
def consent_status():
    z = _settings().get("zustimmung") or {}
    return jsonify(accepted=consent_ok(), version=CONSENT_VERSION, date=z.get("datum"))


@app.post("/api/consent")
def consent_accept():
    body = request.get_json(force=True, silent=True) or {}
    if body.get("accept") is not True:
        return jsonify(error="Ohne Zustimmung keine Nutzung. Bitte die App beenden."), 400
    _remember(zustimmung={"version": CONSENT_VERSION, "datum": time.strftime("%Y-%m-%d %H:%M:%S")})
    threading.Thread(target=start_device, daemon=True).start()
    return jsonify(accepted=True, version=CONSENT_VERSION)


def _ask_save_path(default_name, default_dir):
    """Zeigt den macOS-Sichern-Dialog. Gibt den gewählten Pfad zurück, None bei Abbruch."""
    r = subprocess.run(["osascript", "-e", SAVE_SCRIPT, default_name, default_dir], capture_output=True, text=True, timeout=900)
    if r.returncode != 0:
        if "-128" in r.stderr:
            return None
        raise RuntimeError(r.stderr.strip() or "Sichern-Dialog fehlgeschlagen")
    return r.stdout.strip()


@app.post("/api/doc/save-as")
def save_doc_as():
    """Sichert das Dokument über einen Sichern-Dialog; der Patchname wird Datei- und Dokumentname, der Ordner wird gemerkt."""
    body = request.get_json(force=True) if request.data else {}
    patch = engine.patch(body.get("number")) if body.get("number") is not None else None
    patch = patch or engine.patch(engine.current)
    name = (patch or {}).get("name") or engine.document.get("name") or "Studio Patches"
    safe = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "-", name).strip(" .") or "Studio Patches"
    folder = _settings().get("last_save_dir")
    if not folder or not Path(folder).is_dir():
        folder = str(DOC_DIR if DOC_DIR.is_dir() else Path.home())
    try:
        chosen = _ask_save_path(safe + ".studio4.json", folder)
    except Exception as e:
        return jsonify(error=str(e)), 500
    if not chosen:
        return jsonify(cancelled=True)
    target = Path(chosen).expanduser()
    if target.suffix.lower() != ".json":
        target = target.with_name(target.name + ".studio4.json")
    try:
        with engine_lock:
            engine.document["name"] = name
            target.write_text(json.dumps(engine.document, indent=1, ensure_ascii=False))
            _save_doc()
        _remember(last_save_dir=str(target.parent))
    except OSError as e:
        return jsonify(error=f"Datei konnte nicht geschrieben werden: {e}"), 500
    return jsonify(path=str(target), name=name)


# ---- Nur ein Browserfenster: Seiten melden sich regelmäßig; das Startprogramm fragt, ob schon eines offen ist ----
TAB_TTL = 90.0          # Hintergrund-Tabs werden vom Browser gedrosselt, daher großzügig
_tabs = {"seen": {}, "primary": None, "token": 0}
_tab_lock = threading.Lock()


def _prune(now):
    for t in [t for t, ts in _tabs["seen"].items() if now - ts > TAB_TTL]:
        del _tabs["seen"][t]
    if _tabs["primary"] not in _tabs["seen"]:
        _tabs["primary"] = None


@app.post("/api/ping")
def tab_ping():
    body = request.get_json(force=True, silent=True) or {}
    tab = str(body.get("tab", ""))[:64]
    now = time.time()
    with _tab_lock:
        if tab:
            _tabs["seen"][tab] = now
        _prune(now)
        if tab and (body.get("take") or _tabs["primary"] is None):
            _tabs["primary"] = tab
        return jsonify(token=_tabs["token"], primary=bool(tab) and _tabs["primary"] == tab, tabs=len(_tabs["seen"]))


@app.post("/api/bye")
def tab_bye():
    body = request.get_json(force=True, silent=True) or {}
    with _tab_lock:
        _tabs["seen"].pop(str(body.get("tab", "")), None)
        _prune(time.time())
    return jsonify(ok=True)


@app.post("/api/open")
def tab_open():
    """Vom Startprogramm aufgerufen: Ist schon ein Fenster offen? Dann sollen es die Seiten neu laden."""
    with _tab_lock:
        _prune(time.time())
        existing = bool(_tabs["seen"])
        if existing:
            _tabs["token"] += 1
    return jsonify(existing=existing)


@app.get("/studio4")
def studio4_page():
    return send_from_directory(ROOT / "static", "studio4.html")


def _studio4():
    return studio4_state.ensure(engine.document.setdefault("studio4", studio4_state.default_state()))


@app.get("/api/studio4")
def get_studio4():
    return jsonify(_studio4())


@app.put("/api/studio4")
def put_studio4():
    state = request.get_json(force=True)
    try:
        studio4_state.validate_config(state.get("config", studio4_state.default_config()))
    except ValueError as e:
        return jsonify(error=str(e)), 400
    engine.document["studio4"] = studio4_state.ensure(state)
    DOC_DIR.mkdir(exist_ok=True)
    DOC_PATH.write_text(json.dumps(engine.document, indent=1, ensure_ascii=False))
    return jsonify(ok=True)


@app.post("/api/rebuild")
def rebuild():
    """Rebuild All: Dokument neu einlesen, Zustände zurücksetzen, aktuellen Patch neu aufbauen."""
    engine._held.clear()
    engine.patch_changes_enabled = True
    out = engine.select(engine.current) if engine.current is not None else []
    return jsonify(outputs=[{"device": d, "hex": m.hex(" ")} for d, m in out])


@app.post("/api/studio4/test")
def test_studio4():
    body = request.get_json(force=True)
    try:
        msg = bytes.fromhex(body["hex"])
        if not msg or msg[0] < 0x80:
            raise ValueError("Ereignis muss mit einem Statusbyte beginnen")
    except ValueError as e:
        return jsonify(error=str(e)), 400
    out = studio4_state.apply(_studio4(), int(body["port"]), msg)
    return jsonify(outputs=[{"device": f"Out {o}", "hex": m.hex(" ")} for o, m in out])


@app.get("/api/device")
def device_status():
    st = link.status(int(request.args.get("since", 0)))
    st["live"] = engine.document.get("live", True)
    st["virtual_error"] = link.virtual.error
    return jsonify(st)


@app.post("/api/device/connect")
def device_connect():
    try:
        link.connect()
    except Exception as e:
        return jsonify(error=str(e)), 500
    return jsonify(link.status())


@app.post("/api/device/disconnect")
def device_disconnect():
    link.disconnect()
    return jsonify(link.status())


@app.post("/api/device/live")
def device_live():
    engine.document["live"] = bool(request.get_json(force=True).get("live"))
    return jsonify(live=engine.document["live"])


@app.get("/api/device/state")
def device_state():
    try:
        return jsonify(_read_state_retry())
    except Exception as e:
        return jsonify(error=str(e)), 500


@app.post("/api/device/state/import")
def device_state_import():
    """Liest den Zustand des Geräts und übernimmt ihn in das Studio-4-Fenster."""
    try:
        parsed = _read_state_retry()
    except Exception as e:
        return jsonify(error=str(e)), 500
    old = engine.document.get("studio4") or {}
    st = studio4_state.from_device(parsed)
    for key in ("config", "smpte"):
        if key in old:
            st[key] = old[key]
    engine.document["studio4"] = studio4_state.ensure(st)
    DOC_DIR.mkdir(exist_ok=True)
    DOC_PATH.write_text(json.dumps(engine.document, indent=1, ensure_ascii=False))
    return jsonify(ok=True)


@app.post("/api/quit")
def quit_app():
    """Beendet die App sauber: Gerät zurückschalten, MIDI-Ports abmelden, Prozess beenden."""
    def stop():
        try:
            link.disconnect()
            link.virtual.close()
        finally:
            os._exit(0)
    threading.Timer(0.3, stop).start()
    return jsonify(ok=True)


@app.post("/api/device/routing")
def device_routing():
    """Setzt am Gerät, an welche Ausgänge ein Eingang geroutet wird. Liest vorher und nachher den Zustand."""
    body = request.get_json(force=True)
    try:
        port = int(body["input"]); outs = sorted({int(o) for o in body["outputs"]})
        if not 1 <= port <= 8 or any(not 1 <= o <= 8 for o in outs):
            raise ValueError("Eingang und Ausgänge müssen zwischen 1 und 8 liegen")
        before = _read_state_retry()
        DOC_DIR.mkdir(exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        (DOC_DIR / f"geraetezustand-vor-aenderung-{stamp}.json").write_text(json.dumps(before))
        row = port - 1
        mask = sum(0x8000 >> (o - 1) for o in outs)
        frame = studio4_state.command(studio4_state.ASSUMED["cmd"]["routing"], row,
                                      studio4_state.pack_routing(mask, before["routing"][row][2]))
        link.write_frame(frame)
        time.sleep(0.3)
        after = link.read_state()
    except Exception as e:
        return jsonify(error=str(e)), 400
    rows = lambda st: [[o + 1 for o in range(8) if studio4_state.unpack_routing(r) & (0x8000 >> o)] for r in st["routing"]]
    return jsonify(frame=frame.hex(" "), before=rows(before), after=rows(after), backup=f"geraetezustand-vor-aenderung-{stamp}.json")


def _read_state_retry():
    """Zustand lesen; bei Ausbleiben der Antwort einmal neu verbinden (nach App-Start nötig)."""
    try:
        return link.read_state()
    except TimeoutError:
        link.disconnect()
        time.sleep(1.5)
        link.connect()
        time.sleep(2)
        return link.read_state()


@app.post("/api/device/studio4/apply")
def device_apply():
    """Schreibt einen ganzen Zustand (Vorlage oder übergebenen Zustand) ins Gerät. Sichert vorher, prüft hinterher."""
    body = request.get_json(force=True)
    try:
        if body.get("current"):
            state = _studio4()
        elif "preset" in body:
            state = studio4_state.PRESETS[body["preset"]]()
        else:
            state = studio4_state.ensure(body["state"])
        before = _read_state_retry()
        DOC_DIR.mkdir(exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = DOC_DIR / f"geraetezustand-vor-aenderung-{stamp}.json"
        backup.write_text(json.dumps(before))
        frames = studio4_state.encode(state)
        for f in frames:
            link.write_frame(f)
            time.sleep(0.03)
        time.sleep(0.4)
        after = link.read_state()
    except Exception as e:
        return jsonify(error=str(e)), 400
    want = studio4_state.tables(state)
    mismatch = [k for k in want if want[k] != after[k]]
    rows = lambda st: [[o + 1 for o in range(8) if studio4_state.unpack_routing(r) & (0x8000 >> o)] for r in st["routing"]]
    return jsonify(frames=len(frames), backup=str(backup), mismatch=mismatch, before=rows(before), after=rows(after))


@app.post("/api/device/panic")
def device_panic():
    """Beendet alle hängenden Töne: All Sound Off, All Notes Off und Sustain aus auf allen Ports und Kanälen."""
    if not link.connected:
        return jsonify(error="Nicht mit dem Studio 4 verbunden."), 400
    body = request.get_json(silent=True) or {}
    ports = [int(x) for x in body.get("ports", range(1, 9)) if 1 <= int(x) <= 16]
    try:
        n = link.panic(ports)
        engine._held.clear()
    except Exception as e:
        return jsonify(error=str(e)), 500
    return jsonify(ok=True, messages=n, ports=ports)


@app.post("/api/device/reset")
def device_reset():
    """Reset: Gerätezustand sichern und leeren (beendet auch Schleifen im Gerät), Rechnerbetrieb neu starten, Panic."""
    if not link.connected:
        return jsonify(error="Nicht mit dem Studio 4 verbunden."), 400
    try:
        state = studio4_state.cleared_state()
        before = _read_state_retry()
        DOC_DIR.mkdir(exist_ok=True)
        backup = DOC_DIR / f"geraetezustand-vor-reset-{time.strftime('%Y%m%d-%H%M%S')}.json"
        backup.write_text(json.dumps(before))
        frames = studio4_state.encode(state)
        for f in frames:
            link.write_frame(f)
            time.sleep(0.03)
        time.sleep(0.4)
        link.reset_mode()
        messages = link.panic()
        with engine_lock:
            engine._held.clear()
        after = _read_state_retry()
    except Exception as e:
        return jsonify(error=str(e)), 400
    want = studio4_state.tables(state)
    mismatch = [k for k in want if want[k] != after[k]]
    old = engine.document.get("studio4") or {}
    new = studio4_state.ensure(state)
    for key in ("config", "smpte"):
        if key in old:
            new[key] = old[key]
    with engine_lock:
        engine.document["studio4"] = new
        _save_doc()
    return jsonify(frames=len(frames), messages=messages, backup=str(backup), mismatch=mismatch)


MODULE_NAMES = {"event_filter": "Event Type Filter", "note_splitter": "Note Range Splitter", "velocity_splitter": "Velocity Splitter",
                "channel_splitter": "Channel Splitter", "transposer": "Transposer", "velocity_mod": "Velocity Modifier",
                "mono_at_mod": "Mono Aftertouch Modifier", "poly_at_mod": "Poly Aftertouch Modifier", "control_mod": "Control Value Modifier",
                "control_mapper": "Control Number Mapper", "pitch_bend_mod": "Pitch Bend Modifier", "program_mapper": "Program Change Mapper"}


def _port_of(name):
    return next((d["port"] for d in engine.document.get("devices", []) if d["name"] == name), None)


def _name_of(port):
    return next((d["name"] for d in engine.document.get("devices", []) if d["port"] == port), f"Port {port}")


def _save_doc():
    DOC_DIR.mkdir(exist_ok=True)
    DOC_PATH.write_text(json.dumps(engine.document, indent=1, ensure_ascii=False))


def _targets(node, notes):
    """Alle Ausgänge (Ports), die eine Kette erreicht. Module, die das Gerät nicht kann, landen in notes."""
    if node is None:
        return []
    t = node["type"]
    if t == "destination":
        if node.get("channel"):
            notes.add("Kanalumsetzung am Ziel")
        port = _port_of(node.get("device"))
        return [port] if port else []
    res = []
    if t != "splitter":
        notes.add(MODULE_NAMES.get(t, t))
    if "outputs" in node:
        for o in node["outputs"]:
            res += _targets(o.get("next"), notes)
        return res
    return _targets(node.get("next"), notes)


def routing_of_patch(patch):
    """Matrix für einen Patch: nur reine Verbindungen (Splitter und Ziele, ohne Bearbeitung) –
    Verbindungen mit Modulen verarbeitet der Rechner, sie würden im Gerät doppelt ankommen."""
    routing = [[False] * 8 for _ in range(8)]
    for c in (patch or {}).get("connections", []):
        src = _port_of(c.get("source"))
        notes = set()
        outs = _targets(c.get("chain"), notes)
        if src is None or notes:
            continue
        for o in outs:
            routing[src - 1][o - 1] = True
    return routing


def on_patch_selected(number):
    """Die Matrix im Studio-4-Fenster folgt dem gewählten Patch, auf Wunsch auch das Gerät."""
    routing = routing_of_patch(engine.patch(number))
    state = _studio4()
    state["routing"] = routing
    _save_doc()
    if engine.document.get("sync_device") and link.connected:
        try:
            raw = studio4_state.tables(state)["routing"]
            for i, row in enumerate(raw):
                link.write_frame(studio4_state.command(studio4_state.ASSUMED["cmd"]["routing"], i, bytes(row)))
                time.sleep(0.02)
        except Exception as e:
            link.error = f"Routing beim Patchwechsel nicht ins Gerät geschrieben: {e}"


engine.on_select = on_patch_selected


@app.post("/api/sync-device")
def sync_device_setting():
    engine.document["sync_device"] = bool(request.get_json(force=True).get("on"))
    _save_doc()
    return jsonify(on=engine.document["sync_device"])


@app.post("/api/patch/from-device")
def patch_from_device():
    """Legt aus dem Routing im Studio-4-Fenster einen neuen Patch an (Eingang → Ausgänge)."""
    st = _studio4(); conns = []
    for i in range(8):
        outs = [o + 1 for o in range(8) if st["routing"][i][o]]
        if not outs:
            continue
        dests = [{"type": "destination", "device": _name_of(o), "channel": None} for o in outs]
        chain = dests[0] if len(dests) == 1 else {"type": "splitter", "outputs": [{"next": d} for d in dests]}
        conns.append({"source": _name_of(i + 1), "chain": chain})
    if not conns:
        return jsonify(error="Im Studio-4-Fenster ist nichts geroutet."), 400
    used = {p["number"] for p in engine.document["patches"]}
    number = next((k for k in range(1, 128) if k not in used), None)
    if number is None:
        return jsonify(error="Ein Dokument kann höchstens 128 Patches enthalten."), 400
    with engine_lock:
        engine.document["patches"].append({"number": number, "name": "Geräte-Routing", "connections": conns, "start": [], "end": []})
        _save_doc()
    return jsonify(ok=True, number=number, connections=len(conns))


@app.post("/api/patch/to-device")
def patch_to_device():
    """Setzt das Routing im Studio-4-Fenster nach einem Patch. Module, die das Gerät nicht kann, brauchen eine Bestätigung."""
    body = request.get_json(force=True)
    patch = engine.patch(int(body["number"]))
    if patch is None:
        return jsonify(error="Patch nicht gefunden."), 400
    notes, routing = set(), [[False] * 8 for _ in range(8)]
    for c in patch.get("connections", []):
        src = _port_of(c.get("source"))
        if src is None:
            notes.add("Quelle ohne Port")
            continue
        for out in _targets(c.get("chain"), notes):
            routing[src - 1][out - 1] = True
    if notes and not body.get("force"):
        return jsonify(needs_confirm=True, unsupported=sorted(notes)), 409
    with engine_lock:
        _studio4()["routing"] = routing
        _save_doc()
    return jsonify(ok=True, connections=sum(v for r in routing for v in r), ignored=sorted(notes))


@app.post("/api/device/send")
def device_send():
    body = request.get_json(force=True)
    try:
        msg = bytes.fromhex(body["hex"])
        if not msg or msg[0] < 0x80:
            raise ValueError("Ereignis muss mit einem Statusbyte beginnen")
        link.send(int(body["port"]), msg)
    except Exception as e:
        return jsonify(error=str(e)), 400
    return jsonify(ok=True)


@app.post("/api/select")
def select():
    number = int(request.get_json(force=True)["number"])
    out = engine.select(number)
    engine.document["current"] = number
    return jsonify(outputs=[{"device": d, "hex": m.hex(" ")} for d, m in out])


@app.post("/api/test")
def test():
    body = request.get_json(force=True)
    try:
        msg = bytes.fromhex(body["hex"])
        if not msg or msg[0] < 0x80:
            raise ValueError("Ereignis muss mit einem Statusbyte beginnen")
    except ValueError as e:
        return jsonify(error=str(e)), 400
    out = engine.process(body["source"], msg)
    return jsonify(current=engine.current,
                   chain_position=(engine.document.get("chain") or {}).get("position"),
                   outputs=[{"device": d, "hex": m.hex(" ")} for d, m in out])


def main():
    ap = argparse.ArgumentParser(description="Studio Patches (Nachbau)")
    ap.add_argument("--http", type=int, default=5129)
    args = ap.parse_args()
    apply_doc(load_doc())
    print(f"Studio Patches: http://127.0.0.1:{args.http}")
    import logging
    logging.getLogger("werkzeug").setLevel(logging.WARNING)   # Abfragen der Oberfläche nicht protokollieren
    if consent_ok():
        start_device()             # Zustimmung liegt vor: MIDI-Ports, Gerät und Matrix wie gewohnt
    else:
        print("Warte auf die Zustimmung zum Risikohinweis im Browser – bis dahin kein Zugriff auf Gerät und MIDI.")
    try:
        app.run(host="127.0.0.1", port=args.http, threaded=True)
    finally:
        link.disconnect()          # Gerät zurück in den eigenständigen Betrieb
        link.virtual.close()


if __name__ == "__main__":
    main()
