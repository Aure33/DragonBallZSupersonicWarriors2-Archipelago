# Données des histoires (générées par research/scripts/extract_story_data.py)

Case = ligne × 5 + colonne sur la carte de l'histoire. Scènes : 10000 + n avant le combat du niveau n + 1,
11000 + n après ; 12xxx / 13xxx « et si… » ; 20xxx fins.

| Fiche | Code | Niveaux | Case de chaque niveau (niveau 1 d'abord) |
|---|---|---|---|
| 0 | `gok` | 14 | 0, 5, 6, 7, 8, 9, 11, 16, 1, 12, 17, 3, 14, 19 |
| 1 | `goh` | 12 | 0, 5, 6, 7, 8, 9, 1, 10, 15, 16, 12, 17 |
| 2 | `crr` | 10 | 5, 6, 7, 8, 9, 0, 3, 4, 13, 14 |
| 3 | `pic` | 11 | 0, 5, 6, 7, 8, 9, 11, 13, 18, 19, 14 |
| 4 | `veg` | 10 | 0, 5, 6, 7, 8, 9, 11, 16, 2, 3 |
| 5 | `trk` | 10 | 0, 5, 6, 7, 8, 9, 1, 11, 16, 12 |
| 6 | `gtk` | 10 | 0, 5, 6, 7, 8, 9, 10, 15, 12, 13 |
| 7 | `gnu` | 10 | 0, 5, 6, 10, 15, 16, 11, 12, 13, 14 |
| 8 | `frz` | 9 | 5, 6, 7, 8, 9, 1, 2, 13, 14 |
| 9 | `drg` | 9 | 0, 1, 2, 3, 7, 12, 17, 18, 19 |
| 10 | `egh` | 9 | 0, 5, 6, 7, 8, 9, 10, 15, 16 |
| 11 | `cel` | 10 | 0, 5, 6, 7, 8, 9, 1, 12, 17, 11 |
| 12 | `bmr` | 9 | 0, 5, 6, 7, 8, 9, 11, 12, 17 |
| 13 | `col` | 11 | 0, 5, 6, 7, 10, 11, 12, 1, 2, 3, 4 |
| 14 | `brl` | 11 | 5, 6, 7, 8, 9, 0, 1, 2, 12, 17, 18 |

## Mode Maximum : case de chaque niveau (niveau 1 d'abord)

- Novice (`max_maptable_a.tbl`) : 0, 5, 10, 15, 16, 11, 6, 1, 2, 7, 12, 17, 18, 13, 8, 3, 4, 9, 14, 19
- Hard (`max_maptable_b.tbl`) : 0, 1, 2, 3, 4, 9, 8, 7, 6, 5, 10, 11, 12, 13, 14, 19, 18, 17, 16, 15
- Mania (`max_maptable_c.tbl`) : format non décodé ; relevé à l'écran (« LEVEL n » sous le curseur) : 0, 1, 2, 3, 4, 9, 14, 19, 18, 17, 16, 15, 10, 5, 6, 7, 8, 13, 12, 11

## Techniques (bit du masque de la fiche, à +0x00)

Niveau : celui qu'il faut lancer (scène 10xxx) ou gagner (11xxx, 20xxx) ; « — » : scène « et si… ».

| Code | Bit | Technique | Genre | Scène | Niveau |
|---|---|---|---|---|---|
| `gok` | 0 | Kaioken | special ability | 10000 | 1 |
| `gok` | 1 | Instant Transmission | special ability | 11003 | 4 |
| `gok` | 2 | Level 20 Kaioken | Ultimate Attack | 10002 | 3 |
| `gok` | 3 | Super Saiyan 3 | Ultimate Attack | 11010 | 11 |
| `gok` | 4 | Double Attack | Team Super Attack | 10000 | 1 |
| `gok` | 5 | Super Bajit Sword | Team Super Attack | 10011 | 12 |
| `gok` | 6 | Super Spirit Bomb | Team Super Attack | 20000 | 6 |
| `goh` | 0 | Super Saiyan | special ability | 10000 | 1 |
| `goh` | 1 | Frenzy | special ability | 10008 | 9 |
| `goh` | 2 | True Power Unleashed | special ability | 11004 | 5 |
| `goh` | 3 | Magekisenkoudan | Ultimate Attack | 11000 | 1 |
| `goh` | 4 | Raging Rush | Ultimate Attack | 10001 | 2 |
| `goh` | 5 | Super Kamehameha | Ultimate Attack | 11006 | 7 |
| `goh` | 6 | Family Kamehameha | Team Super Attack | 11001 | 2 |
| `goh` | 7 | Ultimate Kamehameha | Team Super Attack | 12003 | — |
| `crr` | 0 | True Potential | special ability | 10001 | 2 |
| `crr` | 1 | Ryuuseikikoudan | Ultimate Attack | 10000 | 1 |
| `crr` | 2 | Energy Unleashed | Team Super Attack | 11005 | 6 |
| `crr` | 3 | Warriors of Earth | Team Super Attack | 20001 | 8 |
| `crr` | 4 | Dual Destructo - Disk | Team Super Attack | 20002 | 10 |
| `pic` | 0 | Regeneration Ability | special ability | 11003 | 4 |
| `pic` | 1 | Shinmafukumetsu | Ultimate Attack | 11006 | 7 |
| `pic` | 2 | Evil Shot | Team Super Attack | 11000 | 1 |
| `pic` | 3 | Special Beam Cannon | Team Super Attack | 11008 | 9 |
| `pic` | 4 | Outsider Shot | Team Super Attack | 11010 | 11 |
| `veg` | 0 | Rival Awareness | special ability | 20002 | 10 |
| `veg` | 1 | Defeat Kakarot! | special ability | 10004 | 5 |
| `veg` | 2 | Garlic Fire | Ultimate Attack | 20000 | 6 |
| `veg` | 3 | Big Bang Burst | Ultimate Attack | 10003 | 4 |
| `veg` | 4 | Final Explosion | Ultimate Attack | 11004 | 5 |
| `trk` | 0 | Angry | special ability | 11004 | 5 |
| `trk` | 1 | Super Saiyan 1.5 | special ability | 10003 | 4 |
| `trk` | 2 | Buster Blade | Ultimate Attack | 10006 | 7 |
| `trk` | 3 | MAX Buster | Ultimate Attack | 10003 | 4 |
| `trk` | 4 | Garlic Buster | Team Super Attack | 20001 | 10 |
| `trk` | 5 | Twin Sword Slash | Team Super Attack | 10007 | 8 |
| `gtk` | 0 | Super Saiyan | special ability | 11002 | 3 |
| `gtk` | 1 | V For Victory | special ability | 20002 | 10 |
| `gtk` | 2 | Ultra Super Saiyan | Ultimate Attack | 12003 | — |
| `gtk` | 3 | Super Ghost Bomber | Ultimate Attack | 20000 | 6 |
| `gtk` | 4 | Volleyball Attack | Team Super Attack | 10005 | 6 |
| `gnu` | 0 | Special Pose | special ability | 11004 | 5 |
| `gnu` | 1 | Ginyu Storm | Ultimate Attack | 20001 | 10 |
| `gnu` | 2 | Body Change Special | Team Super Attack | 11006 | 7 |
| `gnu` | 3 | Cracker Formation | Team Super Attack | 20001 | 10 |
| `frz` | 0 | 100% Activation | special ability | 10002 | 3 |
| `frz` | 1 | Relax! | special ability | 10008 | 9 |
| `frz` | 2 | Death Ball | Ultimate Attack | 10002 | 3 |
| `frz` | 3 | Ghost King | Ultimate Attack | 10003 | 4 |
| `frz` | 4 | Blind Meteor | Team Super Attack | 10001 | 2 |
| `drg` | 0 | Absorbtion Barrier | special ability | 10006 | 7 |
| `drg` | 1 | Energy Drain | Ultimate Attack | 13002 | — |
| `drg` | 2 | Twin Drain | Team Super Attack | 11007 | 8 |
| `egh` | 0 | Infinite Energy Type | special ability | 10001 | 2 |
| `egh` | 1 | Energy Mine | Ultimate Attack | 10005 | 6 |
| `egh` | 2 | Hell Spiral | Team Super Attack | 10008 | 9 |
| `cel` | 0 | Self-Destruct | special ability | 10005 | 6 |
| `cel` | 1 | Pride | special ability | 10005 | 6 |
| `cel` | 2 | Absorbtion | Ultimate Attack | 11001 | 2 |
| `cel` | 3 | Full Power Rush | Ultimate Attack | 11009 | 10 |
| `cel` | 4 | Cell Junior Dance | Team Super Attack | 10006 | 7 |
| `cel` | 5 | Absolute Evil | Team Super Attack | 10008 | 9 |
| `bmr` | 0 | Regeneration Ability | special ability | 11000 | 1 |
| `bmr` | 1 | Power Shot | special ability | 11004 | 5 |
| `bmr` | 2 | Happy Sweets | Ultimate Attack | 11006 | 7 |
| `bmr` | 3 | Hydra Smasher | Ultimate Attack | 11008 | 9 |
| `bmr` | 4 | Hercule Attack | Team Super Attack | 12002 | — |
| `bmr` | 5 | Galactic Donuts | Team Super Attack | 10004 | 5 |
| `bmr` | 6 | Dark Sword Slash | Team Super Attack | 11008 | 9 |
| `col` | 0 | Honor Redeemed | special ability | 10001 | 2 |
| `col` | 1 | Revive | special ability | 20000 | 4 |
| `col` | 2 | Arc Blast | Ultimate Attack | 20001 | 7 |
| `col` | 3 | Machine Rain | Ultimate Attack | 11007 | 8 |
| `col` | 4 | Freeze Storm | Team Super Attack | 11004 | 5 |
| `brl` | 0 | Blaster Meteor | Ultimate Attack | 11006 | 7 |
| `brl` | 1 | Defeat Kakarot! | special ability | 10002 | 3 |
