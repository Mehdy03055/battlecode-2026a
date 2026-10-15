# Reprise de Claude et campagne locale v12–v14 — 15 octobre 2026

## État récupéré

Le code de Claude est conservé au commit `3fa5780`, dans `bots/wolves-v4`. Les 18 commits depuis v3 ne sont pas écrasés. Le dernier lot retrouvé contient 60 matchs officiels contre Mite, hello, Univardisty of Shingtonwash, Intercontinental Fish, Shawn et VeryGood : **0 victoire**. Chaque adversaire a deux lots de cinq cartes avec corners répétée : 54 couples adversaire/carte distincts, pas 60 preuves indépendantes. [Résultats publics et IDs](benchmarks/claude-v11-public-results.json).

Les premières versions du nouveau bot avaient quelques victoires réelles, selon le journal de Claude ; cela ne justifiait pas de promouvoir automatiquement les variantes suivantes. La v12 est un candidat local, pas une victoire démontrée contre ces équipes.

## Corrections retenues

- Après un mouvement ou un sort, un allié peut sortir de vision et une cible ennemie peut disparaître du tableau. Les lectures d’alliés de plusieurs routines sont gardées par `is_visible()`, le focus est recalculé après les dégâts et la position du poursuivant est copiée avant le sort qui peut le tuer.
- Les téléportations en cours sont ajoutées aux obstacles du dégagement d'urgence.
- Les ablations de récolte retirent le suivi systématique Cassi→Issac et rétablissent le seuil de récupération à 35 %, au lieu de 55 %/70 %. Ce choix est expérimental et mesuré ; il n'est pas une règle universelle contre les leaders.
- Sur rows, la politique de formation de v3 est conservée dans `src/rows/`, avec dépôt à partir de 44 gemmes. Le partage d'une capture peut donner des sacs de 22 ou 33 ; envoyer immédiatement ces petits sacs ralentissait la formation. Le draft associé reste Cassi+Issac, Stellar, Tavi et Varg.

Les autres cartes utilisent la réécriture de Claude avec les correctifs. Les sources originales v3 et v11 restent intactes. Le prototype qui fuit les engagements isolés, les escouades systématiques et la draft de lanceurs sur toutes les cartes n'ont pas été retenus : ils régressaient dans la matrice locale. Les replays confirment cependant que l'entrée isolée d'Issac reste une faiblesse réelle à corriger.

## Premier contrôle reproductible

| Cohorte fixe, cartes × côtés | v11 | v12 |
| --- | ---: | ---: |
| v3 + brawler + poursuite bornée, 54 matchs identiques | 43/54 | **48/54** |
| Quatre autres contrôles, 72 matchs identiques | 62/72 | **64/72** |
| Confrontation v12 contre v11 | — | **12/18** |

La première cohorte gagne cinq configurations sans en perdre ; la deuxième en gagne cinq et en perd trois. Il ne s'agit donc pas d'une amélioration dans chaque configuration. Les quatre JSON `recovery-v11/v12-primary/additional.json` de [benchmarks](benchmarks/) enregistrent les scores, sources, WASM et cartes. Les sources sont figées pendant chaque matrice. V12 a zéro faute moteur et zéro exception interceptée dans ces 144 matchs.

## Budget et mesure

L'analyse officielle des 72 replays de la première matrice est enregistrée dans [recovery-v12-turn-budget.json](benchmarks/recovery-v12-turn-budget.json). Les reprises au tour suivant restent une limite, particulièrement à l'initialisation des grandes cartes : l'absence de faute moteur n'est pas une preuve de respect permanent du budget.

Le décodeur de gemmes a déclenché une vérification de conservation sur un replay. `--budget-only` permet d'examiner les événements de tour indépendamment de cette métrique ; il conserve explicitement l'écart et le mode normal continue à refuser le replay. Les métriques de gemmes acquises non validées ne servent pas au choix de version. Le calcul de dégâts de champions peut aussi inclure la mort liée du jumeau : les anciens ratios bruts ne prouvent pas les dégâts directs des sorts.

## Campagne de modèles adverses

`scripts/leader_model_league.py` produit 56 programmes locaux : sept compositions (six équipes observées dans les replays officiels, plus une référence de lanceurs), deux familles de politiques et quatre profils par famille. Les profils varient regroupement, récupération et durée/rayon de poursuite. La famille de poursuite borne les attaques près du spawn ; la famille économique conserve les limites de la réécriture de Claude et peut encore être attirée vers une mauvaise poursuite.

La campagne compare les deux versions sur **2 016 matchs complets** : 2 × 56 × 9 cartes × 2 côtés. Ce sont des **modèles inspirés des observations**, pas le code privé des leaders. Une composition identique ne reproduit pas leur pathfinding, leur micro ni leurs décisions. Des résultats identiques entre profils n'ajoutent pas de confiance statistique.

Les profils 0–2 servent au réglage ; le profil 3 est réservé à la validation. Les deux candidats restent figés avant les résultats. `scripts/select_league_policy.py` ne choisit une politique par carte que sur les rencontres d'entraînement propres des deux candidats, puis rapporte la validation séparément. Ce mécanisme est une sélection de politiques par tournois, pas un modèle XGBoost entraîné dans le bot.

Le détail distingue toutes les rencontres et celles sans erreur des deux programmes. Une victoire pendant une faute adverse ne vaut pas une victoire propre. Le nombre de parties mesure la couverture des configurations ; ce n'est pas un taux de victoire contre le classement réel.

Pour reproduire depuis un dépôt propre :

```sh
python3 scripts/leader_model_league.py --out work/league-run --model-prefix league-run --jobs 6
python3 scripts/select_league_policy.py work/league-run
```

Le manifeste conserve les empreintes des sources et WASM, les cartes, les compositions observées et leurs matchs sources. Les replays et diagnostics complets restent locaux.

## Résultat des 2 016 matchs

| Version | Tous les matchs | Entraînement | Validation réservée | Erreurs interceptées | Fautes moteur |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude v11 | 766/1 008 | 562/756 | 204/252 | 44 | 0 |
| v12 | **800/1 008** | **594/756** | **206/252** | **8** | 0 |

La hausse globale est de 34 victoires, soit 3,37 points de pourcentage. La validation n'ajoute que deux victoires : cela appelle à la prudence, pas à affirmer une domination des leaders. Les sous-ensembles propres ont des dénominateurs différents : v11 gagne 698/922 rencontres sans erreur des deux bots ; v12 758/954. Pour sélectionner une politique, seules les configurations propres **des deux versions** sont appariées.

| Carte, 112 configurations par version | v11 | v12 |
| --- | ---: | ---: |
| collision | **100** | 92 |
| corners | 52 | **60** |
| elkring | 77 | **82** |
| expanse | 88 | **105** |
| interlock | 86 | 86 |
| lanes | **91** | 85 |
| monolith | 97 | **100** |
| packs | 80 | **81** |
| rows | 95 | **109** |

La sélection fondée sur l'entraînement préfère les anciens réglages sur collision et lanes. La combinaison théorique des deux politiques atteint 207/252 en validation, contre 206/252 pour v12 seule : ce score calculé à partir des anciennes rencontres n'est pas un test d'un nouveau binaire. Une candidate v13 applique ces réglages avec les corrections de sécurité conservées ; elle doit repasser les matchs avant toute conclusion.

Les 72 replays initiaux de v12 ont zéro `FuelExhausted` explicite, mais **176 reprises de frame au tour 1 et 21 ultérieures**. Une divergence comptable de 36 gemmes apparaît sur corners ; elle est signalée et les mesures non validées de gemmes acquises sont exclues. Les huit exceptions de la ligue v12 se situent dans la capture, dans une boucle de capture qui ne revérifiait pas la visibilité. La v13 ajoute une réserve de budget et actualise le numéro de tour après l’initialisation ; cela ne corrige pas cette boucle. La v14 ajoute la vérification manquante après les déplacements précédents.

Les résultats complets et leurs empreintes sont dans `benchmarks/leader-model-league-v12-*`. Aucun de ces 2 016 matchs n'est un défi contre un bot privé du serveur.

## Réglage des politiques et contre-bots plus difficiles

La v13 applique les seuils et le suivi de Cassi de l'ancienne recette sur collision et lanes, en conservant les correctifs des autres cartes. Sur les mêmes 1 008 configurations, elle obtient 804 victoires : 600/756 en entraînement et 204/252 en validation, avec sept exceptions interceptées. L'augmentation du score d'entraînement ne garantit donc pas un meilleur résultat sur la validation.

La v14 corrige la boucle de capture restée sans vérification de visibilité dans v12/v13. Un déplacement précédent peut masquer un allié qui était visible au début du tour. Les huit exceptions de v12 et sept de v13 motivent ce correctif ; leur interception ne doit pas être présentée comme une absence de problème.

`scripts/build_hard_counters.py` sélectionne, **uniquement dans les rencontres d'entraînement propres**, la recette la plus difficile par carte dans chacune des deux familles. Le score choisi minimise nos victoires sur les deux côtés et privilégie ensuite le score du pire côté. Les modèles produits sont recompilés et rejoués : leur score théorique n'est pas repris comme un résultat.

| Contrôle composé, neuf cartes, deux côtés, deux modèles | v11 | v12 | v14 |
| --- | ---: | ---: | ---: |
| Victoires réelles du candidat dans le moteur local | 17/36 | 21/36 | **24/36** |
| Fautes moteur et exceptions des deux programmes | 0 | 0 | 0 |

Ces contrôles punissent mieux nos faiblesses que la moyenne des 56 modèles. Ils restent moins sévères que les leaders réels, qui battaient v11 dans toute sa série officielle. Une victoire contre ces programmes n'est toujours pas une victoire contre Mite ou hello.

Le bundle v14 et ses sources sont identifiés dans [recovery-v14-release.json](benchmarks/recovery-v14-release.json). Le ZIP a été comparé octet par octet aux sources compilées ; il n'est pas envoyé au serveur par cette campagne locale.

## Bilan final retenu

La campagne compte **4 032 configurations terminées** : 1 008 pour v11, v12, v13 et v14. Huit tentatives de v14 avaient rencontré une erreur de lecture de fichier/timeout du CLI ; les mêmes entrées figées ont été relancées, les premiers journaux sont conservés et les relances ne sont pas comptées comme de nouvelles configurations.

| Version | Ensemble /1 008 | Entraînement /756 | Validation /252 | Exceptions interceptées | Fautes moteur |
| --- | ---: | ---: | ---: | ---: | ---: |
| v11 de Claude | 766 | 562 | 204 | 44 | 0 |
| v12 | 800 | 594 | **206** | 8 | 0 |
| v13 | **804** | **600** | 204 | 7 | 0 |
| **v14, candidate retenue** | 803 | 599 | 204 | **0** | 0 |

V14 est retenue pour la correction de visibilité et les contre-bots difficiles (24/36), sans prétendre améliorer la validation réservée : elle reste à 204/252 comme v11. V12 garde deux victoires supplémentaires sur ce sous-ensemble. Le gain global ne constitue pas une preuve de généralisation à des leaders inconnus.

Sur les 887 configurations propres communes entre v11 et v12, les scores sont 675 contre 714 ; sur la validation propre commune, 179 contre 178 sur 218. Cette différence renforce la prudence sur le gain hors entraînement.

Des profils produisent exactement la même partie : le hachage des données de replay donne 879 trajectoires uniques pour les 1 008 rencontres de v11, et 878 pour celles de v12. Les 4 032 configurations ne sont pas 4 032 observations indépendantes. [Contrôle de diversité](benchmarks/leader-model-league-v12-replay-diversity.json).

La candidate finale est `bots/wolves-v14`. Son bundle préparé est `submissions/hidden-wolves-2026a-v14.zip`, SHA256 `7826fbffe35cc91c367ac197503052a9dfcbafe549cb805798506b31e64465d0`. Il n'a pas été téléversé par ces essais. Les performances face aux vrais leaders restent à vérifier sur le serveur.

### Sauvegarde Git

La disponibilité locale d'iCloud avait bloqué certains fichiers Git. Les 18 commits locaux de Claude ont été récupérés dans un clone indépendant, repaquetés et vérifiés par `git fsck`. Soixante-cinq objets Git déchargés ont été restaurés depuis ce clone après vérification de leur identité SHA1 ; leurs anciens fichiers sont conservés dans `.git/icloud-cold-object-backup`. Aucune source de Claude n'a été écrasée.
