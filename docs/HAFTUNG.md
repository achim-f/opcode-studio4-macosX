# Nutzung auf eigene Gefahr – Haftungsausschluss

**Kurzfassung:** Diese Software und Dokumentation werden **„wie besehen“ ohne jede Gewähr** bereitgestellt. Wer sie
benutzt, handelt **auf eigene Verantwortung und Gefahr**. Autor und Mitwirkende haften, soweit gesetzlich zulässig,
nicht für Schäden jeder Art.

*(English version below.)*

## 1. Womit du rechnen musst
Die Software schreibt in ein Gerät, sendet Daten an angeschlossene Geräte und greift direkt auf USB zu. Dabei kann
unter anderem Folgendes passieren:

1. **Einstellungen im Studio 4 gehen verloren.** „An Gerät senden“, „Reset“, die Vorlagen und die Notbefehle überschreiben
   Routing, Muting und Channelizing. Die App sichert den vorherigen Zustand, eine Garantie dafür gibt es nicht.
2. **Das Gerät kann hängen.** Rückkopplungen und Meldungsfluten (zum Beispiel eine Clock-Schleife mit über 1 600 Meldungen
   pro Sekunde oder ein Panic aus einem Musikprogramm mit rund 18 000 Meldungen) haben das Gerät schon blockiert; dann
   half nur Aus- und Einschalten. Es gibt **keinen automatischen Schutz** (keine „Notbremse“).
3. **Angeschlossene Geräte reagieren unerwartet.** Gesendete Lautstärke-, Programm-, Controller- und SysEx-Befehle können
   laute Töne, Fehlfunktionen oder **überschriebene Speicher** (Klänge, Setups) von Synthesizern, Samplern, Effektgeräten
   und Mischpulten auslösen. **Gehör- und Lautsprecherschäden sind nicht ausgeschlossen.** Vor dem Testen Lautstärke
   herunterdrehen.
4. **USB-Adapter:** Die Firmware wird in den Arbeitsspeicher des Adapters geladen; bei Fehlern hängt er und muss neu
   eingesteckt werden. Der direkte USB-Zugriff kann andere Treiber oder Programme stören.
5. **Hintergrunddienst und lokaler Webserver:** Der Autostart läuft dauerhaft im Hintergrund. Die Weboberfläche hat **kein
   Passwort**. Sie ist nur auf diesem Rechner erreichbar und prüft Absender und Herkunft von Befehlen einfach, ist
   aber **nicht sicherheitsgeprüft**. Nicht nach außen freigeben, nicht auf Rechnern betreiben, auf denen andere
   Personen oder unbekannte Programme laufen.
6. **Verkabelung und Elektrik:** Kabel, Schalterstellungen und Netzteile liegen in deiner Verantwortung.
7. **Getestet nur an einem Aufbau** (macOS 15.5 Intel, ein Studio 4, ein Keyspan USA-28XB). Andere Geräte, Versionen oder
   Zubehör können sich anders verhalten (siehe [Testprotokoll](TESTPROTOKOLL.md)).

## 2. Keine Gewähr
**Der Code und die Dokumentation wurden überwiegend von einer KI (Claude, Anthropic) erstellt und nicht vollständig von einem Menschen geprüft.** Auch deshalb: nur mit Vorsicht und Sicherungen einsetzen.

Es wird keine Gewähr übernommen für Funktion, Fehlerfreiheit, Eignung für einen bestimmten Zweck oder dafür, dass die
beschriebenen Erkenntnisse (z. B. das Protokoll) richtig und vollständig sind. **Nicht für Live-Auftritte, Studioproduktionen mit
Termindruck oder sonstige kritische Anwendungen ohne eigene ausgiebige Tests verwenden.**

## 3. Haftung
Soweit gesetzlich zulässig, übernehmen Autor und Mitwirkende **keine Haftung** für direkte oder indirekte Schäden,
Datenverlust, Geräteschäden, Gehörschäden, entgangene Einnahmen oder sonstige Folgen der Nutzung oder Nichtnutzung.
Gesetzlich nicht ausschließbare Haftung (zum Beispiel bei Vorsatz oder bei Verletzung von Leben, Körper oder Gesundheit)
bleibt unberührt.

## 4. Deine rechtliche Verantwortung
Du nutzt die Software nur mit **eigener, rechtmäßig erworbener** Hardware und Software. Urheberrecht, Lizenzbedingungen der
Hersteller und die Regeln zu Interoperabilität und Reverse Engineering in deinem Land prüfst du **selbst**
(siehe [RECHTLICHES](RECHTLICHES.md)). Du stellst den Autor von Ansprüchen Dritter frei, die aus deiner Nutzung entstehen,
soweit das gesetzlich zulässig ist.

## 5. Bevor du loslegst
- Sicherung der Einstellungen machen: In der App „Vom Gerät lesen“ und „Sichern als…“.
- **Lautstärke herunterdrehen**, zuerst ohne angeschlossene Verstärker oder wertvolle Geräte testen.
- Kein Kabel von einem Ausgang auf den gleichnamigen Eingang führen, solange das Clk-Muting dort nicht gesetzt ist.
- Bei einer Flut oder Schleife sofort das Gerät ausschalten oder das Kabel ziehen.

## 6. Kein Rechtsrat
Dieser Text ist kein Rechtsrat und garantiert nicht, dass kein Anspruch geltend gemacht werden kann. Wer das Projekt
veröffentlicht, sollte den Text und die Lizenzwahl juristisch prüfen lassen.

---

# Use at your own risk – disclaimer (English)

This software and documentation are provided **"as is", without warranty of any kind**. You use them **entirely at your own
risk**. To the extent permitted by law, the author and contributors are **not liable** for any damage.

Risks include, among others: **loss of settings in the device** (overwrites; a backup is attempted but not guaranteed), the
**device hanging** under MIDI loops or message floods (there is no automatic protection), **unexpected behaviour of connected gear**
(loud sounds, overwritten synth memory via SysEx, possible **hearing or speaker damage** – turn the volume down),
adapter hangs, interference with other USB drivers, a **password-less local web server and background service** (not security-audited),
and wiring/electrical risks. Tested on a single setup only (macOS 15.5 Intel, one Studio 4, one Keyspan USA-28XB).
Do not use for live performance or critical work without your own thorough testing. You are responsible for the legality of your use
(copyright, manufacturer licences, reverse-engineering rules in your country). Liability that cannot be excluded by law
(e.g. intent, injury to life, body or health) remains unaffected. This is not legal advice.
