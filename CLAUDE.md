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
puis `python3 research/scripts/remote.py "shot ecran" "read 0DD5B4 16"` (captures dans `sw2_research\remote\`).
Fermer avec `taskkill /F` : rien n'est écrit dans la sauvegarde.

## Conventions
Les mêmes que le premier world : pas d'invention (chaque adresse et donnée avec sa source), noms officiels tirés de la
ROM, code et docs du world en anglais, recherche en français, rien du jeu dans Git, petits commits, commits terminés
par « Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com> ».
