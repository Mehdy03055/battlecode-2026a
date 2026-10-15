# Production v5 — expérience figée

Cette variante améliore la production locale sur **rows**, mais **n'atteint pas
1000 dépôts avant le tour 375**. Face au starter, elle termine à 402 tours en A
et 422 en B, contre 430 et 444 pour `wolves-role-invest-v4`. Ces résultats ne
prouvent aucune victoire contre les équipes réelles.

Source de base : `ba9931ba81eaa76876bda13118eba02a7fef6773b1fee674c043f220e88f14da`.
Source figée : `20d80796e5dbedadddd29f62c09015e9f247db435c9aa260bcc38e87a6f7f7c4`.
Module WASM : `5b19f3ab33f7773d3460845ce722baaa9b805d8ecf06030cf74a7f96a1286f4d`.
Deux compilations intégralement propres reproduisent ce même module.

## Changement retenu

Le moteur de décision, la composition, les captures, le transport et les
trajectoires restent ceux de la base. Deux décisions économiques sont modifiées
quand la coalition et son pack de loups dédié existent :

- Après un dépôt, rappeler pour investir à partir de 150 or avant les cinq
  premiers shards, puis 300 or. L'action reste conditionnée à une position
  adjacente à l'autel, aucun sac et aucune menace connue. Tavi est exempté,
  puisqu'il achète sur le terrain.
- Acheter Jungle puis Durability dans la stat productive : Focus pour
  Cassi/Stellar/Prism, Strength pour les autres. Ensuite acheter Power dans cette
  même stat. La protection ne remplace donc plus des augmentations de dégâts par
  de la santé sur les premières visites.

Le test combine ces deux changements ; leurs contributions respectives ne sont
pas isolées. Il ne lit ni nom de carte, ni coordonnées prédéfinies, ni position
future. Le moteur et le SDK officiels ne sont pas modifiés.

## Mesure principale sur rows

Benchmark figé : `20261015T083825891105Z`, six parties, CLI `cambc 2.1.6`.
Scores indiqués du point de vue de production v5.

| Adversaire | A | B |
| --- | --- | --- |
| starter-cpp | 1056–330, tour 402 | 1056–330, tour 422 |
| v2 soumise, hidden-wolves | 1056–726, tour 402 | 1056–858, tour 422 |
| contrôle scouted v4 | 1056–990, tour 402 | 990–1056, tour 418 |

Cinq victoires sur six, zéro mort de nos champions, faute moteur et exception
journalisée. Le décodeur officiel hors réseau compte 12332 fins de tour
`Yielded`, zéro `FuelExhausted` et zéro `Turn rollover` pour nos champions dans
ces six parties. Cela n'exclut pas des actions abandonnées par nos gardes internes
sur le budget de calcul.

Face au starter, au tour 375 les deux côtés ont **990 déposées, 990 acquises et
15 captures**, contre **858 déposées, 924 acquises et 14 captures** dans la base.
La seizième récompense n'est donc pas encore acquise : vider un sac plus tôt ne
résoudrait pas seul l'objectif. En A, les captures suivantes arrivent aux tours
383, 388 et 401 ; en B aux tours 387, 401 et 404.

Les premières captures et dépôts restent 30 et 48. Les dégâts reçus des camps
baissent de 10084 à 6842 en A et de 9616 à 7335 en B. Le stock d'or final n'est
pas uniformément inférieur : les parties se terminent à des dates différentes,
avec 4860 or gagné contre 4590 dans la base. Ces stocks finaux ne mesurent pas à
eux seuls la qualité de l'investissement.

## Contrôle sur les neuf cartes

Matrice v5 : `20261015T083919751563Z`, **38/54**.
Matrice de base correspondante : `20261015T083949740545Z`, **36/54**.
Trois contrôles identiques, neuf cartes, deux côtés, zéro faute moteur ou
exception journalisée dans les 108 matchs. Les empreintes d'entrée sont stables.

Trois nouvelles victoires apparaissent : corners B contre v2, lanes A contre
scouted et rows A contre scouted. Une victoire est perdue : **corners A contre
scouted passe de 1018–672 à 636–1008**. Le total ne justifie donc pas une fusion
globale sans contrôle de cette régression. Expanse reste exactement identique
sur score et durée, des deux côtés contre les trois contrôles.

Une condition inactive ne garantit pas l'identité de comportement : des appels
supplémentaires au SDK peuvent modifier le budget disponible pour une boucle
qui arrête l'évaluation des groupes sous 40000 fuel. Cette possibilité doit être
contrôlée avant d'attribuer tous les changements hors rows à l'économie.

## Essais de construction rejetés

Tous sont conservés avec leurs propres snapshots dans les benchmarks ; ils ne
sont pas présents dans cette source figée.

| Essai | Benchmark | Tours starter A/B | Décision |
| --- | --- | --- | --- |
| Investissement/stat de dégâts initial | 20261015T082758559290Z | 402 / 422 | Base du changement final |
| Tavi capture et transporte deux récompenses | 20261015T082942471171Z | 397 / 422 | Pas de gain stable des deux côtés |
| Tavi amorcé puis courrier Issac | 20261015T083134535590Z | 396 / 425 | Rejeté |
| Priorité d'amorçage renforcée | 20261015T083402123777Z | 398 / 415 | Rejeté |
| Deux paires fixes après ouverture | 20261015T083509006553Z | 470 / 530 | Régression nette |

Le lot `20261015T083754699758Z` est **invalidé** : après restauration de fichiers
avec leurs anciennes dates, la compilation incrémentale a réutilisé des objets
incompatibles avec le layout de `Bot` et produit une équipe immobile. Son module
`a6c8818d…` diffère du module intégralement recompilé malgré une même empreinte de
source. Les six parties propres et la matrice 54 ci-dessus utilisent le module
`5b19f3ab…`. Les empreintes de source ne suffisent donc pas à valider un build.

Les données détaillées, comparaisons et captures au tour 375 sont conservées dans
[données et empreintes](benchmarks/wolves-production-v5-evaluation.json). Les archives et snapshots source sont dans
`replays/benchmarks/` à la racine du dépôt. Aucun test serveur de cette variante
n'a été effectué.
