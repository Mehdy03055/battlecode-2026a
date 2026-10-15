# Expanse : pourquoi notre économie v1 décroche

Analyse du 15 octobre 2026, source soumise `a43dd761908a71514731fff2e00e9576b7d20dcc`. Ces trois matchs serveur se jouent avec notre équipe en A. Leurs événements sont lus hors réseau par le moteur et les décodeurs du visualiseur officiel `cambc 2.1.6` ; scores, durée, conservation des gemmes et KDA concordent avec les archives validées. Aucun accès au code privé adverse.

**Le problème principal est la production de ressources, avant le dépôt.** Contre Mite et Univardisty, personne ne meurt : ils capturent plus vite et réinvestissent davantage. Nos sacs finaux expliquent une partie de l'écart, mais les vider immédiatement ne suffirait pas à atteindre 1000.

| Replay | Fin | Dépôts A/B | Captures A/B | Gemmes acquises A/B | Sacs A/B | Gemmes perdues A/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Univardisty](https://2026a.battlecode.co.uk/game/visualiser/0dc8ce92-9708-48ff-a18a-873a0e6fbaf8) | 352 | 654 / 1016 | 16 / 23 | 724 / 1064 | 70 / 48 | 0 / 0 |
| [Mite](https://2026a.battlecode.co.uk/game/visualiser/6374c6d3-2174-461b-a7ed-c142bed81e40) | 373 | 702 / 1016 | 18 / 29 | 794 / 1016 | 92 / 0 | 0 / 0 |
| [hello](https://2026a.battlecode.co.uk/game/visualiser/9f92fc9b-b6d1-466b-9a95-b9cae7874827) | 362 | 536 / 1010 | 14 / 25 | 654 / 1010 | 22 / 0 | 96 / 0 |

Dans hello, Cassi/Issac subissent un décès lié, compté comme deux morts de corps, et transfèrent 96 gemmes. Ce match mélange donc retard économique et combat. Mite et Univardisty permettent mieux d'isoler la cadence.

## 1. Le nombre et la valeur des captures expliquent le déficit

Chaque petit groupe de deux gem clusters vaut 48 gemmes sans or. Un loup isolé vaut 22 gemmes et 90 or. Le groupe local d'un elk et trois gem clusters vaut 108 gemmes et 160 or. L'elk isolé vaut 36 gemmes et 160 or. Les identifiants ci-dessous sont ceux des groupes **runtime** du replay, après expansion de la symétrie ; ils sont lus avec les exports publics du moteur et ne sont pas déduits des indices du map editor.

Contre Univardisty, nous prenons **11 petits groupes de gemmes, quatre loups et un groupe à 108** : `11×48 + 4×22 + 108 = 724`. Eux prennent **11 petits groupes, huit loups, trois groupes à 108 et un elk isolé** : `11×48 + 8×22 + 3×108 + 36 = 1064`. Les deux équipes ont exactement autant de captures des petits groupes. L'écart de 340 vient de **quatre loups supplémentaires (+88), deux groupes à 108 supplémentaires (+216) et un elk isolé (+36)**.

Contre Mite, nous prenons **12 petits groupes, cinq loups et un groupe à 108** : 794. Mite prend **14 petits groupes, quatorze loups et un elk isolé** : 1016. Leur avantage de 222 se décompose en `+96 +198 −72`. Ils gagnent sans capturer un seul groupe à 108 : il existe donc au moins deux économies victorieuses observées, gros groupes chez Univardisty, rotation de petits camps chez Mite. Copier une liste de champions ou forcer les gros groupes ne suffit pas.

Le déficit de score final contre Univardisty est exactement **340 de production +22 de différence de sacs =362**. Contre Mite : **222 de production +92 de sacs =314**. Le dépôt reste un axe utile, mais ne comble pas le déficit de collecte.

## 2. L'avance précoce au score masque le décrochage

Nos actions sont identiques contre Mite et Univardisty jusqu'au premier ensemble de captures, puis restent très proches malgré leurs politiques différentes.

| Tour | Nos captures / acquises / déposées | Univardisty : captures / acquises / déposées | Mite : captures / acquises / déposées |
| --- | --- | --- | --- |
| 100 | 4 / 166 / 166 | 5 / 188 / 116 | 7 / 258 / 70 |
| 150 | 7 / 284 / 262 | 9 / 388 / 320 | 10 / 350 / 236 |
| 200 | 8 / 332 / 332 | 12 / 506 / 412 | 15 / 512 / 350 |
| 250 | 9 / 380 / 380 | 16 / 706 / 412 | 18 / 630 / 538 |
| 300 | 13 / 606 / 606 | 19 / 812 / 790 | 24 / 854 / 678 |

Au tour 100, nous menons Mite **166–70** au score, mais ils ont déjà acquis **258 contre 166** et gagné **270 or contre 90**. Leur sac retarde l'affichage du gain. Entre les tours 150 et 250, nous ne gagnons que **deux captures**, contre sept chez Univardisty et huit chez Mite. C'est la fenêtre prioritaire à corriger.

## 3. Des trajets longs et des attaques sans récompense immobilisent deux rôles

Notre ouverture répartit Cassi sur les gemmes `(11–12,18)`, Issac sur `(25–26,4)`, Stellar sur `(5–6,35)` et Tavi sur le loup `(5,12)`. Ces choix produisent les premières captures aux tours 45, 48, 51 et 35. Le loup de Tavi reçoit ses premiers dégâts au tour 8, meurt au 26 et est capturé au 35.

Univardisty concentre d'abord Issac, Vendetta et Varg sur le loup miroir `(74,67)` : dégâts aux tours 10–18, capture 24. Mite y fait contribuer Issac, Cassi et Varg : dégâts 8–18, capture 25. Pour les gemmes miroir `(67–68,61)`, Univardisty attaque 14–27 puis capture 33 ; Mite attaque 15–24 puis capture 30. Nos premiers retards n'impliquent donc pas une attente à l'autel : ils existent déjà entre première attaque, élimination et capture.

Le cas le plus coûteux est notre groupe 7, près de `(8–9,58–60)`, valant 108. Contre Mite comme Univardisty, **Tavi commence au tour 80 mais la capture n'arrive qu'au 263**. Ses attaques se répartissent sur 80–102, 187–192 et 253–255. Stellar contribue sur 105–119. Entre ces passages, ils partent ailleurs ou rappellent. Le groupe reçoit au total ses 3900 dégâts nécessaires avant la première capture ; ce sont la fragmentation et le délai de conversion qui posent problème, pas une récompense inexistante.

Univardisty attaque son groupe miroir 6 aux tours **89–120**, avec Varg et Vendetta, puis capture au **126** ; nouvelles captures du même groupe aux tours **231 et 331**. À première attaque presque contemporaine, leur première récompense arrive **137 tours avant la nôtre**, puis ils répètent le cycle.

Notre Stellar, après sa première récompense au tour 51, **n'en reçoit aucune autre avant le tour 263**. Il attaque un groupe voisin à partir de 98, rappelle à 121, traverse jusqu'à la région `(66,10–16)` et rappelle encore à 217 ; il finit par prendre le loup de départ au 263. Contre Univardisty, il effectue **245 déplacements ordinaires en 352 tours**, pour seulement **70 tours avec dégâts aux camps**. Contre Mite : **263 déplacements en 373 tours**, toujours 70 tours avec dégâts. Les téléportations de rappel sont exclues de ces comptes.

Contre les deux adversaires sans morts, **4542 dégâts de notre équipe vont à des groupes que nous ne capturons jamais avant la fin** : 2812 sur le groupe 9 et 1730 sur un autre groupe éloigné. Cela représente 16,5 % des dégâts aux camps contre Univardisty et 15,6 % contre Mite. Ce n'est pas automatiquement du dommage « perdu » : des monstres restent affaiblis et la partie peut finir avant le retour. Mais ces dégâts ne financent aucune de nos récompenses dans les replays observés.

## 4. Les achats révèlent les rôles, pas un problème universel d'or oublié

| Champion | Nos gains de gemmes contre Univardisty | Or gagné / restant | Rappels | Achat observé |
| --- | ---: | ---: | --- | --- |
| Cassi | 288 | 0 / 0 | Aucun | Aucun |
| Issac | 192 | 0 / 0 | Aucun | Aucun |
| Stellar | 70 | 90 / 90 | 121, 217, 349 | Aucun avant la fin au 352 |
| Tavi | 174 | 448 / 28 | 104, 194, 316 | 35, 141, 263, 346 |

Cassi et Issac tournent sur des gem clusters sans or : l'absence d'objet ne provient pas d'un oubli de dépenser un stock. Mais leur puissance reste celle de départ. Tavi concentre **448 des 538 or gagnés**, dont le bonus Treasure ; Stellar ne gagne ses 90 or qu'au tour 263, puis son rappel 349 ne peut même pas finir avant la victoire adverse au 352. Contre Mite, la partie dure assez longtemps pour que Stellar achète trois Power Focus au tour 354. Ce gain très tardif ne contribue presque pas à l'économie qui a précédé.

Mite distribue ses revenus autrement : **Issac 790 or, Varg 540, Stellar 90, Cassi zéro**. Issac rappelle au 73 avec **580/900 PV** et achète au 78 **Jungle Strength complet + une Power Strength** ; il rappelle encore au 134, 239 et 297, puis achète aux tours 139, 244 et 302. Varg rappelle aux tours 165, 250, 330 avec environ 780, 888 et 902 PV ; son premier achat au 170 complète également Jungle Strength. Ces rappels interviennent bien avant une urgence vitale. L'association achat→meilleure cadence est visible ; le replay seul ne permet pas d'isoler ce que produisent objets, cibles et micro.

Univardisty fournit une autre comparaison : Varg obtient Power Strength et trois Durability Health au tour 126, puis complète Durability au 231 ; Vendetta achète aux tours 117, 158, 242, 285. Au total, ils gagnent **1360 or et en gardent 290**, contre nos **538 et 118**. Mite gagne **1420 et garde 180**, contre nos **646 et 16**. Forcer simplement une dépense plus rapide de nos stocks ne produit pas les 774–822 or manquants : il faut d'abord générer plus de revenus et les attribuer aux champions qui les convertiront en captures.

La spécialisation reste pertinente : la Cassi de Mite finit aussi sans or, leur Stellar garde 90 sans achat. Tous les champions n'ont pas besoin du même parcours de boutique.

## 5. Le cas hello contrôle l'effet de composition

hello choisit **exactement nos trois choix : Cassi & Issac, Stellar, Tavi**. Ils prennent 25 camps contre 14 et gagnent 1010–536. Leur Issac alterne gemmes et loup, rappelle aux tours 79/159/230/297 et achète au retour ; Tavi tourne sur des loups et gemmes avec Jungle Strength puis Monster/Power. Leur Stellar traverse aussi loin et ne commence à endommager un camp qu'au tour 101 ; le supprimer de toute comparaison au seul motif du trajet serait donc simpliste. Il capture notamment nos gemmes locales aux tours 118 et 190 et participe à une élimination liée qui transfère 96 gemmes.

La comparaison de micro donne néanmoins une mesure exploitable. Notre Issac n'effectue **aucun tour avec à la fois déplacement ordinaire et dégâts à un camp**, dans les trois matchs. Chez Univardisty, Issac le fait 20 fois, Vendetta 23 et Varg 13 ; chez Mite, Issac 22 fois et Varg 21. Les règles autorisent des combinaisons aux mêlées. Il faut tester l'ordre déplacement/attaque/reset et le choix du pas après l'attaque ; ces comptes ne prouvent pas à eux seuls quelle ligne de code adverse les réalise.

### Contrôle local de la modification melee-v2

Une comparaison supplémentaire porte sur quatre matchs locaux Expanse de la v1 (`20261014T234659756017Z`) et les quatre correspondants de `wolves-melee-v2` (`20261015T035317164068Z`), face aux mêmes empreintes adverses. Le changement évite un premier calcul de combat lorsque le camp est hors de portée. Il ne faut pas assimiler son gain de durée à la généralisation du déplacement suivi d'attaque : **Issac ne passe de zéro à un tour combiné que dans un des quatre matchs**, au tour 342 contre le caster en A. Les trois autres restent à zéro.

| Adversaire local et côté | Durée v1 → melee-v2 | Tours Issac avec pas + dégâts camp v1 → melee-v2 |
| --- | --- | --- |
| burst-caster-v1, A | 517 → 463 | 0 → 1 |
| burst-caster-v1, B | 484 → 484 | 0 → 0 |
| burst-opponent, A | 496 → 487 | 0 → 0 |
| burst-opponent, B | 525 → 525 | 0 → 0 |

Les huit replays ont uniquement des fins de tour champion `Yielded`, aucun `FuelExhausted` et aucun `Turn rollover`, selon les codes nommés du décodeur officiel. Une suspension moteur n'explique donc pas le gain observé dans ce contrôle. Une garde interne fondée sur le budget peut encore modifier les actions sans épuiser le moteur ; cela reste à isoler. Source melee-v2 : `3465fc219be3cdfc88fa769b9e66d6928c222834e791df79d384630cf369b13f`. Les compteurs et identités des adversaires sont conservés dans `analysis/economy-expanse/local-combos-v1-v2.json`. Ce contrôle local ne change pas le résultat serveur de la v1.

## Expériences prioritaires et critères de décision

| Hypothèse | Changement isolé à tester | Mesure quantitative attendue |
| --- | --- | --- |
| Notre coût d'objectif ignore trop souvent le temps jusqu'à **récompense complète**, la santé et le retour nécessaire. | Prévoir trajet, dégâts de tous les membres, soin/boutique et cinq tours de capture ; refuser une tentative solo qui implique un rappel avant achèvement sans renfort prévu. | Dépasser les deux captures de la v1 dans la fenêtre 150–250 et réduire les dégâts sur groupes jamais capturés. Comparer à la référence sans morts, pas seulement au starter. |
| La réservation par champion disperse les renforts et crée des longs voyages. | Affecter une capacité de combat au groupe et autoriser l'aide si elle raccourcit l'achèvement ; garder des rotations locales lorsque le groupe suivant reste hors de portée rentable. | Groupe 7 : rapprocher le délai première attaque→capture de la séquence adverse observée de 37 tours, au lieu de 183 ; maintenir ensuite plusieurs cycles. C'est un objectif d'expérience, pas une garantie. |
| Les revenus arrivent trop tard aux farmers qui en ont besoin. | Attribuer tôt un loup/or rentable à un combattant productif ; rappeler pour un achat complet lorsque son gain attendu dépasse trajet et canal, même sans PV critiques. | Premier achat utile avant la fin du deuxième cycle de farm ; suivre or et captures **après** l'achat. Ne pas rappeler Cassi uniquement pour acheter si elle n'a gagné aucun or. |
| Les actions compatibles des mêlées sont sous-utilisées. | Tester la séquence déplacement, attaque, reset et poursuite du nettoyage sur un cycle donné. | Mesurer tours combinant pas et dégâts, tours par groupe et récompense, sans accroître blessures/rappels. Les 20–23 tours combinés adverses donnent une référence observée. |
| Les dépôts trop fréquents réduisent le débit, mais des sacs trop longs retardent la victoire. | Comparer retour opportuniste et seuil de sac à trajets et captures identiques. | Suivre simultanément acquises et déposées : contre Univardisty, même une conversion instantanée plafonne notre v1 à 724 ; contre Mite à 794. Ne pas déclarer une correction économique sur le seul ratio de conversion. |

Pour être dans la course aux durées de ces replays, il faut produire puis sécuriser **1000 en environ 350–375 tours**, soit 2,7–2,9 dépôts par tour en moyenne. Notre v1 dépose 1,86 contre Univardisty et 1,88 contre Mite. Toute amélioration locale doit conserver son identité source, isoler son changement et être ensuite rejouée face aux équipes réelles ; ces neuf cartes déjà étudiées ne constituent pas une validation indépendante.

## Fichiers et limites de mesure

Les archives validées et leurs empreintes sont dans `outputs/battlecode-server-v1/analysis/validated/`, à côté du dépôt dans cette conversation. L'extraction économique supplémentaire conserve les actions complètes, dégâts par camp et appartenance runtime des groupes dans `outputs/battlecode-server-v1/analysis/economy-expanse/`. [SERVEUR-V1.md](SERVEUR-V1.md) et [EVALUATION-LOCALE.md](EVALUATION-LOCALE.md) gardent la distinction entre ces échecs réels et les anciennes victoires locales.

Les snapshots par tour sont échantillonnés à la dernière frontière de phase ; les dates d'actions, dégâts, captures et achats viennent des sous-étapes du moteur. Un déplacement peut être une téléportation de rappel : les déplacements dits ordinaires ci-dessus ont une distance de Chebyshev d'au plus deux et excluent ces retours au spawn. Les compteurs de dégâts décrivent les coups causés directement par des champions ; ils ne révèlent pas leurs décisions internes. Aucun paramètre de politique privée n'est déduit comme un fait.
