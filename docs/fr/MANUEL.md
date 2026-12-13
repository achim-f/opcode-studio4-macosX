[Deutsch](../BEDIENUNG.md) · [English](../en/MANUAL.md) · **Français**

# OMS STUDIO4 – Trop beau pour être jeté !
## Manuel d'utilisation

**Un éditeur web en Python qui remplace le pilote Mac OS 9 de l'Opcode Studio 4.**

> **Aucune garantie – utilisation à vos risques et périls – aucune responsabilité.** Le logiciel est fourni « en l'état », sans
> aucune garantie. Dans la mesure permise par la loi, l'auteur et les contributeurs n'assument aucune responsabilité.
> **Si vous n'acceptez pas cela, vous ne devez pas utiliser le logiciel et devez quitter le programme.** Texte complet :
> [clause de non-responsabilité](../HAFTUNG.md) (allemand, avec versions anglaise et française à la fin).

Lisez d'abord les [prérequis techniques](../VORAUSSETZUNGEN.md) (allemand) et la [clause de non-responsabilité](../HAFTUNG.md).

**Langue de l'interface :** l'interface de l'application est en allemand. Dans ce manuel, chaque libellé allemand est écrit en
**gras**, suivi de sa signification entre parenthèses, par exemple **Verbinden** (connecter).

## 0. Ce qu'il vous faut
| Élément | Quoi | Remarque |
|---|---|---|
| Interface MIDI | **Opcode Studio 4** | commutateurs **1 MHz**, **MIDI**, **1-8** |
| Adaptateur USB-série | **Keyspan USA-28XB** « USB Twin Serial Adapter » (inscription « P/N: USA-28X B », identifiant USB `06cd:0113`) | USA-28X non testé ; **ne conviennent pas** : USA-28 beige, USA-28XA, USA-19, USA-49, adaptateurs d'autres fabricants |
| Firmware de l'adaptateur | `usa28xb.fw` de l'archive `linux-firmware` | © 1999–2001 Keyspan, a division of InnoSys Incorporated ; **non** fourni avec le projet, vous le téléchargez vous-même (commande dans le README), uniquement non modifié et uniquement avec du matériel Keyspan |
| Ordinateur | Mac sous macOS | **testé et attesté par l'auteur : macOS 15.5 (Sequoia) sur Mac Intel** (13/11/2026) ; Apple Silicon et autres versions non testés |

L'attestation vaut uniquement pour cette configuration et n'est pas une garantie. Détails : [prérequis](../VORAUSSETZUNGEN.md),
[compatibilité](../KOMPATIBILITAET.md), [protocole de test](../TESTPROTOKOLL.md) (tous en allemand).

## 1. Première mise en service
1. **Câblage :** Studio 4 (port **A**) vers le port 1 de l'adaptateur Keyspan ; sur le Studio 4 **1 MHz**, **MIDI**, **1-8** ;
   allumer l'appareil.
2. **Installation :** voir le [README](../../README.fr.md) (libusb, environnement Python, téléchargement du firmware).
3. **Brancher l'adaptateur, charger le firmware :** `.venv/bin/python load_firmware.py` (ou démarrage automatique avec
   `./install_autoload.sh` : au branchement apparaît une boîte de dialogue « Firmware und Treiber jetzt laden? » (charger le
   firmware et le pilote maintenant ?) avec OK/Annuler).
4. **Démarrer l'application :** `.venv/bin/python -m studio_patches.app`, ou double-cliquer sur le lanceur « OMS Studio 4 »
   (`tools/make_app.sh`). L'interface s'ouvre à l'adresse `http://127.0.0.1:5129`.
5. **Accepter l'avertissement :** au premier lancement apparaît l'**avertissement sur les risques** (voir
   [section 1a](#1a-accord-sur-lavertissement)). Cocher la case et cliquer sur **Fortfahren** (continuer), ou sur
   **App beenden** (quitter l'application). Ce n'est qu'après l'accord que l'application déclare les ports MIDI et se connecte
   au Studio 4.
6. **Connecter :** après l'accord (et à chaque démarrage ultérieur), l'application se connecte d'elle-même ; sinon cliquer en
   haut sur **Verbinden** (connecter). Le voyant passe au vert. Cliquer ensuite sur **Vom Gerät lesen** (lire depuis
   l'appareil) pour que la fenêtre affiche l'état réel.

L'application démarre aussi sans Studio 4 raccordé. Le voyant indique alors « nicht verbunden » (non connecté) ; matrice,
patches et fichiers restent utilisables, seules les commandes de l'appareil répondent « Zuerst mit dem Studio 4 verbinden »
(se connecter d'abord au Studio 4).

**Une seule fenêtre :** un double-clic sur le lanceur n'ouvre pas de deuxième fenêtre. Si l'interface est déjà ouverte, elle
**se recharge** et le navigateur passe au premier plan. Si vous ouvrez tout de même l'adresse dans une deuxième fenêtre,
celle-ci est **verrouillée** (« Bereits in einem anderen Fenster geöffnet », déjà ouvert dans une autre fenêtre) ; avec
**Hier weiterarbeiten** (continuer ici), vous prenez la main et l'autre fenêtre est verrouillée. Pour cela, les fenêtres se
signalent à l'application toutes les deux secondes ; après la fermeture d'une fenêtre, la place est aussitôt libre. Merci de
fermer une fois les fenêtres ouvertes avant l'introduction de cette fonction.

## 1a. Accord sur l'avertissement
- **Quand :** l'avertissement n'apparaît **qu'au premier lancement**. Ensuite l'application démarre sans demander, même dans un
  autre navigateur ou après l'effacement des données du navigateur.
- **Où il est enregistré :** l'accord figure dans le fichier de réglages **`einstellungen.json` dans le dossier du projet**,
  sous l'entrée `"zustimmung"` (accord) avec la version de l'avertissement et la date, par exemple
  `{"version": "2026-12-13", "datum": "2026-12-13 20:18:59"}`. Il reste sur votre ordinateur et n'est transmis nulle part.
- **Nouvelle demande :** si le texte de l'avertissement change de manière importante dans une nouvelle version du logiciel,
  l'application demande **une fois de plus**.
- **Retirer l'accord :** quitter l'application, supprimer l'entrée `"zustimmung"` dans `einstellungen.json` (ou tout le fichier ;
  le dossier d'enregistrement mémorisé est alors perdu aussi) et redémarrer l'application. L'avertissement réapparaît.
- **En cas de refus :** **App beenden** (quitter l'application) ferme complètement le programme. Sans accord, l'interface n'est
  pas utilisable.
- **Rien ne se passe sur l'appareil avant l'accord :** pas de ports MIDI de macOS, pas de connexion au Studio 4, pas de réglage
  de la matrice, pas d'enregistrement de fichiers. L'application répond à de telles commandes par « Zuerst den Risikohinweis
  annehmen » (accepter d'abord l'avertissement).
- **Concerne uniquement l'application :** `load_firmware.py` et le démarrage automatique (`autoload.py`) chargent seulement le
  firmware dans l'adaptateur et n'envoient rien au Studio 4. Le démarrage automatique demande d'abord confirmation par une
  boîte de dialogue.

## 2. La barre du haut (sur les deux pages)
| Élément | Effet |
|---|---|
| **Studio Patches** / **Studio 4** | change de page |
| Menu **Gerät** (appareil ; page Studio 4) | Configure…, SMPTE Reader, Stripe SMPTE – actuellement **interface seulement, rien n'est envoyé à l'appareil** |
| **Öffnen…** (ouvrir) | charge un fichier (document, état du Studio 4 ou sauvegarde de l'appareil) |
| **Sichern als…** (enregistrer sous) | affiche la boîte d'enregistrement de macOS ; nom du fichier = nom du patch choisi ; le dossier est mémorisé |
| Voyant et texte | vert = connecté, rouge = erreur ; affiche les compteurs et « macOS-MIDI aktiv » (MIDI de macOS actif) |
| **Verbinden / Trennen** (connecter / déconnecter) | connexion au Studio 4 (mode ordinateur activé/désactivé) |
| **Vom Gerät lesen** (lire depuis l'appareil) | reprend le routage, le muting et le channelizing de l'appareil dans la fenêtre |
| **An Gerät senden** (envoyer à l'appareil) | écrit l'état de la fenêtre dans l'appareil ; l'ancien état est sauvegardé avant, puis relu et comparé |
| **Panic** | envoie immédiatement All Sound Off, All Notes Off et maintien désactivé sur tous les canaux des huit ports |
| **Reset…** | Panic **et** mise de l'appareil à « tout vide » (routage, muting, channelizing effacés), redémarrage du mode ordinateur ; sauvegarde préalable |
| **Patches live** | fait passer le MIDI entrant par le patch actuel |
| **Monitor** | journal de tous les messages, notes de test par sortie, « Gerätezustand lesen » (lire l'état de l'appareil), « Vom Gerät übernehmen » (reprendre de l'appareil) |
| **Beenden** (quitter) | quitte l'application : remet l'appareil en mode autonome, retire les ports MIDI |

## 3. Page « Studio 4 » : routage, channelizing et muting
La **matrice** montre à gauche les huit entrées (lignes) et en haut les huit sorties (colonnes). Une flèche signifie : l'entrée
n est transmise à la sortie m.

**Utiliser les cases**
- **Clic gauche** active ou désactive une case.
- **Maintenir le bouton droit et faire glisser** trace un rectangle de sélection ; avec **Maj**, la nouvelle sélection s'ajoute
  à la précédente. Un clic droit sélectionne une case.
- **Maj + clic gauche** sélectionne une case sans la basculer.
- Un clic sur un **numéro** sélectionne toute la ligne ou la colonne.
- Puis, dans la barre sous la matrice : **Setzen** (activer), **Ausschalten** (désactiver) ou **Umschalten** (basculer)
  (touches : Entrée = activer, Retour arrière/Suppr = désactiver, Échap = annuler la sélection, Cmd/Ctrl+A = tout).
- **Clear…** ouvre la boîte « Clear all » (routages, mutings d'entrée/sortie, channelizing d'entrée/sortie ; « Clear
  Everything » vide tout).

**Boutons à chaque entrée et sortie**
- **M** ouvre la fenêtre de **muting** du port : en haut **ALL** (tous les événements, port complètement « mort »), en dessous
  les canaux (Maj + clic en sélectionne plusieurs, « Alle » = tous) et les types d'événements Notes, Program Changes,
  Aftertouch, Poly Aftertouch, Pitch Bend, Controls ainsi qu'Active Sensing, Beat Clock, Timecode, System Exclusive, Misc. System.
- **Ch** ouvre la fenêtre de **channelizing** : indiquer un canal cible pour chaque canal (vide = désactivé) ; « Normal »
  réinitialise tout.
- **Clk** coupe l'**horloge** du port (avec Start, Continue et Stop) ; **orange = horloge coupée**. Maj + clic s'applique à
  toutes les entrées ou sorties. *Un contrôleur n'a pas besoin d'horloge, un séquenceur si.* Clk sur un port dont la sortie
  revient à l'entrée de même numéro empêche la boucle d'horloge.
- **Couleur :** bouton plein = un réglage est actif sur le port (reste en changeant de page) ; anneau = la fenêtre de ce port
  est ouverte ; rouge = port entièrement coupé (numéro barré, cases assombries).

**Vorschau** (aperçu, à droite) : calcule ce que l'appareil ferait d'un événement ; n'envoie rien.

**Important :** les modifications dans la fenêtre n'agissent sur l'appareil qu'après **An Gerät senden** (envoyer à l'appareil).

## 4. Page « Studio Patches »
- **Liste des patches (à gauche) :** numéro, nom, ◊ = patch actuel (un clic dans la première colonne rend un patch actuel).
  **New Patch**, **Clear** (supprime le patch choisi).
- **Edit Patch (au milieu) :** chaque connexion part d'une **source MIDI**, traverse des modules et aboutit à une ou plusieurs
  **destinations**. Choisir un module dans la palette, puis cliquer sur un **+** en pointillés ; un clic sur un module affiche
  ses réglages. Modules : Event Type Filter, Note Range / Velocity / Channel Splitter, Splitter, Transposer, Velocity /
  Aftertouch / Poly-Aftertouch / Pitch-Bend / Control Value Modifier, Control Number Mapper, Program Change Mapper, MIDI Destination.
- **Test :** envoie des notes, des contrôleurs ou vos propres octets hexadécimaux à travers le patch actuel et montre ce qui
  arriverait à quelle destination.
- Les menus **Patch** et **Windows** proposent en outre séquence de début et de fin, Program Change Sources, Patch Chain,
  contrôleurs virtuels et instruments (ces fenêtres ont été ajoutées lors d'une extension nocturne et ne sont vérifiées que
  partiellement).
- **Patches live :** le MIDI entrant passe par le patch actuel et retourne à l'appareil. Les changements de programme venant
  d'un numéro d'entrée choisi comme source changent de patch.
- **Barre « Routing im Gerät » (routage dans l'appareil) :** affiche le routage de la matrice (ports coupés barrés) et se met à
  jour seule. **Als Patch übernehmen** (reprendre comme patch) en crée un nouveau patch ; **Gewählten Patch als
  Geräte-Routing** (patch choisi comme routage de l'appareil) règle la matrice d'après le patch (les traitements que
  l'appareil ne sait pas faire demandent confirmation). La case **beim Patchwechsel auch ins Gerät schreiben** (écrire aussi
  dans l'appareil au changement de patch ; désactivée par défaut) écrit le routage dans le Studio 4 à chaque changement de patch.
- **La matrice suit le patch :** au changement de patch et au démarrage de l'application, la matrice de la fenêtre Studio 4 est
  réglée d'après les **connexions simples** du patch (source → splitter → destination sans traitement). Les connexions avec
  modules sont traitées par l'ordinateur ; elles n'entrent pas dans la matrice afin de ne pas arriver deux fois.
- Les ports coupés dans l'appareil portent dans le patch une étiquette rouge (« Eingang im Gerät stumm », entrée coupée dans
  l'appareil ; « Ausgang stumm », sortie coupée).

## 5. Fichiers et sauvegardes
| Fichier | Contenu |
|---|---|
| `patches/Studio Patches.json` | document de travail (enregistré en continu) |
| `*.studio4.json` (via **Sichern als…**, enregistrer sous) | document complet : patches, appareils, état du Studio 4 |
| `patches/geraetezustand-vor-…json` | sauvegarde automatique de l'état de l'appareil avant « An Gerät senden » (envoyer à l'appareil), un changement de routage ou un reset |
| `einstellungen.json` | fichier de réglages : accord sur l'avertissement (version, date) et dossier mémorisé de la boîte d'enregistrement |
| `app.log` | sorties de l'application, seulement si elle tourne via le lanceur (pour le dépannage) |
| `examples/` | trois exemples : un à un, tous vers tous, tout vide |

**Öffnen…** (ouvrir) reconnaît trois types de fichiers : un document complet, un état du Studio 4 et une sauvegarde de
l'appareil (`geraetezustand-…json`). La sauvegarde de l'appareil ne remplace que les réglages de la fenêtre Studio 4 ; elle
n'arrive dans l'appareil qu'avec **An Gerät senden** (envoyer à l'appareil).

## 6. Travailler avec le MIDI de macOS et Logic
- Tant que l'application tourne, il existe des **sources « Studio 4 In 1–8 »** (données des entrées MIDI) et des
  **destinations « Studio 4 Out 1–8 »** (données vers les sorties).
- **Logic Pro :** enregistre depuis toutes les sources. Pour la sortie, créer une piste de type **MIDI externe** ; régler la
  **destination MIDI** (dans les réglages de l'instrument) sur « Studio 4 Out n ». Les ports n'apparaissent **pas** dans
  Configuration audio et MIDI, car ils sont virtuels.
- Un **Panic depuis le logiciel de musique** (environ 18 000 messages) occupe la ligne environ 30 secondes. Mieux vaut utiliser
  le **bouton Panic de l'application**.
- N'envoyer l'horloge du logiciel de musique qu'à des ports dont la sortie ne revient pas à l'entrée de même numéro, ou y couper Clk.

## 7. Opérations courantes
1. **Contrôleur sans horloge :** matrice : à l'entrée où est branché le contrôleur, cliquer sur **Clk** (orange) →
   **An Gerät senden** (envoyer à l'appareil).
2. **Couper complètement un port :** **M** sur le port → cocher **ALL** → **An Gerät senden**.
3. **Configurer le routage :** sélectionner les cases au rectangle → **Setzen** (activer) → **An Gerät senden** → vérifier
   dans la barre « Routing im Gerät ».
4. **Tout remettre à zéro :** confirmer **Reset…** (l'ancien état est sauvegardé) ou ouvrir
   `examples/Studio4-3-Alles-leer.studio4.json` et l'envoyer.
5. **Restaurer un ancien état de l'appareil :** **Öffnen…** (ouvrir) → `geraetezustand-vor-…json` → **An Gerät senden**.

## 8. Dépannage
| Problème | Cause possible et solution |
|---|---|
| « Kein Adapter 06cd:0110 gefunden » (aucun adaptateur trouvé) | firmware non chargé : `load_firmware.py` ; rebrancher l'adaptateur ; l'adaptateur est-il occupé par un autre programme ? |
| « keine Zustandsantwort vom Studio 4 » (pas de réponse d'état du Studio 4) | vérifier les commutateurs (**MIDI**, **1 MHz**, **1-8**), câble sur le port **A**, appareil allumé ; **Verbinden** (connecter) à nouveau (l'application essaie une fois d'elle-même) |
| L'appareil ne répond plus, les LED s'emballent | boucle ou flot MIDI : éteindre et rallumer l'appareil ; vérifier le câble OUT n → IN n ; y couper Clk |
| Ports absents de Logic | l'application tourne-t-elle ? Redémarrer Logic après le démarrage de l'application ; choisir le port dans les **réglages de l'instrument** (pas dans la barre latérale) |
| Boîte d'enregistrement invisible | peut-être derrière le navigateur ; autoriser l'automatisation pour « System Events » |
| La deuxième fenêtre est verrouillée | voulu : une seule fenêtre ; cliquer sur **Hier weiterarbeiten** (continuer ici) ou fermer l'autre fenêtre |
| L'avertissement apparaît à chaque démarrage | `einstellungen.json` non modifiable (vérifier les droits du dossier du projet) ou nouvelle version de l'avertissement (alors une seule fois) |
| Tout est verrouillé, message « Zuerst den Risikohinweis annehmen » (accepter d'abord l'avertissement) | recharger la page et accepter l'avertissement, ou quitter l'application |
| La page ne se charge pas | l'application tourne-t-elle ? Consulter `app.log` dans le dossier du projet ; le port 5129 est-il occupé ? |
| L'adaptateur est bloqué | le rebrancher et recharger le firmware |

## 9. Limites connues
- Quel côté de l'appareil correspond aux **entrées** et lequel aux **sorties** est une hypothèse (motifs testés jusqu'ici de
  façon symétrique).
- **Mode Fast, SMPTE, Configure** n'existent que dans l'interface et n'envoient rien.
- Sans les graphismes d'Opcode (voir le README), les tuiles de modules n'ont pas d'images.
- Pas de frein d'urgence automatique en cas de boucle.

## 9a. Vos retours sont les bienvenus
Vous avez testé OMS STUDIO4 avec succès sur **une autre version de macOS**, **une autre plateforme** (par exemple un Mac à puce
Apple de la série M) ou avec **un autre adaptateur** ? **Je serais très heureux d'avoir de vos nouvelles !**
Le plus simple est d'ouvrir une **issue** dans le dépôt GitHub avec le modèle **« Testbericht / Test report / Rapport de test »**.
Informations utiles :
1. la sortie de `.venv/bin/python tools/check_system.py`,
2. modèle de Mac, version de macOS, adaptateur et appareil,
3. ce qui a fonctionné ou non ; en cas d'erreur, un extrait de `app.log`.

Merci de **ne pas joindre de données personnelles**. Avec votre accord, les tests réussis sont ajoutés à la
[liste de compatibilité](../KOMPATIBILITAET.md).

## 10. Protection des données et cookies
- **Pas de cookies.** L'application ne dépose aucun cookie et n'utilise aucune connexion par compte.
- **Stockage du navigateur :** uniquement pour la fonction « une seule fenêtre », la page enregistre un identifiant de fenêtre
  aléatoire dans le stockage de session du navigateur (`sessionStorage`). Il ne contient rien sur vous et est effacé à la
  fermeture de la fenêtre. Des versions antérieures enregistraient l'accord dans le navigateur (`localStorage`, clé
  `oms4_risiko`). Cette entrée n'est plus utilisée et peut être effacée via les données du navigateur.
- **Rien ne part sur Internet :** l'interface tourne uniquement sur votre ordinateur (`127.0.0.1:5129`). L'application ne charge
  aucun contenu externe (ni polices, ni scripts, ni images d'Internet), n'envoie aucune statistique d'utilisation, ne cherche
  pas de mises à jour et n'établit d'elle-même aucune connexion Internet. Seul le téléchargement du firmware de l'adaptateur
  indiqué dans le README passe par Internet, et c'est vous qui le lancez.
- **Fichiers locaux :** ce que l'application enregistre (`einstellungen.json`, `patches/`, sauvegardes, `app.log`) reste dans
  le dossier de votre projet.
- **Pour les utilisateurs de l'UE (RGPD) :** l'auteur **ne demande, ne collecte, ne traite et n'utilise aucune donnée
  personnelle**. Il ne reçoit aucune donnée de l'application. Si vous envoyez volontairement un retour (par exemple sous forme
  d'issue sur GitHub), la politique de confidentialité de cette plateforme s'applique ; merci de ne pas y joindre de données
  personnelles. Ceci n'est pas un conseil juridique.

## 11. Licence et redistribution
OMS STUDIO4 est **Copyright (C) 2026 Achim Froehlich** et est distribué sous la **GNU General Public License, version 2 ou
ultérieure** (`GPL-2.0-or-later`, texte dans `LICENSE`), **sans aucune garantie**. Redistribution uniquement avec le code source,
`LICENSE`, `LICENSES/`, `NOTICE.md`, `docs/HAFTUNG.md` et toutes les mentions de droits d'auteur ; **sans** le firmware Keyspan
et **sans** logiciel ni graphisme d'Opcode. Les sources et droits d'auteur utilisés figurent dans le
[README](../../README.fr.md#sources-et-droits-dauteur-utilisés) et dans [NOTICE.md](../../NOTICE.md).
