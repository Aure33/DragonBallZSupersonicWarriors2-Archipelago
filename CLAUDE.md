# DBZ: Supersonic Warriors 2 → Archipelago

## But
Ajouter *Dragon Ball Z: Supersonic Warriors 2* (Nintendo DS, 2005) à Archipelago, avec le client BizHawk générique,
sur le modèle du world *Attack of the Saiyans* (`~/Coding/ArchipelagoRom/DragonBallZAttackoftheSaiyans-Archipelago`,
à réutiliser : télécommande, outils de test, organisation, client).
Étude de départ : [research/etude_faisabilite.md](research/etude_faisabilite.md).

## Utilisateur
- Développeur Python ; débutant sur Archipelago et la rétro-ingénierie. Explications **courtes, en français**.
- Veut tout faire faire par Claude via la télécommande BizHawk ; ne lui parler que de ce qui le concerne.

## Ce que veut l'utilisateur (2026-10-25)
- Lieux : chaque niveau d'histoire gagné (chaque route alternative compte), chaque combat du **mode Maximum** dans
  chaque difficulté (Novice, Hard, Mania ; boss finaux Cell, Broly, Goku).
- Objets : chaque niveau d'histoire, chaque personnage, les difficultés du Maximum. Gagner un niveau n'ouvre **pas**
  le suivant. Tout dans le pot commun (pas de part locale).
- Maximum : un combat reçu (ex. le 10) doit être jouable directement, sans les précédents.

## État actuel
- 2026-10-25 : étude faite, dépôt créé. Points décisifs vérifiés en jeu : ouvrir un niveau d'histoire au hasard et
  lancer directement le niveau 10 du Maximum (`research/ram_map.md`). États de Claude sur `sw2_research` :
  1 = menu des modes (sauvegarde de l'utilisateur), 2 = carte de Goku, 3 = début du 1er combat, 4 = niveau 1 gagné,
  5 = niveau 10 de Goku ouvert, 6 = menu avec Maximum débloqué, 7 = choix de difficulté, 8 = carte Maximum Novice,
  9 = Maximum Novice avec 9 niveaux franchis.

- 2026-10-26 : **world 0.1.0 (histoire de Goku)** dans `worlds/dbz_sw2` (lien dans le clone d'Archipelago) :
  14 lieux (niveau gagné), 13 objets « Goku Story - Level N » (le niveau 1 est ouvert), but = niveau 14. Client :
  checks, ouverture des niveaux reçus et refermeture de ceux que le jeu ouvre, curseur placé sur le premier niveau
  ouvert à l'arrivée sur la carte. 15 tests du world + tests génériques verts. **Essai réel réussi** (seed avec
  APQuest) : niveau 1 gagné → objet envoyé à Ami ; niveau 10 reçu → ouvert, curseur dessus, gagné → niveau 3 reçu.
  - Outils : `research/scripts/play_level.py <octet du niveau>` (joue et gagne un niveau), `win_fight.py`,
    `tools/build_apworld.sh --deploy`, `tools/live_test.sh` (comme le premier world).
  - Piège : un BizHawk Client resté ouvert chez l'utilisateur prend la connexion au script de BizHawk (un seul client
    accepté) : demander avant de le fermer.
  - Suite : autres histoires (tables de cases à décoder), personnages en objets (bits de 0x1DC), mode Maximum.

- 2026-10-26 : **world 0.2.0 (15 histoires)** : 155 lieux, 140 objets de niveaux + 10 personnages qui font apparaître
  les 8 histoires cachées (Cell et Bou : l'un ou l'autre de leurs deux personnages) ; les 18 autres personnages restent
  au jeu. Option `goal` (`all_stories` par défaut, `goku_story`). Données : `research/scripts/extract_story_data.py`
  → `research/story_data.md` (cases des 155 niveaux, 76 techniques). Vérifié en jeu (seed + APQuest) : bit de Cell
  posé par le jeu refermé, Bardock laissé ; Freezer reçu → son histoire ; niveau 1 gagné → check ; le niveau 2 ouvert
  par le jeu reste inatteignable sur la carte affichée ; curseur placé sur le niveau 3 reçu au retour du combat.
  - Pièges : la carte affichée garde sa copie des niveaux jouables (bit 0x10 des cases, `0x0DE514`) ; `0x0DE300` et
    `0x0E1AB1` ne disent pas si une carte est affichée (après un combat) → `0x0DE500` = 0xFF.
  - Seeds : avec 150 objets de progression pour 155 lieux, ~13 % des seeds échouaient (accessibilité `minimal`,
    plusieurs joueurs SW2) → résolu en 0.3.0 par les techniques (plus de lieux).

- 2026-10-26 : **world 0.3.0 (techniques)** : +72 lieux « <Histoire> Story - Learn <technique> » (bit du masque à +0x00
  de la fiche) → 227 lieux. Scènes délimitées par `4F 04 <scène>` (et non par la table d'en-tête), sauts `52 04`.
  Une technique s'apprend en lançant un niveau (scène 10xxx, vérifié : Kaioken et Double Attack partent avant le
  combat du niveau 1 de Goku), en le gagnant (11xxx) ou dans la fin qui le suit (20xxx, sauts sans condition) : règle
  = niveau jouable. 4 techniques des scènes « et si… » (12xxx/13xxx, condition de combat non décodée : variables
  `46 0C 12..15`) laissées de côté. 150/150 seeds sans imposer `full` (contrainte retirée). Essai réel réussi.
  - SKIP d'une scène donne bien la technique (vérifié par l'utilisateur) ; l'écran tactile ne répond pas à la
    télécommande (ordre `drag` ajouté sans effet).

- 2026-10-26 : **world 0.4.0 (mode Maximum)** : +60 lieux « Maximum <Rang> - Level N Cleared » (287 lieux) ; objets
  « Maximum Mode » (mode + Novice), « Maximum Hard Rank », « Maximum Mania Rank », niveaux 2 à 20 de chaque rang, et
  les 28 personnages (18 « useful »). Option `goal: maximum_mania`. Client : bit du mode, rangs du choix de rang
  (`0x1284E0`), cases atteignables sur la carte, progression du rang = niveau sous le curseur − 1 pour qu'il soit la
  frontière, et un lieu quand la progression monte de un. Essai réel réussi : Maximum apparu, Hard choisissable sans
  avoir fini Novice, niveau 1 puis niveau 10 Novice gagnés → lieux envoyés, curseur placé, cases non reçues
  inatteignables. 150/150 seeds.

- 2026-10-26 : dépôt rangé comme le premier world : README (anglais), CHANGELOG, guides `setup_en.md` / `setup_fr.md`,
  modèle YAML dans `examples/`, GitHub Actions (`tests.yml` : tests + 100 seeds ; `release.yml` : sur tag `vX.Y.Z`),
  modèle de bug. Release **v0.4.0**. Publier : monter `world_version`, section du CHANGELOG, commit + push, puis
  `git tag -a vX.Y.Z -m "…" && git push origin vX.Y.Z`.
- Recherche : interpréteur des scripts et bloc de résultat du combat décodés (`research/ram_map.md`, fin) ; les 4
  techniques « et si… » attendent la liste des n° de personnages et le sens des bits du masque `0x0DD5A0`.

- 2026-11-13 : **world 0.5.0** : options `stories_required` (1 à 15) et `maximum_mode` (Maximum laissé au jeu, le client
  n'y touche plus), **DeathLink** (étape du combat `0x0DD4C5`, PV à 0 écrits pendant le combat : `ram_map.md`).
  Vérifié : aucun blocage possible au départ (13 lieux en sphère 1, combattants de base toujours jouables) ; couper
  les techniques est impossible (215 lieux pour 228 objets). 300/300 seeds, essai réel de DeathLink réussi. Pas
  encore tagué (prévu après la partie à plusieurs). Défilement R / L sur la carte (boutons à `0x0DD4E0`, client toutes
  les 0,05 s sur une carte ; un appui très bref peut être manqué). Les 4 techniques « et si… » restent de côté (choix de
  l'utilisateur ; conditions décodées dans `ram_map.md`). Reste : partie à plusieurs, puis release v0.5.0.

## Environnement
| Élément | Emplacement |
|---|---|
| Ce dépôt | `~/Coding/ArchipelagoRom/DragonBallZSupersonicWarriors2-Archipelago` (WSL) |
| Archipelago (sources, venv) | `~/Coding/ArchipelagoRom/Archipelago` (0.6.8) ; Windows : `C:\ProgramData\Archipelago` |
| BizHawk | `C:\Users\Aurelien\Desktop\archipelago\BizHawk-2.11.1-win-x64\EmuHawk.exe` (melonDS) |
| ROM de l'utilisateur | `C:\Users\Aurelien\Desktop\TOUT\Jeu\SAve jeu\Rom DS\Dragon Ball Z - Supersonic Warriors 2.nds` (EU `ADBP` rév. 0) — **jamais dans Git**, **ne jamais toucher à son `.sav`** |
| Dossier de recherche (Windows) | `C:\Users\Aurelien\Desktop\archipelago\sw2_research\` : copie de la ROM `sw2_research.nds` (sa sauvegarde BizHawk `sw2_research.SaveRAM` et ses états sont à Claude, séparés de ceux de l'utilisateur), `remote.lua`, `remote/`, `dumps/` |

Lancer BizHawk pour la recherche (demander avant de fermer un BizHawk de l'utilisateur) :
`EmuHawk.exe --lua=C:\Users\Aurelien\Desktop\archipelago\sw2_research\remote.lua C:\Users\Aurelien\Desktop\archipelago\sw2_research\sw2_research.nds`
(pour un essai réel avec le connecteur aussi : `--lua=…\sw2_research\test_session.luases`).
puis `python3 research/scripts/remote.py "shot ecran" "read 0DD5B4 16"` (captures dans `sw2_research\remote\`).
Fermer avec `taskkill /F` : rien n'est écrit dans la sauvegarde.

## Conventions
Les mêmes que le premier world : pas d'invention (chaque adresse et donnée avec sa source), noms officiels tirés de la
ROM, code et docs du world en anglais, recherche en français, rien du jeu dans Git, petits commits, commits terminés
par « Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com> ».
