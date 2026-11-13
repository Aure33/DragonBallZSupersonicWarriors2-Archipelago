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

Les histoires disponibles au départ : Goku, Sangohan, Krilin, Piccolo, Vegeta, Trunks, Gotrunks. Les 8 autres
apparaissent sur la roue quand l'un de ces bits est allumé (✅ 2026-10-26, un bit écrit puis la roue photographiée) :
Ginyu = bit 8, Freezer = 6, Dr Gero = 9, C-18 = 10, Cell = 11 **ou** 12, Bou = 13 **ou** 14, Cooler = 15, Broly = 17.
La roue relit les bits à chaque entrée.

### Techniques (masque à +0x00 de la fiche)
Un bit par technique de l'histoire, les bits inutilisés à 1 (76 techniques en tout). ✅ Goku : bit 0 (Kaioken) puis
bit 4 (Double Attack) s'allument pendant la scène d'avant-combat du niveau 1 (0x80 → 0x81 → 0x91). Dans les scripts, la commande
`46 0C <n° de fiche> <bit>` teste le bit juste avant le message « Learned … » (et `46 0C 0F <bit>` le bit d'un
personnage). Liste complète, avec la scène où chaque technique s'apprend : [story_data.md](story_data.md).

## Cartes (histoire et Maximum)

Les deux modes sont des cartes de niveaux en grille de **5 colonnes** (case = ligne × 5 + colonne).

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Case du curseur, carte d'histoire | `0x0DE508` | ✅ | 0 → 5 en descendant d'une case ; 12 écrit → curseur sur le niveau 10, qui se lance avec A |
| Case du curseur, carte du Maximum | `0x0DE56C` | ✅ | niveau 1 = 0, niveau 9 = 2, niveau 10 = 7 ; 7 écrit puis A → combat du niveau 10 (Goku, Sangohan, Vegeta) |
| Histoire choisie sur la roue, donc celle de la carte (0 = Goku, ordre des fiches) | `0x0DE4F4` | ✅ | Suit la roue de 0 à 14 ; carte de Freezer = 8 |
| **Carte d'histoire affichée** : 0xFF, sinon 0 | `0x0DE500` | ✅ | 0xFF sur 7 photos de cartes d'histoire (en venant de la roue ou après un combat), 0 sur la roue, le menu, la carte du Maximum, en combat |
| **Cases de la carte affichée** (u32, adresse DS) : 20 × 12 octets, un par case | `0x0DE514` | ✅ | 0 hors carte d'histoire. Octet +8 d'une case : liaisons (4 bits bas) et bit `0x10` = le curseur peut y aller (voir ci-dessous) |
| Écran : 26 sur une carte en arrivant de la roue, 28 sur la même carte après un combat, 26 aussi sur la roue | `0x0E1AB1` | ❌ | Pas fiable pour savoir si une carte est affichée |
| Type de carte : 0x40 sur une carte d'histoire en venant de la roue, mais 0 après un combat | `0x0DE300` | ❌ | Remplacé par `0x0DE500` |
| Boutons enfoncés (u16, ordre KEYINPUT de la DS : R = 0x100, L = 0x200) | `0x0DD4E0` | ✅ | Photos R / L tenus |

**La carte affichée garde sa propre copie** des niveaux jouables, faite à son ouverture depuis la fiche : après une
victoire, le jeu y ouvre les niveaux suivants, et refermer ces niveaux dans la fiche ne suffit pas (le niveau 4 de
Freezer, refermé dans la fiche, a pu être atteint et lancé). Le bit `0x10` de l'octet +8 de chaque case commande
les déplacements du curseur : éteint, le curseur ne va plus sur la case ; allumé sur une case fermée, il y va (✅ :
Goku, case 5). Il ne bloque pas le lancement d'un niveau déjà sous le curseur. Le client le tient donc à jour, et
place le curseur sur un niveau ouvert à l'arrivée sur la carte.

Le curseur ne se déplace qu'entre niveaux reliés et atteints : un niveau ouvert isolé n'est atteignable qu'en
écrivant la case du curseur. Valeurs d'un niveau : 0 caché, 1 « ? » visible non jouable, 3 ouvert, 4 et 5 comptés
gagnés et jouables (4 : sans note ?), 2 et 6 cachés.

Case de chaque niveau : `romdata/scene/maptables.bin` (archive de 19 tables `story_maptable_<code>.tbl`,
`max_maptable_a/b/c.tbl`), décodée pour les 15 histoires par `research/scripts/extract_story_data.py` →
[story_data.md](story_data.md) (155 niveaux ; le nombre de niveaux de chaque histoire est celui de la sauvegarde, où
les octets au-delà valent 5). Vérifié en jeu sur les cartes de Goku et de Freezer.

## Combat

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Chronomètre (u16) | `0x101B3C` | 🟡 | Suit l'affichage (1690, 1667, 1649…) |
| PV / PV max (u16 + u16) du 1er combattant du joueur | `0x107812` | 🟡 | Goku 13000 max, tombe à 0 au K.O. |
| PV / PV max des adversaires | `0x1080FA`, `0x1083D2` | 🟡 | 1 écrit → barre presque vide, adversaire K.O. au coup suivant. Les adversaires suivants d'une équipe ne sont pas toujours là : ne pas écrire à l'aveugle (une écriture a figé le jeu) |

## Mode Maximum (2026-10-26, ✅ = vérifié en jeu)

Ordre des écrans : menu → choix de l'équipe (Dragon Power) → choix du rang (Novice / Hard / Mania) → carte de 20
niveaux → combat → carte.

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| **Carte du Maximum affichée** : 0xFF, sinon 0 (combats compris) | `0x0DE55C` | ✅ | Cartes Novice, Hard, Mania ; 0 sur les autres écrans |
| Rang de la carte affichée (0 Novice, 1 Hard, 2 Mania) | `0x0DE558` | ✅ | Les trois cartes |
| Case du curseur ; l'écrire déplace le curseur et l'étiquette « LEVEL n », A lance ce niveau | `0x0DE56C` | ✅ | Niveau 10 lancé depuis une carte toute fermée |
| Cases de la carte affichée (u32, adresse DS) : même format que la carte d'histoire, bit `0x10` = le curseur peut y aller | `0x0DE588` | ✅ | 10 cases à `0x10` avec 9 niveaux franchis ; écrit en direct, le curseur suit |
| **Choix du rang affiché** : 0xFF | `0x0DE59C` | ✅ | 0 ailleurs |
| Choix du rang : curseur (0 à 2) puis un octet par rang, 0xFF = choisissable | `0x1284E0` | ✅ | Objet d'écran (même adresse dans tous les essais, aussi en revenant de la carte) ; rempli à l'ouverture d'après la progression (Hard si Novice = 20, Mania si Hard = 20), lu au choix : l'écrire en direct ouvre le rang |

- La progression (`0x0DD798` + rang) ne monte que si l'on gagne le niveau juste après elle (la « frontière ») : 9 écrit,
  niveau 10 gagné → 10. La carte est construite à son ouverture d'après la progression (pas relue ensuite).
- Le menu des modes est construit à son ouverture : le bit du mode Maximum écrit pendant qu'il est affiché ne se voit
  qu'en ressortant du menu.
- Case de chaque niveau : [story_data.md](story_data.md) (Novice et Hard tirés de la ROM, Mania relevé à l'écran).

## Interpréteur des scripts d'histoire et résultat du combat (2026-10-26, code ARM9 lu avec capstone)

- Boucle de l'interpréteur : aiguillage sur la commande (`cmp r0, #0x53` à `0x02036A34`, table de 0x54 cas à
  `0x02036A40`). Une commande = octet de commande, octet de taille, paramètres. Les adresses de saut sont relatives à
  la première scène (`[script + 0x804]`).
- `46 0C <cat> <val> <A u32> <B u32>` (fonction `0x02035434`) : si la condition est **fausse**, saut à A ; sinon on
  continue (souvent un saut vers B ou un `52 04 <scène>`). Catégories :
  - `0x0F` : bit `val` des personnages (`0x0DD790`) ; `0x10` : niveau `val` de l'histoire en cours ouvert (octet de la
    fiche non nul ; `26 04 10 <n>` ouvre le niveau n) ; autre valeur (< 0x0F en pratique) : bit `val` du masque de
    techniques de l'histoire en cours.
  - `0x12` : `0x0DD5A4` == val ; `0x13` : bit `val` (0 à 4) du masque `0x0DD5A0` ; `0x14` : `0x0DD594` == val ;
    `0x15` : `0x0DD598` == val ; `0x16` : val dans la liste `0x0DD57C` (3 u32) ; `0x17` : val dans `0x0DD588`.
- Ces valeurs forment le **bloc de résultat du combat** `0x0DD564` (0x50 octets), copié en fin de combat
  (`0x0201228C`) depuis `[0x020DE3A0] + 0x1BE20` :
  - +0x00 équipe du joueur (3 n° de personnage, 0x26 = vide) ; +0x18 membres encore debout ; +0x24 membres K.O. ;
  - +0x30 n° du combattant pointé par `+0x11D0` du moteur, +0x34 celui de `+0x11D4` (après le niveau 1 de Goku :
    0 et 6, sans doute Goku et Vegeta) ; +0x38 nombre debout, +0x39 nombre K.O. ;
  - +0x3C masque : 0x08 au départ (effacé si `combattant + 0x8D7` bit 1), 0x04 posé puis effacé si un combattant a
    `+0x254` bit 0x200, 0x02 posé si un compteur u16 dépasse `+0x1BCA6`, 0x10 posé si une valeur du combattant ≥ 50
    (sans doute ses PV en %). Après le niveau 1 de Goku (PV gardés au maximum) : 0x18.
- Les scènes « et si… » en dépendent (`46 0C` puis `52 04 12xxx`) : Sangohan 12003 si `0x14` = 5, Gotrunks 12003 si
  bit 0x02, Bou 12002 si bit 0x04, Dr Gero 13002 si `0x15` = 24. Leurs 4 techniques restent hors du world tant que
  la liste des n° de personnages et le sens exact de chaque bit ne sont pas sûrs.

## DeathLink (2026-11-13, états 3 et 9 de Claude sur `sw2_research`)

| Donnée | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| **Étape du combat** : 7 pendant le combat (histoire et Maximum), 0x11 dès qu'un camp est K.O. (victoire **ou** défaite), 2 sur l'écran « Game Over / Continue? » du Maximum, 0 hors combat | `0x0DD4C5` | ✅ | Photos mémoire : 2 en combat (histoire), carte, menu, carte du Maximum, après une défaite ; puis combat du Maximum (7), défaite (0x11 → 2), victoire (0x11) |
| PV des combattants du joueur : 0 écrit à tous pendant le combat → « KnockOut!! LOSE » | `0x107812` (+ 0x2D8 par emplacement) | ✅ | Histoire : retour à la carte ; Maximum : « Game Over / Continue? ». Hors combat, ces emplacements gardent des valeurs sans rapport |

Défaite = l'étape passe de 7 à 0x11 avec tous les combattants présents (PV max non nul) à 0 PV. Essai réel (seed SW2 +
faux 2e joueur) : mort reçue → combat perdu, sans écho ; combat perdu → « Aure lost a battle. » reçu par l'autre ;
combat gagné → rien.


## Scènes « et si… » : conditions en clair (2026-11-13, code ARM9 et ROM)

- **N° de personnage** : table de 37 fiches dans l'ARM9 (67 octets chacune, nom du fichier
  `romdata/chara/<code>_img.arc`) : 0 `gkn` Goku, 1 `gks`, 2 `ghk`, 3 `gho`, 4 `crr` Krilin, **5 `pic` Piccolo**,
  6 `vgn` Vegeta, 7 `vgs`, 8 `trk`, 9 `gtk`, 10 `frz`, 11 `frm`, 12 `gnu`, 13 `drg`, 14 `egh`, 15 `cel`, 16 `bmr`,
  17 `bmj`, 18 `col`, 19 `com`, 20 `brl`, 21 `vga`, 22 `trn`, 23 `gtn`, **24 `ghn` Sangohan**, 25 `cey`, 26 `tsh`,
  27 `dnd`, 28 `stn`, 29 `sxsv`, 30 `bvd`, 31 `cej`, 32 `zbdd`, 33 `bdk`, 34 `dbr`, 35 `srn`, 36 `nmz` ; 0x26 = vide.
  Recoupé : après le niveau 1 de Goku, +0x30 = 0 (Goku, au joueur) et +0x34 = 6 (Vegeta, adversaire).
- Bloc de résultat : +0x30 = combattant du joueur sur le terrain à la fin, +0x34 = dernier adversaire. Bit 0x04 de
  +0x3C : posé, puis effacé si un combattant du joueur a le drapeau 0x200 à +0x254 de sa fiche ; ce drapeau est posé
  par la fonction des dégâts (`0x020293A4`, PV à fiche + 0x24A) → **« aucun dégât reçu »**. Bit 0x02 : posé si le
  seuil `moteur + 0x1BE5A` (copié de +0x3A des paramètres du combat, à son début) dépasse le chronomètre
  `moteur + 0x1BCA6` (= `0x101B3C`) ; seuil 0 au niveau 1 de Goku.
- Donc : **Ultimate Kamehameha** (Sangohan, après le niveau 4) = finir avec Piccolo sur le terrain ; **Energy Drain**
  (Dr Gero, après le niveau 3) = battre Sangohan en dernier ; **Hercule Attack** (Bou, après le niveau 3) = gagner
  sans prendre de dégâts ; **Ultra Super Saiyan** (Gotrunks, après le niveau 4) = condition de temps, seuil de ce
  combat pas encore lu. Aucune vérifiée en jeu (changer de combattant passe par l'écran tactile, que la télécommande
  n'actionne pas).

## Boutons (2026-11-13)

| Donnée | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Boutons tenus (u16, bits du clavier DS : Haut 0x40, R 0x100, L 0x200) | `0x0DD4E0` | ✅ | Photos mémoire sur la carte de Goku : sans bouton, L, R, Haut tenus. L et R ne font rien sur une carte d'histoire dans le jeu |

