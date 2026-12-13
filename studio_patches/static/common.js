// SPDX-License-Identifier: GPL-2.0-or-later
// Copyright (C) 2026 Achim Froehlich – OMS STUDIO4 (opcode-studio4-macosX)
// Gemeinsame Leiste für beide Seiten: Geräteverbindung, MIDI-Monitor, Datei öffnen/sichern.
(function () {
  const bar = document.querySelector(".menubar");
  if (!bar) return;
  const css = document.createElement("style");
  css.textContent = `
    .devbox{display:flex;gap:8px;align-items:center;margin-left:auto;flex-wrap:wrap}
    .devbox button{font:inherit;cursor:pointer}
    .lamp{width:10px;height:10px;border-radius:50%;background:#999;display:inline-block;box-shadow:inset 0 0 2px #0008}
    .lamp.on{background:#2ecc40;box-shadow:0 0 6px #2ecc40}.lamp.err{background:#e74c3c;box-shadow:0 0 6px #e74c3c}
    #monitor{position:fixed;right:12px;bottom:12px;width:440px;max-width:calc(100vw - 24px);z-index:50;display:none;
      background:Canvas;color:CanvasText;border:1px solid #0006;border-radius:10px;box-shadow:0 10px 30px #0006;padding:10px}
    #monitor h4{margin:0 0 6px;display:flex;justify-content:space-between;align-items:center}
    #monlog{height:190px;overflow:auto;font:11px ui-monospace,Menlo,monospace;white-space:pre;border:1px solid #0003;border-radius:6px;padding:4px}
    #monitor .r{display:flex;gap:4px;flex-wrap:wrap;align-items:center;margin:6px 0}
    #monstate{font:11px ui-monospace,Menlo,monospace;white-space:pre-wrap;max-height:120px;overflow:auto}`;
  document.head.append(css);

  const box = document.createElement("span");
  box.className = "devbox";
  box.innerHTML = `
    <button id="fopen" title="Dokument aus einer Datei laden">Öffnen…</button>
    <button id="fsave" title="Dokument als Datei auf dem Rechner sichern">Sichern als…</button>
    <input id="ffile" type="file" accept=".json,.studio4,application/json" hidden>
    <span class="lamp" id="devlamp"></span><span id="devtext">Studio 4 getrennt</span>
    <button id="devbtn">Verbinden</button>
    <button id="devread" title="Routing, Muting und Channelizing aus dem Studio 4 einlesen">Vom Gerät lesen</button>
    <button id="devsend" title="Zustand aus dem Studio-4-Fenster ins Gerät schreiben">An Gerät senden</button>
    <button id="devpanic" title="Alle hängenden Töne beenden (All Notes Off, All Sound Off, Sustain aus) auf allen Ports">Panic</button>
    <button id="devreset" title="Panic und Gerät zurücksetzen: Einstellungen im Studio 4 löschen, Rechnerbetrieb neu starten">Reset…</button>
    <label title="Eingehendes MIDI durch den aktuellen Patch schicken"><input type="checkbox" id="devlive"> Patches live</label>
    <button id="monbtn">Monitor</button>
    <button id="quitbtn" title="App beenden: Gerät zurückschalten und MIDI-Ports abmelden">Beenden</button>`;
  const state = document.getElementById("state");
  bar.append(box);
  if (state) state.style.marginLeft = "0";

  const mon = document.createElement("div");
  mon.id = "monitor";
  mon.innerHTML = `<h4><span>MIDI-Monitor</span><button id="monclose">Schließen</button></h4>
    <div id="monlog"></div>
    <div class="r">Testnote an Ausgang ${[1,2,3,4,5,6,7,8].map(n => `<button data-out="${n}">${n}</button>`).join("")}</div>
    <div class="r"><button id="readstate">Gerätezustand lesen</button><button id="importstate" title="Routing, Muting und Channelizing des Geräts ins Studio-4-Fenster übernehmen">Vom Gerät übernehmen</button><span id="moninfo"></span></div>
    <div id="monstate"></div>`;
  document.body.append(mon);

  const $ = id => document.getElementById(id);
  const api = async (method, url, body) => {
    const r = await fetch(url, {method, headers: {"Content-Type": "application/json"}, body: body ? JSON.stringify(body) : undefined});
    return r.json();
  };
  let seq = 0, connected = false;

  function show(st) {
    connected = st.connected;
    $("devlamp").className = "lamp" + (st.error ? " err" : st.connected ? " on" : "");
    $("devtext").textContent = st.error ? st.error : st.connected
      ? `Studio 4 verbunden · ${st.counters.rx} ein / ${st.counters.tx} aus` + (st.virtual ? " · macOS-MIDI aktiv" : "")
      : "Studio 4 getrennt";
    $("devbtn").textContent = st.connected ? "Trennen" : "Verbinden";
    if (st.live !== undefined) $("devlive").checked = st.live;
    const log = $("monlog");
    for (const e of st.log || []) {
      log.textContent += `${e.t} ${e.dir} ${e.cable ? "Port " + e.cable : "Gerät "} ${e.hex}\n`;
      seq = Math.max(seq, e.seq);
    }
    if ((st.log || []).length) log.scrollTop = log.scrollHeight;
  }
  async function poll() { try { show(await api("GET", "/api/device?since=" + seq)); } catch (e) { /* Server nicht erreichbar */ } }
  setInterval(poll, 1000); poll();

  $("devbtn").onclick = async () => {
    $("devbtn").disabled = true; $("devtext").textContent = connected ? "trenne …" : "verbinde …";
    const st = await api("POST", connected ? "/api/device/disconnect" : "/api/device/connect");
    $("devbtn").disabled = false;
    if (st.error && st.connected === undefined) { $("devlamp").className = "lamp err"; $("devtext").textContent = st.error; }
    else show(st);
  };
  const needDevice = () => { if (!connected) { alert("Zuerst mit dem Studio 4 verbinden."); return false; } return true; };
  $("devread").onclick = async () => {
    if (!needDevice() || !confirm("Routing, Muting und Channelizing im Studio-4-Fenster durch den Zustand des Geräts ersetzen?")) return;
    const r = await api("POST", "/api/device/state/import");
    if (r.error) { alert(r.error); return; }
    location.href = "/studio4";
  };
  $("devsend").onclick = async () => {
    if (!needDevice() || !confirm("Den Zustand aus dem Studio-4-Fenster (Routing, Muting, Channelizing) jetzt ins Gerät schreiben?\nDer bisherige Gerätezustand wird vorher gesichert.\n\nAuf eigene Gefahr.")) return;
    if (typeof window.saveCurrent === "function") await window.saveCurrent();
    $("devtext").textContent = "sende …";
    const r = await api("POST", "/api/device/studio4/apply", {current: true});
    if (r.error) { alert(r.error); return; }
    alert(`Gesendet: ${r.frames} Befehle.\n` + (r.mismatch.length ? "Beim Zurücklesen weichen ab: " + r.mismatch.join(", ") : "Zurückgelesen: stimmt mit dem Gerät überein.") + "\nSicherung des vorherigen Gerätezustands:\n" + r.backup);
  };
  $("devpanic").onclick = async () => {
    if (!needDevice()) return;
    $("devtext").textContent = "Panic …";
    const r = await api("POST", "/api/device/panic");
    if (r.error) { alert(r.error); return; }
    $("devtext").textContent = `Panic gesendet (${r.messages} Meldungen)`;
  };
  $("devreset").onclick = async () => {
    if (!needDevice() || !confirm("Reset: Alle hängenden Töne beenden und das Studio 4 zurücksetzen?\n\n• Routing, Muting und Channelizing im Gerät werden gelöscht (alles leer)\n• der Rechnerbetrieb wird neu gestartet\n• der bisherige Gerätezustand wird vorher gesichert\n\nAuf eigene Gefahr.")) return;
    $("devtext").textContent = "Reset läuft …";
    const r = await api("POST", "/api/device/reset");
    if (r.error) { alert(r.error); return; }
    alert(`Reset fertig.\n${r.frames} Befehle, ${r.messages} Panic-Meldungen.\n` + (r.mismatch.length ? "Beim Zurücklesen weichen ab: " + r.mismatch.join(", ") : "Gerät zurückgelesen: alles leer.") + "\nSicherung des vorherigen Zustands:\n" + r.backup);
    if (location.pathname.startsWith("/studio4")) location.reload();
  };
  $("devlive").onchange = e => api("POST", "/api/device/live", {live: e.target.checked});
  $("monbtn").onclick = () => { mon.style.display = mon.style.display === "block" ? "none" : "block"; };
  $("monclose").onclick = () => { mon.style.display = "none"; };
  mon.querySelectorAll("button[data-out]").forEach(b => b.onclick = async () => {
    const port = +b.dataset.out;
    const r = await api("POST", "/api/device/send", {port, hex: "90 3c 64"});
    if (r.error) { $("moninfo").textContent = r.error; return; }
    setTimeout(() => api("POST", "/api/device/send", {port, hex: "80 3c 00"}), 300);
  });
  $("readstate").onclick = async () => {
    $("moninfo").textContent = "lese …";
    const s = await api("GET", "/api/device/state");
    if (s.error) { $("moninfo").textContent = s.error; return; }
    $("moninfo").textContent = "gelesen";
    const normal = t => t.every(row => row.every((v, i) => v === i));
    const quiet = t => t.every(row => row.every(v => v === 0));
    $("monstate").textContent =
      `Channelizing: Seite 0 ${normal(s.chan_f0) ? "Normal" : "verändert"}, Seite 1 ${normal(s.chan_f1) ? "Normal" : "verändert"}\n` +
      `Muting je Kanal: Seite 0 ${quiet(s.mute_f0) ? "nichts stumm" : "aktiv"}, Seite 1 ${quiet(s.mute_f1) ? "nichts stumm" : "aktiv"}\n` +
      `System-Muting (roh): ${s.sys_f0.join(" ")} | ${s.sys_f1.join(" ")}\n` +
      `Routing (roh, je Port 3 Bytes): ${s.routing.map(r => r.map(v => v.toString(16).padStart(2, "0")).join("")).join(" ")}`;
  };

  $("importstate").onclick = async () => {
    if (!confirm("Routing, Muting und Channelizing im Studio-4-Fenster durch den Zustand des Geräts ersetzen?")) return;
    $("moninfo").textContent = "lese …";
    const r = await api("POST", "/api/device/state/import");
    if (r.error) { $("moninfo").textContent = r.error; return; }
    location.href = "/studio4";
  };

  $("quitbtn").onclick = async () => {
    if (!confirm("OMS Studio 4 beenden? Die MIDI-Ports verschwinden dann aus allen Programmen.")) return;
    if (typeof window.saveCurrent === "function") await window.saveCurrent();
    await api("POST", "/api/quit");
    document.body.innerHTML = '<p style="font:16px sans-serif;margin:40px">OMS Studio 4 ist beendet. Zum Neustart das Programm „OMS Studio 4“ doppelklicken.</p>';
  };

  // ---- Datei öffnen / sichern -------------------------------------------------
  $("fsave").onclick = async () => {
    if (typeof window.saveCurrent === "function") await window.saveCurrent();
    const number = (typeof selPatch !== "undefined" && selPatch !== null) ? selPatch : null;
    $("devtext").textContent = "Sichern-Dialog …";
    const r = await api("POST", "/api/doc/save-as", {number});
    if (r.cancelled) { $("devtext").textContent = "Sichern abgebrochen"; return; }
    if (r.error) { alert(r.error); return; }
    if (typeof doc !== "undefined" && doc) { doc.name = r.name; if (typeof render === "function") render(); }
    $("devtext").textContent = "Gesichert: " + r.path;
  };
  $("fopen").onclick = () => $("ffile").click();
  $("ffile").onchange = async e => {
    const file = e.target.files[0]; e.target.value = "";
    if (!file) return;
    let doc;
    try { doc = JSON.parse(await file.text()); } catch (err) { alert("Die Datei ist kein gültiges Dokument."); return; }
    if (!confirm(`„${file.name}“ laden? Das aktuelle Dokument bzw. die Studio-4-Einstellungen werden ersetzt.`)) return;
    const r = await api("POST", "/api/doc/load", doc);
    if (r.error) { alert(r.error); return; }
    location.reload();
  };

  // ---- Patches-Seite: Routing im Gerät und Verbindung zu den Patches --------------------------
  if (document.getElementById("patchlist")) {
    const st2 = document.createElement("style");
    st2.textContent = `.routebar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:10px 12px 0;padding:8px 12px;border-radius:10px;
      background:var(--accent-soft);border:1px solid var(--accent)}.routebar b{white-space:nowrap}.routebar .sum{flex:1;min-width:240px;font-variant-numeric:tabular-nums}
      .routebar .sum .dd{opacity:.6;text-decoration:line-through}.routebar .sum s{color:var(--warn)}
      .conn.dead-src{box-shadow:inset 4px 0 0 var(--warn)}.conn.dead-src::before{content:"Eingang im Gerät stumm";position:absolute;margin:-8px 0 0 6px;font-size:10px;font-weight:700;color:#fff;background:var(--warn);padding:0 6px;border-radius:5px}
      .box.dead-dst{box-shadow:inset 0 0 0 2px var(--warn)}.box.dead-dst::after{content:"Ausgang stumm";display:block;font-size:10px;font-weight:700;color:var(--warn)}
      .routebar .sum span{display:inline-block;margin:1px 10px 1px 0;padding:0 8px;border-radius:6px;background:var(--win);border:1px solid var(--line-2)}`;
    document.head.append(st2);
    const rb = document.createElement("div");
    rb.className = "routebar";
    rb.innerHTML = `<b title="Das ist die Einstellung im Gerät selbst (Seite „Studio 4“). Sie folgt dem gewählten Patch (nur reine Verbindungen ohne Bearbeitung).">Routing im Gerät:</b>
      <span class="sum" id="routesum">…</span>
      <button id="rb_from" title="Aus dem Routing im Gerät einen neuen Patch anlegen">Als Patch übernehmen</button>
      <button id="rb_to" title="Den gewählten Patch als Routing ins Studio-4-Fenster setzen">Gewählten Patch als Geräte-Routing</button>
      <label title="Beim Patchwechsel das Routing zusätzlich ins Studio 4 schreiben (sonst folgt nur die Matrix im Studio-4-Fenster)"><input type="checkbox" id="rb_sync"> beim Patchwechsel auch ins Gerät schreiben</label>
      <a href="/studio4">bearbeiten</a>`;
    bar.after(rb);
    let last = "";
    window.__dead = {in: new Set(), out: new Set()};
    async function refreshRoute() {
      try {
        const s = await api("GET", "/api/studio4");
        const isDead = (side, p) => s[side + "_mute"][p].every(m => m.length === 6) && s[side + "_sys_mute"][p].length === 5;
        const dead = {in: new Set(), out: new Set()};
        for (let p = 0; p < 8; p++) { if (isDead("in", p)) dead.in.add(p + 1); if (isDead("out", p)) dead.out.add(p + 1); }
        const key = JSON.stringify([s.routing, [...dead.in], [...dead.out]]);
        window.__dead = dead; annotateConns();
        if (key === last) return;
        last = key;
        const parts = [];
        s.routing.forEach((row, i) => {
          const outs = row.map((v, o) => v ? o + 1 : null).filter(Boolean); if (!outs.length) return;
          const chip = document.createElement("span");
          if (dead.in.has(i + 1)) chip.className = "dd";
          chip.append(`${i + 1}${dead.in.has(i + 1) ? " (stumm)" : ""} → `);
          outs.forEach((o, k) => { const t = document.createElement(dead.out.has(o) ? "s" : "span"); t.textContent = o + (dead.out.has(o) ? " (stumm)" : ""); t.style.display = "inline"; chip.append(t, k < outs.length - 1 ? ", " : ""); });
          parts.push(chip);
        });
        $("routesum").replaceChildren(...(parts.length ? parts : [Object.assign(document.createElement("i"), {textContent: "nichts geroutet"})]));
      } catch (e) { /* Server nicht erreichbar */ }
    }
    // Im Patchfenster: Verbindungen von/zu stummen Ports markieren (nur Klassen, kein Umbau der Seite)
    function portOf(name) { const d = (typeof doc !== "undefined" && doc && doc.devices || []).find(x => x.name === name); return d ? d.port : null; }
    function annotateConns() {
      const dead = window.__dead;
      document.querySelectorAll("#conns .conn").forEach(conn => {
        const sel = conn.querySelector("select"); const sp = sel ? portOf(sel.value) : null;
        conn.classList.toggle("dead-src", !!sp && dead.in.has(sp));
        conn.querySelectorAll(".box").forEach(b => {
          const cap = b.querySelector(".cap.mut"); if (!cap || !b.innerText.includes("MIDI Destination")) return;
          const dp = portOf(cap.textContent.split("·")[0].trim());
          b.classList.toggle("dead-dst", !!dp && dead.out.has(dp));
        });
      });
    }
    const conns = document.getElementById("conns");
    if (conns) new MutationObserver(annotateConns).observe(conns, {childList: true, subtree: true});
    setInterval(refreshRoute, 1500); refreshRoute();
    api("GET", "/api/doc").then(d => { $("rb_sync").checked = !!d.sync_device; });
    $("rb_sync").onchange = e => api("POST", "/api/sync-device", {on: e.target.checked});
    $("rb_from").onclick = async () => {
      if (typeof window.saveCurrent === "function") await window.saveCurrent();
      const r = await api("POST", "/api/patch/from-device");
      if (r.error) { alert(r.error); return; }
      location.reload();
    };
    $("rb_to").onclick = async () => {
      if (typeof selPatch === "undefined" || selPatch === null) { alert("Zuerst einen Patch in der Liste wählen."); return; }
      if (typeof window.saveCurrent === "function") await window.saveCurrent();
      let r = await api("POST", "/api/patch/to-device", {number: selPatch});
      if (r.needs_confirm) {
        if (!confirm("Das Gerät kann diese Bearbeitungen nicht ausführen:\n• " + r.unsupported.join("\n• ") + "\n\nNur die Verbindungen (Eingang → Ausgänge) als Geräte-Routing übernehmen?\nDie Bearbeitungen laufen weiter nur über „Patches live“ im Rechner.")) return;
        r = await api("POST", "/api/patch/to-device", {number: selPatch, force: true});
      }
      if (r.error) { alert(r.error); return; }
      refreshRoute();
      alert(`Geräte-Routing im Studio-4-Fenster gesetzt (${r.connections} Verbindungen).\nMit „An Gerät senden“ in der Leiste oben schreibst du es ins Studio 4.`);
    };
  }

  // ---- Risikohinweis: muss beim ersten Öffnen bestätigt werden --------------------------------
  (async function risk() {
    let st = {accepted: false};
    try { st = await api("GET", "/api/consent"); } catch (e) { /* Server nicht erreichbar: Hinweis zeigen */ }
    if (st.accepted) return;
    const ov = document.createElement("div");
    ov.style.cssText = "position:fixed;inset:0;z-index:1000;background:#000b;display:flex;align-items:center;justify-content:center;padding:16px";
    ov.innerHTML = `<div style="max-width:580px;max-height:92vh;overflow:auto;background:Canvas;color:CanvasText;border-radius:12px;padding:20px 22px;box-shadow:0 20px 60px #000a;font:14px/1.45 -apple-system,'Helvetica Neue',Arial,sans-serif">
      <h2 style="margin:0 0 4px">OMS STUDIO4 – Zu schade zum Wegwerfen!</h2>
      <h3 style="margin:0 0 8px">⚠️ Keine Garantie – auf eigene Gefahr – ohne jede Verantwortung</h3>
      <p>Diese Software wird <b>„wie besehen“ ohne jegliche Gewähr</b> bereitgestellt. Du benutzt sie <b>ausschließlich auf eigene Gefahr und Verantwortung</b>.</p>
      <ul style="padding-left:18px;margin:8px 0">
        <li>Sie <b>schreibt in dein Studio 4</b>: Einstellungen (Routing, Muting, Channelizing) können verloren gehen.</li>
        <li>Sie <b>sendet MIDI an angeschlossene Geräte</b>: laute Töne, überschriebene Synthesizer-Speicher, mögliche <b>Gehör- und Lautsprecherschäden</b>. Lautstärke herunterdrehen.</li>
        <li>MIDI-<b>Schleifen oder Fluten</b> (z. B. Clock von Ausgang n zurück auf Eingang n) können Geräte blockieren. Es gibt keinen automatischen Schutz.</li>
        <li>Der lokale Webserver hat <b>kein Passwort</b> und ist nicht sicherheitsgeprüft.</li>
      </ul>
      <p>Autor und Mitwirkende übernehmen, soweit gesetzlich zulässig, <b>keinerlei Verantwortung und Haftung</b>. Vollständiger Text: <code>docs/HAFTUNG.md</code> im Projektordner. Kein Rechtsrat.</p>
      <p><b>Wenn du nicht zustimmst, klicke „App beenden“.</b> Das Programm wird dann beendet.</p>
      <p><label><input type="checkbox" id="riskchk"> Ich habe den Hinweis gelesen und nutze die Software auf eigene Verantwortung.</label></p>
      <div style="display:flex;gap:8px;justify-content:flex-end"><button id="riskquit">App beenden</button><button id="riskok" disabled>Fortfahren</button></div></div>`;
    document.body.append(ov);
    const chk = ov.querySelector("#riskchk"), okb = ov.querySelector("#riskok");
    chk.onchange = () => { okb.disabled = !chk.checked; };
    okb.onclick = async () => {
      okb.disabled = true;
      const r = await api("POST", "/api/consent", {accept: true});
      if (r.accepted) location.reload(); else { alert(r.error || "Zustimmung konnte nicht gespeichert werden."); okb.disabled = false; }
    };
    ov.querySelector("#riskquit").onclick = async () => {
      await api("POST", "/api/quit");
      document.body.innerHTML = '<p style="font:16px sans-serif;margin:40px">OMS Studio 4 ist beendet.</p>';
    };
  })();

  // ---- Nur ein Fenster: melden, neu laden wenn das Startprogramm es verlangt, zweites Fenster sperren ----
  (function single() {
    let tab;
    try { tab = sessionStorage.getItem("oms4_tab"); if (!tab) { tab = Math.random().toString(36).slice(2, 10) + Date.now().toString(36); sessionStorage.setItem("oms4_tab", tab); } }
    catch (e) { tab = "t" + Math.random().toString(36).slice(2); }
    let token = null, overlay = null;
    function lock() {
      overlay = document.createElement("div");
      overlay.style.cssText = "position:fixed;inset:0;z-index:900;background:#000c;display:flex;align-items:center;justify-content:center;padding:16px";
      overlay.innerHTML = `<div style="max-width:520px;background:Canvas;color:CanvasText;border-radius:12px;padding:20px 22px;box-shadow:0 20px 60px #000a;font:14px/1.45 -apple-system,'Helvetica Neue',Arial,sans-serif">
        <h2 style="margin:0 0 8px">Bereits in einem anderen Fenster geöffnet</h2>
        <p>OMS Studio 4 ist schon in einem anderen Browserfenster offen. Damit keine widersprüchlichen Anzeigen entstehen, ist dieses Fenster gesperrt.</p>
        <div style="display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap"><button id="oms_close">Dieses Fenster schließen</button><button id="oms_take">Hier weiterarbeiten</button></div>
        <p id="oms_hint" style="margin:8px 0 0;font-size:12px;opacity:.8"></p></div>`;
      document.body.append(overlay);
      overlay.querySelector("#oms_take").onclick = () => ping(true);
      overlay.querySelector("#oms_close").onclick = () => { window.close(); overlay.querySelector("#oms_hint").textContent = "Der Browser erlaubt das Schließen hier nicht – bitte den Tab von Hand schließen."; };
    }
    async function ping(take) {
      let r; try { r = await api("POST", "/api/ping", {tab, take: !!take}); } catch (e) { return; }
      if (token === null) token = r.token; else if (r.token !== token) { location.reload(); return; }
      if (!r.primary && !overlay) lock(); else if (r.primary && overlay) { overlay.remove(); overlay = null; }
    }
    setInterval(() => ping(false), 2000); ping(false);
    window.addEventListener("pagehide", () => { try { navigator.sendBeacon("/api/bye", new Blob([JSON.stringify({tab})], {type: "application/json"})); } catch (e) { /* egal */ } });
  })();
})();
