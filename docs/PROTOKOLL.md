# Studio-4-Protokoll und Keyspan-Anbindung

Stand: 13.11.2026. Alles wurde an einem echten **Opcode Studio 4** über einen **Keyspan USA-28X/XB**
auf **macOS 15.5 (Intel)** geprüft. Kennzeichnung: **[bestätigt]** = am Gerät beobachtet,
**[Annahme]** = plausibel, nicht getrennt geprüft, **[offen]** = ungeklärt.

## 1. Verkabelung und Schalter
- Studio 4, Anschluss A (Mac-Mini-DIN-8), über ein serielles Kabel an Port 1 des Keyspan-Adapters.
- Schalter am Gerät: **1 MHz** (nicht Fast), **MIDI** (nicht Thru), **1-8**.
- Serielle Strecke: 31 250 Baud. Alle acht MIDI-Ports teilen sich diese eine Leitung (etwa 3 100 Byte/s,
  gemessen etwa 570 Meldungen/s mit Kabelmarkierung). **[bestätigt]**

## 2. Keyspan USA-28X/XB (USB 06cd:0113 → 06cd:0110)
1. Ohne Firmware meldet sich der Adapter als `06cd:0113`. Die Firmware `usa28xb.fw` stammt aus dem
   linux-firmware-Archiv (nicht in diesem Repository, siehe README).
2. Laden (EZ-USB AN2131): CPUCS (`0x7F92`) auf 1 schreiben, alle Records mit Vendor-Request `0xA0` ins RAM
   schreiben, CPUCS auf 0. Danach meldet sich der Adapter als `06cd:0110`. **[bestätigt]**
   Dateiformat `.fw` = Linux-ihex-Binärformat: `be32 Adresse, be16 Länge, Daten`, auf 4 Byte aufgefüllt.
3. Datenverkehr im USA-26-Nachrichtenformat (wie im Linux-Treiber `keyspan.c`):
   Datenendpunkte je Port `0x81`/`0x83` (ein), `0x01`/`0x03` (aus, abwechselnd mit `+1`), Steuerung `0x05`/`0x06`,
   Status `0x87`. Die 32 Steuerfelder und die Baudratenberechnung (Takt 12 MHz) stehen in `keyspan.py`.
4. **macOS-Fallen** **[bestätigt]**:
   - `clear_halt` auf den Empfangsendpunkten bringt die Adapter-Firmware zum Hängen (Adapter muss neu
     eingesteckt werden).
   - Der Data-Toggle von Mac und Adapter läuft nach dem Öffnen sonst auseinander (jedes zweite Öffnen verliert
     das erste Empfangspaket, oder die Sendeendpunkte sind einen Schritt versetzt). Lösung: beim Öffnen im
     internen Loopback-Modus zwei Prüfbytes (`FD`, `FE`) über beide Sendeendpunkte schicken und daran
     Empfangsseite und Sendereihenfolge abgleichen (`Keyspan._synchronize`). 60 von 60 Läufen fehlerfrei.
   - Nach dem Start der App antwortet das Gerät manchmal nicht auf die erste Zustandsabfrage; erneutes
     Verbinden hilft (die App macht das selbst).

## 3. Befehle an das Studio 4
Rahmen: `F0 00 00 16 02 <Befehl> <Einheit*8 + Port> <Daten …> F7` **[bestätigt]**

| Befehl | Bedeutung |
|---|---|
| `40 01` / `40 00` | Rechnerbetrieb ein / aus **[bestätigt]** |
| `30 uu` | Zustand anfordern; Antwort `F0 00 00 16 02 20 uu …` **[bestätigt]** |
| `04`, `05` | Channelizing, 16 Byte je Port, Seite 0 / Seite 1 **[bestätigt: schreiben + zurücklesen]** |
| `06`, `07` | Muting je Kanal, 16 Byte je Port, Seite 0 / Seite 1 **[bestätigt]** |
| `08`, `09` | Muting System, 1 Byte je Port, Seite 0 / Seite 1 **[bestätigt]** |
| `0A` | Routing, 3 Byte je Port **[bestätigt]** |

### Rechnerbetrieb und Port-Markierung
Im Rechnerbetrieb (`40 01`) steht vor Daten der Ports `F5 <Kabel>` (Kabel 1–8), in beide Richtungen.
Das durchlaufende Active Sensing des Geräts (`FE` etwa alle 0,3 s) verschwindet. **[bestätigt]**

### Zustandsantwort (585 Byte nach dem Kopf von 7 Byte, dann `F7`)
| Offset | Inhalt |
|---|---|
| `0x000` / `0x080` | Channelizing Seite 0 / 1: 8 × 16 Byte (Werkszustand `00 01 … 0F` je Port) |
| `0x100` / `0x180` | Muting je Kanal Seite 0 / 1: 8 × 16 Byte |
| `0x200` / `0x208` | Muting System Seite 0 / 1: 8 × 1 Byte |
| `0x210` | Routing: 8 × 3 Byte |
| `0x228 …` | weitere Daten (ungedeutet) |

### Muting-Masken (gesetztes Bit = stumm)
- Je Kanal: Notes `03`, Program Change `10`, Aftertouch `20`, Poly-Aftertouch `04`, Pitch Bend `40`, Controls `08`.
- System: Active Sensing `04`, **Beat Clock `10`**, Timecode `01`, SysEx `02`, Misc. System `68`.
- `7F` je Kanal und `7F` im Systembyte = Port komplett stumm („ALL“). **[bestätigt]**
- **Beat Clock allein (`10`) stoppt Clock, Start, Continue und Stop** und damit die unten beschriebene
  Clock-Schleife. **[bestätigt]**

### Routing
16-Bit-Maske je Zeile, Bit 15 = Ausgang 1, gepackt in drei Byte:
`b0 = (m >> 9) & 7F`, `b1 = (m >> 2) & 7F`, `b2 = (b2_alt & 1F) | ((m << 5) & 60)`.
Hin- und Rückübersetzung der echten Geräteantwort ergibt Byte für Byte denselben Zustand. **[bestätigt]**

### Eingang oder Ausgang?
- Seite 0 = Eingänge, Zeile der Routing-Tabelle = Eingang. **[Annahme]** Alle bisher getesteten Muster
  (eins zu eins, alle auf alle, leer, Port 5 in und out gemeinsam) sind symmetrisch; getrennt geprüft ist es nicht.

## 4. Verhalten, das man kennen muss
- **Clock-Schleife [bestätigt]:** Ein einzelnes `F8` an einen Ausgang, dessen Kabel an den gleichnamigen Eingang
  zurückgeführt ist (Port 5 auf 5), kreist im Gerät mit mehr als 1 600 Meldungen pro Sekunde, **auch wenn im
  Routing nichts eingetragen ist**. Realtime-Meldungen scheinen unabhängig von der Matrix verteilt zu werden
  **[Annahme]**. Wirksam dagegen: Mute-Bit „Beat Clock“ (oder „ALL“) am Port. Routing leeren und Reset helfen
  nicht, weil sie das Muting nicht setzen.
- **Flut aus einer DAW:** Ein Panic aus Logic (Note-Off für 128 Noten × 16 Kanäle × 8 Ports, rund 18 500
  Meldungen) belegt die serielle Strecke etwa 30 Sekunden.
- **Eigener Panic** der App: All Sound Off, All Notes Off, Sustain aus je Kanal und Port (384 Meldungen).

## 5. Offen
- Eingang/Ausgang-Zuordnung der Seiten, Bedeutung von Zustandsbereich `0x228 …`.
- Betriebsart „Fast“ (4 × MIDI-Geschwindigkeit), SMPTE-Befehle, Befehle `0B`/`0D`/`0E`/`50`.
