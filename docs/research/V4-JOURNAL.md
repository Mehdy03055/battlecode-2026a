# wolves-v4 — journal du 15 octobre 2026

Nouveau bot écrit de zéro dans `bots/wolves-v4` (soumis comme versions 4 à 9). Ce journal résume ce qui a été mesuré, en local et sur le serveur.

## Outils

| Script | Rôle |
| --- | --- |
| `scripts/arena.py BOT OPP...` | Toutes les cartes, deux côtés, en parallèle (≈3 s pour 18 parties). |
| `scripts/modes.sh BOT OPP MAP` | Répartition du temps de chaque champion (farm, trajet, capture, dépôt, combat…). |
| `scripts/tune.py BOT --params ...` | Réglage automatique des constantes de `params.h`. |
| `scripts/server_results.py GROUP...` | Résultats publics des défis, téléchargement des replays. |
| `scripts/fight_stats.py GROUP...` | Bilan joueur contre joueur : dégâts infligés/subis, morts. |
| `scripts/fight_log.py`, `death_context.py`, `summarize_replay.py` | Lecture détaillée d'un replay. |

Adversaires locaux : `idle` (passif, mesure la vitesse de farm pure), `hidden-wolves` (v2), `wolves-candidate-v3-final` (v3), `brawler` (escouade agressive).

## Résultats serveur contre le top 6

| Version | Changement principal | Victoires | Ratio dégâts PvP | Morts / partie (nous vs eux) |
| --- | --- | ---: | ---: | --- |
| v2 (ancienne) | — | 0/30 (3 équipes) | — | — |
| v5 | nouveau bot, combats Lanchester | 6/60 | 0,56 | 8,0 vs 1,5 |
| v6 | draft « méta » par carte | 3/60 | 0,50 | 8,2 vs 1,4 |
| v7 | achats Santé/Durabilité, ancienne draft sur rows/monolith | 2/30 | 0,51 | 7,1 vs 1,3 |

## Ce que les replays montrent

- **Économie** : sur *rows* on tient le rythme de hello (858 gemmes chacun au tour ~346). *expanse* est gagné contre Mite, hello et Intercontinental Fish.
- **Combat** : c'est là que tout se perd. Sur *corners*, hello inflige 20 890 dégâts aux champions contre 7 261 pour nous ; leurs 5 champions frappent chaque tour et focalisent une cible, les nôtres fuient au contact et ne ripostent pas.
- Les leaders achètent du Power dans la stat principale + un emblème Durabilité-Santé ; leurs frontliners atteignent 1 400 à 5 100 PV.
- Tuer Cassi tue aussi Issac : les leaders la focalisent en premier.
- La draft « méta » observée au top 10 n'aide pas notre bot sur *rows* et *monolith*.

## En cours

v8-v9 : riposte systématique au contact, focus de la Cassi adverse, pas de double étourdissement, protection de notre Cassi, mémoire des zones où l'ennemi a été vu.
