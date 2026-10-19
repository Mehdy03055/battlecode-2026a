# État du bot au 18 octobre 2026, 22h : version serveur 59

## En bref

- **Le bot actif sur le serveur est la version 59**, c'est-à-dire `bots/wolves-alex` au commit `9ade46a`, fusionné dans `main` (PR #1). Il est parti de v68.
- **Depuis le 19/10 à 20h09 (heure de Paris)**, le serveur joue le commit `53792dc` : la v59 plus les tactiques de rushbait-v2 et de swirl (branche `dorian-maps-15-17`). Le reste de ce document décrit la v59.
- **Chaque changement ne concerne qu'une carte.** Le bot reconnaît la carte à sa taille et à son nombre de groupes de camps (`tactics.cpp`, `draft.cpp`, `script_data.h`). Les cartes non modifiées jouent exactement comme v68.
- **On ne peut pas encore juger.** La v56 (premiers changements) a gagné 38 matchs sur 70 (54 %). Les v57 à v59 en ont gagné 27 sur 60 (45 %), mais avec 2 à 6 matchs par carte seulement. Le rang est passé de 166e à **204e sur 652** (138e sur 400 équipes internationales, rating 1574). Ce n'est pas bon signe, mais l'échantillon est trop petit pour savoir si c'est une vraie baisse.
- **Le plan :** ne plus rien changer pendant quelques heures, puis comparer carte par carte, et revenir à v68 sur toute carte qui baisse. Ça se fait carte par carte, puisque chaque changement est isolé.

## Ce qui a changé, carte par carte

« Avant » : matchs classés depuis le passage au moteur 0.0.3 (16 octobre, 22h), jusqu'à la v56. Les colonnes serveur suivantes comptent des matchs sur des fenêtres courtes : ce sont des indications, pas des preuves.

| Carte | Changement | Version | Test local | Avant | v56 | v57-v59 |
|---|---|---|---|---|---|---|
| elkring | `altarWatch = 0`, le bot dépose même si un ennemi a été vu près d'un autel | v56 | bat camper 2/2 ; 2/2 contre v68 | 27 % | 1/4 | 1/3 |
| expanse | Détection de la carte à 24 groupes, plus le script enregistré de Let's LARP (victoire en 421 rounds) | v56 | 10/10, 479 rounds (v68 : 609) | 84 % | 6/6 | 3/3 |
| fragment | Draft C&I, stellar, **ren** (au lieu de varg) | v56 | 10/10 | 44 % | 4/4 | 2/3 |
| interlock | Draft C&I, **ryth**, stellar, varg (au lieu de tavi) | v56 | 9/10 | 54 % | 3/4 | 3/5 |
| rushbait-v2 | Draft C&I, ryth, stellar, ren (carte jusque-là non reconnue) | v57 | 2/2 contre wolves-alex | 20 % | — | 0/4 |
| pilgrimage | Draft C&I, ryth, stellar, varg, tavi (carte jusque-là non reconnue) | v57 | 2/2 contre wolves-alex | 62 % | — | 1/3 |
| eight | Draft C&I, ryth, stellar, ren, varg | v57 | 2/2 contre wolves-alex | 65 % | — | 3/6 |
| lanes | Script enregistré de new team(4) (victoire en 380 rounds) | v57 | 7/8, 2/2 contre wolves-alex | 22 % | — | 1/3 |
| monolith | Script enregistré de Nyxius (336 rounds), à la place de l'ancien script | v57 | 7/8 | 51 % | — | 2/3 |
| collision | Toute l'équipe ensemble, avec l'ouverture des experts g0 → g2 → g4 → g6 | v58 | 8/8, 2/2 | 40 % | — | 0/2 |
| packs | Toute l'équipe ensemble, avec l'ouverture (8,2) → (16,2) → (11,17) → (18,12) | v58 | 8/8, 2/2 | 44 % | — | 0/2 |
| swirl | Nouvelle fiche `swirl.h` (carte jusque-là non reconnue), ouverture d'EvilMangohh | v58 | 8/8, 2/2 | 39 % | — | 3/6 |
| corners | Retrait de la consigne « rester dans notre moitié » (v68) | v59 | 8/8, 2/2 contre la version avec la consigne | 6 % | — | 0/5 |
| ambush, contest, rows, stampede | Inchangées (comme v68) | — | — | 59 %, 61 %, 100 %, 52 % | | |

Les tests locaux opposent chaque version à `wolves-v14`, `hard-model-economic` et `hard-model-focus-leashed`, des deux côtés A et B, plus deux matchs directs contre la version précédente. Ces bots locaux sont plus faibles que les adversaires du serveur : un bon résultat local ne garantit rien.

**À surveiller en priorité :**
- **corners** : 0/5 depuis le changement. Mehdy avait mesuré en v52 que la consigne « rester dans notre moitié » aidait contre le top 6 (129 → 309 gems). Si ça continue, il faut la remettre.
- **rushbait-v2** (0/4), **collision** et **packs** (0/2 chacune) : les nouveaux réglages sont peut-être moins bons que prévu.

## Ce qui a été essayé puis abandonné

- Drafts des experts sur ambush, stampede (prism fait s'effondrer notre bot : 0 à 1080), swirl, lanes, packs et contest. Les deux derniers ont été repris plus tard sous une autre forme.
- Scripts enregistrés sur ambush (procless) et elkring (hi lol) : 1/2 contre wolves-alex.
- Ouvertures des experts avec toute l'équipe sur fragment, interlock, corners (deux variantes) et stampede.
- Chaque champion de son côté sur ambush, et le draft de KratosMessi sur stampede : 0/2 chacun.

## Pourquoi on perdait sur elkring

Nos 8 défaites serveur décodées montrent que l'ouverture était la même que celle des experts et qu'on mourait moins que l'adversaire. En revanche, on faisait **1 à 18 dépôts par partie contre 12 à 26** pour les experts. Avec `altarWatch = 9` (ajouté en v56 contre le bot local `camper`), les deux autels étaient « dangereux » 67 à 87 % du temps, et le bot renonçait à déposer. Détails dans [docs/research/ALEX-ELKRING.md](docs/research/ALEX-ELKRING.md).

## Outils

- **`scripts/api/`** (dans le dépôt) :
  - `our_maps.py` et `report_ours.py` : nos statistiques par carte ;
  - `experts.py` : les experts du top 20 par carte, plus un script de console pour télécharger leurs replays (il faut être connecté au site) ;
  - `place_replays.py` : range les replays téléchargés.
  - Les sorties vont dans `work/api/`. Sous Windows, lancer avec `PYTHONIOENCODING=utf-8`.
- **Décodage des replays :** `scripts/topdb_decode.mjs` demande Node.js et **cambc 2.2.5** (moteur 0.0.3). `requirements-dev.txt` indique encore 2.1.6, qui n'a que le moteur 0.0.1 : il faut le mettre à jour.
- **Non versionnés pour l'instant** (dans `work/`, ignoré par Git) : `work/tools/script_new.py` génère un script enregistré pour les nouvelles cartes à partir d'un replay d'expert ; `work/alex-tests/grid.sh` et `summary.py` lancent et résument les séries de tests. On peut les ajouter à `scripts/` si l'équipe en veut.

## Pistes d'amélioration, par priorité

1. **Coordonner les sorts sur un porteur de gems qu'on peut tuer.** Celui qui tue un champion récupère **toutes ses gems**. Stellar (2 × focus), cassi, et l'étourdissement de ryth, ren ou tavi, lancés sur la même cible au même tour, peuvent tuer avant qu'elle se replie. Un octet de mémoire partagée suffit pour annoncer la cible. C'est utile sur toutes les cartes à combat.
2. **Poser des verrous d'autel.** Un verrou coûte 10 gold, annule le dépôt ennemi en cours, et demande 3 attaques pour être enlevé. Notre bot sait attaquer les verrous ennemis, mais n'en pose jamais. À tester quand on a du gold en trop, sur les cartes à un seul autel central (corners, collision, interlock).
3. **Répartir les camps entre champions, comme les experts.** Sur expanse, issac et ren prennent les petits camps proches pendant que cassi et stellar vont ensemble sur les gros camps. C'est un intermédiaire entre « toute l'équipe ensemble » et « chacun pour soi », qui ont tous deux échoué sur corners, ambush et stampede.
4. **Prism.** Les meilleurs sur stampede et contest (Mite, procless) le prennent, mais notre bot ne sait pas bien s'en servir : la variante avec prism s'effondre. Il faudrait un vrai support de ses sorts.
5. **Plus de scripts enregistrés** sur les cartes de course : on peut les régénérer à partir de replays d'experts plus récents ou plus rapides. La limite est la désynchronisation dès qu'il y a des combats.
6. **À long terme : recalculer la décision à chaque tour** au lieu d'empiler des états mémorisés (voir plus bas). Beaucoup de nos bugs viennent d'états qui restent bloqués : `altarWatch`, les oscillations de dépôt, etc.

## Leçons du compte rendu de Pantheon (gagnant de l'édition précédente)

Le jeu était différent (robots constructeurs, convoyeurs, tourelles), mais plusieurs principes s'appliquent à nous :

- **Format du tournoi l'an dernier :** les sprints étaient des tournois hebdomadaires ouverts à tous (Pantheon était « Top 128 » au Sprint 1, puis top 4 à 8). La qualification passait par un **tournoi des 8 meilleures équipes hors Royaume-Uni**, qui menait à la Grande Finale avec les 8 meilleures équipes britanniques. Les règles de cette année sont à vérifier.
- **Architecture sans mémoire :** à chaque tour, chaque robot note 7 actions possibles d'après l'état actuel et fait la meilleure. Il ne garde que de petits caches qui expirent (« cette cible a échoué, pas avant 100 rounds »). C'est ce qui les a fait passer devant les équipes du haut.
- **Notes plafonnées :** chaque action a une note maximale, et on évalue d'abord les actions les plus prioritaires. Dès qu'une note ne peut plus être battue, on s'arrête. Ça économise du calcul.
- **Partage des cibles :** chaque robot ne prend que les cibles qu'il atteint avant ses coéquipiers (inondation simultanée depuis tous les robots), pour éviter que deux robots visent la même.
- **Tirs coordonnés :** les tourelles attendent que les autres aient la cible pour tirer ensemble et la détruire d'un coup, avant toute réparation. C'est l'équivalent de notre piste 1.
- **Ordre des cibles :** d'abord ce qu'on peut détruire d'un coup, puis ce qui est loin des renforts ennemis, puis ce qui a le plus de valeur.
- **Gêner l'adversaire quand on est riche :** leur état « Disrupt » bloque les ressources ennemies pour pas cher, seulement quand ils ont de la marge. C'est l'équivalent de notre piste 2.
- **Zones dangereuses dans les chemins :** cases interdites près des tourelles fortes, cases plus coûteuses près des faibles. Pour nous, ça permettrait de faire contourner les zones ennemies aux porteurs de gems.
- **Robots bloqués :** ils réagissent après `2 + (id mod 8)` tours, pour que tous ne réagissent pas en même temps.
- **Performance :** ils mesurent où part le temps de calcul. Nos replays contiennent un fichier `team-*.fuel` qui permettrait de vérifier qu'on reste sous le budget (100 000 de fuel par tour en C++).
- **Méthode :** plusieurs réécritures complètes ; leur plus gros gain (une stratégie d'attaque) est arrivé **la veille de la finale**. Tester beaucoup et ne garder que ce qui gagne.

## Ce que montre le dépôt de Pantheon

Leur code est public : [HerbertTheBird/Cambridge-Battlecode](https://github.com/HerbertTheBird/Cambridge-Battlecode). Ils ont soumis `bots/Lethe` pour la qualification internationale et `bots/Khaos` pour la finale. Le code du bot n'apporte pas grand-chose de plus que le PDF, mais le dépôt montre **comment ils testaient**, et c'est là que nous avons le plus à apprendre.

- **Un outil de test rigoureux (`gauntlet.py`).** Leur bot affronte chaque adversaire sur toutes les cartes, des deux côtés, avec plusieurs graines aléatoires. Les résultats sont groupés **par paire** (même carte, un match de chaque côté : 2-0, 1-1 ou 0-2), ce qui neutralise l'avantage d'un côté. Chaque comparaison est accompagnée d'une **valeur p** (test binomial) et de la **probabilité de gagner une série**. Exemple dans leurs journaux : Hades contre Lethe, 41-17, p = 0,0011, 70,7 % des paires gagnées.
- **Beaucoup de cartes.** Leur dossier `maps/` contient 333 fichiers, et leurs journaux montrent des évaluations sur 20, 30 puis 70 cartes, y compris des cartes inventées, pour ne pas se spécialiser.
- **Leurs anciennes versions comme adversaires.** Chaque nouvelle version (Artemis, Demeter, Hades, Lethe, Khaos) devait battre les précédentes.
- **Pas d'apprentissage automatique.** Leur `train_rl.py` ne contient que des lettres de « a » à « z ». Ils ont gagné avec des notes écrites à la main et beaucoup de tests.
- **Mesure du temps de calcul** (`combine_profiles.py`) : le profil de nombreuses parties est additionné pour trouver les fonctions les plus coûteuses.
- **Un `CLAUDE.md`** avec toute la documentation de l'API, chargé au début de chaque séance de travail avec Claude Code.
- **Un bot écrit à la main pour une carte spéciale** (dossier `_PONG`), comme nos scripts enregistrés par carte.

**Ce que ça dit de nos tests du 18 octobre :** nos décisions reposaient souvent sur **2 matchs directs** (« 2/2 contre wolves-alex »). Contre l'hypothèse « les deux versions se valent », 2/2 donne p = 0,25 : ce n'est pas significatif. Même 8/8 (p ≈ 0,004) ne vaut que contre les adversaires testés, qui sont plus faibles que ceux du serveur. C'est une explication probable de l'écart entre le local et le serveur (corners : 8/8 en local, 0/5 sur le serveur). Les calculs sont détaillés dans [MATHS-STRATEGIE.md](MATHS-STRATEGIE.md#13-mesurer-correctement).

## Prochaines étapes

1. **Améliorer notre outil de test** (`work/alex-tests/grid.sh`), sur le modèle de `gauntlet.py` :
   - les 17 cartes du pool, des deux côtés, plus les anciennes versions de 9 cartes déjà dans `maps/`, puis des variantes faites avec `cambc mapeditor` ;
   - des adversaires plus variés : nos anciennes versions (`wolves-v14`, v53, v63, v68…) en plus de `hard-model-*` et `camper` ;
   - des résultats par paire, la valeur p et la probabilité de gagner une série de 5 matchs (le format de nos séries classées) ;
   - le versionner dans `scripts/`, avec `work/tools/script_new.py`.
2. **Revoir les changements de la v59** avec cet outil, en commençant par corners, rushbait-v2, collision et packs, en parallèle des résultats du serveur. Revenir à v68 sur les cartes qui baissent.
3. **Ajouter un `CLAUDE.md`** à la racine : liens vers `docs/official/` (règles et API C++), la répartition des cartes, les outils, et les règles Git de l'équipe.
4. Essayer les pistes 1 et 2 (sorts coordonnés, verrous d'autel) sur une branche dédiée, en les validant avec le nouvel outil.
5. Décider en équipe si on ajoute au dépôt les 17 cartes du pool actuel (récupérées avec `cambc maps pull`), pour que tout le monde teste sur les mêmes fichiers.
