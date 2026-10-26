# Données des histoires (générées par research/scripts/extract_story_data.py)

Case = ligne × 5 + colonne sur la carte de l'histoire. Scène 11000 + n : après le combat du niveau n + 1 ;
12xxx / 13xxx : scènes « et si… » ; 20xxx : fins.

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

## Techniques (bit du masque de la fiche, à +0x00)

| Code | Bit | Technique | Genre | Scène |
|---|---|---|---|---|
| `gok` | 0 | Kaioken | special ability | 11000 |
| `gok` | 1 | Instant Transmission | special ability | 11003 |
| `gok` | 2 | Level 20 Kaioken | Ultimate Attack | 11002 |
| `gok` | 3 | Super Saiyan 3 | Ultimate Attack | 11011 |
| `gok` | 4 | Double Attack | Team Super Attack | 11000 |
| `gok` | 5 | Super Bajit Sword | Team Super Attack | 11012 |
| `gok` | 6 | Super Spirit Bomb | Team Super Attack | 20001 |
| `goh` | 0 | Super Saiyan | special ability | 11000 |
| `goh` | 1 | Frenzy | special ability | 12003 |
| `goh` | 2 | True Power Unleashed | special ability | 12003 |
| `goh` | 3 | Magekisenkoudan | Ultimate Attack | 11000 |
| `goh` | 4 | Raging Rush | Ultimate Attack | 11001 |
| `goh` | 5 | Super Kamehameha | Ultimate Attack | 12003 |
| `goh` | 6 | Family Kamehameha | Team Super Attack | 11002 |
| `goh` | 7 | Ultimate Kamehameha | Team Super Attack | 12003 |
| `crr` | 0 | True Potential | special ability | 11001 |
| `crr` | 1 | Ryuuseikikoudan | Ultimate Attack | 11000 |
| `crr` | 2 | Energy Unleashed | Team Super Attack | 12003 |
| `crr` | 3 | Warriors of Earth | Team Super Attack | 20002 |
| `crr` | 4 | Dual Destructo - Disk | Team Super Attack | 20002 |
| `pic` | 0 | Regeneration Ability | special ability | 11004 |
| `pic` | 1 | Shinmafukumetsu | Ultimate Attack | 12004 |
| `pic` | 2 | Evil Shot | Team Super Attack | 11001 |
| `pic` | 3 | Special Beam Cannon | Team Super Attack | 12004 |
| `pic` | 4 | Outsider Shot | Team Super Attack | 20000 |
| `veg` | 0 | Rival Awareness | special ability | 20002 |
| `veg` | 1 | Defeat Kakarot! | special ability | 12003 |
| `veg` | 2 | Garlic Fire | Ultimate Attack | 20002 |
| `veg` | 3 | Big Bang Burst | Ultimate Attack | 12003 |
| `veg` | 4 | Final Explosion | Ultimate Attack | 12003 |
| `trk` | 0 | Angry | special ability | 12002 |
| `trk` | 1 | Super Saiyan 1.5 | special ability | 12002 |
| `trk` | 2 | Buster Blade | Ultimate Attack | 12002 |
| `trk` | 3 | MAX Buster | Ultimate Attack | 12002 |
| `trk` | 4 | Garlic Buster | Team Super Attack | 20001 |
| `trk` | 5 | Twin Sword Slash | Team Super Attack | 12002 |
| `gtk` | 0 | Super Saiyan | special ability | 12001 |
| `gtk` | 1 | V For Victory | special ability | 20002 |
| `gtk` | 2 | Ultra Super Saiyan | Ultimate Attack | 12003 |
| `gtk` | 3 | Super Ghost Bomber | Ultimate Attack | 20001 |
| `gtk` | 4 | Volleyball Attack | Team Super Attack | 12003 |
| `gnu` | 0 | Special Pose | special ability | 12001 |
| `gnu` | 1 | Ginyu Storm | Ultimate Attack | 20001 |
| `gnu` | 2 | Body Change Special | Team Super Attack | 12001 |
| `gnu` | 3 | Cracker Formation | Team Super Attack | 20001 |
| `frz` | 0 | 100% Activation | special ability | 12001 |
| `frz` | 1 | Relax! | special ability | 20001 |
| `frz` | 2 | Death Ball | Ultimate Attack | 12001 |
| `frz` | 3 | Ghost King | Ultimate Attack | 12003 |
| `frz` | 4 | Blind Meteor | Team Super Attack | 12001 |
| `drg` | 0 | Absorbtion Barrier | special ability | 13002 |
| `drg` | 1 | Energy Drain | Ultimate Attack | 13002 |
| `drg` | 2 | Twin Drain | Team Super Attack | 13002 |
| `egh` | 0 | Infinite Energy Type | special ability | 12001 |
| `egh` | 1 | Energy Mine | Ultimate Attack | 12001 |
| `egh` | 2 | Hell Spiral | Team Super Attack | 20000 |
| `cel` | 0 | Self-Destruct | special ability | 12003 |
| `cel` | 1 | Pride | special ability | 12003 |
| `cel` | 2 | Absorbtion | Ultimate Attack | 11002 |
| `cel` | 3 | Full Power Rush | Ultimate Attack | 20000 |
| `cel` | 4 | Cell Junior Dance | Team Super Attack | 12003 |
| `cel` | 5 | Absolute Evil | Team Super Attack | 12003 |
| `bmr` | 0 | Regeneration Ability | special ability | 11001 |
| `bmr` | 1 | Power Shot | special ability | 12003 |
| `bmr` | 2 | Happy Sweets | Ultimate Attack | 12003 |
| `bmr` | 3 | Hydra Smasher | Ultimate Attack | 20001 |
| `bmr` | 4 | Hercule Attack | Team Super Attack | 12002 |
| `bmr` | 5 | Galactic Donuts | Team Super Attack | 12003 |
| `bmr` | 6 | Dark Sword Slash | Team Super Attack | 20001 |
| `col` | 0 | Honor Redeemed | special ability | 12001 |
| `col` | 1 | Revive | special ability | 20002 |
| `col` | 2 | Arc Blast | Ultimate Attack | 20002 |
| `col` | 3 | Machine Rain | Ultimate Attack | 12002 |
| `col` | 4 | Freeze Storm | Team Super Attack | 12002 |
| `brl` | 0 | Blaster Meteor | Ultimate Attack | 12002 |
| `brl` | 1 | Defeat Kakarot! | special ability | 12002 |
