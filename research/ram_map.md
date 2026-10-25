# Carte de la mémoire — Supersonic Warriors 2 (EU `ADBP`, rév. 0)

Adresses dans le domaine « Main RAM » de BizHawk (adresse DS moins `0x02000000`). Toutes trouvées le 2026-10-25,
sur la copie de recherche (`sw2_research`), avec la télécommande. ✅ = vérifié par une écriture et son effet à l'écran.

## Sauvegarde

Toute la partie tient dans un bloc de **0x200 octets** (en-tête « `DBZ2` »), répété 16 fois dans le fichier de 8 Ko.
Le jeu travaille directement sur sa copie en mémoire, et la réécrit dans la sauvegarde après une victoire en histoire.

| Élément | Adresse | Position dans le bloc | Statut | Comment trouvé |
|---|---|---|---|---|
| Image de la sauvegarde (celle que le jeu lit et modifie) | `0x0DD5B4` | 0x000 | ✅ | « DBZ2 » en mémoire, identique au `.sav` ; seule copie modifiée après une victoire |
| Meilleurs scores du Z-Battle (5 × 0x14) | `0x0DD5C4` | 0x010 | 🟡 | Mêmes valeurs que l'écran « HI-SCORE RANKING » (100000…60000) |
| Fiches d'histoire (15 × 0x18, dans l'ordre de `script.bin` : Goku, Sangohan, Krilin…) | `0x0DD628` | 0x074 | ✅ | Voir ci-dessous |
| **Personnages débloqués** (u32, bits 0 à 27, table ci-dessous) | `0x0DD790` | 0x1DC | ✅ | Victoire du niveau 2 de Goku → bit 6 (Freezer) ; tous les bits → grille complète ; bit 6 → histoire de Freezer dans la roue |
| Personnages « nouveaux » (mêmes bits, allumés en même temps) | `0x0DD794` | 0x1E0 | 🟡 | Allumé avec 0x1DC à la victoire ; seul, ne débloque rien |
| Progression du Maximum : nombre de niveaux franchis, un octet par difficulté (Novice, Hard, Mania) | `0x0DD798` | 0x1E4 | ✅ Novice, Hard | Novice 0 → 1 après le niveau 1 ; 9 écrit → niveaux 1 à 9 franchis et 10 ouvert ; Hard = 5 → 5 niveaux franchis sur sa carte. **Hard se choisit quand Novice vaut 20** (Mania sans doute quand Hard vaut 20) |
| Récompenses (Dragon Power infinie…), 0x22 dans la sauvegarde de l'utilisateur | `0x0DD79C` | 0x1E8 | 🟡 | Tout à 1 → « DRAGONPOWER ∞/∞ » |
| Déblocages (u32) : bit `0x10` de l'octet `0x0DD7A6` = **mode Maximum** | `0x0DD7A4` | 0x1F0 | ✅ Maximum | Bit écrit → « MAXIMUM » à la place de « ??? ». Les autres bits (Hard, Mania, personnages ?) restent à tester |

### Fiche d'histoire (0x18 octets)
- +0x00, 16 bits : techniques apprises (bit 0 = Kaioken, bit 4 = Double Attack pour Goku ; bits inutilisés à 1). ✅
- +0x04, 20 octets : **un octet par niveau** de la carte de l'histoire : `0` fermé, `3` ouvert, `5` gagné. Les
  octets au-delà du nombre de niveaux valent `5` (Goku 14 niveaux → 6 octets à 5 ; Sangohan 12 → 8). ✅
  - Après la victoire du niveau 1 de Goku : niveau 1 = 3 → 5, niveau 2 = 0 → 3.
  - Écrire `3` pour le niveau 10 (sans les autres) l'affiche ouvert sur la carte, et il **se lance** (scène
    « Goku was sent to the other dimension… »).

### Personnages : bit de 0x1DC (commande de script `46 0C 0F <bit>` juste avant le message « New Character … »)

| Bit | Personnage | Débloqué par (histoire, scène) |
|---|---|---|
| 0 | Goku (SS) | Goku 11007 (après le niveau 8) |
| 1 | Gohan (SS2) | Sangohan 11001 |
| 2 | Gohan (Teen) | Sangohan 11002 |
| 3 | Vegeta (SS) | Vegeta 11002 ou 12002 |
| 4 | Trunks (SS) | Trunks 10000 |
| 5 | Gotenks (SS3) | Gotrunks 11004 |
| 6 | Frieza | Goku 11001 (après le niveau 2) |
| 7 | Mecha Frieza | Freezer, fin 20000 |
| 8 | Ginyu Force | Vegeta 11001 |
| 9 | Dr. Gero | Sangohan, fin 20001 |
| 10 | Android #18 | Krilin, fin 20000 |
| 11 | Cell (Second Form) | Dr Gero, fin 20000 |
| 12 | Cell (Complete) | Cell 10002 |
| 13 | Buu (Good) | Gotrunks, fin 20001 |
| 14 | Buu (Evil) | Bou 11002 |
| 15 | Cooler | Freezer, fin 20001 |
| 16 | Metal Cooler | Cooler 11002 |
| 17 | Broly | Goku 11008 (après le niveau 9) |
| 18 | Tien & Yamcha | Krilin 11006 |
| 19 | Dende | Piccolo 11009 |
| 20 | Hercule | Bou 12002 |
| 21 | Android #17/#16 | C-18, fin 20001 |
| 22 | Babidi | Vegeta 11004 |
| 23 | Cell Junior | Cell 10006 |
| 24 | Zarbon & Dodoria | Freezer 11000 |
| 25 | Bardock | Goku 11009 (après le niveau 10) |
| 26 | Dabura | Bou 11007 |
| 27 | Shenron | Ginue 11008 |

Les histoires disponibles au départ : Goku, Sangohan, Krilin, Piccolo, Vegeta, Trunks, Gotrunks ; celle d'un autre
personnage apparaît avec son bit (vérifié pour Freezer).

## Cartes (histoire et Maximum)

Les deux modes sont des cartes de niveaux en grille de **5 colonnes** (case = ligne × 5 + colonne).

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Case du curseur, carte d'histoire | `0x0DE508` | ✅ | 0 → 5 en descendant d'une case ; 12 écrit → curseur sur le niveau 10, qui se lance avec A |
| Case du curseur, carte du Maximum | `0x0DE56C` | ✅ | niveau 1 = 0, niveau 9 = 2, niveau 10 = 7 ; 7 écrit puis A → combat du niveau 10 (Goku, Sangohan, Vegeta) |

| Histoire affichée sur la carte (0 = Goku, 1 = Sangohan, ordre de `script.bin`) | `0x0DE4F4` | 🟡 | Carte de Goku 0, de Sangohan 1 |
| Écran : 26 sur une carte (histoire ou Maximum), 27 sur le menu des modes, 0 sur la roue des histoires | `0x0E1AB1` | 🟡 | 4 photos |
| Boutons enfoncés (u16, ordre KEYINPUT de la DS : R = 0x100, L = 0x200) | `0x0DD4E0` | ✅ | Photos R / L tenus |

Le curseur ne se déplace qu'entre niveaux reliés et atteints : un niveau ouvert isolé n'est atteignable qu'en
écrivant la case du curseur. Valeurs d'un niveau : 0 caché, 1 « ? » visible non jouable, 3 ouvert, 4 et 5 comptés
gagnés et jouables (4 : sans note ?), 2 et 6 cachés.

Case de chaque niveau : `romdata/scene/maptables.bin` (archive de 19 tables `story_maptable_<code>.tbl`,
`max_maptable_a/b/c.tbl`). Pour Goku, 20 enregistrements de 47 octets, un par case, chacun terminé par les numéros de
scène avant / après (10000 + n / 11000 + n ; 10000 / 10000 = case vide) : niveaux 0→case 0, 1→5, 2→6, 3→7, 4→8,
5→9, 6→11, 7→16, 8→1, 9→12, 10→17, 11→3, 12→14, 13→19. Les autres tables ont des enregistrements de taille
variable (à décoder).

## Combat

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Chronomètre (u16) | `0x101B3C` | 🟡 | Suit l'affichage (1690, 1667, 1649…) |
| PV / PV max (u16 + u16) du 1er combattant du joueur | `0x107812` | 🟡 | Goku 13000 max, tombe à 0 au K.O. |
| PV / PV max des adversaires | `0x1080FA`, `0x1083D2` | 🟡 | 1 écrit → barre presque vide, adversaire K.O. au coup suivant. Les adversaires suivants d'une équipe ne sont pas toujours là : ne pas écrire à l'aveugle (une écriture a figé le jeu) |
