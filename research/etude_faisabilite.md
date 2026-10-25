# Dragon Ball Z: Supersonic Warriors 2 → Archipelago : étude de faisabilité

Date : 2026-10-25. Ce qui est **vérifié** vient de la ROM (lecture avec ndspy) ou de la sauvegarde de l'utilisateur.
Ce qui est **à vérifier** se règle en jeu, dans BizHawk.

## Verdict

**Faisable**, avec la même méthode que *Attack of the Saiyans* :
- BizHawk ;
- le client BizHawk générique d'Archipelago ;
- un client Python qui lit et écrit la mémoire ;
- aucune modification de la ROM.

Le contenu est plus simple : pas de cartes, pas de coffres, seulement des combats et des déblocages. Tout le
travail sera de trouver en mémoire où le jeu note les combats gagnés et les personnages débloqués. La sauvegarde est
claire (ni compressée ni chiffrée), ce qui est bon signe.

Aucun world Archipelago n'existe pour ce jeu (recherche web du 2026-10-25).

## Ce que contient le jeu (vérifié dans la ROM)

**ROM** : `Dragon Ball Z - Supersonic Warriors 2.nds`, titre `DRAGONBALLZ2`, code **`ADBP`** (version européenne),
révision 0, MD5 `0961480b8a5e757248972a82300205c9`. Langues : EN, FR, DE, IT, ES (plus le japonais dans les fichiers).

- 38 jeux de graphismes de personnages (`romdata/chara/<code>_img.arc`) : personnages jouables, formes et soutiens.
- 15 décors de combat (`romdata/game/stg_1` à `stg_15`).
- **Mode histoire** : `romdata/scene/script.bin` regroupe 96 scripts compressés (LZ10), un par histoire et par langue.

### Mode histoire : 15 histoires, 155 combats

Chaque combat a une scène avant (n° 10000 + i) et une scène après (11000 + i). Les scènes 12xxx et 13xxx sont des
embranchements « et si… », et les scènes 20000 et suivantes sont les fins.

| Histoire (code) | Combats | Embranchements / fins | Personnages débloqués dans cette histoire (texte du jeu) |
|---|---|---|---|
| Goku (`gok`) | 14 | 2 fins | Freezer, Goku (super S), Broly, Bardock |
| Sangohan (`goh`) | 12 | 1 embr., 3 fins | Sangohan (super S2), Sangohan (ado), Dr Gero |
| Krilin (`crr`) | 10 | 1 embr., 3 fins | Tenshinhan & Yamcha, C-18 |
| Piccolo (`pic`) | 11 | 1 embr., 1 fin | Dendé |
| Vegeta (`veg`) | 10 | 2 embr., 3 fins | Ginue, Super Vegeta, Babidi |
| Trunks (`trk`) | 10 | 1 embr., 2 fins | Trunks (super S) |
| Gotrunks (`gtk`) | 10 | 2 embr., 3 fins | Gotrunks (super S3), Bou (bon) |
| Ginue (`gnu`) | 10 | 1 embr., 2 fins | Syenron |
| Freezer (`frz`) | 9 | 2 embr., 3 fins | Zabon & Doria, Mecha Freezer, Cooler |
| Dr Gero (`drg`) | 9 | 2 embr., 1 fin | Cell (2e forme) |
| C-18 (`egh`) | 9 | 1 embr., 2 fins | C-17/C-16 |
| Cell (`cel`) | 10 | 2 embr., 1 fin | Cell, Cell junior |
| Bou (`bmr`) | 9 | 2 embr., 2 fins | Bou (mauvais), M. Satan, Dabra |
| Cooler (`col`) | 11 | 2 embr., 3 fins | Metal Cooler |
| Broly (`brl`) | 11 | 2 embr., 2 fins | — |
| **Total** | **155** | | **27 déblocages** |

Le tutoriel (`tut`, 15 étapes) n'est pas compté. Le jeu annonce chaque déblocage par un message du type :
« Nouveau personnage "Freezer" déverrouillé ! ».

### Sauvegarde (vérifié sur `Dragon Ball Z - Supersonic Warriors 2.sav`)

- 8 Ko, en-tête « `DBZ2` », plusieurs copies du même bloc de 0x200 octets, avec une somme de contrôle en fin de bloc.
- On y voit 15 fiches de 0x1C octets, **une par histoire**. Chaque fiche contient un masque de bits (16 bits) et une
  valeur par combat (souvent `05`). C'est probablement la progression et la note de chaque combat.
- Le reste du bloc (personnages débloqués, mode Maximum, options) n'est pas encore identifié.

### Modes et difficultés

- Modes : Histoire, Z Battle, VS, Maximum, Combat libre, Entraînement.
- Le mode visé par le world, en plus de l'histoire, est le **mode Maximum** (confirmé par l'utilisateur le 2026-10-25).
  Il se débloque ainsi :
  - **Novice** : finir le Z Battle une fois, avec n'importe quelle équipe ;
  - **Hard** : finir le Maximum en Novice ;
  - **Mania** : finir le Maximum en Hard.
- Une source parle de **60 combats en mode Maximum**, soit 20 par difficulté (à vérifier en jeu). D'après
  l'utilisateur, les boss finaux sont Cell, Broly et Goku.

Sources : [GameFAQs (codes)](https://gamefaqs.gamespot.com/ds/925597-dragon-ball-z-supersonic-warriors-2/cheats),
[Giant Bomb](https://giantbomb.com/wiki/Games/Dragon_Ball_Z_Supersonic_Warriors_2),
[Cheat Code Central](https://www.cheatcc.com/articles/dragon-ball-z-supersonic-warriors-2-cheats-codes-cheat-codes-walkthrough-guide-faq-unlockables-for-nintendo-ds-ds/).
Les pages complètes n'ont pas pu être lues : seuls leurs extraits l'ont été.

### Premiers essais dans BizHawk (2026-10-25, copie de la ROM et de la sauvegarde dans `sw2_research`)

- Le jeu tourne sous BizHawk 2.11.1 (cœur melonDS). Les menus sont en anglais, car BizHawk règle la console en anglais.
- Sur la sauvegarde de l'utilisateur, le mode Maximum est encore verrouillé (« ??? » dans le menu) et 5 personnages
  sont jouables.
- La sauvegarde est recopiée telle quelle en mémoire, à `0x0DD5B4` : c'est l'image que le jeu écrit.
- Une autre copie des fiches d'histoire se trouve à `0x0CFD8C` + 0x74. Il reste à vérifier si c'est l'état que le jeu
  utilise vraiment.
- Une fiche d'histoire fait 0x18 octets : un u32 (masque de 16 bits), un u32 (3), puis 16 octets, un par emplacement
  de combat (`00` = emplacement utilisé, `05` = vide, d'après le nombre de combats de Sangohan). Le sens du masque
  reste à trouver avec un essai : gagner un combat et comparer la mémoire avant et après.

### Les deux points décisifs : vérifiés (2026-10-25)

Détails et adresses : [ram_map.md](ram_map.md).

1. **Histoire : ouvrir un niveau au hasard.** Chaque histoire est une carte de niveaux reliés. Chaque niveau a un
   octet d'état dans la sauvegarde (`0` fermé, `3` ouvert, `5` gagné). Ouvrir le niveau 10 de Goku seul, puis placer
   le curseur dessus, le lance bien, sans les niveaux 2 à 9. Le client pourra :
   - ouvrir les niveaux reçus ;
   - refermer ceux que le jeu ouvre tout seul après une victoire ;
   - voir qu'un niveau est gagné quand son octet passe à 5.
2. **Maximum : jouer le niveau 10 sans les précédents.** Le Maximum est aussi une carte de 20 niveaux par difficulté.
   - Un compteur de « niveaux franchis » dans la sauvegarde rend les niveaux visibles.
   - Le curseur se place par écriture, et le niveau 10 se lance directement.
   - Le déverrouillage du mode est un bit de la sauvegarde.

   Pour n'autoriser que les niveaux reçus, le client remettra le curseur sur un niveau reçu.

Reste à trouver :
- les bits de Hard et de Mania ;
- les compteurs Hard et Mania ;
- les bits des personnages (probablement dans le même champ de déblocages) ;
- comment savoir qu'un niveau du Maximum vient d'être gagné.

## Proposition de world (à valider)

**Lieux (checks)**, environ 230 :
- chaque combat d'histoire gagné : 155 ;
- chaque fin d'histoire, en option ;
- chaque combat du mode Maximum dans chaque difficulté (60 s'il y en a bien 20 par difficulté).

**Objets** :
- **les personnages** : un objet par personnage à débloquer. On ne peut jouer un personnage, ni son histoire, qu'une
  fois son objet reçu ;
- **les histoires** : un objet par histoire. Une variante plus longue donne un objet « progression » par tranche de
  combats ;
- **les difficultés** du mode Maximum : Novice, Hard, Mania. Elles remplacent les conditions du jeu : il ne serait
  plus nécessaire de finir le Z Battle ou la difficulté précédente ;
- des objets de remplissage pour compléter le nombre de lieux. Il faut en trouver qui aient un sens dans le jeu (à
  étudier).

**Choix de l'utilisateur (2026-10-25)** :
- tout va dans le pot commun d'Archipelago, sans part réservée à son propre jeu ;
- chaque niveau d'histoire est un objet, et chaque route alternative en est un autre ;
- gagner un niveau ne débloque plus le suivant ;
- en mode Maximum, recevoir le combat 10 doit permettre de le jouer directement, sans faire les combats 1 à 9. Le
  client devra changer, en mémoire, le combat de départ de la série (à étudier une fois le Maximum débloqué).

**Objectif** : finir le mode Maximum en Mania, c'est-à-dire battre ses boss finaux (Cell, Broly et Goku selon
l'utilisateur). Une option permettrait de choisir la difficulté visée.

**Logique** :
- un combat d'histoire demande son histoire, plus le personnage qu'on y joue ;
- un combat du mode Maximum demande sa difficulté, plus assez de personnages pour faire une équipe de 3.

Le jeu se joue à la manette : pas de risque de blocage par une carte ou un objet clé, comme dans AotS.

## Ce qu'il faut trouver en jeu (phase de recherche)

1. **La copie de la sauvegarde en mémoire** : chercher « `DBZ2` » dans une photo mémoire. Si elle existe, la carte
   de la mémoire découle de celle de la sauvegarde.
2. **Combat d'histoire gagné** : quel bit ou quelle valeur change dans la fiche de l'histoire.
3. **Personnage débloqué** : quel bit change quand le message « déverrouillé » apparaît. Le client devra le remettre
   à zéro tant que l'objet n'est pas reçu, comme la Clé du champ de neige dans AotS.
4. **Bloquer une histoire ou un combat** : le jeu se sert-il de ces bits pour proposer ou cacher une histoire et ses
   combats ? C'est le point le plus incertain.
5. **Mode Maximum** : où sont gardées la progression par combat et les difficultés débloquées (Novice, Hard,
   Mania). Le client devra pouvoir les forcer.
6. **Un endroit libre dans la sauvegarde** pour le compteur des objets reçus.
7. BizHawk (cœur melonDS) fait-il tourner le jeu sans souci ? Ce sera le premier essai.

## Risques

- **Bloquer l'accès** (point 4) : si le menu ne lit pas ces bits, il faudra trouver une autre façon d'empêcher
  l'accès à une histoire ou à un combat. Par exemple, le client pourrait renvoyer au menu et afficher un message.
- **Objets de remplissage** : le jeu n'a peut-être rien de « petit » à donner. On peut garder un remplissage neutre,
  comme le font d'autres worlds.
- Les noms de modes et de difficultés en français sont des images dans la ROM : je ne les ai pas encore lus.

## Prochaines étapes proposées

1. Créer le dépôt (privé, comme AotS) avec la même organisation et les mêmes outils : télécommande BizHawk, photos
   mémoire, tests, `mass_seeds`.
2. Phase de recherche en jeu, points 1 à 7, sur une **nouvelle partie** dans des états de sauvegarde à moi : ta
   sauvegarde actuelle n'est pas touchée.
3. Un premier world minimal : l'histoire de Goku seule, avec ses combats comme lieux et ses déblocages comme objets.
   Puis on l'étend.
