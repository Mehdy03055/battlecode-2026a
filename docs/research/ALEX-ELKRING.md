# Elkring : pourquoi on perd, et `bots/wolves-alex`

Alex, cartes 6 à 9 (elkring, expanse, fragment, interlock), 18 octobre 2026. Moteur 0.0.3.

## Résultats serveur (matchs classés depuis le 16 octobre, 22h)

| Carte | Matchs | Victoires | Gems nous / eux | Rounds |
|---|---|---|---|---|
| rows (référence) | 75 | 97 % | 1045 / 701 | 351 |
| expanse | 68 | 74 % | 987 / 824 | 597 |
| interlock | 55 | 55 % | 865 / 779 | 904 |
| fragment | 68 | 53 % | 646 / 700 | 1032 |
| elkring | 64 | **23 %** | 609 / 952 | 639 |

## Elkring : on ne dépose pas nos gems

8 de nos défaites décodées, comparées à 7 victoires de Mite, Intercontinental Fish et KratosMessi :

- L'ouverture est la même que celle des experts (g0 → g2 → g4), et on meurt moins que l'adversaire (3,6 morts contre 7,4).
- En revanche, on fait **1 à 18 dépôts par partie, contre 12 à 26** pour les experts. Nos champions gardent 200 à 300 gems sur eux pendant des centaines de rounds. Contre Janglibaaba's kids : un seul dépôt, score de 36 à 1008.
- La cause est `altarWatch = 9`, introduit en v56 contre le bot local `camper`. Avec ce réglage, les deux autels seraient « chauds » (un ennemi vu à moins de 9 cases dans les 30 derniers rounds) **67 à 87 % du temps**, et le bot renonce alors à déposer. Mite subit la même pression (66 à 80 %) mais dépose 20 à 25 fois par partie.

## `bots/wolves-alex`

Copie de v68 avec un seul changement : `altarWatch = 0` sur elkring. Tests locaux sur elkring, chaque adversaire joué des deux côtés A et B :

| Version | camper | v68 | v14 |
|---|---|---|---|
| v68 | 2/2 | 1/2 (contre elle-même) | 2/2 |
| wolves-alex | 2/2 | 2/2 | 1/2 |

Ces tests locaux ne prouvent pas grand-chose : c'est peu de matchs, et nos bots locaux ne jouent pas comme les adversaires du serveur. **À valider sur le serveur.** Au passage, v63 joue elkring exactement comme v68.

## Autres points relevés

- **expanse** : v68 ne reconnaît pas la carte actuelle. `tactics.cpp` attend 30 groupes, mais la carte en a maintenant 24, donc ni `expanse.h` ni le script enregistré ne servent. Les experts (procless, invisibleAgain) gagnent en environ 440 rounds, contre 597 pour nous.
- **fragment** : pas de `fragment.h`. Les experts limitent l'adversaire à environ 400 gems. Notre variante avec ren au lieu de varg a gagné 7 matchs sur 9.
- **interlock** : tous les experts prennent ryth (ryth + C&I + stellar + varg ou ren). Nous prenons C&I + stellar + varg + tavi. On gagne seulement 36 % des matchs côté A.

## Outils (`scripts/api/`)

- `our_maps.py [JOURS]` puis `report_ours.py [PATCH]` : nos statistiques par carte, à partir de l'API publique.
- `experts.py [TOP] [SÉRIES] [REPLAYS]` : les équipes du top qui gagnent sur nos cartes, et un script de console `work/api/download_experts.js` pour télécharger leurs replays (il faut être connecté ; gère les replays en préparation, `"status":"pending"`).
- `place_replays.py FICHIER.bin` : range les replays téléchargés dans `replays/`.
- Les sorties vont dans `work/api/`. Sous Windows, lancer avec `PYTHONIOENCODING=utf-8`, et avec `PYTHONUTF8=1` pour les scripts `topdb_*`. Le décodage (`topdb_decode.mjs`) demande cambc 2.2.5 et Node.js.
