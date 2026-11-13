# Dragon Ball Z - Supersonic Warriors 2 : guide d'installation

## Logiciels nécessaires

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 ou plus récent
- [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.10 ou plus récent (testé avec 2.11.1, cœur melonDS)
- Votre propre copie de la version européenne de Dragon Ball Z: Supersonic Warriors 2 (code `ADBP`, révision 0).
  Les autres versions ne sont pas prises en charge.

## Installation

1. Installez `dbz_sw2.apworld` : Archipelago Launcher > « Install APWorld ». Seule la personne qui génère le
   multiworld en a besoin.
2. Remplissez un YAML pour « Dragon Ball Z - Supersonic Warriors 2 » (modèle dans la release, ou Archipelago
   Launcher > « Generate Template Options ») et générez le multiworld comme d'habitude. Un world ajouté se génère en
   local ; le résultat peut ensuite être hébergé sur archipelago.gg ou sur votre ordinateur.

## Connexion

1. Ouvrez votre fichier `AP_..._<votre nom>.apdbzsw2` avec l'Archipelago Launcher (« Open Patch »). La première fois,
   choisissez votre ROM quand c'est demandé. La ROM n'est pas modifiée : le fichier sert seulement à lancer BizHawk.
2. BizHawk démarre avec la ROM et le script de connexion, et le BizHawk Client s'ouvre. Connectez-vous au serveur et
   tapez le nom de votre slot.
3. Jouez sur la sauvegarde du jeu propre à ce fichier : BizHawk garde une sauvegarde par nom de fichier, donc un
   nouveau multiworld part d'une sauvegarde vierge. Ne reprenez pas une sauvegarde où des niveaux sont déjà gagnés :
   ils seraient envoyés comme des checks.

Gardez le BizHawk Client ouvert pendant la partie : c'est lui qui ouvre les niveaux, personnages et rangs du Maximum
reçus, et qui envoie vos checks. Un seul BizHawk Client peut parler à BizHawk à la fois.

## Pendant la partie

- **Mode histoire** : un niveau ne s'ouvre que quand son objet est reçu. À l'arrivée sur une carte, le curseur se
  place sur le premier niveau ouvert pas encore gagné, et **R / L** l'amènent au niveau ouvert non gagné suivant /
  précédent (garder le bouton enfoncé un court instant) ; les niveaux que le jeu ouvre tout seul après une victoire
  restent inatteignables. Une histoire autre que les sept premières apparaît sur la roue quand l'un de ses
  personnages est reçu.
- **Mode Maximum** : « Maximum Mode » fait apparaître le mode dans le menu. S'il arrive pendant que le menu est
  affiché, sortez du menu et revenez-y. Les rangs reçus se choisissent après l'équipe ; sur la carte, le curseur se
  place sur le premier niveau reçu pas encore gagné, et seuls les niveaux reçus sont atteignables.
- **Techniques** (messages « Learned ... ») : chacune envoie aussi un check, même en passant la scène.
- Les objets reçus s'affichent dans la zone de messages de BizHawk.

## En cas de problème

- Le client attend BizHawk : vérifiez que `connector_bizhawk_generic.lua` tourne dans la console Lua de BizHawk et
  qu'aucun autre BizHawk Client n'est ouvert. Si un client a été fermé pendant qu'il était connecté, relancez BizHawk.
- Un niveau gagné sans check : le client n'était pas connecté à ce moment-là. Regagnez le niveau, client connecté.
