**Deutsch** · [English](en/MANUAL.md) · [Français](fr/MANUEL.md)

# OMS STUDIO4 – Zu schade zum Wegwerfen!
## Bedienungsanleitung

**Python-Webeditor als Ersatz für den OS-9-Treiber des Opcode Studio 4.**

> **Keine Garantie – Nutzung auf eigene Gefahr – ohne jede Verantwortung.** Die Software wird „wie besehen“ ohne jegliche
> Gewähr bereitgestellt. Autor und Mitwirkende übernehmen, soweit gesetzlich zulässig, keinerlei Verantwortung und Haftung.
> **Wer das nicht annimmt, darf die Software nicht benutzen und beendet das Programm.** Vollständiger Text:
> [Haftungsausschluss](HAFTUNG.md).

Zuerst die [Voraussetzungen](VORAUSSETZUNGEN.md) und den [Haftungsausschluss](HAFTUNG.md) lesen.

## 0. Was du brauchst
| Teil | Was | Hinweis |
|---|---|---|
| MIDI-Interface | **Opcode Studio 4** | Schalter **1 MHz**, **MIDI**, **1-8** |
| USB-Seriell-Adapter | **Keyspan USA-28XB** „USB Twin Serial Adapter“ (Aufdruck „P/N: USA-28X B“, USB-Kennung `06cd:0113`) | USA-28X ungetestet; **nicht** geeignet: beiger USA-28, USA-28XA, USA-19, USA-49, Adapter anderer Hersteller |
| Adapter-Firmware | `usa28xb.fw` aus dem Archiv `linux-firmware` | © 1999–2001 Keyspan, A division of InnoSys Incorporated; **nicht** im Projekt enthalten, du lädst sie selbst (Befehl im README), nur unverändert und nur mit Keyspan-Hardware |
| Rechner | Mac mit macOS | **getestet und vom Autor bescheinigt: macOS 15.5 (Sequoia) auf Intel-Mac** (13.11.2026); Apple Silicon und andere Versionen ungetestet |

Die Bescheinigung gilt nur für diesen einen Aufbau und ist keine Garantie. Einzelheiten: [Voraussetzungen](VORAUSSETZUNGEN.md),
[Kompatibilität](KOMPATIBILITAET.md), [Testprotokoll](TESTPROTOKOLL.md).

## 1. Erste Inbetriebnahme
1. **Verkabeln:** Studio 4 (Anschluss **A**) an Port 1 des Keyspan-Adapters; am Studio 4 **1 MHz**, **MIDI**, **1-8**; Gerät einschalten.
2. **Installieren:** siehe README (libusb, Python-Umgebung, Firmware herunterladen).
3. **Adapter einstecken, Firmware laden:** `.venv/bin/python load_firmware.py` (oder Autostart mit `./install_autoload.sh`: beim
   Einstecken erscheint ein Dialog „Firmware und Treiber jetzt laden?“ mit OK/Abbrechen).
4. **App starten:** `.venv/bin/python -m studio_patches.app`, oder das Startprogramm „OMS Studio 4“ (`tools/make_app.sh`) doppelklicken.
   Die Oberfläche öffnet sich unter `http://127.0.0.1:5129`.
5. **Risikohinweis annehmen:** Beim ersten Öffnen erscheint der **Risikohinweis** (siehe [Abschnitt 1a](#1a-zustimmung-zum-risikohinweis)).
   Häkchen setzen und **Fortfahren**, oder **App beenden**. Erst nach der Zustimmung meldet die App die MIDI-Ports an und verbindet sich mit dem Studio 4.
6. **Verbinden:** Die App verbindet sich nach der Zustimmung (und bei jedem späteren Start) von selbst; sonst oben auf **Verbinden**. Die Lampe wird grün.
   Dann **Vom Gerät lesen**, damit das Fenster den echten Zustand zeigt.

Ohne angeschlossenes Studio 4 startet die App trotzdem. Die Lampe zeigt dann „nicht verbunden“; Matrix, Patches und Dateien lassen sich
bedienen, nur die Gerätebefehle melden „Zuerst mit dem Studio 4 verbinden“.

**Nur ein Fenster:** Ein Doppelklick auf das Startprogramm öffnet kein zweites Fenster. Ist die Oberfläche schon offen, **lädt sie sich neu** und der
Browser wird nach vorn geholt. Öffnest du die Adresse trotzdem in einem zweiten Fenster, ist dieses **gesperrt** („Bereits in einem anderen Fenster
geöffnet“); mit **Hier weiterarbeiten** übernimmst du, das andere Fenster wird dann gesperrt. Dafür melden sich die Fenster alle zwei Sekunden bei der App;
nach dem Schließen eines Fensters ist der Platz sofort wieder frei. Fenster, die vor der Einführung dieser Funktion geöffnet wurden, bitte einmal schließen.

## 1a. Zustimmung zum Risikohinweis
- **Wann:** Der Hinweis erscheint **nur beim ersten Öffnen**. Danach startet die App ohne Rückfrage, auch in einem anderen Browser
  oder nach dem Löschen der Browserdaten.
- **Wo gespeichert:** Die Zustimmung steht in der Einstellungsdatei **`einstellungen.json` im Projektordner**, als Eintrag
  `"zustimmung"` mit Fassung des Hinweises und Datum, zum Beispiel `{"version": "2026-12-13", "datum": "2026-12-13 20:18:59"}`.
  Sie bleibt auf deinem Rechner und wird nirgendwohin übertragen.
- **Erneute Frage:** Wird der Hinweistext in einer neuen Fassung der Software wesentlich geändert, fragt die App **einmal erneut**.
- **Zurücknehmen:** App beenden, in `einstellungen.json` den Eintrag `"zustimmung"` löschen (oder die ganze Datei; dann geht auch der gemerkte
  Sichern-Ordner verloren) und die App neu starten. Dann erscheint der Hinweis wieder.
- **Bei Ablehnung:** **App beenden** beendet das Programm vollständig. Ohne Zustimmung lässt sich die Oberfläche nicht bedienen.
- **Bis zur Zustimmung passiert nichts am Gerät:** keine macOS-MIDI-Ports, keine Verbindung zum Studio 4, kein Setzen der Matrix, kein Speichern
  von Dateien. Die App beantwortet solche Befehle mit „Zuerst den Risikohinweis annehmen“.
- **Gilt nur für die App:** `load_firmware.py` und der Autostart (`autoload.py`) laden nur die Firmware in den Adapter und senden nichts ans
  Studio 4. Der Autostart fragt vorher per Dialog nach.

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
| `einstellungen.json` | Einstellungsdatei: Zustimmung zum Risikohinweis (Fassung, Datum) und gemerkter Ordner des Sichern-Dialogs |
| `app.log` | Ausgaben der App, nur wenn sie über das Startprogramm läuft (zur Fehlersuche) |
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
| Risikohinweis erscheint bei jedem Start | `einstellungen.json` nicht beschreibbar (Rechte des Projektordners prüfen) oder neue Fassung des Hinweises (dann nur einmal) |
| Alles gesperrt, Meldung „Zuerst den Risikohinweis annehmen“ | Seite neu laden und den Hinweis annehmen, oder App beenden |
| Seite lädt nicht | App läuft? `app.log` im Projektordner ansehen; Port 5129 belegt? |
| Adapter hängt | Neu einstecken und Firmware erneut laden |

## 9. Bekannte Grenzen
- Welche Seite des Geräts die **Eingänge** und welche die **Ausgänge** sind, ist eine Annahme (Muster bisher symmetrisch getestet).
- **Fast-Modus, SMPTE, Configure** sind nur als Oberfläche vorhanden und senden nichts.
- Ohne die Opcode-Grafiken (siehe README) fehlen die Bilder auf den Modulkacheln.
- Keine automatische Notbremse bei Schleifen.

## 9a. Rückmeldungen willkommen
Hast du OMS STUDIO4 erfolgreich auf einem **anderen macOS**, einer **anderen Plattform** (zum Beispiel einem Mac mit Apple-Chip
der M-Serie) oder mit einem **anderen Adapter** getestet? **Dann freue ich mich sehr über eine Rückmeldung!**
Am einfachsten als **Issue** im GitHub-Repository mit der Vorlage **„Testbericht / Test report / Rapport de test“**. Hilfreich sind:
1. die Ausgabe von `.venv/bin/python tools/check_system.py`,
2. Mac-Modell, macOS-Version, Adapter und Gerät,
3. was funktioniert hat und was nicht, bei Fehlern ein Auszug aus `app.log`.

Bitte **keine persönlichen Daten** mitschicken. Erfolgreiche Tests kommen mit deinem Einverständnis in die [Kompatibilitätsliste](KOMPATIBILITAET.md).

## 10. Datenschutz und Cookies
- **Keine Cookies.** Die App setzt keine Cookies und benutzt keine Anmeldung.
- **Browser-Speicher:** Nur für die Funktion „Nur ein Fenster“ legt die Seite im Sitzungsspeicher des Browsers (`sessionStorage`) eine
  zufällige Fensterkennung ab. Sie enthält nichts über dich und wird beim Schließen des Fensters gelöscht. Frühere Fassungen speicherten die
  Zustimmung im Browser (`localStorage`, Schlüssel `oms4_risiko`). Dieser Eintrag wird nicht mehr benutzt und kann über die Browserdaten
  gelöscht werden.
- **Nichts geht ins Netz:** Die Oberfläche läuft nur auf deinem Rechner (`127.0.0.1:5129`). Die App lädt keine fremden Inhalte (keine
  Schriften, Skripte oder Bilder aus dem Internet), sendet keine Nutzungsstatistik, prüft nicht auf Updates und baut von sich aus keine
  Verbindung ins Internet auf. Nur der Download der Adapter-Firmware im README geht ins Netz, und den führst du selbst aus.
- **Lokale Dateien:** Was die App speichert (`einstellungen.json`, `patches/`, Sicherungen, `app.log`), bleibt in deinem Projektordner.
- **Für Nutzer in der EU (DSGVO):** Der Autor fragt **keinerlei personenbezogene Daten** ab, erhebt keine, verarbeitet keine und verwendet
  keine. Er erhält von der App überhaupt keine Daten. Wer freiwillig eine Rückmeldung schickt (zum Beispiel als Issue auf GitHub), für den
  gelten die Datenschutzbestimmungen der jeweiligen Plattform; bitte dabei keine persönlichen Daten mitschicken. Kein Rechtsrat.

## 11. Lizenz und Weitergabe
OMS STUDIO4 ist **Copyright (C) 2026 Achim Froehlich** und steht unter der **GNU General Public License, Version 2 oder später**
(`GPL-2.0-or-later`, Text in `LICENSE`), **ohne jede Gewährleistung**. Weitergabe nur mit Quelltext, `LICENSE`, `LICENSES/`, `NOTICE.md`,
`docs/HAFTUNG.md` und allen Urheberrechtsvermerken; **ohne** Keyspan-Firmware und **ohne** Opcode-Software oder -Grafiken. Die verwendeten
Quellen und Copyrights stehen im [README](../README.md#verwendete-quellen-und-copyrights) und in [NOTICE.md](../NOTICE.md).
