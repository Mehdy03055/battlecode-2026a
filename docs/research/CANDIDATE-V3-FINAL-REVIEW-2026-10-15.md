# Revue finale de l'assemblage v3 — 15 octobre 2026

## Conclusion et périmètre

La revue en lecture seule ne trouve pas de défaut bloquant évident dans le dispatch, le record de draft ou l'assemblage des six politiques. Aucun bot n'est modifié ni reconstruit par cette revue. Les six modules intégrés sont identiques aux sources figées après normalisation mécanique des noms de classes, chemins d'inclusion et déclaration de phase.

Le candidat final est `wolves-candidate-v3-final`, source `67373432e5ee20ba9f486ee84d76bb4e81c42a15236417f3aa9700a0bfdeece7`, WASM `fcd0c2e68f09b0eaafae8493a48abab969c16ad731ec5d5f205a79aca01ca20c`. La matrice `20261015T090823227884Z` contient 90 matchs complets, avec entrées stables. Le hash des sources encore présentes a été comparé à celui de la matrice après décodage.

Le bilan local est de 66/90, dont 52/72 contre les quatre contrôles, les dix-huit autres matchs étant contre v2. Ces configurations ont servi aux recherches et au choix des politiques ; elles ne constituent pas un échantillon indépendant de généralisation. Aucun résultat serveur de ce candidat n'est acquis par cette revue. La v2 active reste à 0/30 sur ses tests réels.

## Fidélité des modules

Les fichiers `bot.h` et `bot.cpp` de chaque référence ont été comparés octet pour octet après les seuls renommages attendus. Les six configurations sont également identiques. `hub_strategy.h` correspond exactement au helper de hub v9.

| Module | Référence | SHA256 des sources de référence |
| --- | --- | --- |
| BaselineBot | hidden-wolves, v2 | `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd` |
| BankBot | wolves-early-bank-v10 | `cffdd817616493c721d364c0fc15444c0d5c45ef6705d9215eff5631aad3e6de` |
| DenseBot | wolves-production-v5 | `20d80796e5dbedadddd29f62c09015e9f247db435c9aa260bcc38e87a6f7f7c4` |
| HubBot | wolves-hub-v9 | `4eecfbbfa003cd538b8cc045d52de62d75a1eaac2a286eb969fcc771a79cd74b` |
| WideBot | wolves-allocator-v11 | `c56e9cdb8ea5ed0a9c918c586c6f0c972509f6cf04e1d724fd0ea25bc1169dbd` |
| DominantBot | wolves-dominant-efficient-v13 | `f40689dd2746a6bbf141c41bc98204eb7c4963a350e572f490c96655ce76caa9` |

Le passage du candidat v3 précédent au final ajoute seulement DominantBot, son cas de dispatch et son prédicat après les priorités existantes. Le garde `!groups.empty()` évite aussi la majorité vide dans la classification dense. Les autres fichiers de politique ne changent pas. Une égalité de sources normalisées ne garantit pas une égalité de fuel ou de comportement entre binaires différents : la matrice complète et les traces finales restent nécessaires.

## Draft, classification et huit octets

La classification se calcule pendant le draft à partir des groupes, des statistiques de base et des positions statiques des autels. Ces données sont publiques. Aucun état vivant d'un camp, position ennemie cachée ou propriété d'un allié hors vision n'entre dans ce choix.

Le draft écrit quatre octets `0x48,0x57,3,policy` dans les 1024 octets de `draft_memory`. Cette mémoire devient un snapshot en lecture seule au démarrage des champions, conformément au SDK et au règlement. Le lecteur vérifie la taille, la signature, la version et la plage de l'enum ; un record absent ou invalide revient à BaselineBot. Il ne tente pas de relire immédiatement son propre envoi pendant le draft, ce que le snapshot du SDK ne permettrait pas.

Le main construit une seule instance de la politique enregistrée par champion, puis conserve ce choix toute la partie. Les politiques n'écrivent donc pas des protocoles concurrents dans la mémoire partagée. Les quatre octets du draft sont séparés des huit octets mutables du match. En coalition, l'octet 0 porte la tâche, 1 à 6 les captures et 7 le rôle Varg lorsqu'il existe ; le filtre d'au plus six corps protège ces positions. En solo, les revendications utilisent les indices de rang bornés à huit. L'assemblage n'ajoute aucune écriture à ces huit octets et n'intègre pas le marqueur de transition du prototype v12.

Le prédicat dominant examine un groupe d'au moins quatre membres : le plus grand total de PV d'un membre doit dépasser deux fois la somme des PV des autres. Il arrive après hub, dense, wide et bank. Sur monolith, 20000 PV dépassent deux fois les 4000 PV des huit ressources. La vérification sur les neuf géométries officielles confirme que cette nouvelle branche ne sélectionne que monolith dans le pool.

| Carte | Politique finale | Victoires locales / 10 | Contre contrôles / 8 |
| --- | --- | ---: | ---: |
| Collision | BankBot | 6 | 4 |
| Corners | HubBot | 9 | 7 |
| Elkring | BankBot | 6 | 5 |
| Expanse | BankBot | 10 | 8 |
| Interlock | BankBot | 4 | 2 |
| Lanes | WideBot | 8 | 7 |
| Monolith | DominantBot | 6 | 5 |
| Packs | BaselineBot | 8 | 7 |
| Rows | DenseBot | 9 | 7 |

La preuve de classification, ses propriétés et les empreintes des cartes sont dans `benchmarks/CANDIDATE-V3-FINAL-CLASSIFICATION.json`. Elle utilise le moteur officiel pour les géométries et les statistiques de camps du règlement. Les groupes bruts peuvent être les modèles d'une moitié miroir ; le ratio utilisé par le filtre dense reste identique après duplication.

## États et caches relus

Les états mort, rappel, dépôt et téléportation restent traités par les politiques d'origine. L'assemblage n'ajoute aucun mouvement pendant un canal. Les réservations de capture ne changent pas de format au milieu d'un match.

Dans DominantBot, les vues de combat sont remplies avant la sélection ; leurs vecteurs ne grandissent plus lorsque des pointeurs vers leurs éléments sont retenus. Les valeurs utiles au score des compétences sont copiées avant les actions, tandis que les handles de la cible sont conservés pour les tests de visibilité et de vie avant les attaques suivantes. La revue ne trouve pas de pointeur invalidé ni de nouvelle lecture dynamique hors vision dans ce cache. La borne sur le plus gros membre empêche de traiter les PV du dernier survivant comme des dégâts de zone parallélisables.

Les limites stratégiques des modules subsistent : l'esquive du hub peut retarder une livraison ; une réservation vivante peut rester retenue pendant un trajet ; les scores de risque et de trajet sont des estimations. La sélection structurelle et les résultats locaux ne prouvent pas une supériorité sur les leaders réels, ni sur toute carte future.

## Budget final observé, 90 replays officiels

Les 90 replays finaux ont été décodés intégralement par le visualiseur officiel avec `scripts/inspect_replay.mjs --damage-rounds 0`. Le zéro désactive seulement le journal de dégâts détaillé ; les événements de fin de tour et de rollover sont toujours lus jusqu'à la fin de chaque partie.

| Carte, 10 matchs chacune | FuelExhausted candidat | Rollovers candidat | FuelExhausted adversaires | Rollovers adversaires |
| --- | ---: | ---: | ---: | ---: |
| Collision | 0 | 0 | 0 | 0 |
| Corners | 0 | 0 | 0 | 2 |
| Elkring | 0 | 0 | 0 | 0 |
| Expanse | 0 | 0 | 0 | 9 |
| Interlock | 0 | 0 | 0 | 0 |
| Lanes | 0 | 0 | 0 | 2 |
| Monolith | 0 | 11 | 0 | 2 |
| Packs | 0 | 0 | 0 | 0 |
| Rows | 0 | 0 | 0 | 0 |
| **Total** | **0** | **11** | **0** | **15** |

Ces onze reprises de frame sont distinctes d'une faute moteur ou d'une exception interceptée, toutes deux absentes de la matrice des deux côtés. Elles empêchent néanmoins de revendiquer zéro suspension CPU. Neuf concernent Varg, une Stellar et une Ryth ; elles apparaissent aux tours 27 à 921, pas uniquement à l'initialisation.

Le précédent candidat v3, source `e2bcb47790132f1077faf7cbfad8dc8e66f046d6b422a5ea3c4348e50e6dcc99`, a lui aussi ses 90 replays entièrement décodés : zéro FuelExhausted, quatorze rollovers candidat, tous sur monolith, et vingt-quatre adverses. Le final réduit ces reprises sans les éliminer. Les observations portent sur ces matrices complètes, sans estimation de marge de fuel ni garantie sur tous les futurs combats.

## Archives

Les dossiers locaux `work/candidate-v3-analysis/decoded/` et `work/candidate-v3-final-analysis/decoded/` du workspace parent conservent les analyses détaillées des deux matrices, sans effacer les précédentes.

Sous `docs/research/benchmarks/`, les fichiers `20261015T090518378985Z-official-budget.json/.csv` et `20261015T090823227884Z-official-budget.json/.csv` donnent le tableau par carte et les événements par match, avec chemins et empreintes des replays. Le résumé officiel final est aussi archivé sous `20261015T090823227884Z-official-analysis-summary.json`. Aucun asset du visualiseur ni replay n'est ajouté à ces archives documentaires. Cette revue ne crée ni n'envoie de soumission.
