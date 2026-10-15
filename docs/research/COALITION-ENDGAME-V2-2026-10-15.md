# Coalition v2 : utilité de fin de partie — 15 octobre 2026

Le candidat `bots/wolves-coalition-endgame-v2` est figé. La release serveur v1 et `wolves-coalition-stable-v2` n'ont pas été modifiées.

## Mutation isolée

Le sélecteur de la formation remplace la valeur totale des gemmes d'un groupe par `min(gemmes du groupe, max(1, 1000 − score déjà déposé))`. Lorsque100 gemmes ou moins manquent, la valeur économique de l'or devient zéro. Les trajets, coûts de combat, délais de réapparition, règles de capture et protocoles restent identiques.

Le calcul est fait uniquement lorsqu'une nouvelle tâche est attribuée. Il n'ajoute aucune préemption de tâche en cours et ne change pas le sélecteur solo. Le diff par rapport à la stable comprend une lecture du score et trois lignes de valorisation.

## Preuve causale du gain

La stable gagne rows côtéB contre v1 en675 tours mais choisit un groupe de monolithes après sa capture458, alors qu'elle atteint990 gemmes déposées au485. L'engagement reste inachevé jusqu'à son délai d'abandon et la capture suivante arrive au657.

La variante endgame conserve les mêmes captures jusqu'au458, puis choisit des loups qui suffisent à finir. Après le450, tous les dégâts aux camps observés de son équipe concernent des loups ; aucun monolithe n'est attaqué. La capture suivante arrive au484 et la victoire au502.

| Mesure rows B contre v1 | Stable | Endgame |
| --- | ---: | ---: |
| Tour de victoire | 675 | 502 |
| Score final | 1056:726 | 1056:462 |
| Dernière capture | 657 | 484 |
| Plus grand écart entre captures | 199 | 56 |
| Morts | 4 | 1 |

La défaite rowsA contre `wolves-meta` persiste à660:1056. Ses longues périodes sans capture surviennent avant900 gemmes déposées et ne sont donc pas corrigées par cette modification.

## Matrices complètes

| Cohorte | Stable | Endgame | Résultats endgame |
| --- | ---: | ---: | --- |
| 9 cartes ×2 côtés × v1 +2 proxies forts | 33/54 | 33/54 | `20261015T052713314712Z` |
| 9 cartes ×2 côtés ×4 anciennes références +starter | 84/90 | 85/90 | `20261015T052747185011Z` |
| Rows ×2 côtés ×8 opposants | 14/16 | 15/16 | `20261015T035739876663Z` |

La dernière petite cohorte recoupe les deux matrices complètes : elle ne constitue pas16 parties indépendantes supplémentaires. L'unique inversion de résultat dans les90 rencontres est rowsB contre `wolves-leader`, qui passe de858:1056 à1056:858. Aucun résultat gagnant de la stable ne devient perdant dans les54 ou90 rencontres appariées.

Les vérifications `scripts/check_benchmark.py` passent sur les trois cohortes pour le candidat : zéro faute moteur, zéro exception interceptée et zéro stagnation0:0. Les adversaires des54 rencontres et des16 rencontres rows ont eux aussi zéro faute/exception. Les anciennes références des90 rencontres accumulent25 exceptions interceptées, avec zéro faute moteur : le score85/90 doit donc être interprété comme un contrôle limité contre ces versions imparfaites. Les sources, les binaires, le SDK, CMake et les cartes sont empreintés ; `inputs_stable` est vrai dans les trois fichiers de résultats. Le gain causal vérifié de173 tours contre v1 est une preuve plus utile que ce score contre les anciennes références.

Les proxies forts sont nos adversaires locaux, pas les programmes des équipes serveur. Ces matrices déterministes ne sont pas des échantillons indépendants et ne prouvent pas une victoire contre le classement. Le candidat n'a pas encore été soumis sur le serveur ; les30 défaites serveur analysées concernent seulement v1.

## Empreintes de la version

- Sources SHA256 : `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`.
- WASM compilé/injecté SHA256 : `1fe1662a5db771e7886de07434892ba15ea8e43c26209453a2d97d17736be3de`.
- SDK `cambc.h` SHA256 : `90f4242686f22305b28d76d4fa2297187931b3c974f96faf324199e93979203d`.
- Sources de la stable de comparaison : `62bc8d91abecd0681d0f97c677b950931350c5a4fb0a3b8ab432e3fa74c02723`.
- Revue du protocole et de la coalition : `COALITION-V2-2026-10-15.md`.

L'agent principal conserve la décision de promotion, la création du bundle final et la demande de validation pour sa soumission.
