# Rechtliches: was nicht im Repository liegt, was abgeleitet ist und wen du fragen musst

Stand 13.11.2026. **Das ist keine Rechtsberatung.** Es ist der sorgfältig recherchierte Stand der Herkunft aller Teile. Vor einer Veröffentlichung sollte eine
fachkundige Person (Urheber- und Softwarerecht) den Text und die Lizenzwahl prüfen. Pflichtangaben und Lizenztexte stehen in [NOTICE.md](../NOTICE.md).

## 1. Was nicht im Repository liegt – und warum
| Nicht enthalten | Grund | Ersatz |
|---|---|---|
| Opcode-Software (OMS, Studio-4-Treiber, Studio Patches Editor, OMS Setup, Installer, Handbücher) | urheberrechtlich geschützt, keine Weitergabeerlaubnis bekannt | eigene, rechtmäßig erworbene Kopie verwenden |
| Grafiken und Symbole der Opcode-Programme | urheberrechtlich geschützt | `tools/extract_assets.py` erzeugt sie lokal aus der eigenen Kopie |
| Disassemblierter Code und Code-Adressen des Original-Treibers | abgeleitet aus geschütztem Code | nur die **Ergebnisse** (Befehle, Bitbelegungen) stehen in `docs/PROTOKOLL.md` |
| Mac-OS-Abbilder, ROM-Dateien | geschützt | – |
| **Keyspan-Firmware** `usa28xb.fw` | gehört Keyspan (InnoSys); die Lizenz erlaubt die Weitergabe nur als Teil eines Open-Source-Betriebssystemkerns (Wortlaut: [NOTICE.md](../NOTICE.md)) | Download-Befehl im README; jeder lädt sie selbst aus dem Archiv `linux-firmware` |
| Persönliche Dokumente und Gerätesicherungen (`patches/`) | privat | Beispiele in `examples/` |
| `fshstk/patchbay` (GPL-3.0, Studio 128X) | fremdes Projekt, andere GPL-Version | nicht enthalten, nicht benutzt |

## 2. Abgeleitet: `keyspan.py` aus dem Linux-Treiber
`keyspan.py` überträgt Nachrichtenformat, Endpunkttabelle, Takt und Baudratenberechnung aus dem Linux-Treiber nach Python:
- **`keyspan.c`** steht unter **GPL-2.0-or-later** (Hugh Blemings, Greg Kroah-Hartman). Eine Übertragung in eine andere Programmiersprache ist ein abgeleitetes Werk.
  Folge: Die Datei steht **ebenfalls unter GPL-2.0-or-later**.
- **`keyspan_usa26msg.h`** steht unter **BSD-3-Clause** (InnoSys). Folge: Urheberrechtsvermerk und Lizenzbedingungen müssen erhalten bleiben (sie stehen oben in `keyspan.py` und im Volltext in `NOTICE.md`).

**Reicht ein Verweis?** *Nein, nicht für übertragenen Code.* Ein Verweis auf den Linux-Treiber genügt nur, wenn man **keinen** Code oder Ausdruck daraus übernommen hat. Hier wurde übernommen, also gelten dessen Lizenzbedingungen:
Urheberrechtsvermerke erhalten, Lizenztext mitliefern (`LICENSES/GPL-2.0-or-later.txt`), Quelltext verfügbar halten, die abgeleitete Datei unter denselben Bedingungen anbieten. Das ist erledigt.
**Wen fragen?** Bei der GPL und der BSD-Lizenz ist **keine** Rückfrage nötig; die Lizenz erteilt die Erlaubnis, wenn die Bedingungen eingehalten werden.

**Kombiniertes Werk:** `studio_patches/device.py` importiert `keyspan.py`. Wer das Projekt als Ganzes weitergibt, gibt nach üblicher Auffassung ein **kombiniertes Werk** weiter, das insgesamt unter
**GPL-kompatiblen** Bedingungen stehen muss. Das hat Folgen für die Lizenzwahl:
- **Möglich:** das ganze Projekt unter **GPL-2.0-or-later** (einfachste, lückenlose Lösung) oder die übrigen Dateien unter einer GPL-kompatiblen, erlaubnisreichen Lizenz (z. B. MIT) bei Weitergabe des Ganzen unter GPL.
- **Nicht möglich:** ein Lizenztext, der Änderungen und Weitergabe **verbietet** („nicht editierbar“, „alle Rechte vorbehalten“ für das Ganze), solange `keyspan.py` darin ist.
- **Ausweg** für eine restriktive Lizenz: `keyspan.py` ohne Übernahme aus dem Linux-Code **neu schreiben** (nur aus dem BSD-lizenzierten Header, dem Adapterverhalten und eigenen Messungen). Der Autor dieses Codes (eine KI) kannte den GPL-Code; eine „saubere“ Neuschreibung wäre daher durch einen Menschen zu erstellen.
- Bis zur Entscheidung gilt: **für `keyspan.py` GPL-2.0-or-later, für alles andere noch keine Lizenz** (alle Rechte vorbehalten). Das ist für eine **öffentliche** Fassung widersprüchlich und muss vorher aufgelöst werden.

## 3. Keyspan (heute vertrieben durch Tripp Lite/Eaton, soweit recherchiert)
- **Nennung des Produktnamens** und Verweis auf die Firmware: **keine Rückfrage nötig** (beschreibende Nennung; siehe Marken in `NOTICE.md`).
- **Firmware:** Der Lizenztext verbietet ohne schriftliche Zustimmung von Keyspan jede Weitergabe außer als Teil eines Open-Source-Betriebssystemkerns und lässt die Nutzung **nur mit Keyspan-Hardware** und **unverändert** zu.
  Dieses Projekt verteilt, bündelt und verändert die Firmware nicht. Der Nutzer lädt sie selbst aus dem Archiv und in seinen eigenen Adapter.
  **Eine Rückfrage ist nötig,** sobald die Firmware **mitgeliefert, in ein Installationspaket gelegt oder automatisch heruntergeladen/verteilt** werden soll. Wer Gewissheit will, dass die Nutzung **außerhalb eines Linux-Kernels** (hier auf macOS) ausdrücklich erlaubt ist,
  muss Keyspan bzw. den heutigen Rechteinhaber **schriftlich** fragen; der Lizenztext regelt das nicht ausdrücklich.

## 4. Opcode / Gibson
Die Untersuchung der Originalsoftware diente der **Interoperabilität** des vorhandenen Geräts mit aktuellen Systemen. In der EU erlaubt Art. 6 der Richtlinie 2009/24/EG (in Deutschland § 69e UrhG)
unter engen Bedingungen das Dekompilieren, soweit es für die Interoperabilität unerlässlich ist. Die gewonnenen Informationen dürfen **nach meinem Verständnis** unter anderem nicht für andere Zwecke benutzt und nicht an Dritte weitergegeben werden,
soweit das nicht für die Interoperabilität eines unabhängig geschaffenen Programms nötig ist. **Ob die Veröffentlichung der Protokollbeschreibung davon gedeckt ist, ist rechtlich nicht sicher** und hängt auch von Lizenzbedingungen der Originalsoftware ab.
Gemildert wird das Risiko dadurch, dass die Befehle zusätzlich am Gerät **durch Beobachtung bestätigt** wurden (siehe [Testprotokoll](TESTPROTOKOLL.md)) und dass **kein** Code, keine Adressen und keine Grafiken des Originals veröffentlicht werden.
Das beseitigt die Frage nicht; sie gehört vor einer Veröffentlichung zu einer rechtlichen Prüfung. Eine Rückfrage beim Rechteinhaber ist **freiwillig**, aber der sicherste Weg, wenn er sich ermitteln lässt.

## 5. Urheberrecht an KI-Ergebnissen
Ob und bei wem ein Urheberrecht an überwiegend von einer KI erzeugtem Code entsteht, ist in vielen Ländern ungeklärt oder unterschiedlich geregelt. Das beeinflusst, welche Lizenz wirksam ist, und lässt sich nur durch rechtliche Prüfung klären.

## 6. Checkliste vor dem Öffentlichschalten
1. **Lizenz** wählen und Widerspruch zu `keyspan.py` auflösen (Abschnitt 2).
2. Interoperabilitäts-Frage (Abschnitt 4) und KI-Frage (Abschnitt 5) prüfen lassen.
3. Entscheiden, ob die Firmware-Zustimmung bei Keyspan eingeholt werden soll (Abschnitt 3); sonst unverändert bei „jeder lädt selbst“ bleiben.
4. `NOTICE.md`, `docs/HAFTUNG.md` und README noch einmal lesen.
