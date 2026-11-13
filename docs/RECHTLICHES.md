# Was nicht im Repository liegt – und warum

Dieses Projekt wurde durch Untersuchung der eigenen Kopie der Originalsoftware und durch Messungen am Gerät
möglich. Weitergegeben wird nur, was selbst geschrieben oder gemessen wurde:

| Nicht enthalten | Grund | Ersatz |
|---|---|---|
| Opcode-Software (OMS, Studio-4-Treiber, Studio Patches Editor, OMS Setup, Installer, Handbücher) | urheberrechtlich geschützt, keine Weitergabeerlaubnis bekannt | eigene Kopie verwenden |
| Grafiken und Symbole der Opcode-Programme | urheberrechtlich geschützt | `tools/extract_assets.py` erzeugt sie aus der eigenen Kopie |
| Disassemblierter Code des Originaltreibers | abgeleitet aus geschütztem Code | die **Ergebnisse** (Befehle, Bitbelegungen) stehen in `docs/PROTOKOLL.md` |
| Mac-OS-Abbilder, ROM-Dateien | geschützt | – |
| Keyspan-Firmware `usa28xb.fw` | stammt aus dem linux-firmware-Archiv; Lizenz dort prüfen | Download-Befehl im README |
| Persönliche Dokumente und Gerätesicherungen (`patches/`) | privat | Beispiele in `examples/` |

**Hinweis zur Zulässigkeit:** Die Protokollbeschreibung dient der Interoperabilität eines vorhandenen Geräts mit aktueller
Software. Ob und wie das in deinem Rechtsraum zulässig ist, prüfe bitte selbst; dies ist keine Rechtsberatung.

Drittprojekte, auf die verwiesen wird (nicht enthalten): `fshstk/patchbay` (GPL-3.0, Studio 128X), Linux-Kernel-Treiber
`keyspan.c` (GPL-2.0, Vorlage für die Nachrichtenformate des Adapters).

## Lizenzfragen vor einer Veröffentlichung
- **`keyspan.py`** überträgt Nachrichtenformat und Baudratenberechnung aus dem Linux-Treiber `keyspan.c` (GPL-2.0) nach Python. Für diese Datei können die
  Bedingungen der GPL-2.0 gelten. Wer die Datei unter einer anderen Lizenz weitergeben möchte, muss das prüfen oder die Stellen neu schreiben.
- **Urheberrecht an KI-Ergebnissen:** Ob und bei wem ein Urheberrecht an überwiegend von einer KI erzeugtem Code entsteht, ist in vielen Ländern ungeklärt oder
  unterschiedlich geregelt. Das beeinflusst, welche Lizenz wirksam ist.
- **Nur eigene Veröffentlichung:** Weitergeben darfst du nur, was du selbst weitergeben darfst; siehe Tabelle oben.
- Eine Lizenzdatei ist noch **nicht** vorhanden; bis dahin gilt: alle Rechte vorbehalten. Eine Lizenzwahl sollte juristisch geprüft werden.
