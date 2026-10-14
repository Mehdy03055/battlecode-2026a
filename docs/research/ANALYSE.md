# Recherche historique pour Hidden Wolves

Recherche effectuée le 15 octobre 2026. Objectif : identifier des méthodes de conception et d'évaluation qui peuvent rendre notre bot compétitif en Cambridge Battlecode 2026 Autumn.

## Conclusion utile

La prochaine étape la plus rentable est un système de mesure, suivi d'une allocation intelligente des camps et d'une gestion sûre des gemmes. Les capacités et le placement en combat viennent ensuite. C'est une proposition pour notre jeu, à valider par des matchs : aucune performance compétitive n'est encore démontrée.

## Périmètre et limites

L'édition précédente Cambridge retrouvée est **Easter / printemps 2026**. Le vainqueur Pantheon publie son bot Khaos et son rapport ; Muteki publie un bot finaliste ; Blue Dragon publie Albiorix et des outils de test ; Austen Wayne publie son bot gagnant de la division novice. Leurs sources décrivent un jeu de mines, convoyeurs et bases. Notre édition comporte champions, camps et autels : ces programmes sont incompatibles avec CAMBC 2.1.6. [Pantheon](https://github.com/HerbertTheBird/Cambridge-Battlecode), [Muteki](https://github.com/lxorb/muteki), [Blue Dragon](https://github.com/BenjaminKovacs/Blue-Dragon-2026-Cambridge-Battlecode), [Austen Wayne](https://github.com/AustenWayne/battlecode-bot).

Pour élargir la recherche, j'ai parcouru l'[historique officiel du MIT](https://battlecode.org/past.html), qui remonte à 2001. Il s'agit d'une autre compétition. Les rapports liés par cette page couvrent surtout 2019–2026 ; les anciennes éditions ont souvent seulement une description et une vidéo.

Collecte : 35 références de rapports/guides, dont 26 PDF téléchargés (409 pages au total), 15 dépôts clonés pour consultation, un inventaire GitHub de 40 résultats Cambridge et 68 dépôts de l'organisation `battlecode-archive` (2022–2026). La lecture a ciblé les sections de stratégie, navigation, combat, tests et conclusions. Les 409 pages ne constituent pas une revendication de lecture intégrale ; les 15 dépôts n'ont pas tous été analysés ligne par ligne. Les statuts de consultation sont dans [CATALOGUE.md](CATALOGUE.md).

L'exhaustivité des travaux publics n'est pas garantie : code privé, publications non indexées et vidéos non transcrites restent hors analyse. Certaines anciennes pages MIT sont inaccessibles. Les anciennes pages `game.battlecode.cam` redirigent désormais vers l'automne : ne pas confondre leurs résultats indexés avec un classement actuel vérifié. Les rangs ci-dessous sont attribués aux déclarations des auteurs ou aux archives officielles.

## Cambridge : travaux les plus utiles

| Source | Observation vérifiée | Utilité pour notre bot |
| --- | --- | --- |
| [Pantheon / Khaos](https://github.com/HerbertTheBird/Cambridge-Battlecode/blob/main/postmortem/postmortem.tex) — vainqueur des finales selon le README | Chaque tour, les tâches sont notées et la meilleure choisie. Partition des cibles par distance, chemins pondérés par menace, bitmasks et caches. Le code de `builder.py` confirme la sélection par score. | Réévaluer les objectifs, éviter que les champions se disputent les mêmes camps, préférer un détour sûr. |
| [Pantheon / gauntlet](https://github.com/HerbertTheBird/Cambridge-Battlecode/blob/main/gauntlet.py) | Les matchs sont générés par adversaire, carte et seed, dans les deux positions. | Retenir la matrice d'évaluation ; les options de l'ancien CLI ne sont pas toutes disponibles dans le nouveau. |
| [Muteki](https://github.com/lxorb/muteki) — 5e/6e selon le README | Outils de comparaison de versions et agrégation des victoires/défaites par carte. | Voir les régressions carte par carte au lieu de regarder seulement un score global. |
| [Blue Dragon](https://github.com/BenjaminKovacs/Blue-Dragon-2026-Cambridge-Battlecode) | Bot final Albiorix, scripts de collecte de matchs et tableaux de résultats. Les scripts visent l'ancien serveur. | Associer chaque changement à des résultats et à des replays. |
| [Austen Wayne / Clankers](https://github.com/AustenWayne/battlecode-bot/blob/main/Cambridge_Battlecode_Postmortem.pdf) — vainqueur novice selon son rapport | Réseau économique élaboré, puis défense et harcèlement. L'auteur juge avoir consacré trop de temps à l'économie avant les autres composants. | Développer tôt une défense minimale et un cycle de score complet. |
| [Make Fire / Ismail Fateen](https://ismailfateen.me/blog/cambc_postmortem) | Passage de rôles aléatoires à une répartition déterministe ; correction d'une exploration où tous les agents suivaient le même parcours ; phases explicites. L'auteur rapporte avoir manqué la qualification d'une victoire. | Plan initial distinct par champion et tests des conflits de coordination. |
| [PraWek / final](https://github.com/PraWek/CambridgeBattlecode/blob/master/tests/final/VALIDATION.md) | Fusion d'économie et combat, résultats locaux mixtes. La validation précise qu'elle ne démontre pas une supériorité générale. | Tester chaque interaction : deux modules efficaces séparément peuvent se gêner une fois réunis. |
| [Strategy Lab / Trivonacci](https://github.com/Grzybiarzzzz/battlecode-strategy-lab/blob/main/docs/strategies/sprint.md) | Ouvertures spécifiques aux cartes, coordination des tâches et limites sur cartes inconnues. L'auteur ne revendique pas un taux de victoire mesuré. | Préparer des ouvertures depuis la géométrie de la carte et conserver une stratégie générale. |

Autres dépôts consultés à un niveau d'orientation : Coook13 (nombreuses versions expérimentales), AdUhTkJm (problèmes de navigation documentés), rjav1 (organisation d'expériences), Temoffy (collection communautaire). Aucun n'est présenté ici comme un gagnant vérifié. Les commits consultés et les fichiers précis sont enregistrés dans `reviewed-repositories.json`.

## MIT : enseignements transférables

Ces observations viennent de leurs propres rapports et concernent des jeux différents.

| Édition et source | Enseignement |
| --- | --- |
| [2026 — Generalized Stroke's Theorem, 2e](https://battlecode.org/assets/files/postmortem-2026-generalized-strokes-theorem.pdf) | Combat évalué sur les neuf positions locales, combinaisons d'actions et informations des alliés. L'équipe insiste sur les replays et l'essai de plusieurs stratégies. |
| [2025 — Just Woke Up, 1er](https://battlecode.org/assets/files/postmortem-2025-just-woke-up.pdf) | Organisation des décisions, adaptation aux patches, comparaison aux anciennes versions. Les auteurs déconseillent d'importer une technique qu'on ne comprend pas. |
| [2025 — confused, 2e](https://battlecode.org/assets/files/postmortem-2025-confused.pdf) | Réduire les tours improductifs, choisir les améliorations cohérentes avec la stratégie et regarder les défaites. Une préférence d'exploration a été coûteuse sur une carte de finale. |
| [2025 — Om Nom, 3e](https://battlecode.org/assets/files/postmortem-2025-om-nom.pdf) | Navigation combinant recherche locale par bits et contournement d'obstacles. Le dépôt contient des templates pour générer du Java et un système de comparaison. |
| [2024 — cout for clout, vainqueur lycée](https://battlecode.org/assets/files/postmortem-2024-cout-for-clout.pdf) | La qualité du combat et les détails d'exécution font la différence entre des équipes utilisant des idées proches. |
| [2023 — Gone Fishin', 2e](https://battlecode.org/assets/files/postmortem-2023-gone-fishin.pdf) | Congestion, communication compacte, choix des cibles et combat. Certaines unités coûteuses ont été abandonnées après comparaison. |
| [2023 — 4 Musketeers, 3e](https://battlecode.org/assets/files/postmortem-2023-4-musketeers.pdf) | Navigation avec gestion des obstacles et de la progression ; leur BugNav a ensuite été adapté par Make Fire à Cambridge. |
| [2022 — 5 Musketeers](https://battlecode.org/assets/files/postmortem-2022-5-musketeers.pdf) | Beaucoup de versions conservées et une grille de résultats contre plusieurs références dès le début. |
| [2021 — 3 Musketeers](https://battlecode.org/assets/files/postmortem-2021-musketeers.pdf) | Les transitions d'état et l'ordre des tours peuvent créer des bugs ou permettre une attaque coordonnée. |
| [2020 — Java Best Waifu, 1er](https://battlecode.org/assets/files/postmortem-2020-java-best-waifu.pdf) | Construire tôt des primitives robustes de navigation, communication et combat. |
| [2019 — Big Red Battlecode](https://battlecode.org/assets/files/postmortem-2019-big-red-battlecode.pdf) | Obtenir rapidement une base fonctionnelle, puis l'améliorer. |
| [Guide XSquare / Ivan Geffner](https://battlecode.org/assets/files/battlecode-guide-xsquare.pdf) | Modules fiables, tests dans les deux positions, anciennes versions, replays et prévention du surapprentissage des cartes. |

Les autres rapports téléchargés restent disponibles pour approfondissement. L'inventaire des codes MIT est un catalogue ; quatre dépôts ont été consultés : Just Woke Up 2025, Om Nom 2025, 4 Musketeers 2023 et wololo 2022. Les mécanismes Java de bytecode ne doivent pas être transposés directement à notre exécution C++/WASM.

## Diagnostic de notre starter

Vérifié dans `bots/hidden-wolves/src/` :

- Draft et choix du type de shard aléatoires.
- Pas d'utilisation des capacités ou des wards.
- Pas d'affectation explicite des camps entre champions.
- Priorité à la première cible attaquable, sans estimation de la rentabilité du combat.
- Dépôt dès qu'une gemme est portée ; politique fixe, sans estimation du détour ni du risque.
- Rappel sous 35 % de santé ; seuil non adapté au champion ou aux dangers.
- Mémoire partagée utilisée pour afficher le round, pas pour coordonner.
- Les achats sont ignorés pendant la mort, alors que les règles autorisent normalement cette possibilité.

Ce sont des opportunités de comparaison, pas la preuve que chaque alternative améliorera le taux de victoire.

## Plan proposé pour Autumn 2026

Les choix suivants sont nos hypothèses de conception. Les [règles actuelles](../official/GameRules.md) et l'[API C++](../official/BotAPICpp.md) restent la référence pour les rendre exécutables.

### 1. Installer une boucle de mesure

Comparer une version figée à une autre sur les 9 cartes et dans les deux positions : **18 configurations par adversaire**. Ajouter progressivement plusieurs styles adverses : farmer, agressif, contestation des autels et anciennes versions de notre propre bot.

Enregistrer commit, CLI, hash de la carte, position, résultat, gemmes déposées, or, morts, tours et replay. Ne pas assimiler un test de 50 rounds à une mesure de victoire. Le CLI 2.1.6 expose `--statistics` mais **aucun argument `--seed` dans `cambc run --help`** : ne pas recopier l'ancienne commande. Des répétitions identiques d'un match déterministe ne sont pas des observations indépendantes.

Mesurer aussi les mécanismes : temps jusqu'au premier dépôt, gemmes perdues, distance inutile, captures abandonnées, tour sans action productive, budget de fuel. Analyser les échecs les plus coûteux avant le changement suivant. Distinguer erreurs techniques, matchs inachevés et défaites.

### 2. Planifier la draft et le début du match

La carte est entièrement visible pendant la draft. Estimer la proximité des camps, autels et zones contestables, puis choisir une composition et des premières affectations adaptées. Stocker le plan compact dans les 1 024 octets de draft. Évaluer les champions par leur contribution au cycle de score : dégâts aux camps, maintien en vie, mobilité, capacités et besoins en équipement.

Attention : Cassi & Issac sont une sélection qui crée deux unités. Utiliser les entités réelles, pas supposer qu'une sélection correspond toujours à une unique instance.

### 3. Choisir les camps selon le rendement attendu

Pour chaque cible candidate, estimer :

```
valeur = gemmes déposables attendues / temps du cycle
         + valeur de l'or et de la contestation
         - coût du risque de mort et des gemmes perdues
```

Le cycle comprend déplacement, combat du groupe entier, capture, trajet vers un autel, canalisation et récupération éventuelle. Le camp le plus proche n'est pas forcément le meilleur. Intégrer le risque de contestation et le délai de respawn.

Commencer par une affectation déterministe simple. Autoriser une coopération quand elle fait gagner assez de temps ou réduit le risque. Comparer à un fonctionnement indépendant pour mesurer le bénéfice réel de coordination.

### 4. Conserver les engagements utiles

Architecture proposée : un planificateur qui note les tâches et une exécution avec phases explicites (`FARM`, `CAPTURE`, `DEPOSIT`, `RECOVER`, `FIGHT`). Une tâche garde un bonus de continuité pour éviter les changements de cible incessants. Les captures et canalisations ont des règles particulières : une réévaluation ne doit pas les annuler machinalement.

Les positions adverses vieillissent : une information ancienne représente une incertitude, pas une présence certaine. Les 8 octets partagés doivent servir aux informations qui changent une décision : réservation ou alerte urgente. Définir taille, durée de validité et règles d'écriture avant le protocole ; ne pas supposer une vision commune.

### 5. Améliorer navigation et combat

Garder le chemin vers une case libre à portée de la cible. Combiner distance statique et pénalités dynamiques : menace, congestion, autel verrouillé. Prévoir une détection de blocage et une solution de repli.

Pour le combat, évaluer les déplacements et actions légalement combinables : dégâts infligés, dégâts attendus avant notre prochain tour, éliminations, contrôles, gemmes transportées et chemin de sortie. Prévoir des règles par champion. Le ranged ne peut normalement pas marcher et attaquer dans le même tour ; l'ordre d'action et les exceptions de capacités comptent.

Le dépôt est une décision économique : comparer le coût du détour, les futures captures et le risque de transport. Acheter selon le gain attendu du prochain équipement, et choisir le rappel selon le danger à venir.

### 6. Optimiser à partir de mesures

Utiliser les bitboards et champs de distance du SDK avant de réécrire ces primitives. Mettre en cache les calculs statiques ; rafraîchir les données dynamiques. Mesurer le fuel restant dans les situations chargées. Conserver assez de budget pour exécuter une action utile et terminer le tour. Les optimisations ne sont retenues que si elles réduisent le coût ou améliorent les résultats sans introduire de régression.

## Ordre des expériences

| Priorité | Expérience | Mesure décisive |
| --- | --- | --- |
| P0 | Matrice d'évaluation et traces | Résultats complets, reproductibles et comparables |
| P1 | Draft déterministe et première affectation | Premier dépôt, camps distincts et santé après combat |
| P1 | Allocation des camps et capture fiable | Gemmes déposées par round, captures terminées |
| P1 | Capacités et achats utiles | Temps de combat et survie pour chaque champion |
| P2 | Dépôt / rappel adaptatifs | Gemmes perdues, tours de retour, score final |
| P2 | Combat local et contestation | Résultats contre adversaires agressifs |
| P3 | Coordination avancée, chokepoints, optimisation | Gain supplémentaire sur plusieurs styles et cartes |

Chaque expérience doit isoler un changement, conserver une référence figée et examiner les replays des régressions. La meilleure stratégie sera celle qui gagne nos comparaisons puis résiste aux adversaires de l'édition actuelle ; la recherche historique donne des hypothèses, pas une garantie de première place.
