# Keine Garantie – Nutzung auf eigene Gefahr – ohne jede Verantwortung

**Kurzfassung:** Diese Software und Dokumentation werden **„wie besehen“ ohne jede Gewähr** bereitgestellt. Wer sie
benutzt, handelt **auf eigene Verantwortung und Gefahr**. Autor und Mitwirkende haften, soweit gesetzlich zulässig,
nicht für Schäden jeder Art und übernehmen **keinerlei Verantwortung**.

**Wer diese Bedingungen nicht annimmt, darf die Software nicht benutzen und muss das Programm beenden.** Die App zeigt den
Hinweis beim ersten Öffnen an; ohne Zustimmung lässt sie sich nicht bedienen und greift nicht auf Gerät oder MIDI zu,
„App beenden“ beendet sie. Die Zustimmung wird mit Datum in `einstellungen.json` im Projektordner gespeichert.

*(English version and version française below.)*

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
risk**, and the author and contributors accept **no responsibility whatsoever**. **If you do not accept these terms, do not use the
software and quit the program** (the app asks on first launch and stores the consent with its date in `einstellungen.json`). To the extent permitted by law, the author and contributors are **not liable** for any damage.

Risks include, among others: **loss of settings in the device** (overwrites; a backup is attempted but not guaranteed), the
**device hanging** under MIDI loops or message floods (there is no automatic protection), **unexpected behaviour of connected gear**
(loud sounds, overwritten synth memory via SysEx, possible **hearing or speaker damage** – turn the volume down),
adapter hangs, interference with other USB drivers, a **password-less local web server and background service** (not security-audited),
and wiring/electrical risks. Tested on a single setup only (macOS 15.5 Intel, one Studio 4, one Keyspan USA-28XB).
Do not use for live performance or critical work without your own thorough testing. You are responsible for the legality of your use
(copyright, manufacturer licences, reverse-engineering rules in your country). Liability that cannot be excluded by law
(e.g. intent, injury to life, body or health) remains unaffected. This is not legal advice.

---

# Aucune garantie – utilisation à vos risques et périls – aucune responsabilité (français)

Ce logiciel et sa documentation sont fournis **« en l'état », sans aucune garantie**. Vous les utilisez **entièrement à vos
risques et périls**, et l'auteur et les contributeurs n'assument **aucune responsabilité**. Dans la mesure permise par la loi,
ils ne sont **pas responsables** des dommages, quels qu'ils soient. **Si vous n'acceptez pas ces conditions, n'utilisez pas le
logiciel et quittez le programme** (l'application le demande au premier lancement et enregistre l'accord avec sa date dans
`einstellungen.json`).

Les risques comprennent notamment : la **perte de réglages dans l'appareil** (écrasement ; une sauvegarde est tentée mais pas
garantie), le **blocage de l'appareil** par des boucles MIDI ou des flots de messages (il n'existe aucune protection
automatique), un **comportement inattendu des appareils raccordés** (sons forts, mémoire de synthétiseur écrasée par SysEx,
**dommages possibles à l'audition ou aux haut-parleurs** – baissez le volume), le blocage de l'adaptateur, des interférences avec
d'autres pilotes USB, un **serveur web local et un service d'arrière-plan sans mot de passe** (non audités), ainsi que les risques
liés au câblage et à l'électricité. Testé sur une seule configuration (macOS 15.5 Intel, un Studio 4, un Keyspan USA-28XB).
Ne pas utiliser en concert ni pour un travail critique sans vos propres tests approfondis. Vous êtes responsable de la légalité
de votre utilisation (droit d'auteur, licences des fabricants, règles sur l'ingénierie inverse dans votre pays). La responsabilité
qui ne peut pas être exclue par la loi (par exemple en cas de faute intentionnelle ou d'atteinte à la vie, au corps ou à la santé)
reste inchangée. Ceci n'est pas un conseil juridique.
