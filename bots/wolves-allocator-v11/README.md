# Allocator v11 — scan complet après initialisation

Cette variante corrige un coût de calcul démontré, mais **ne démontre pas un
progrès général de niveau de jeu**. Sur les trois cartes demandées, elle gagne
14/24 matchs contre 15/24 pour la v2. Expanse régresse malgré le scan complet ;
lanes progresse. Cette source expérimentale reste figée pour revue.

Base exacte : v2 soumise, `hidden-wolves`, source
`3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`.
Source figée : `c56e9cdb8ea5ed0a9c918c586c6f0c972509f6cf04e1d724fd0ea25bc1169dbd`.
WASM : `1cdc8330201dd96120e47737247128272f9b55c2d1dd5af63d6d287d5999ceb1`.

## Problème et changement

L'allocation abandonne sa boucle sous 40000 fuel. L'ancienne conversion de la
vision énumère chaque tuile visible, alloue un vecteur de booléens et le remplit
avant même de scorer les groupes. Les copies de diagnostic de role-invest v4
montrent sur Expanse 51% de scans coupés en A et 85% en B : les derniers groupes
de la liste sont régulièrement ignorés. Un appel moteur supplémentaire dans une
branche inactive peut déplacer la coupure et modifier le comportement.

Le changement reste limité à `select_camp` et `select_camp_solo` :

- Exporter une fois le masque de vision au format linéaire compact de l'API
  publique, puis tester les bits directement ; supprimer l'énumération des
  positions et le remplissage de `vector<bool>`.
- Lire une fois les PV et Strength des camps visibles pendant cette décision,
  puis réutiliser ces valeurs. Mettre aussi en cache Focus pour Varg.
- Garder les formules de scores, distance, santé, réservations, seuil de fuel,
  choix de champions, navigation, combat, achats et banque de v2.

Il n'y a aucune action pendant ce calcul : ces snapshots locaux ne deviennent
pas périmés entre lecture et utilisation. Aucune règle ne lit le nom de carte,
une coordonnée prédéfinie ou une donnée privée adverse.

## Preuve de budget, séparée des parties de validation

Les copies de diagnostic ajoutent des compteurs et de la sortie standard. Elles
modifient le budget et les actions ; leurs scores ne sont pas utilisés comme
preuves de performance. Quatre parties contre starter inspectent corners et
expanse, les deux côtés. Les deux versions instrumentées ne forment pas un
contrôle compétitif indépendant.

| Carte / côté | Appels après le tour 1 | Scans de 30/30 | Fuel restant min / médiane |
| --- | ---: | ---: | ---: |
| corners A | 1828 | 1828 | 54722 / 60060 |
| corners B | 1767 | 1767 | 48407 / 60105 |
| expanse A | 1548 | 1548 | 47746 / 53637 |
| expanse B | 1675 | 1675 | 49895 / 53855 |

Le tour d'initialisation reste particulier : corners évalue seulement 20–22 des
30 groupes pour chacun des six corps, Expanse zéro pour chacun des quatre.
L'absence de coupure n'est donc établie qu'après ce tour dans ces quatre traces ;
elle n'est pas une garantie formelle pour toutes les compositions et cartes.
L'ordre initial et une future coupure peuvent encore créer un biais. La source
ne prétend pas avoir supprimé ce risque universellement.

## Parties normales avec source figée

CLI `cambc 2.1.6`, moteur normal et SDK inchangés. Matrice v11
`20261015T085753314616Z`, référence v2 `20261015T085903774609Z`.
Quatre adversaires figés, expanse/lanes/monolith, les deux côtés. Les 48 matchs
sont complets, sans faute moteur ni exception journalisée ; les empreintes source
et binaires restent stables. `scripts/check_benchmark.py` valide les deux lots.

| Carte | v2 | Allocator v11 |
| --- | ---: | ---: |
| expanse | 7/8 | 4/8 |
| lanes | 3/8 | 6/8 |
| monolith | 5/8 | 4/8 |
| Total | 15/24 | 14/24 |

Six matchs de la référence opposent v2 à elle-même. Ils servent à comparer les
actions et les côtés, pas à créer un adversaire indépendant. En excluant ces six
matchs, le résultat est 13/18 pour v11 et 12/18 pour v2 contre scouted v4 et les
deux anciens bursts. Ces trois contrôles partagent notre code et ne constituent
pas des équipes de niveau serveur.

## Ce qu'Expanse montre encore

Contre v2, v11 perd en A 980–1068 au tour 474 : 1028 acquises et 48 dans le sac,
sans mort. En B, 830–1040 au tour 460 : seulement 878 acquises et 48 en sac, sans
mort. Contre scouted B, 926–1100 au tour 521 : 1034 acquises et 108 en sac, sans
mort. Contre scouted A, 872 acquises et déposées au tour 458, sans mort.

Une conversion complète des sacs suffirait arithmétiquement à atteindre 1000
dans deux de ces quatre parties ; dans les deux autres, la production reste
insuffisante. Cela n'établit pas qu'un retour anticipé gagne le match : le trajet
et les interactions adverses prennent du temps. Le scan complet révèle aussi
que la formule actuelle peut choisir des objectifs moins productifs ; il ne
corrige pas ses estimations de trajet, le morcellement des engagements ou les
réservations qui découragent une aide utile.

Données comparées et empreintes : [EVALUATION.json](EVALUATION.json).
Traces intrusives dans `work/allocator-v11/audit/` à la racine de la conversation.
Aucune soumission ni test serveur de cette variante n'a été effectué.
