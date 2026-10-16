# Survie face aux groupes : expérience non retenue

Base : `wolves-carrier-exp` (livraison plus sûre, même draft que v1), avec cache des camps actifs de `wolves-retreat-exp`. Toutes les données ennemies proviennent de la vision autorisée : position, force, portée et deux sorts ; les cooldowns sont interrogés directement, sans employer `is_ready()` pour déduire la disponibilité au prochain tour adverse. La menace compte au plus un sort par ennemi et deux attaques dans une fenêtre de deux tours. Les sorts de contrôle ajoutent une exposition aux attaques.

Le prototype compte les alliés et adversaires proches, refuse certains engagements isolés, puis choisit un pas moins exposé ou un chemin vers une zone sûre. Les camps endommagés sont capturés une seule fois dans un tableau position/force pour chaque décision de fuite.

## Résultats

Matchs complets : collision, corners, lanes, deux côtés ; 6 par adversaire. Les deux adversaires forts figés sont `wolves-burst-caster-v1` SHA 2498e533… et `wolves-burst-opponent` SHA 91b7f063….

| Expérience (dossier benchmark UTC) | Forts /12 | Contrôle v1 /6 | Exceptions journalisées |
| --- | ---: | ---: | ---: |
| Baseline v1, 20261015T034605251349Z (sous-ensemble) | 4 | — | 0 |
| Seuil précoce, 20261015T034456753204Z | 7 | 2 | 0 |
| Seuil moins conservateur, 20261015T034533478793Z | 6 | 2 | 0 |
| Riposte à portée de sort avant sélection des camps, 20261015T034556616863Z | 9 | 3 | 1 |
| Gardes de round supplémentaires, 20261015T034624607671Z | 6 | 3 | 0 |
| Priorité combat / camps exclus, 20261015T034650171172Z | 7 | 1 | 0 |
| Dash et CC défensifs, 20261015T034728134608Z | 5 | 3 | 1 |
| Version actuelle, gardes de round et logique initiale, 20261015T034756061057Z | 5 | 2 | 0 |

Le prototype initial a fait passer les morts de 514 à 485 et les dépôts de 7226 à 10568 sur les 12 rencontres fortes. Il perd cependant quatre des six matchs de contrôle contre v1. La version actuelle convertit 9526/13308 gemmes (71,58 %), contre 7226/10824 (66,76 %) pour v1, sans constituer une amélioration générale.

Décision : ne pas intégrer. Les snapshots exacts et leurs empreintes figurent dans chaque dossier `replays/benchmarks/<date>/source_snapshot` et `results.json`. Aucun upload, commit ou changement de v1. Zéro exception et zéro défaut moteur ne démontrent pas l'absence de suspension par manque de fuel.
