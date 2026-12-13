[Deutsch](README.md) · [English](README.en.md) · **Français**

# OMS STUDIO4 – Trop beau pour être jeté !

**Un éditeur web en Python qui remplace le pilote Mac OS 9 de l'Opcode Studio 4** – pour macOS actuel, sans extension de
noyau, sans Mac OS classique, sans émulateur.

Dépôt : `opcode-studio4-macosX`. Le nom distingue le projet du **logiciel d'origine pour Mac OS 9** : il s'agit d'un nouveau
développement pour macOS actuel, et non d'une copie.

> ## ⚠️ Aucune garantie – utilisation à vos risques et périls – aucune responsabilité
> Ce logiciel est fourni **« en l'état », sans aucune garantie**. Vous l'utilisez **exclusivement à vos propres risques et sous
> votre propre responsabilité**. Dans la mesure permise par la loi, l'auteur et les contributeurs **n'assument aucune
> responsabilité** pour des dommages de quelque nature que ce soit.
>
> Le logiciel écrit dans votre appareil (des réglages peuvent être perdus), envoie du MIDI aux appareils raccordés (sons forts,
> mémoires de synthétiseurs écrasées, dommages possibles à l'audition et aux haut-parleurs) et peut bloquer des appareils par
> des boucles MIDI ou des flots de messages. Le serveur web local n'a pas de mot de passe et n'a fait l'objet d'aucun audit de
> sécurité.
>
> **Si vous n'acceptez pas ces conditions, vous ne devez pas utiliser le logiciel et devez quitter le programme.** L'application
> affiche l'avertissement au premier lancement. Sans accord, elle ne peut pas être utilisée, et **« App beenden »** (quitter)
> ferme le programme.
>
> Texte complet et liste des risques : **[docs/HAFTUNG.md](docs/HAFTUNG.md)** (allemand, avec versions anglaise et française à
> la fin). Avant la première utilisation : baisser le volume, sauvegarder les réglages, pas de boucle de câble d'une sortie vers
> l'entrée de même numéro sans sourdine Clk.

L'**Opcode Studio 4** (interface MIDI 8 × 8 avec SMPTE, 1992) se raccorde au port série du Mac et n'était livré par Opcode
qu'avec des pilotes pour Mac OS classique. Sans un vieil ordinateur, ce serait un déchet électronique. Ce projet le rend de
nouveau utilisable sous macOS actuel :

- **Chargeur de firmware et pilote** pour l'adaptateur USB-série **Keyspan USA-28XB** (sans extension de noyau, via
  libusb/pyusb) : `load_firmware.py`, `keyspan.py`, démarrage automatique au branchement (`autoload.py`).
- **Le protocole du Studio 4** (relevé dans le pilote d'origine de l'auteur à des fins d'interopérabilité et confirmé sur
  l'appareil) : lire l'état, écrire le routage, le muting et le channelizing. Voir [docs/PROTOKOLL.md](docs/PROTOKOLL.md) (allemand).
- **Une application web** (`studio_patches/`, Flask) dans le style de l'ancien logiciel :
  - **Matrice de routage** 8 × 8 avec sélection par rectangle (bouton droit de la souris), muting (par type d'événement ou
    complet « ALL »), channelizing et un **bouton Clk** par port.
  - **Éditeur Studio Patches** : patches composés de sources, de modules (transposer, splitter, filtre, modificateur …) et de
    destinations.
  - **MIDI de macOS :** les huit ports apparaissent comme sources et destinations virtuelles « Studio 4 In/Out 1–8 » dans
    Logic et d'autres programmes.
  - Lire l'état de l'appareil, l'envoyer à l'appareil, **Panic** et **Reset**.

L'interface est en allemand. Le [manuel en français](docs/fr/MANUEL.md) donne chaque libellé allemand avec sa signification.

## Système testé (attesté par l'auteur)
L'auteur atteste que le projet a été testé le **13 novembre 2026** sur la configuration suivante et y a fonctionné comme décrit
dans le [protocole de test](docs/TESTPROTOKOLL.md) (allemand) :

| Élément | Version testée |
|---|---|
| Système d'exploitation | **macOS 15.5 (Sequoia)** |
| Ordinateur | **Mac Intel (x86_64)** |
| Python | 3.9.6 (Python système des Command Line Tools) |
| libusb | 1.0.30 (Homebrew) |
| Paquets Python | pyusb 1.3.1, flask 3.1.3, python-rtmidi 1.5.8 |
| Adaptateur USB-série | **Keyspan USA-28XB** |
| Interface MIDI | **Opcode Studio 4** (commutateurs 1 MHz, MIDI, 1-8) |
| Logiciel de musique | Logic Pro (visibilité des ports MIDI) |

Cette attestation vaut **uniquement pour cette configuration**. Elle n'est **ni une assurance** de caractéristiques **ni une
garantie**. **Apple Silicon et les autres versions de macOS ne sont pas testés** (voir [compatibilité](docs/KOMPATIBILITAET.md),
allemand). `tools/check_system.py` indique en quoi votre système diffère de la configuration testée. Testé avec succès sur un
autre système ? Voir [Vos retours sont les bienvenus](#vos-retours-sont-les-bienvenus).

## Adaptateur USB-série nécessaire
| | |
|---|---|
| **Type** | **Keyspan USA-28XB** « USB Twin Serial Adapter » (2 × série Mac, mini-DIN-8 / RS-422) |
| **Identifiant USB** | `06cd:0113` sans firmware, `06cd:0110` après le chargement du firmware |
| **Reconnaissable à** | l'inscription « P/N: USA-28X B » sur le dessous |
| **Devrait fonctionner, non testé** | Keyspan USA-28X (même format de messages selon le pilote Linux) |
| **Ne convient pas** | Keyspan USA-28 (premier modèle beige : autre horloge, pas exactement 31 250 bauds, autre format de messages), USA-28XA, USA-19, USA-49 et adaptateurs d'autres fabricants |
| **Pilotes du fabricant** | **pas** nécessaires ; ils ne doivent pas occuper l'adaptateur |

**Droits d'auteur et marques de l'adaptateur :** « Keyspan » et les désignations de produits sont des marques de Keyspan, a
division of InnoSys Incorporated (selon les recherches de l'auteur, aujourd'hui distribuée par Tripp Lite/Eaton), ou de leurs
ayants droit. Elles ne sont citées que pour décrire l'adaptateur compatible. Le **firmware de l'adaptateur** est
**Copyright (C) 1999–2001 Keyspan, a division of InnoSys Incorporated (« Keyspan »), All Rights Reserved**. Il **ne fait pas
partie de ce projet** et n'est pas fourni. Chaque utilisateur le télécharge lui-même depuis l'archive `linux-firmware` et, selon
la licence Keyspan, ne peut l'utiliser **que non modifié et uniquement avec du matériel Keyspan** (texte exact dans
[NOTICE.md](NOTICE.md)). Le format des messages provient de `keyspan_usa26msg.h`, **Copyright (C) 1998–2000 InnoSys
Incorporated, licence BSD**. Ce projet n'a **aucun lien** avec Keyspan, InnoSys, Tripp Lite ou Eaton.

## Installation
```bash
brew install libusb
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
curl -L -o usa28xb.fw https://gitlab.com/kernel-firmware/linux-firmware/-/raw/main/keyspan/usa28xb.fw
.venv/bin/python tools/check_system.py
```
La commande `curl` télécharge le firmware de l'adaptateur (absent du dépôt, voir ci-dessus). `check_system.py` vérifie si votre
système convient.

Câblage : port A du Studio 4 vers le port 1 de l'adaptateur ; sur l'appareil **1 MHz**, **MIDI** (pas Thru) et **1-8**.

## Utilisation
```bash
.venv/bin/python load_firmware.py
.venv/bin/python -m studio_patches.app
./tools/make_app.sh
```
1. `load_firmware.py` une fois à chaque branchement de l'adaptateur (ou `./install_autoload.sh` pour le chargement
   automatique).
2. `studio_patches.app` démarre l'interface à l'adresse `http://127.0.0.1:5129`. Au premier lancement, lire et accepter
   l'avertissement, sinon **App beenden** (quitter). L'accord est enregistré dans `einstellungen.json` dans le dossier du
   projet ; l'avertissement n'apparaît donc qu'au premier lancement. Tant que vous n'avez pas accepté, l'application n'accède
   ni au Studio 4 ni au MIDI.
3. `make_app.sh` crée en option un lanceur « OMS Studio 4 ».

Dans l'application, cliquer en haut sur **Verbinden** (connecter), puis sur **Vom Gerät lesen** (lire depuis l'appareil). Les
programmes voient les ports sous le nom « Studio 4 In/Out 1–8 » tant que l'application tourne. L'application démarre aussi sans
Studio 4 raccordé ; l'interface est alors utilisable sans l'appareil.

## Protection des données
Pas de cookies, pas de connexion, pas de statistiques d'utilisation, aucune connexion Internet établie par l'application. Tout
reste sur votre ordinateur. Pour les utilisateurs de l'UE (RGPD) : l'auteur **ne demande, ne collecte, ne traite et n'utilise
aucune donnée personnelle**. Détails : [manuel, section 10](docs/fr/MANUEL.md#10-protection-des-données-et-cookies).

## Important : boucles d'horloge
Un seul octet d'horloge envoyé à une sortie dont le câble revient à l'entrée de même numéro tourne sans fin dans l'appareil
(plus de 1 600 messages par seconde). Couper « Beat Clock » sur ce port l'empêche ; dans la matrice, c'est le bouton **Clk**.
Détails dans [docs/PROTOKOLL.md](docs/PROTOKOLL.md#4-verhalten-das-man-kennen-muss) (allemand).

## Vos retours sont les bienvenus
Vous avez testé OMS STUDIO4 avec succès sur **une autre version de macOS**, **une autre plateforme** (par exemple un Mac à puce
Apple de la série M) ou avec **un autre adaptateur** ? **Je serais très heureux d'avoir de vos nouvelles !**
Le plus simple est d'ouvrir une **issue** dans le dépôt GitHub avec le modèle **« Testbericht / Test report / Rapport de test »**.
Informations utiles :
1. la sortie de `.venv/bin/python tools/check_system.py`,
2. modèle de Mac, version de macOS, adaptateur et appareil,
3. ce qui a fonctionné ou non ; en cas d'erreur, un extrait de `app.log`.

Merci de **ne pas joindre de données personnelles**. Avec votre accord, les tests réussis sont ajoutés à la
[liste de compatibilité](docs/KOMPATIBILITAET.md).

## Graphismes du logiciel d'origine
Le dépôt ne contient **aucun** programme ni graphisme d'Opcode. Les icônes des modules de l'interface de patches peuvent être
générées à partir de **votre propre** copie de Studio Patches Editor :
```bash
.venv/bin/python tools/extract_assets.py "/chemin/vers/Studio Patches Editor"
```
Tout fonctionne sans ces icônes, simplement sans images sur les tuiles de modules. Voir
[docs/RECHTLICHES.md](docs/RECHTLICHES.md) (allemand).

## Documentation
- **[Manuel (français)](docs/fr/MANUEL.md)** · [Bedienungsanleitung (Deutsch)](docs/BEDIENUNG.md) · [Manual (English)](docs/en/MANUAL.md)
- En allemand uniquement : [prérequis techniques](docs/VORAUSSETZUNGEN.md), [compatibilité](docs/KOMPATIBILITAET.md),
  [protocole](docs/PROTOKOLL.md), [protocole de test](docs/TESTPROTOKOLL.md), [notes juridiques](docs/RECHTLICHES.md) ;
  [clause de non-responsabilité](docs/HAFTUNG.md) en allemand, anglais et français

## Structure
| Chemin | Contenu |
|---|---|
| `keyspan.py`, `load_firmware.py`, `autoload.py` | adaptateur : chargement du firmware, pilote, démarrage automatique |
| `studio4_probe.py` | première interrogation de l'appareil (lecture seule) |
| `studio_patches/` | application web : `device.py` (appareil, MIDI de macOS), `studio4_state.py` (modèle d'état), `engine.py` (traitement des patches) |
| `docs/` | protocole, protocole de test, notes juridiques, manuels |
| `examples/` | documents d'exemple (un à un, tous vers tous, tout vide) – à charger dans l'application via « Öffnen… » (ouvrir) |
| `tests/` | données mesurées sur l'appareil pour les tests |

## Licence
**Copyright (C) 2026 Achim Froehlich.**

Ce programme est un logiciel libre. Vous pouvez le redistribuer et/ou le modifier selon les termes de la **GNU General Public
License, version 2 ou (à votre choix) toute version ultérieure** (`GPL-2.0-or-later`). Le texte de la licence se trouve dans
[`LICENSE`](LICENSE).

Ce programme est distribué dans l'espoir qu'il sera utile, mais **SANS AUCUNE GARANTIE**, sans même la garantie implicite de
**QUALITÉ MARCHANDE** ou d'**ADÉQUATION À UN USAGE PARTICULIER** (sections 11 et 12 de la GPL). La clause de
non-responsabilité de [docs/HAFTUNG.md](docs/HAFTUNG.md) s'applique en outre.

## Redistribution
Vous pouvez copier, modifier et redistribuer le projet, y compris sous forme modifiée, à condition de respecter la GPL. En
particulier :

1. **Fournir le code source** ou le rendre disponible, sous la même licence `GPL-2.0-or-later`.
2. **Joindre sans modification :** `LICENSE`, `LICENSES/`, [`NOTICE.md`](NOTICE.md), [`docs/HAFTUNG.md`](docs/HAFTUNG.md) et
   toutes les mentions de droits d'auteur dans les fichiers, en particulier la mention InnoSys et Linux en tête de `keyspan.py`.
3. **Signaler les modifications :** qui modifie des fichiers l'indique, avec la date, dans les fichiers modifiés.
4. **Ne pas joindre :** le firmware Keyspan `usa28xb.fw`, les logiciels Opcode, leurs graphismes (y compris ceux générés avec
   `tools/extract_assets.py`), les manuels et les images de Mac OS. Ce projet n'a aucune autorisation pour cela.
5. **Pas de publicité avec le nom d'autrui :** selon la licence BSD, le nom InnoSys Incorporated ne peut pas servir à promouvoir
   des produits dérivés. Opcode, Keyspan et Apple ne doivent pas être cités comme s'ils soutenaient ou vérifiaient le projet.
6. **Transmettre la clause de non-responsabilité :** quiconque redistribue le projet le fait également **sans garantie**.

## Sources et droits d'auteur utilisés
| Source | Titulaire des droits | Licence | Utilisation dans le projet |
|---|---|---|---|
| Pilote Linux `drivers/usb/serial/keyspan.c` | (C) 2000–2001 Hugh Blemings, (C) 2002 Greg Kroah-Hartman ; soutien d'InnoSys, Inc. et de Keyspan, Inc. ; basé sur le pilote Keyspan PDA de Brian Warner | GPL-2.0-or-later | format des messages, points de terminaison, horloge et calcul du débit transposés en Python dans `keyspan.py` |
| `drivers/usb/serial/keyspan_usa26msg.h` | (C) 1998–2000 InnoSys Incorporated | BSD-3-Clause | structure des messages de commande dans `keyspan.py` |
| Procédure de chargement EZ-USB (manuel du fabricant), Linux `ezusb.c` | Cypress (Anchor Chips) / auteurs du noyau Linux | documentation / GPL-2.0 | procédure de chargement du firmware dans `load_firmware.py` ; le code Linux a servi de comparaison |
| Firmware Keyspan `usa28xb.fw` de `linux-firmware` | (C) 1999–2001 Keyspan, a division of InnoSys Incorporated | licence Keyspan (redistribution uniquement dans des noyaux de systèmes d'exploitation) | **non fourni** ; l'utilisateur le télécharge lui-même |
| Opcode Studio 4, OMS, pilote Studio 4, Studio Patches Editor, manuel | Opcode Systems, Inc. ou son ayant droit (Gibson) | propriétaire | **non fourni** ; examiné uniquement à des fins d'interopérabilité, résultats dans `docs/PROTOKOLL.md` |
| `pyusb`, `flask`/`werkzeug` | projets respectifs | BSD-3-Clause | dépendances, installées lors de la mise en place |
| `python-rtmidi` | projet respectif | MIT | dépendance |
| `libusb` | projet respectif | LGPL-2.1-or-later | bibliothèque système via Homebrew |
| `machfs`, `macresources` | projets respectifs | MIT | uniquement pour `tools/extract_assets.py` |

Textes complets et détails : [NOTICE.md](NOTICE.md) et [docs/RECHTLICHES.md](docs/RECHTLICHES.md) (allemand).

**Marques :** Opcode, Studio 4, OMS, Keyspan, Apple, Mac, macOS, Mac OS et Logic Pro sont des marques de leurs titulaires
respectifs. Elles ne servent qu'à décrire la compatibilité. Ce projet n'a **aucun lien** avec Opcode, Gibson, Keyspan, InnoSys,
Tripp Lite, Eaton ou Apple et n'est ni soutenu ni vérifié par eux.

## Auteur et assistance par IA
Idée, objectifs, appareil, tests sur la configuration et toutes les décisions : **Achim Froehlich**.
**La plus grande partie du code, des outils et de la documentation a été écrite par une IA** : **Claude** (Anthropic), en
dialogue avec l'auteur. L'auteur a essayé les résultats sur l'appareil et a dirigé le travail ; le code source **n'a pas été
entièrement relu ligne par ligne par un humain**. Des erreurs sont possibles (voir la
[clause de non-responsabilité](docs/HAFTUNG.md)).
