# Évaluation locale — ce que les résultats démontrent

Analyse du 15 octobre 2026. Chaque résultat désigne une version figée de `hidden-wolves`, avec `cambc 2.1.6`, les neuf cartes officielles et les deux côtés A/B. Les variantes adverses sont nos bots locaux ; elles ne reproduisent pas le code privé des équipes du classement.

## Résultat réel après ces tests : v1 à 0/30 sur le serveur

La version issue des tests ci-dessous, commit `a43dd761908a71514731fff2e00e9576b7d20dcc`, a ensuite perdu les trente défis contre hello, Mite et Univardisty of Shingtonwash. Les neuf cartes sont couvertes face à chaque équipe ; collision est rejouée, soit 27 couples adversaire/carte distincts. Les trente replays placent notre bot en A. [SERVEUR-V1.md](SERVEUR-V1.md) conserve les résultats, les liens et les causes observées.

**Les 69/72 victoires locales ne validaient pas la force face aux meilleures équipes.** Elles restent des preuves d'exécution et des régressions utiles contre des adversaires identifiés. Sur le serveur, rows montre une première capture au tour 135 contre 31 avec des farmers dispersés ; expanse montre un déficit de collecte sans aucune mort ; collision et corners exposent de lourdes pertes en combat. Ces cas conduisent à revoir coordination, coût des trajets et estimation de menace, puis à refaire une validation réelle. Les modifications ultérieures à la v1 n'héritent d'aucun de ces résultats.

La provenance exacte de la soumission et des trente archives figure dans [VALIDATION.md](../VALIDATION.md). Les sources SHA-256 de la v1 sont bien celles de la série de 72 ci-dessous ; le ZIP soumis porte le SHA-256 `7b691608530eb10c38818d65ebbdd460995071520533c8a2c5bd0565d426cc34`.

## Historique local : navigation intégrée, série de 72 matchs

La série **`20261014T233054680274Z`** gagne **69/72 matchs**, dont **18/18 contre le starter officiel** et **51/54 contre les trois références figées**. Toutes les victoires atteignent au moins 1000 dépôts. Aucun match n'arrive au plafond de 2000 tours, aucun score du candidat n'est nul, aucune faute moteur ni exception capturée n'est enregistrée. Les anciennes pannes de dépôt sont corrigées dans ces scénarios ; ce n'est pas une preuve de supériorité sur les équipes du serveur.

| Adversaire | Victoires | Médiane des tours des victoires |
| --- | ---: | ---: |
| starter-cpp officiel | 18/18 | 506,5 |
| wolves-economy | 18/18 | 507,5 |
| wolves-leader | 16/18 | 540 |
| wolves-meta | 17/18 | 463 |
| Trois références, sans starter | **51/54** | **503** |

Sur les 72 matchs, le candidat gagne 35/36 en A et 34/36 en B. Sur les seules références, 26/27 en A et 25/27 en B. Les matchs durent de 359 à 792 tours. Les neuf cartes et les empreintes des trois adversaires sont identiques à celles de l'étape historique ; la médiane des victoires à 1000 contre ces références passe de 619 à 503 tours.

| Carte | A, quatre adversaires | B, quatre adversaires | Total |
| --- | ---: | ---: | ---: |
| collision | 3/4 | 4/4 | 7/8 |
| corners | 4/4 | 4/4 | 8/8 |
| elkring | 4/4 | 4/4 | 8/8 |
| expanse | 4/4 | 3/4 | 7/8 |
| interlock | 4/4 | 4/4 | 8/8 |
| lanes | 4/4 | 3/4 | 7/8 |
| monolith | 4/4 | 4/4 | 8/8 |
| packs | 4/4 | 4/4 | 8/8 |
| rows | 4/4 | 4/4 | 8/8 |

### Les trois défaites restantes ont des mécanismes différents

| Match | Dépôts candidat/adverse | Tour | Collectées | Portées | Résidu non conservé | Morts de corps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| collision A / meta | 758 / 1020 | 792 | 1194 | 22 | 414 | 11 |
| expanse B / leader | 912 / 1002 | 467 | 1128 | 216 | 0 | 2 |
| lanes B / leader | 946 / 1018 | 440 | 982 | 36 | 0 | 4 |

**Collision : priorité au risque et à la survie des porteurs.** Le bot a collecté assez pour gagner, mais ne convertit que 63,5 % en dépôts. Il dépense 3770 des 3886 or gagnés ; l'absence d'achats n'est donc pas l'explication générale. L'adversaire obtient huit éliminations contre deux et ne compte que trois morts de corps contre onze. Les 414 gemmes résiduelles orientent l'analyse vers les morts et transferts, à confirmer événement par événement. Ce cas n'est plus l'ancien blocage à zéro dépôt.

**Expanse : priorité au dépôt gagnant.** Le bot conserve 216 gemmes, sans résidu perdu, alors que 88 dépôts supplémentaires auraient suffi à atteindre 1000. Il termine avec 1128 collectées contre 1002 chez l'adversaire, qui n'a plus de sac. Le déficit final vient de la conversion dans cette partie ; vérifier trajet, canal et moment du retour avant de conclure qu'un seul seuil suffit à la gagner.

**Lanes : priorité à la cadence et aux interruptions.** Même déposer instantanément les 36 restantes ne donnerait que 982. L'adversaire a collecté 1090 et compte trois éliminations contre une. Ici, avancer le dépôt ne remplace pas la collecte manquante ; examiner combats, morts et tours sans capture.

Sur l'ensemble des 72 matchs, **73 404 déposées / 78 366 collectées = 93,7 %** ; 2476 restent portées. Ce taux agrégé mélange victoires et défaites et ne localise pas les pertes. Les 69 victoires convertissent 94,3 % au total, les trois défaites 79,2 %. Les morts comptent chaque corps, y compris les deux membres liés Cassi/Issac.

**Identité de la preuve :** source candidat SHA-256 `55d4986567f7c0f8b860b78b5365c0da53daee97b0897c68af451cbeb5176677`. Résultats, statistiques, empreintes de cartes et copies des sources sont conservés dans le dossier local `replays/benchmarks/20261014T233054680274Z/`. Le hash de source est l'identifiant de cette preuve ; une modification ultérieure, même issue du même commit Git, exige une nouvelle validation.

**Suite après l'échec serveur :** garder la matrice de 72 comme régression ; isoler les changements de coordination, de combat et de dépôt ; figer de nouvelles politiques adverses qui n'ont pas servi au réglage ; confronter ensuite la nouvelle version aux bots réels du serveur. Les mêmes cartes ont déjà servi à régler le bot et ne constituent pas un holdout.

## Étape historique : 39/54 avant cette preuve

La dernière version gagne **39/54 matchs**, comme la référence. Elle gagne plus vite ses courses victorieuses, mais conserve des défauts graves et des régressions par carte. Ce résultat ne démontre pas qu'elle bat les meilleures équipes.

| Mesure | Référence `20261014T232344036013Z` | Dernière `20261014T232543241824Z` |
| --- | ---: | ---: |
| Victoires | 39/54 | 39/54 |
| Victoires avec au moins 1000 dépôts | 36 | 37 |
| Victoires au plafond de 2000 tours | 3 | 2 |
| Victoires côté A | 16/27 | 17/27 |
| Victoires côté B | 23/27 | 22/27 |
| Médiane des tours, victoires à 1000 uniquement | 691 | 619 |
| Fautes moteur / exceptions capturées du candidat | 0 / 0 | 0 / 0 |

Les deux victoires au plafond de la dernière version sont collision A : **800–624** contre `wolves-economy`, **242–218** contre `wolves-leader`. Elles satisfont les règles, mais ne valident pas une cadence compétitive. La référence avait aussi une victoire packs A à **756–756**, départagée après le score selon les autres critères. Il faut séparer course à 1000 et résultat au plafond.

Identité du candidat : SHA-256 source `52c70e4c7ffdb3ba50ecf2005a18d6aa5ffea508c452b173bd513e2d9901ec19` pour la référence, `2165d1965d18938d9fa53f9a9ee90d30cca859b517eae903c00bc6134f2a6709` pour la dernière. Les trois empreintes adverses sont identiques entre les séries. Le commit Git indiqué par les résultats ne suffit pas à identifier ces versions, car leurs modifications n'étaient pas encore commitées. La dernière série contient une copie des sources ; la référence ne contient pas ce dossier.

### Cartes et côtés de l'étape historique

Chaque carte contient six matchs, trois adversaires × deux côtés. La durée médiane inclut les défaites et plafonds ; elle ne mesure donc pas seule la vitesse du bot.

| Carte | Dernière A | Dernière B | Dernière total | Référence total | Durée médiane dernière |
| --- | ---: | ---: | ---: | ---: | ---: |
| collision | 2/3 | 3/3 | 5/6 | 5/6 | 1543 |
| corners | 0/3 | 3/3 | 3/6 | 5/6 | 1330,5 |
| elkring | 1/3 | 2/3 | 3/6 | 5/6 | 656,5 |
| expanse | 3/3 | 2/3 | 5/6 | 4/6 | 471 |
| interlock | 3/3 | 3/3 | 6/6 | 4/6 | 641,5 |
| lanes | 3/3 | 3/3 | 6/6 | 5/6 | 432,5 |
| monolith | 1/3 | 2/3 | 3/6 | 3/6 | 828,5 |
| packs | 2/3 | 3/3 | 5/6 | 5/6 | 651 |
| rows | 2/3 | 1/3 | 3/6 | 3/6 | 703,5 |

Par adversaire, la dernière version gagne 15/18 contre `wolves-economy`, 12/18 contre `wolves-leader`, 12/18 contre `wolves-meta`. L'asymétrie A/B est nette. Elle peut venir du placement, des trajets, de la priorité des champions ou de l'ordre des actions ; ces statistiques finales ne permettent pas de choisir l'une de ces explications.

### Défaites historiques qui ont orienté les corrections

| Match de la dernière série | Dépôts candidat/adverse | Tour final | Collectées | Encore portées | Morts de corps |
| --- | ---: | ---: | ---: | ---: | ---: |
| collision A / meta | 0 / 220 | 2000 | 370 | 370 | 0 |
| corners A / economy | 96 / 192 | 2000 | 154 | 58 | 4 |
| corners A / meta | 0 / 1080 | 1345 | 72 | 72 | 2 |
| elkring A / leader | 324 / 1008 | 709 | 360 | 36 | 2 |
| monolith A / meta | 974 / 1026 | 741 | 1018 | 0 | 9 |
| rows B / leader | 990 / 1056 | 741 | 1188 | 132 | 7 |
| rows B / meta | 990 / 1056 | 713 | 1122 | 66 | 4 |

**Collision A / meta :** le candidat a collecté 370, conserve les 370, ne meurt pas et réalise deux éliminations, mais ne dépose rien en 2000 tours. Le problème est la conversion vers l'autel ou l'achèvement du dépôt. Le détail exact du blocage exige une trace de positions et de canaux ; augmenter les dégâts ne traite pas ce symptôme.

**Rows B :** contre leader, 1188 collectées donnent seulement 990 dépôts, 132 portées et un résidu de 66 non conservées. Contre meta, 1122 donnent 990, 66 portées et un résidu de 66. Le sac final aurait pu franchir 1000 dans les deux cas, s'il avait été sécurisé et déposé à temps. Cela justifie de tester le dépôt gagnant et la protection des porteurs ; cela ne prouve pas que changer un seuil seul aurait gagné, puisque trajet, interruption et capture suivante peuvent intervenir.

**Elkring A / leader :** cinq éliminations contre zéro pour l'adversaire, mais seulement 360 collectées contre un score adverse de 1008. Les combats ne compensent pas le déficit de collecte. **Monolith A / meta :** les 1018 collectées auraient suffi sans le résidu de 44 perdues, mais aucun sac ne reste à la fin ; la protection des ressources compte davantage ici que le simple trajet de dépôt.

Les morts comptent chaque corps. Cassi et Issac meurent ensemble : ces totaux ne sont pas directement le nombre d'éliminations accordées à l'équipe adverse. Le résidu `collectées − déposées − portées` est compatible avec des pertes ou transferts sur mort ; il faut vérifier les événements avant d'attribuer toutes ces gemmes à une cause précise.

### Achats historiques et mesures manquantes

L'or final non dépensé révèle des points à examiner, sans prouver à lui seul une erreur de boutique. Corners A / meta termine avec **320 gagnés, zéro dépensé** ; corners A / leader avec **980 gagnés, 320 dépensés, 660 conservés**. Rows B / leader conserve **1360 sur 4690 gagnés**, packs A / economy **1050 sur 3520**. Un retour à la boutique pourrait accroître la puissance, mais prend du temps de collecte et de dépôt. Il faut comparer ce coût au gain attendu, à composition et navigation constantes.

Les statistiques finales ne donnent pas le premier dépôt, les tours perdus en rappel, l'attente autour d'un autel, la durée du blocage, ni le budget de calcul restant. Elles ne permettent donc pas encore une analyse causale complète du timing. Le drapeau `stalled` actuel n'identifie que les matchs à 2000 avec **0–0** : il rate collision A / meta à **0–220** et corners A / economy à **96–192**. Zéro faute et zéro exception ne garantissent pas des actions utiles ni l'absence de suspension par manque de fuel.

### Protocole tiré de cette étape historique

1. **Garder les cas critiques comme tests de régression obligatoires.** Collision A, corners A et les deux défaites rows B doivent progresser en dépôts ; vérifier aussi les côtés opposés. Ajouter des mesures temporelles : premier dépôt, dernier progrès de score, porteur assez riche pour gagner, attente/interruptions à l'autel, temps sans mouvement ni capture, fuel avant action.
2. **Isoler chaque changement.** Comparer navigation, règle de dépôt, boutique puis draft séparément, contre des sources adverses figées. Une amélioration générale du taux de victoire ne doit pas masquer une nouvelle panne sur une carte ou un côté.
3. **Réserver une validation non utilisée pour régler les paramètres.** Les neuf cartes actuelles ont déjà servi à choisir les heuristiques : elles ne constituent plus un holdout. Utiliser des politiques adverses nouvelles et figées, une nouvelle version réelle d'équipe, ou de nouvelles cartes officielles si elles deviennent disponibles. Inclure farmer rapide, contestation d'autels et poursuite de porteurs ; des adversaires qui partagent notre même moteur de décision couvrent mal ces comportements.
4. **Comparer aux vraies équipes.** Conserver leurs versions, replays et dates quand le serveur les fournit, faire les deux côtés et plusieurs cartes. Leurs replays publics éclairent les mécanismes ; nos variantes locales ne permettent pas d'affirmer les battre.
5. **Rapporter la distribution, pas seulement les victoires.** Victoires à 1000, résultats au plafond, score/tour, collecte, sacs, pertes, morts, or non dépensé, fautes et exceptions ; résultats par carte et côté. Les répétitions déterministes ne sont pas des observations indépendantes : ne pas produire un intervalle de confiance comme si ces 54 matchs étaient 54 tirages indépendants.

Ces priorités rejoignent les cas publics analysés dans [ADVERSAIRES-2026A.md](ADVERSAIRES-2026A.md) : à composition égale, dépôt et cadence font la différence ; les éliminations ne valent que ce qu'elles permettent de convertir en score.
