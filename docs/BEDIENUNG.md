# Bedienungsanleitung

Zuerst die [Voraussetzungen](VORAUSSETZUNGEN.md) und den [Haftungsausschluss](HAFTUNG.md) lesen.

## 1. Erste Inbetriebnahme
1. **Verkabeln:** Studio 4 (Anschluss **A**) an Port 1 des Keyspan-Adapters; am Studio 4 **1 MHz**, **MIDI**, **1-8**; Gerät einschalten.
2. **Installieren:** siehe README (libusb, Python-Umgebung, Firmware herunterladen).
3. **Adapter einstecken, Firmware laden:** `.venv/bin/python load_firmware.py` (oder Autostart mit `./install_autoload.sh`: beim
   Einstecken erscheint ein Dialog „Firmware und Treiber jetzt laden?“ mit OK/Abbrechen).
4. **App starten:** `.venv/bin/python -m studio_patches.app`, oder das Startprogramm „OMS Studio 4“ (`tools/make_app.sh`) doppelklicken.
   Die Oberfläche öffnet sich unter `http://127.0.0.1:5129`.
5. **Verbinden:** Beim ersten Öffnen der Oberfläche erscheint der **Risikohinweis**, den du bestätigen musst. Die App verbindet sich beim Start von selbst; sonst oben auf **Verbinden**. Die Lampe wird grün. Dann **Vom Gerät lesen**,
   damit das Fenster den echten Zustand zeigt.

**Nur ein Fenster:** Ein Doppelklick auf das Startprogramm öffnet kein zweites Fenster. Ist die Oberfläche schon offen, **lädt sie sich neu** und der
Browser wird nach vorn geholt. Öffnest du die Adresse trotzdem in einem zweiten Fenster, ist dieses **gesperrt** („Bereits in einem anderen Fenster
geöffnet“); mit **Hier weiterarbeiten** übernimmst du, das andere Fenster wird dann gesperrt. Dafür melden sich die Fenster alle zwei Sekunden bei der App;
nach dem Schließen eines Fensters ist der Platz sofort wieder frei. Fenster, die vor der Einführung dieser Funktion geöffnet wurden, bitte einmal schließen.

## 2. Die obere Leiste (auf beiden Seiten)
| Element | Wirkung |
|---|---|
| **Studio Patches** / **Studio 4** | wechselt die Seite |
| Menü **Gerät** (Seite Studio 4) | Configure…, SMPTE Reader, Stripe SMPTE – derzeit **nur Oberfläche, es wird nichts ans Gerät gesendet** |
| **Öffnen…** | lädt eine Datei (Dokument, Studio-4-Zustand oder Gerätesicherung) |
| **Sichern als…** | zeigt den macOS-Sichern-Dialog; Dateiname = Name des gewählten Patches; der Ordner wird gemerkt |
| Lampe und Text | grün = verbunden, rot = Fehler; zeigt Zähler und „macOS-MIDI aktiv“ |
| **Verbinden / Trennen** | Verbindung zum Studio 4 (Rechnerbetrieb ein/aus) |
| **Vom Gerät lesen** | Routing, Muting und Channelizing aus dem Gerät ins Fenster übernehmen |
| **An Gerät senden** | Zustand aus dem Fenster ins Gerät schreiben; der alte Zustand wird vorher gesichert, danach wird zurückgelesen und verglichen |
| **Panic** | sendet sofort All Sound Off, All Notes Off und Sustain aus auf alle Kanäle der acht Ports |
| **Reset…** | Panic **und** Gerät auf „alles leer“ setzen (Routing, Muting, Channelizing gelöscht), Rechnerbetrieb neu starten; Sicherung vorher |
| **Patches live** | eingehendes MIDI durch den aktuellen Patch schicken |
| **Monitor** | Protokoll aller Meldungen, Testnoten je Ausgang, „Gerätezustand lesen“, „Vom Gerät übernehmen“ |
| **Beenden** | App beenden: Gerät zurückschalten, MIDI-Ports abmelden |

## 3. Seite „Studio 4“: Routing, Channelizing und Muting
Die **Matrix** zeigt links die acht Eingänge (Zeilen) und oben die acht Ausgänge (Spalten). Ein Pfeil heißt: Eingang n wird an
Ausgang m weitergegeben.

**Felder bedienen**
- **Linksklick** schaltet ein Feld.
- **Rechte Maustaste halten und ziehen** zieht einen Auswahlrahmen; mit **Umschalt** kommt die neue Auswahl zur bisherigen dazu. Ein Rechtsklick wählt ein Feld.
- **Umschalt-Linksklick** wählt ein Feld nur aus, ohne es zu schalten.
- Ein Klick auf eine **Nummer** wählt die ganze Zeile bzw. Spalte.
- Dann in der Leiste unter der Matrix **Setzen**, **Ausschalten** oder **Umschalten** (Tasten: Eingabe = Setzen, Rückschritt/Entf = Ausschalten, Esc = Auswahl aufheben, Cmd/Strg+A = alle).
- **Clear…** öffnet den Dialog „Clear all“ (Routings, Input/Output Mutings, Input/Output Channelizing; „Clear Everything“ leert alles).

**Knöpfe an jedem Ein- und Ausgang**
- **M** öffnet das **Muting**-Fenster des Ports: oben **ALL** (alle Events, Port komplett „tot“), darunter Kanäle (Umschalt-Klick wählt mehrere, „Alle“) und die Ereignisarten
  Notes, Program Changes, Aftertouch, Poly Aftertouch, Pitch Bend, Controls sowie Active Sensing, Beat Clock, Timecode, System Exclusive, Misc. System.
- **Ch** öffnet das **Channelizing**-Fenster: je Kanal einen Zielkanal eintragen (leer = Off); „Normal“ setzt alles zurück.
- **Clk** schaltet **Clock** (mit Start, Continue und Stop) des Ports stumm; **orange = Clock ist stumm**. Umschalt-Klick gilt für alle Ein- bzw. Ausgänge.
  *Ein Controller braucht keine Clock, ein Sequenzer schon.* Clk an einem Port, dessen Ausgang auf den gleichnamigen Eingang zurückgeführt ist,
  verhindert die Clock-Schleife.
- **Farbe:** ein gefüllter Knopf = am Port ist etwas eingestellt (bleibt beim Wechsel); ein Ring = Fenster für diesen Port ist offen; rot = Port komplett stumm
  (Nummer durchgestrichen, Felder abgedunkelt).

**Vorschau** (rechts): rechnet nach, was das Gerät mit einem Ereignis täte; sendet nichts.

**Wichtig:** Änderungen im Fenster wirken erst am Gerät nach **An Gerät senden**.

## 4. Seite „Studio Patches“
- **Patchliste (links):** Nummer, Name, ◊ = aktueller Patch (Klick in die erste Spalte macht einen Patch aktuell). **New Patch**, **Clear** (löscht den gewählten Patch).
- **Edit Patch (Mitte):** jede Verbindung läuft von einer **MIDI-Quelle** durch Module zu einem oder mehreren **Zielen**. Modul in der Palette wählen, dann auf ein
  gestricheltes **+** klicken; Klick auf ein Modul zeigt seine Einstellungen. Module: Event Type Filter, Note Range / Velocity / Channel Splitter, Splitter, Transposer,
  Velocity / Aftertouch / Poly-Aftertouch / Pitch-Bend / Control Value Modifier, Control Number Mapper, Program Change Mapper, MIDI Destination.
- **Test:** schickt Noten, Controller oder eigene Hex-Bytes durch den aktuellen Patch und zeigt, was an welchem Ziel herauskäme.
- Menüs **Patch** und **Windows** bieten zusätzlich Start-/End-Sequenz, Program Change Sources, Patch Chain, virtuelle Controller und Instrumente
  (diese Fenster entstanden beim nächtlichen Ausbau und sind nur eingeschränkt geprüft).
- **Patches live:** eingehendes MIDI geht durch den aktuellen Patch und wieder ans Gerät. Programmwechsel von einer als Quelle gewählten Eingangsnummer wechseln den Patch.
- **Leiste „Routing im Gerät“:** zeigt das Routing der Matrix (stumme Ports durchgestrichen) und aktualisiert sich selbst.
  **Als Patch übernehmen** legt daraus einen neuen Patch an; **Gewählten Patch als Geräte-Routing** setzt die Matrix nach dem Patch (Bearbeitungen, die das Gerät nicht kann, fragen nach).
  Der Haken **beim Patchwechsel auch ins Gerät schreiben** (standardmäßig aus) schreibt das Routing bei jedem Patchwechsel ins Studio 4.
- **Matrix folgt dem Patch:** Beim Patchwechsel und beim Start der App wird die Matrix im Studio-4-Fenster nach den **reinen Verbindungen** des Patches gesetzt
  (Quelle → Splitter → Ziel ohne Bearbeitung). Verbindungen mit Modulen verarbeitet der Rechner; sie kommen nicht in die Matrix, damit sie nicht doppelt ankommen.
- Ports, die im Gerät stumm sind, tragen im Patch ein rotes Schild („Eingang im Gerät stumm“, „Ausgang stumm“).

## 5. Dateien und Sicherungen
| Datei | Inhalt |
|---|---|
| `patches/Studio Patches.json` | Arbeitsdokument (wird laufend gespeichert) |
| `*.studio4.json` (über **Sichern als…**) | komplettes Dokument: Patches, Geräte, Studio-4-Zustand |
| `patches/geraetezustand-vor-…json` | automatische Sicherung des Gerätezustands vor „An Gerät senden“, Routing-Änderung oder Reset |
| `einstellungen.json` | gemerkter Ordner des Sichern-Dialogs |
| `examples/` | drei Beispiele: eins zu eins, alle auf alle, alles leer |

**Öffnen…** erkennt drei Dateiarten: ein komplettes Dokument, einen Studio-4-Zustand und eine Gerätesicherung (`geraetezustand-…json`). Die Gerätesicherung ersetzt nur die Einstellungen im Studio-4-Fenster; ins Gerät kommt sie erst mit **An Gerät senden**.

## 6. Mit macOS-MIDI und Logic arbeiten
- Solange die App läuft, gibt es **Quellen „Studio 4 In 1–8“** (Daten von den MIDI-Eingängen) und **Ziele „Studio 4 Out 1–8“** (Daten an die Ausgänge).
- **Logic Pro:** nimmt von allen Quellen auf. Für die Ausgabe eine Spur vom Typ **Externes MIDI** anlegen; das **MIDI-Ziel** (in den Instrumenteneinstellungen) auf „Studio 4 Out n“ stellen. Die Ports erscheinen **nicht** im Audio-MIDI-Setup, weil sie virtuell sind.
- Ein **Panic aus dem Musikprogramm** (rund 18 000 Meldungen) belegt die Leitung etwa 30 Sekunden. Besser den **Panic-Knopf der App** benutzen.
- Clock-Ausgabe des Musikprogramms nur an Ports schalten, deren Ausgang nicht auf den gleichnamigen Eingang zurückgeführt ist, oder dort Clk stummschalten.

## 7. Typische Abläufe
1. **Controller ohne Clock:** Matrix: bei dem Eingang, an dem der Controller hängt, **Clk** anklicken (orange) → **An Gerät senden**.
2. **Einen Port komplett abschalten:** **M** am Port → **ALL** ankreuzen → **An Gerät senden**.
3. **Routing einrichten:** Felder per Rahmen wählen → **Setzen** → **An Gerät senden** → in der Leiste „Routing im Gerät“ nachsehen.
4. **Alles zurück auf Anfang:** **Reset…** bestätigen (der alte Zustand wird gesichert) oder `examples/Studio4-3-Alles-leer.studio4.json` öffnen und senden.
5. **Alten Gerätezustand zurückholen:** **Öffnen…** → `geraetezustand-vor-…json` → **An Gerät senden**.

## 8. Fehlerbehebung
| Problem | Mögliche Ursache und Abhilfe |
|---|---|
| „Kein Adapter 06cd:0110 gefunden“ | Firmware nicht geladen: `load_firmware.py`; Adapter neu einstecken; Adapter von keinem anderen Programm belegt? |
| „keine Zustandsantwort vom Studio 4“ | Schalter prüfen (**MIDI**, **1 MHz**, **1-8**), Kabel an Anschluss **A**, Gerät an; erneut **Verbinden** (die App versucht es einmal selbst) |
| Gerät reagiert nicht mehr, LEDs rasen | MIDI-Schleife oder Flut: Gerät aus und wieder ein; Kabel OUT n → IN n prüfen; Clk dort stummschalten |
| Ports nicht in Logic | App läuft? Logic nach dem App-Start neu starten; Port-Auswahl in den **Instrumenteneinstellungen** (nicht in der Seitenleiste) |
| Sichern-Dialog nicht sichtbar | liegt evtl. hinter dem Browser; Automations-Berechtigung für „System Events“ erlauben |
| Zweites Fenster ist gesperrt | gewollt: nur ein Fenster; **Hier weiterarbeiten** klicken oder das andere Fenster schließen |
| Seite lädt nicht | App läuft? `app.log` im Projektordner ansehen; Port 5129 belegt? |
| Adapter hängt | Neu einstecken und Firmware erneut laden |

## 9. Bekannte Grenzen
- Welche Seite des Geräts die **Eingänge** und welche die **Ausgänge** sind, ist eine Annahme (Muster bisher symmetrisch getestet).
- **Fast-Modus, SMPTE, Configure** sind nur als Oberfläche vorhanden und senden nichts.
- Ohne die Opcode-Grafiken (siehe README) fehlen die Bilder auf den Modulkacheln.
- Keine automatische Notbremse bei Schleifen.
