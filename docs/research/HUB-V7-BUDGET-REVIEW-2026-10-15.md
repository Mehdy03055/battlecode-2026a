# Hub v7 : revue ciblée de l'initialisation — 15 octobre 2026

La lecture et les tests ne modifient aucun bot. Le candidat `wolves-hub-v7` conserve l'empreinte source `a87e954a251903f19c48422b102d4168b5e49755d4a44d1cfdf1778aaaea6690` et le WASM `73d04af37eea91708baf26755b281d576ec5de59139ee9c6dfefd92e77cc9a2d`.

## Portée de la mesure

La demande principale porte sur corners des deux côtés, expanse A et lanes A. Les corners existants contre v2 proviennent de `20261015T082954866780Z`. Les deux autres cartes sont exécutées contre starter, des deux côtés, dans `20261015T083458312389Z`. Les quatre nouvelles rencontres ont des entrées stables et leurs empreintes sources correspondent au candidat figé.

Les six replays complets sont décodés avec le visualiseur officiel via `scripts/inspect_replay.mjs`. Les fins de tour et reprises de frame sont inspectées jusqu'à la fin de chaque partie, sans limiter l'observation au premier tour.

| Carte et côté de hub v7 | Adversaire | Tour final | `Yielded` du candidat | `FuelExhausted` du candidat | Rollovers du candidat |
| --- | --- | ---: | ---: | ---: | ---: |
| Corners A | V2 | 529 | 2640 | 0 | 0 |
| Corners B | V2 | 458 | 2287 | 0 | 0 |
| Expanse A | Starter | 463 | 1851 | 0 | 0 |
| Lanes A | Starter | 400 | 2394 | 0 | 0 |
| Expanse B, contrôle supplémentaire | Starter | 509 | 2034 | 0 | 0 |
| Lanes B, contrôle supplémentaire | Starter | 412 | 2467 | 0 | 0 |

L'initialisation v7 ne traverse donc pas de frame dans ces cas. La v6 produisait vingt rollovers au premier tour sur expanse et lanes contre le contrôle à poursuite bornée ; le changement d'adversaire empêche d'en faire une comparaison appariée complète. Aucun nombre de fuel restant ni marge de sécurité n'est mesuré ici. Ces six replays ne justifient aucune affirmation de budget CPU global pour toutes les cartes ou situations.

Il faut distinguer les équipes. Dans les deux corners, v2 produit trois puis huit rollovers. Les quatre starter produisent 949 rollovers et 25 exceptions interceptées, mais aucune faute moteur. Hub v7 n'a aucune faute moteur ni exception interceptée. Les victoires contre starter ne sont donc pas un contrôle compétitif propre ; elles servent ici à vérifier les frames du candidat. Aucun `FuelExhausted` explicite n'est observé chez les deux équipes dans les six replays.

## Conformité de la détection

Le helper reçoit désormais les groupes et autels déjà chargés par référence constante. Il n'appelle plus `map::camp_groups()` lui-même. Le SDK précise que cette fonction interroge la disposition statique des groupes à chaque appel ; supprimer cet appel redondant évite réellement une reconstruction et une requête hôte supplémentaires.

La détection utilise seulement les récompenses statiques, les membres stockés dans chaque groupe et leurs positions de spawn publiques. `gold_value()`, `gem_value()`, `camps()` et `spawn_position()` renvoient ces données en cache et ne requièrent pas de vision. Aucun état vivant d'un groupe ni aucune position adverse cachée n'est lu.

Le prédicat compte au moins deux groupes distincts sans or, ayant chacun au moins 48 gemmes et au moins un membre à distance de Chebyshev inférieure ou égale à six du même autel. Le compteur est réinitialisé pour chaque autel ; plusieurs membres d'un seul groupe ne peuvent pas satisfaire le seuil de deux groupes. Il ne signifie pas que tous les membres des deux groupes sont dans ce rayon.

Dans l'initialisation, la boucle `for (auto g : map_groups)` copie chaque groupe avant de déplacer cette copie vers le cache du bot. Les objets de `map_groups` restent donc intacts lorsque le helper les parcourt ensuite. Il n'y a pas de référence vers un temporaire conservée après le retour du helper.

Le draft appelle le helper dans le bloc `draft_mode == 4`, dont la configuration figée est bien active. Le comportement est conforme à v6 pour ce candidat. La même transformation ne préserverait pas l'override hub pour d'autres valeurs de `draft_mode` ; aucune généralisation aux autres modes n'est annoncée.

## Preuves conservées

- `docs/research/benchmarks/20261015T083458312389Z-results.json` et son résumé : copie exacte des quatre nouveaux matchs, avec les erreurs adverses explicites.
- `docs/research/benchmarks/HUB-V7-TARGETED-BUDGET-2026-10-15.json` : résultats de décodage, provenance officielle, empreintes des replays et événements de rollover des six cas.
- Analyses détaillées locales : `work/hub-v7-budget-review/` dans le workspace parent.

Aucune promotion ni soumission n'est effectuée. La release serveur v2 reste inchangée et son bilan réel reste 0/30.
