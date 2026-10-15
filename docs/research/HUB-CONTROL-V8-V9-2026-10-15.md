# Corners : objectif central puis défense à portée de sort

`wolves-hub-control-v8` corrige le détour initial vers les élans, mais ne gagne que 6/10. L'ablation suivante `wolves-hub-v9` ajoute seulement la préemption des ennemis visibles à portée de sort autour du hub et gagne 9/10. Elle reste insuffisante contre le contrôle à poursuite bornée côté A. Aucun bot n'est promu ni envoyé au serveur dans cette expérience.

## Sources figées et protocole

Les cinq adversaires, les deux côtés et la carte corners sont identiques entre les matrices. Les parties sont complètes, sans retouche du candidat pendant les tests. Les trois matrices ont `inputs_stable=true`.

| Variante | SHA256 des sources | SHA256 du WASM |
| --- | --- | --- |
| v7, base intacte | `a87e954a251903f19c48422b102d4168b5e49755d4a44d1cfdf1778aaaea6690` | `73d04af37eea91708baf26755b281d576ec5de59139ee9c6dfefd92e77cc9a2d` |
| hub-control-v8 | `88e16c03c502390ce7fcb1e8b70f524ed345bdc7473479aef1ec86cd99a72851` | `b33a8235e22b37f037afacc6e7079d08791a57866722fa874f434a64ef9c8088` |
| hub-v9 | `4eecfbbfa003cd538b8cc045d52de62d75a1eaac2a286eb969fcc771a79cd74b` | `9354fe168bee47cfd36148ad5bf9844f13e9ac094999f78e0329431615cdd236` |

Matrices : v7 `20261015T082954866780Z`, v8 `20261015T083418813430Z`, v9 `20261015T085328068570Z`. Leurs résultats identifient aussi les sources, binaires, SDK, cartes et adversaires. v7 et la release `hidden-wolves` restent intacts.

## Première ablation : réserver les objectifs du hub

v8 marque les groupes sans or, de 48 gemmes ou plus, dont au moins un membre est à six cases ou moins d'un même autel partagé par au moins deux groupes. L'allocateur de la formation choisit d'abord le meilleur de ces groupes, avec son score ordinaire. Il retombe sur l'allocateur général si tous sont réservés, inaccessibles, encore loin de leur réapparition, ou exposés pour un travailleur isolé. Aucun poids arbitraire ni comportement de combat n'est ajouté.

La lecture de v7 contre leashed prouvait le problème initial : côté A, première attaque sur les élans `(25,59)` au tour 20, capture52, dépôt85 ; l'adversaire capture déjà les quatre groupes centraux aux tours 30/39/47/54 et dépose dès 34. v7 gagne pourtant les combats 10 kills contre 3, sans gemme perdue, et perd 480:1008 avec seulement6 captures contre 21. Côté B, le même détour retarde la première capture à 88 et le dépôt à 117.

v8 corrige réellement cette ouverture : premier dégât central au tour 14, cinq champions au centre au tour 20. Ce changement seul ne suffit pas. Contre leashed A, la formation recule dès les tours 24–30 et n'obtient sa première capture qu'à 208. Côté B, elle capture aux tours 39/53/54 puis retourne vers les élans entre60 et80 pendant les réapparitions. Les deux parties restent perdues. Ce résultat négatif est conservé sans retuning contre leashed.

## Preuve micro : mêmes champions, décisions différentes

Les actions ci-dessous sont décodées à chaque microétape avec le moteur officiel installé, et non déduites d'images. Le contrôle leashed utilise les mêmes cinq champions que notre formation. Ses priorités internes sont Ryth, Ren, Prism, Stellar, Tavi ; notre ordre reste Ryth, Stellar, Prism, Ren, Tavi. Les règles alternent les équipes et appliquent les priorités seulement à l'intérieur de chaque équipe : aucune supériorité globale de priorité n'est supposée.

Dans le replay v8 côté B :

1. Au tour 24, notre Ryth id5 attaque deux fois le camp7 et Tavi id9 l'attaque également. Pendant ce tour, Ren adverse id3 inflige125 à notre Ren id8, puis Prism et Tavi adverses le frappent. Notre Ren tombe à 530 PV.
2. Au tour 25, notre Ryth frappe encore le camp7. L'adversaire concentre Ryth100, Prism80+35 et Tavi220+35 sur notre Ren, qui finit à 60 PV. Notre Tavi dépense son contrôle220 sur le camp7, pas sur le groupe adverse.
3. Au tour 26, notre Ren meurt après les attaques de Ren puis Tavi adverses. Notre Ryth et Tavi continuent d'attaquer le camp1. Aux tours 27–28, Ryth poursuit encore ce camp. Ce n'est donc pas seulement un défaut de ralliement : des actions disponibles sont consommées par le farm pendant un affrontement visible.

`play_turn()` n'appelait normalement `fight(...,true)` avant le farm que lorsque `danger()` annonçait des dégâts de base. Un adversaire à quatre cases, dans la portée des sorts mais hors de portée de base, pouvait ainsi être ignoré. `fight()` savait déjà lancer ces sorts et choisir un ennemi à quatre cases ; l'appel était simplement absent dans cette situation.

## Deuxième ablation : préempter le farm, sans poursuivre

v9 est une copie exacte de v8 plus une seule règle : lorsque le champion est à huit cases ou moins d'un groupe du hub et qu'un ennemi visible du snapshot est à quatre cases ou moins, les branches attente, capture et farm peuvent appeler le combat ennemi même si le danger de base est nul. Le test utilise les positions déjà stockées, sans requête de vision supplémentaire pour détecter cette situation. Le combat appelé conserve ses requêtes et sa logique existantes.

La nouvelle décision se trouve après la logique de dépôt ; elle ne passe donc pas devant un dépôt gagnant. Elle n'ajoute aucun déplacement d'approche, aucune poursuite, aucun nouvel ordre de priorité ni protocole de focus. Les retraits déjà présents restent inchangés.

La trace confirme une action différente : côté B au tour 26, Tavi lance son contrôle220 sur le Ren ennemi id3, puis l'attaque, au lieu du contrôle220 gaspillé sur le camp7 au tour 25 en v8. Sur les tours 20–30, les dégâts de farm passent de 1180 à 480 ; les dégâts infligés aux champions passent de 2260 à 2195. Le gain ne doit donc pas être présenté comme une simple hausse des dégâts initiaux : c'est le choix et le moment des actions qui changent.

## Résultats et limites

Scores du candidat, puis de l'adversaire ; chaque cellule contient côté A puis côté B.

| Adversaire | v7 | v8 | v9 |
| --- | --- | --- | --- |
| V2 | 1008:480 ; 1092:336 | 1008:384 ; 1044:192 | 1030:720 ; 1044:0 |
| Burst caster | 1080:216 ; 1032:996 | 706:1030 ; 888:1024 | 1032:480 ; 1008:746 |
| Burst sustain | 1030:192 ; 1044:192 | 1008:336 ; 1008:948 | 1008:0 ; 1008:166 |
| Scouted | 1008:372 ; 1032:192 | 1030:468 ; 1032:48 | 1056:288 ; 1044:96 |
| Leashed | 480:1008 ; 288:1008 | 528:1008 ; 264:1008 | 624:1008 ; 1008:768 |
| Victoires | 8/10 | 6/10 | 9/10 |

Les10 parties v9 passent le vérificateur : aucune faute moteur, exception interceptée ni stagnation0:0. Le décodage officiel des 10 replays observe zéro `FuelExhausted` et zéro rollover chez v9. Les4 replays v8 leashed/caster inspectés ont également zéro de ces événements. Cela ne mesure pas la marge de fuel disponible.

Leashed A reste perdu : v9 réalise15 captures contre 21, perd144 gemmes et subit13 morts. Côté B, la victoire arrive tard, après une première capture seulement au tour 183. Contre caster B, la victoire coûte encore59 morts et286 gemmes perdues. La préemption est utile mais ne constitue donc pas une solution complète de survie ou de contrôle continu.

Le prédicat du hub a été vérifié sur les neuf géométries officielles : seule corners est positive, autour de l'autel `(35,34)`. Les deux groupes originaux y deviennent quatre groupes avec la symétrie. Les huit autres cartes ne prennent pas ces décisions de formation ou de préemption. Cela borne la portée fonctionnelle ; une future combinaison doit néanmoins repasser la matrice globale, car le budget d'exécution et les autres modules peuvent interagir.

Preuves locales : matrices sous `replays/benchmarks/`, décodages sous `replays/review-hub-control-v8/`, détails des microactions et contrôle des neuf géométries sous `work/hub-v8-micro/` dans le workspace parent. Les résumés de benchmark et de décodage sont copiés dans `docs/research/benchmarks/`.

La prochaine hypothèse macro, distincte et non testée ici, est de garder la formation hors des cases de spawn près des cycles pendant leur cooldown au lieu de lancer un détour vers les élans. Les résultats actuels ne prouvent aucune victoire contre les sources privées des leaders.
