# Sélection de camps bornée : expérience non retenue

Base v1 inchangée hors `select_camp()`. Chaque groupe est évalué par un score préliminaire reposant sur distance, PV statiques/mémorisés, valeur des récompenses, autel et réservations alliées. Les huit meilleurs sont raffinés par leur état vivant ; la cible persistante est toujours incluse. La boucle ne s'arrête plus selon une marge de fuel dépendant de l'ordre des groupes.

## Résultats complets

9 cartes, deux côtés, contre les deux adversaires forts figés et v1 (54 rencontres par expérience).

| Benchmark | Forts /36 | v1 /18 | Total /54 | Exceptions journalisées |
| --- | ---: | ---: | ---: | ---: |
| 20261015T035042192713Z, premier score complet puis huit raffinements | 14 | 5 | 19 | 0 |
| 20261015T035125920007Z, rafraîchissement des états de tous les groupes visibles | 11 | 8 | 19 | 6 |
| 20261015T035250757269Z, pré-score simplifié (source actuelle) | 16 | 6 | 22 | 0 |

Baseline v1 : 20/36 sur la même grille forte fraîche (`20261015T034605251349Z`). Aucune variante ne justifie une intégration. Les décisions de v1 et son draft restent inchangés dans le dépôt principal.

## Audit causal du fuel

L'hypothèse selon laquelle v1 abandonnerait systématiquement une partie des groupes n'est pas confirmée par les échantillons légers. `wolves-fuel-audit`, qui journalise une ligne tous les 50 tours, a examiné 30/30 groupes sur corners, 20/20 sur collision, 10/10 sur elkring, 16/16 sur interlock, 8/8 sur packs et 9/9 sur rows. Sur corners, la sélection commençait avec 94,6–97,5k fuel et terminait avec 36,6–46,7k. Les journaux détaillés précédents consommaient eux-mêmes assez de fuel pour déplacer ces marges. Les snapshots de menace plus coûteux peuvent également modifier ce comportement.

Le score préliminaire n'est pas gratuit dans WASM. Le premier prototype borné finissait parfois avec seulement 12–36k sur corners ; même le score simplifié finissait avec 24,7–39,6k. Il duplique des calculs que le scan intégral, pour les groupes invisibles, faisait déjà à faible coût. Le plafonnement du nombre de requêtes vivantes ne suffit donc pas à réduire le coût total.

Mesures : `replays/fuel-audit/*` (v1 instrumentée) et `replays/select-fuel-audit/*` (shortlist instrumentée). Ce sont des parties tronquées destinées au profilage, pas des résultats de victoire. Les instruments figurent dans `bots/wolves-fuel-audit` et `bots/wolves-select-audit`.

Conclusion : conserver v1 ; traiter un éventuel cache des champs de distance et une planification par phases comme une nouvelle expérience. Ne pas attribuer les défaites réelles des leaders à une coupure par ordre sans mesure directe. Zéro défaut/exception ne prouve pas zéro suspension.
