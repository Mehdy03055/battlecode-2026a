# Pourquoi les équipes gagnent ou perdent — Battlecode UK 2026a

Observations du 15 octobre 2026, visualiseur officiel. Les classements et les bots évoluent : chaque conclusion concerne les replays liés, pas toutes les versions d'une équipe. Les replays ne contiennent pas les logs internes des adversaires. Une corrélation d'achats ou de composition ne prouve donc pas à elle seule la cause d'une victoire.

## 1. Rows : même composition, mêmes captures, le dépôt départage

[C*mbridge Battlechuds A contre Univardisty of Shingtonwash B](https://2026a.battlecode.co.uk/game/visualiser/22d301d1-4f07-4687-8ede-6fabbe22fc49).

Les deux équipes choisissent Cassi & Issac, Stellar, Tavi, Varg.

| Tour | Or A/B | Gemmes déposées A/B | Éliminations A/B | Camps A/B |
| --- | --- | --- | --- | --- |
| 100 | 810 / 540 | 66 / 0 | 0 / 0 | 3 / 2 |
| 200 | 1890 / 2160 | 330 / 264 | 0 / 0 | 7 / 8 |
| 404, fin | 4320 / 4320 | 1056 / 990 | 0 / 0 | 16 / 16 |

À la fin, Cassi de B porte encore **66 gemmes**. A n'en porte plus. L'écart de score est exactement 66. B a même plus de captures et d'or au tour 200 mais est déjà derrière au score.

**Constat solide :** ni le nombre d'éliminations, ni le choix des champions, ni le total final de camps n'expliquent l'écart. La conversion des ressources en dépôts explique l'écart observé. Le replay montre de gros dépôts de 132 au tour 162 pour B et 382 pour A ; cela ne signifie pas qu'attendre 132 soit toujours optimal.

**Conséquence pour notre bot :** déposer immédiatement quand son sac permet de franchir 1000 ; saisir un autel proche même avec un petit sac ; comparer le coût du détour à celui de la prochaine capture. Vérifier les deux côtés de la carte et la circulation des alliés.

## 2. Packs : le combat peut ouvrir une avance économique

[Mite A contre l'équipe aux hiéroglyphes B](https://2026a.battlecode.co.uk/game/visualiser/c132aee6-fa58-456a-9cf8-8b30ec29827f).

Mite : Varg, Stellar, Cassi & Issac. B : Varg, Vendetta, Cassi & Issac.

| Tour | Or A/B | Gemmes déposées A/B | Éliminations A/B | Camps A/B |
| --- | --- | --- | --- | --- |
| 40 | 180 / 180 | 44 / 44 | 0 / 0 | 1 / 1 |
| 60 | 280 / 180 | 44 / 44 | 2 / 0 | 1 / 1 |
| 97 | 600 / 360 | 140 / 88 | 2 / 0 | 4 / 2 |
| 409, fin | 3280 / 1260 | 1012 / 308 | 7 / 0 | 23 / 7 |

Les premières éliminations précèdent la divergence des captures : les highlights situent les combats aux tours 46–53 et 54–56. Au tour 97, Varg de Mite a Durability Strength + Jungle Strength + une Bruiser Health ; Stellar a Jungle Focus + une Durability Focus. Varg de B a Monster Strength et garde 200 or non dépensés.

**Constat solide :** l'ouverture économique est égale avant les premiers combats ; Mite prend ensuite une avance en camps qui continue de croître.

**Hypothèse à tester :** contrôle/stun, dégâts de zone et résistance aux camps permettent de rester actif et de convertir un combat en ressources. Le seul choix Stellar/Vendetta ne permet pas d'isoler cet effet ; les déplacements et achats diffèrent aussi. L'or non dépensé peut signaler un retard de retour à la boutique, mais le stock isolé ne prouve pas une erreur.

**Conséquence :** évaluer le combat par les ressources qu'il débloque. Tester Jungle contre Monster à composition et navigation identiques. Achever cinq shards d'une famille pour obtenir le passif ; ne pas compter sur un passif encore incomplet.

## 3. Lanes : davantage d'éliminations n'assure pas la victoire

[Mite A contre la même équipe B](https://2026a.battlecode.co.uk/game/visualiser/46d12762-ddb2-4cd1-bf4b-a7cb3f188f9f).

Mite : Varg, Stellar, Cassi & Issac, Tavi, Ren. B : Varg, Vendetta, Cassi & Issac, Ryth, Ren.

| Tour | Or A/B | Gemmes déposées A/B | Éliminations A/B | Camps A/B |
| --- | --- | --- | --- | --- |
| 100 | 210 / 430 | 204 / 186 | 1 / 0 | 7 / 10 |
| 200 | 690 / 950 | 430 / 422 | 2 / 0 | 20 / 22 |
| 300 | 960 / 1470 | 734 / 786 | 2 / 0 | 32 / 35 |
| 380, fin | 1490 / 1770 | 890 / 1008 | 3 / 1 | 40 / 43 |

**Constat solide :** B mène en captures et en or dès le tour 100, avant de dépasser Mite au score. Mite conserve l'avantage en éliminations mais perd. Son avance en dépôts au tour 100 est trompeuse si l'on ignore le débit de ressources adverse.

**Conséquence :** mesurer simultanément captures, or, sacs portés et dépôts ; éviter un objectif « maximiser les kills ». Les détours et interruptions de farm doivent être justifiés par un gain de score attendu.

## 4. Elkring : hello gagne les combats mais perd la course

[lETHal A contre hello B](https://2026a.battlecode.co.uk/game/visualiser/0e2be217-081f-460e-8858-9262d06a7527).

A : Stellar, Tavi, Cassi & Issac, Prism, Willow. B : Cassi & Issac, Tavi, Varg, Stellar, Ren. hello adapte sa composition selon la carte : sur lanes, une autre partie observée utilisait Cassi & Issac, Stellar, Ryth, Ren, Prism.

| Tour | Or A/B | Gemmes déposées A/B | Éliminations A/B | Camps A/B |
| --- | --- | --- | --- | --- |
| 99 | 780 / 780 | 108 / 144 | 0 / 0 | 4 / 4 |
| 200 | 1560 / 2000 | 252 / 252 | 0 / 1 | 8 / 10 |
| 300 | 2730 / 3075 | 468 / 396 | 0 / 3 | 14 / 15 |
| 545, fin | 5610 / 5225 | 1008 / 792 | 3 / 7 | 28 / 25 |

Au tour 300, hello porte 144 gemmes : Issac 36, Varg 36, Ren 72. lETHal porte 36. hello a alors plus d'or et de captures, mais moins de dépôts. À la fin, hello porte encore 108 gemmes : Cassi 36, Ren 72 ; lETHal n'en porte plus. Ces 108 représentent la moitié de l'écart final de 216 ; l'autre moitié ne doit pas être attribuée au dépôt sans vérifier les récompenses et pertes.

**Constat solide :** l'avance de hello en combats et en économie à mi-partie n'est pas convertie en victoire. lETHal dépasse aussi hello en captures dans la seconde moitié. Le choix de Willow n'établit pas à lui seul que le soin cause cette victoire.

**Conséquence :** suivre la conversion collecte→dépôt et la cadence des captures. Privilégier un retour rentable, conserver la sécurité du porteur et éviter de prolonger un combat quand le score gagné par un dépôt vaut plus.

## 5. Corners : même draft, trois morts précèdent la domination

[C*mbridge Battlechuds A contre Univardisty of Shingtonwash B](https://2026a.battlecode.co.uk/game/visualiser/ffcc5a82-1d4e-4e1f-a46c-2cd511d8817e).

Les deux équipes : Ryth, Stellar, Prism, Ren, Tavi. Le visualiseur situe un combat aux tours 27–56, avec trois éliminations obtenues par B et des contrôles suivis d'attaques. Cela mérite une analyse du ciblage et de l'ordre d'action ; le résumé automatique du highlight ne décrit pas le code.

| Tour | Or A/B | Gemmes déposées A/B | Éliminations A/B | Camps A/B |
| --- | --- | --- | --- | --- |
| 60 | 0 / 240 | 144 / 0 | 0 / 3 | 3 / 1 |
| 100 | 0 / 240 | 144 / 118 | 0 / 3 | 3 / 3 |
| 200 | 0 / 620 | 144 / 450 | 0 / 7 | 3 / 11 |
| 419, fin | 300 / 1060 | 180 / 1044 | 1 / 12 | 5 / 24 |

Au tour 35, les champions visibles convergent dans le passage central. Stellar de B rappelle à 170/750 PV, pendant que Ryth reste à 1060/1200, Prism à 620/700, Ren à 840/900, Tavi à 495/750. Leurs priorités sont respectivement 10, 9, 8, 7, 6 selon l'ordre Ryth, Stellar, Prism, Ren, Tavi.

**Constat solide :** A a sécurisé un premier score supérieur avant la domination de B. Le même draft ne donne pas la même résistance aux combats ; l'absence de nouveaux camps pour A entre les tours 60 et 200 coïncide avec les éliminations. À la fin, le nombre de morts d'A totalise 12 corps contre une mort de B.

**Hypothèse à tester :** l'enchaînement des contrôles, les attaques concentrées et le retrait du mage blessé maintiennent les autres unités actives. La priorité observée est simplement l'ordre du draft ; elle ne prouve pas une adaptation dynamique. Les premiers combats arrivent avant un équipement significatif, donc les achats ne suffisent pas à expliquer cette ouverture.

**Conséquence :** vérifier qu'une retraite rejoint une zone sûre avant recall, éviter une dispersion qui offre des unités isolées, et mesurer ce qu'un combat fait perdre en tours de farm. Un early score élevé peut être insuffisant si toute l'équipe est ensuite immobilisée ou éliminée.

## Comment traduire ces observations en expériences

1. **Robustesse d'abord.** Un calcul de sélection trop coûteux laissait notre bot presque sans budget pour agir sur lanes/expanse. Cache des données fixes, réserve de budget et nouvelle lecture des occupants après un déplacement qui révèle un obstacle. Contrôler séparément fautes moteur et exceptions capturées : zéro faute moteur peut masquer des erreurs locales.
2. **Dépôts.** Comparer seuil fixe, dépôt opportuniste près d'un autel et dépôt immédiat gagnant. Mesurer score par tour, taux de conversion et gemmes encore portées à la fin.
3. **Achats.** Comparer Power/Monster à Jungle + Durability, avec cinq shards complets pour chaque passif. Mesurer dégâts reçus des camps, morts et cadence. Les copies du même emblème n'ajoutent pas de passif.
4. **Draft.** Comparer les compositions sur les neuf cartes, en A et B, avec exactement le même moteur de décisions. Les variantes locales sont nos propres bots ; elles ne reproduisent pas le code privé des équipes observées.
5. **Validation externe.** Les matchs contre le starter servent aux régressions. Seuls des matchs contre les versions réelles des meilleures équipes pourront établir que notre bot rivalise avec elles. Aucun résultat local ne démontre une victoire globale.

## Autres replays collectés pour approfondissement

Les liens ci-dessous ont servi au repérage ; leur analyse causale n'est pas aussi détaillée que les quatre cas ci-dessus.

- [hello gagne sur lanes, 1016 contre 968 en 363 tours](https://2026a.battlecode.co.uk/game/visualiser/eff0437f-b4e9-468d-8d62-60064f41ac1c).
- [hello gagne sur monolith, 1054 contre 556 en 459 tours](https://2026a.battlecode.co.uk/game/visualiser/fdecc4f7-c086-45d4-a374-70299263731a).
- [Univardisty perd sur expanse, 976 contre 1024](https://2026a.battlecode.co.uk/game/visualiser/f48371c9-1dc1-43ea-8729-ee5a250620e4).
- [Univardisty gagne sur corners, 1044 contre 180](https://2026a.battlecode.co.uk/game/visualiser/ffcc5a82-1d4e-4e1f-a46c-2cd511d8817e).
- [Mite gagne sur corners, 1012 contre 262](https://2026a.battlecode.co.uk/game/visualiser/32f50f81-ca5b-4a5f-a1b3-31f3fb619694).
- [Mite perd sur rows, 990 contre 1056](https://2026a.battlecode.co.uk/game/visualiser/f8327f13-05d8-4853-9508-e5ed63ba05ac).
