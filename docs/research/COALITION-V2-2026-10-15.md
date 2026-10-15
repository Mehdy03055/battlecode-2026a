# Coalition persistante v2 — validation locale du 15 octobre 2026

## Version figée et périmètre

Le candidat est `bots/wolves-coalition-stable-v2`. La version soumise v1 reste inchangée. Aucun nouveau bot n'a été envoyé sur le serveur pendant cette expérience.

- SHA256 des sources : `62bc8d91abecd0681d0f97c677b950931350c5a4fb0a3b8ab432e3fa74c02723`.
- SHA256 du WASM compilé et injecté : `321fd017cbed0ac621c18266fd767cb151099b26f321f21b87e3d6f41739f899`.
- SDK `cambc.h` : `90f4242686f22305b28d76d4fa2297187931b3c974f96faf324199e93979203d`.
- CLI officiel : Cambridge Battlecode 2.1.6.
- Matrice54 : `replays/benchmarks/20261015T035306600553Z/results.json`, avec sources et binaires figés, SDK/CMake/cartes empreintés et `inputs_stable: true`.

Les adversaires `wolves-burst-opponent` et `wolves-burst-caster-v1` sont des programmes locaux indépendants, construits pour tester le focus, les contrôles et les soins. Ils ne sont pas les bots des équipes serveur. La release v1 a perdu les30 rencontres serveur analysées ; ce candidat v2 n'a encore aucun résultat serveur.

## Changement de comportement

Une formation conserve un objectif commun jusqu'à la fin du combat. Quand le groupe est vidé, elle élit un seul capturateur parmi les alliés visibles et disponibles, en choisissant celui qui est géométriquement le plus proche des cases du groupe. Le capturateur garde sa tâche ; les autres commencent ensemble le groupe suivant. Le porteur rejoint ensuite le dépôt selon les règles de banque existantes.

Le changement décisif consiste à comparer une vague locale en attente avec une expédition lointaine. Le coût estimé ajoute `max(0, respawn restant − trajet)` au lieu de rejeter tout groupe non encore revenu. Si cette vague est choisie, la formation attend à portée **hors des cases de spawn**, afin de ne pas retarder sa réapparition.

La coalition s'active seulement avec au plus six corps et lorsque la moitié au moins des groupes contiennent trois membres ou plus, des monstres infligeant des dégâts, au plus90 dégâts de base et au plus6000PV. Les cartes plus dispersées conservent le sélecteur solo et les réservations de v1. Cette règle utilise la structure publique des groupes ; aucun nom de carte n'est requis.

La nouvelle distance de formation bloque les camps visibles et mesure la plus courte approche vers un membre restant à portée d'attaque. Le sélecteur solo conserve celui de v1. Les caches des membres morts sont invalidés lorsqu'un retour du groupe est observé, ou lorsque sa fenêtre de réapparition mémorisée est passée hors vision.

## Protocole de huit octets

| Octet | Sens en formation |
| --- | --- |
| 0 | Groupe à combattre en commun, index+1 ; zéro signifie aucun objectif |
| 1 à6 | Groupe réservé pour capture par chacun des six rangs de champion, index+1 ; zéro signifie libre |
| 7 | Réservé, inutilisé dans la version stable |

Chaque mutation écrit un seul octet. Les rangs sont triés par identité de champion, identiques dans les instances d'une équipe. Les réservations des morts sont nettoyées. Le propriétaire libère sa capture lorsqu'il voit le groupe revenu/en réapparition, commence une banque ou une retraite, ou meurt. La tâche commune est remplacée après capture ou abandonnée après180 tours d'observation sans changement. Au-delà de six corps, le bot conserve le fonctionnement solo.

En mode solo, les huit octets retrouvent leur ancien sens : une réservation par champion. Les deux protocoles ne sont jamais mélangés sur une carte donnée.

Le sélecteur complet est exécuté à l'attribution d'une nouvelle tâche, pas à chaque tour de chaque membre. Les autres tours vérifient la tâche publique sous vision. Les gardes de fuel avant sélection, trajet et combat restent actives ; après coordination, un budget inférieur à18000 termine le tour.

## Résultats contrôlés

Neuf cartes officielles, deux côtés, trois adversaires, matchs complets :

| Adversaire | Victoires du candidat |
| --- | ---: |
| v1 soumise | 11/18 |
| Proxy sustain et contrôles | 10/18 |
| Proxy caster et contrôles | 12/18 |
| Total | 33/54 |

Les54 rencontres se terminent avec zéro faute moteur, zéro exception interceptée et zéro stagnation0:0. Les deux côtés ont été contrôlés dans les logs.

Contre les deux proxies, la v1 de référence gagne20/36 ; le candidat gagne22/36. Sur ces36 rencontres exactement appariées, deux défaites deviennent des victoires : rows côtéA contre sustain (`924:1023` devient `1056:638`) et monolith côtéB contre caster (`732:1018` devient `1032:894`). Aucune victoire de v1 ne devient une défaite dans cette comparaison. Cela constitue un gain local mesuré, pas une estimation statistique de force sur le serveur.

Le candidat garde des faiblesses importantes : collision, interlock et certains côtés de corners/lanes perdent encore contre les proxies. La coalition ne remplace pas une meilleure gestion des contrôles, du burst et des engagements.

## Cadence observée avec le visualiseur officiel

La matrice de mise au point `20261015T035147361420Z` teste le même SHA source avant sa copie vers le nom stable. Les replays ont été extraits offline avec `scripts/inspect_replay.mjs`.

Sur rows contre les deux proxies et le starter :

- première capture au30, puis60/61 et89/90 ;
-17 captures en519 ou545 tours ;
- plus grand intervalle entre deux captures :47 ou45 tours ;
- zéro mort dans ces six rencontres.

Avant l'ajout du coût d'attente, une rencontre comparable contenait un intervalle445→663, soit218 tours. Ce trou disparaît contre ces références.

Contre v1, rows côtéA gagne1056:858 en592 tours, avec18 captures et un intervalle maximal de69 tours. Le côtéB gagne1056:726 en675 tours, mais conserve un trou458→657 de199 tours, quatre morts et aucune gemme perdue. La revue complémentaire a identifié sa cause : après la capture458, les champions attaquent les monolithes18/19 entre499 et628 (environ5007 et14971 dégâts), ainsi que deux amas de gemmes, sans finir ce groupe. Cassi/Issac meurent au552, Varg au569 et les survivants rappellent. La tâche commune n'est remplacée qu'après son délai d'environ180 tours, puis des loups sont capturés au657. Il s'agit donc d'un engagement devenu trop difficile et insuffisamment réévalué après perte de puissance ; ce n'est pas une preuve d'un défaut du format des huit octets.

## Ablations non retenues

- Formation obligatoire sur expanse : le groupe perd trop de temps à partager de petites cibles ; le repli vers le comportement solo est conservé.
- Préférer Tavi comme capturateur avec au plus deux pas supplémentaires :8/12 contre9/12 pour le capturateur le plus proche ; non retenu.
- Retour boutique coordonné150/300or, un seul rappel à la fois via un ticket horodaté sur l'octet7 : `wolves-coalition-shop-v2` obtient13/16 contre15/16 pour la stable sur la même petite matrice. Les deux rencontres rows contre v1 régressent ; non retenu.

L'or inutilisé reste un axe réel : plusieurs victoires rows terminent avec1100 à2700or en poche. La variante de boutique a cependant un coût de déplacement et de disponibilité qui n'a pas encore été compensé par les achats.

## Limites de revue

Les réservations de capture ne portent pas d'horodatage global. Un propriétaire vivant et éloigné peut conserver sa réservation jusqu'à son retour, sa banque ou sa retraite. Le délai de180 tours de la tâche commune est mémorisé par chaque champion, pas par un coordinateur unique. La proximité du capturateur est géométrique, sans BFS individuel. Ces points doivent être surveillés dans les futurs replays, sans les confondre avec des défauts déjà reproduits. En revanche, le maintien d'une tâche de monolithe après morts/rappels a été reproduit dans le trou décrit ci-dessus : la formation doit pouvoir réévaluer sa capacité à terminer un engagement, sans retomber dans les changements de cible à chaque tour.

La validation supplémentaire contre anciennes références et starter, la revue finale, la préparation d'un bundle et toute éventuelle promotion ou soumission appartiennent à l'agent principal.
