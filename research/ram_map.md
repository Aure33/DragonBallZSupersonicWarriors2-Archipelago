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
| Progression du Maximum : nombre de niveaux franchis (u32) | `0x0DD798` (Novice) | 0x1E4 | ✅ Novice | 0 → 1 après le niveau 1 ; 9 écrit → niveaux 1 à 9 franchis et niveau 10 ouvert. 0x1DC et 0x1E0 sont sans doute Hard et Mania (à vérifier) |
| Déblocages (u32) : bit `0x10` de l'octet `0x0DD7A6` = **mode Maximum** | `0x0DD7A4` | 0x1F0 | ✅ Maximum | Bit écrit → « MAXIMUM » à la place de « ??? ». Les autres bits (Hard, Mania, personnages ?) restent à tester |

### Fiche d'histoire (0x18 octets)
- +0x00, 16 bits : techniques apprises (bit 0 = Kaioken, bit 4 = Double Attack pour Goku ; bits inutilisés à 1). ✅
- +0x04, 20 octets : **un octet par niveau** de la carte de l'histoire : `0` fermé, `3` ouvert, `5` gagné. Les
  octets au-delà du nombre de niveaux valent `5` (Goku 14 niveaux → 6 octets à 5 ; Sangohan 12 → 8). ✅
  - Après la victoire du niveau 1 de Goku : niveau 1 = 3 → 5, niveau 2 = 0 → 3.
  - Écrire `3` pour le niveau 10 (sans les autres) l'affiche ouvert sur la carte, et il **se lance** (scène
    « Goku was sent to the other dimension… »).

## Cartes (histoire et Maximum)

Les deux modes sont des cartes de niveaux en grille de **5 colonnes** (case = ligne × 5 + colonne).

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Case du curseur, carte d'histoire | `0x0DE508` | ✅ | 0 → 5 en descendant d'une case ; 12 écrit → curseur sur le niveau 10, qui se lance avec A |
| Case du curseur, carte du Maximum | `0x0DE56C` | ✅ | niveau 1 = 0, niveau 9 = 2, niveau 10 = 7 ; 7 écrit puis A → combat du niveau 10 (Goku, Sangohan, Vegeta) |

Le curseur ne se déplace qu'entre niveaux reliés et atteints : un niveau ouvert isolé n'est atteignable qu'en
écrivant la case du curseur.

## Combat

| Élément | Adresse | Statut | Comment trouvé |
|---|---|---|---|
| Chronomètre (u16) | `0x101B3C` | 🟡 | Suit l'affichage (1690, 1667, 1649…) |
| PV / PV max (u16 + u16) du 1er combattant du joueur | `0x107812` | 🟡 | Goku 13000 max, tombe à 0 au K.O. |
| PV / PV max des adversaires | `0x1080FA`, `0x1083D2` | 🟡 | 1 écrit → barre presque vide, adversaire K.O. au coup suivant. Les adversaires suivants d'une équipe ne sont pas toujours là : ne pas écrire à l'aveugle (une écriture a figé le jeu) |
