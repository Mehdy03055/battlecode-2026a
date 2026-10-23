# Pathfinding : diagnostic et candidat `tune-pf-los` (23/10/2026, 13h15)

Étude faite dans une conversation reliée au PC de Dorian, à la demande de Dorian (23/10, 12h13) : v68 (`tune-prism`) est très forte quand les chemins vers les dépôts et les élans sont bons, mais perd quand des champions restent bloqués contre un mur (capture d'écran de 00ambush : le chemin vers les élans passe par le bas puis par la droite de la pièce). Copie du document `claude/pathfinding-tune-pf.md` du projet claude.ai.

## 1. Ce que fait le bot (v68)

- **Chemin** : champ de distances BFS en 8 directions, calculé par le SDK sur bitboards (`distance_field::compute`, murs = murs, trous, autels, spawn ennemi et camps vus). Le champion avance d'une case vers le voisin le plus proche du but, avec en plus un coût de danger (`tileDanger`) en mode prudent. C'est l'algorithme qui convient : déplacement uniforme en 8 directions, plusieurs buts à la fois, plusieurs agents. Il donne le plus court chemin.
- **Le défaut n'est pas dans le calcul du chemin mais dans les buts.** Pour approcher un camp, attendre sa réapparition ou attendre les alliés, le bot visait des anneaux de Chebyshev (« toute case à 3 ou 4 cases du camp »), sans tenir compte des murs. Or une attaque demande une cible visible, et la vue est bloquée par les murs et les buissons (shadowcasting symétrique, `GameRules.md`). Une case à 3 cases d'un élan mais derrière un mur est un but « atteint » : le champion s'y arrête, ne voit rien et attend.

## 2. Mesure (trace « I » : un champion vivant, hors spawn, qui ne bouge ni n'agit pendant un round)

74 parties locales de v68 contre v66 (37 cartes, 2 côtés) :
- marche vers un camp (`travel`) : 9 020 rounds perdus, dont **79 % à 4 cases ou moins du camp mais sans ligne de vue** ;
- exemple de la capture d'écran : 00ambush, case (47,61), juste au-dessus du mur de la pièce aux élans du groupe 0 (et (52,38), sous la pièce du groupe 1, par symétrie) : environ 100 rounds par partie ;
- dépôt : 4 871 rounds, presque tous sur **01boss_battle**. Le seul autel (25,20) n'a qu'une case libre à 1 case (`submit_gems_range` = 1, vérifié en partie), la (24,20), occupée par le monolithe (2 × 20 000 PV). Tant qu'il vit, personne ne dépose : 0 gemme pour nous comme pour v66 en local. Nos champions attendaient à côté de l'autel ; un champion bas en vie près de l'autel retentait le dépôt chaque round au lieu de rentrer ;
- cas suivant : **la case suivante du chemin est occupée** (allié dans un couloir, porte), le champion attend au lieu de contourner.

## 3. Recherche : les algorithmes adaptés à ce jeu

| Méthode | Ce qu'elle apporte | Pour nous |
|---|---|---|
| BFS multi-sources / champ de distances (« Dijkstra map ») | plus court chemin exact sur grille à coût uniforme, un seul calcul pour plusieurs buts et plusieurs agents | **déjà le cœur du bot**, calculé nativement par le SDK : à garder |
| A*, Jump Point Search (Harabor et Grastien) | accélèrent une recherche entre deux points sur grande grille uniforme | inutile : le BFS natif est rapide, et JPS ne gère ni les buts multiples ni les coûts |
| Dijkstra avec coûts (danger, buissons) | évite les minima locaux d'un coût ajouté case par case | piste : notre coût de danger est glouton (1 pas) ; le SDK n'a pas de champ pondéré |
| Pathfinding coopératif (WHCA*, Silver) ; ordre de passage | évite que les agents se bloquent entre eux | trop lourd ; version simple : recalculer avec les cases occupées comme murs (contournement), codée dans `tune-pf` |
| Hybride BFS + bug nav (Battlecode 2026) ; contrôle de progression | quand la distance ne baisse plus, changer de méthode | nos gardiens (`OSC`, `WATCHDOG`) mesurent la position, pas la progression sur le chemin |
| **Buts définis par la ligne de vue** (shadowcasting symétrique, `bitboard::shadow_cast` du SDK) | les cases d'où l'on voit la cible = les cases que la cible voit | **la correction qui manquait**, codée |
| Cristaux de téléportation comme arêtes du graphe (3 cases à travers les murs) | raccourcis à travers les murs (prism best girl : environ 5 par partie) | piste suivante ; le bot n'en achète jamais |

## 4. Le candidat : `bots/tune-pf-los` (v68 + `P_LOS_GOALS`)

Changement global (`bot.cpp`), derrière `P_LOS_GOALS` (0 = v68). Base : `bots/tune-prism` (v68, commit `61599bd`).
1. `sight(t, r)` = `(walls | bushes).shadow_cast(t, r)` ∩ cases marchables, mis en cache par (case, rayon) ; repli sur l'anneau si aucune case ne voit la cible.
2. Buts de marche vers un camp, d'approche d'un tireur, d'attente de réapparition et de ralliement : les cases qui voient le camp.
3. Aucun chemin vers une case qui voit le groupe : le groupe est abandonné 40 rounds (`stuckFail`).
4. Aucun chemin vers une case libre à côté d'un autel : dépôt abandonné aussitôt pour 30 rounds (`noRouteUntil`), y compris pour les appels qui passent outre `depositSkipUntil` (bas en vie, victoire) ; un champion bas en vie rentre au lieu d'attendre.
5. Trace `I round rang mode x y cible gemmes distance raison` (`P_IDLE_LOG`) et `SET submit_range` à l'initialisation.

`bots/tune-pf` = la même chose + `P_DETOUR` (contournement d'un passage occupé si le détour fait au plus 8 cases de plus) : deuxième candidat, à ne pas mélanger avec le premier. Les deux dossiers ne diffèrent que par `P_DETOUR` dans `params.h`.

## 5. Vérification locale (moteur 1.0.2, 296 parties appariées : 37 cartes × 2 côtés × v66, v62, hard-model-economic, tune-imit-hor)

| | v68 (+ trace) | `tune-pf-los` | `tune-pf` |
|---|---|---|---|
| victoires | 214 | **232** | 230 |
| écart de gemmes meilleur / pire que v68 | – | **154 / 112** (p ≈ 0,005) | 163 / 118 (p ≈ 0,004) |
| gemmes déposées | 233 669 | 249 701 (+6,9 %) | 249 727 (+6,9 %) |
| rounds perdus : marche vers un camp | 41 957 | 11 331 | 5 944 |
| : dépôt | 20 443 | 3 002 | 2 227 |
| : approche d'un tireur | 6 919 | 6 589 | 2 017 |
| erreurs du bot | mêmes erreurs qu'avant (assist, observe), aucune nouvelle | | |

- `tune-pf` contre `tune-pf-los` : 230 / 232 victoires, écart 144 / 132 (p ≈ 0,24) : le contournement réduit encore l'attente, mais sans gain visible en local.
- Par carte (8 parties, v68 → `tune-pf-los`) : **00ambush 5 → 8**, **00rushbait_v2 4 → 8**, 01elk_arena 4 → 7, 00lanes 4 → 7, 01boss_battle 6 → 8, 00expanse 6 → 8, 00corners 5 → 7, 00reverse_spiral 5 → 7 ; reculs : 01starvation 8 → 6, 00monolith 6 → 4, 00pilgrimage 5 → 3.
- Le « v68 (+ trace) » est `tune-pf` avec `P_LOS_GOALS 0` et `P_DETOUR 0` (identique à `tune-prism` à la trace près).
- Rappel : le local ne prédit pas le serveur ; c'est le non classé (les 16 groupes de v68) qui décide.

## 6. Soumission proposée (à décider par Dorian)

```
cambc bundle tune-pf-los --output work/submit/tune-pf-los.zip
```
Note : `tune-pf-los (on v68 tune-prism 61599bd): line-of-sight goals (shadow_cast) for travel/attack/wait/rally, drop unreachable targets and altars at once (01boss_battle); local 214 -> 232 / 296 vs v68.`

## 7. Pistes suivantes

- `tune-pf` (contournement) si `tune-pf-los` tient au serveur.
- **01boss_battle** : le monolithe garde l'autel. Le tuer (400 gemmes, et l'autel ouvert 150 rounds) est sans doute la clé de la carte : à étudier dans les parties des meilleurs.
- Cristaux de téléportation dans le routage (franchir un mur de 1 ou 2 cases) ; coût de danger intégré au calcul du chemin plutôt qu'ajouté case par case.

## Outils : `scripts/pf/` (mode d'emploi : `scripts/pf/README.md`)

Données du serveur ajoutées dans `docs/sprint2/data/server/` : `unranked-v66-*`, `unranked-v67-*`, `unranked-v68-*` (jeu 3 et jeu ciblé rows-elk, copiés du PC de Dorian le 23/10 à 14h).

Sources : postmortems Battlecode « The Kragle » 2025 et « Generalized Strokes Theorem » 2026 (battlecode.org), *Pathfinding on a Grid* (gridbugs), Harabor et Grastien (Jump Point Search, AAAI), Silver (*Cooperative Pathfinding*, AIIDE 2005).
