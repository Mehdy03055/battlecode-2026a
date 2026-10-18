# Les maths au service de la stratégie

Ce document explique où les mathématiques peuvent améliorer `wolves-alex` (le bot actif, version serveur 59), sur deux plans :

1. **Hors partie** : régler les paramètres du bot avec des méthodes d'optimisation.
2. **Pendant la partie** : remplacer des seuils fixés à la main par des décisions calculées.

L'état actuel du bot est décrit dans [ETAT-BOT-V59.md](ETAT-BOT-V59.md).

---

## 1. Régler les paramètres du bot

### Le problème

Le bot a **53 paramètres** dans `params.h` (seuil de dépôt `P_DEP_GEMS`, repli `P_LOW_HP`, patience de dépôt…) et des réglages par carte dans `src/maps/*.h` (`breakRatio`, `midFactor`, `dangerFactor`, `engage`…). On cherche :

$$\theta^* = \arg\max_{\theta} \; P(\text{victoire} \mid \theta)$$

où $\theta$ est le vecteur des paramètres. C'est un problème d'optimisation, mais pas d'un type qu'on peut résoudre directement.

### Pourquoi la descente de gradient ne marche pas telle quelle

- **Pas de dérivée.** Une partie se gagne ou se perd ; un petit changement de $\theta$ ne change souvent rien, ou bien fait basculer le résultat. La fonction est en escalier.
- **Beaucoup de bruit.** Avec $n$ matchs et un taux de victoire $p$, l'écart-type de l'estimation vaut $\sqrt{p(1-p)/n}$. Avec $n = 20$ et $p = 0{,}6$, c'est environ **±11 points**. Distinguer 55 % de 60 % demande des centaines de matchs.
- **Chaque mesure coûte cher.** Un match local prend environ une minute ; 4 en parallèle sur un PC donnent environ 240 matchs par heure.

### Ce qu'on peut utiliser à la place : l'optimisation « boîte noire »

| Méthode | Principe | Quand l'utiliser |
|---|---|---|
| **Montée de colline aléatoire** | On modifie un paramètre au hasard et on garde le changement s'il améliore le score | C'est ce que fait déjà `scripts/tune.py` |
| **SPSA** (*Simultaneous Perturbation Stochastic Approximation*) | La descente de gradient adaptée au bruit : on joue avec $\theta + c\,\Delta$ puis $\theta - c\,\Delta$, où $\Delta$ est un vecteur de $\pm 1$ tirés au hasard, et on estime la pente par $\hat g = \frac{f(\theta + c\Delta) - f(\theta - c\Delta)}{2c}\,\Delta^{-1}$ | Plusieurs paramètres continus à la fois : deux évaluations par itération, quel que soit le nombre de paramètres |
| **CMA-ES** | Une population de candidats tirés selon une loi normale, dont la moyenne et la covariance se resserrent autour des meilleurs | 5 à 20 paramètres ; très robuste au bruit |
| **Optimisation bayésienne** | On modélise $f(\theta)$ (processus gaussien), puis on teste là où on espère le plus apprendre | Quand on ne peut faire que quelques dizaines de mesures |
| **Tests séquentiels / bandits** | On arrête le test d'une variante dès qu'elle est clairement perdante | Comparer des drafts, des ouvertures ou des scripts avec moins de matchs |

### Le vrai piège : le surapprentissage

Le 18 octobre, le retrait de la consigne « rester dans notre moitié » sur corners a gagné **8/8 en local**, puis perdu **0/5 sur le serveur**. Les bots locaux (`wolves-v14`, `hard-model-*`, `camper`) ne jouent pas comme les adversaires réels. Un optimiseur plus puissant collerait encore mieux à ces mauvais adversaires.

`scripts/tune.py` a le même défaut : il minimise le nombre de rounds pour atteindre 1000 gems **contre `idle`** (un bot qui ne fait rien), donc il optimise la vitesse de farm, pas la victoire.

**Avant de lancer une optimisation automatique, il faut :**

1. **De meilleurs adversaires locaux.** Par exemple, des scripts enregistrés tirés des replays d'experts (avec `work/tools/script_new.py`), ou nos anciennes versions qui ont battu de vraies équipes.
2. **Un critère prudent.** On compare la borne basse plutôt que la moyenne : $\hat p - \sqrt{\hat p(1-\hat p)/n}$.
3. **Une validation sur le serveur** des meilleurs candidats, carte par carte, avant de les garder.
4. **Peu de paramètres à la fois.** 5 à 10 par carte, choisis parmi ceux qui changent vraiment le jeu.

### 1.3 Mesurer correctement

Avant d'optimiser, il faut savoir **quand une différence est réelle**. Les outils statistiques de base suffisent, et l'équipe Pantheon (gagnante de l'édition précédente) les utilisait systématiquement dans son outil de test `gauntlet.py`.

**La valeur p d'un test binomial.** On veut savoir si la version A est meilleure que B. Si les deux se valent, chaque match est un pile ou face. Après $n$ matchs dont $k$ victoires de A, la probabilité d'obtenir au moins $k$ victoires par hasard vaut

$$p = \sum_{i=k}^{n} \binom{n}{i} \left(\tfrac{1}{2}\right)^n$$

| Résultat | Valeur p | Conclusion |
|---|---|---|
| 2/2 | 0,25 | rien de significatif |
| 8/8 | 0,004 | significatif, mais seulement contre les adversaires testés |
| 41-17 (Pantheon, Hades contre Lethe) | 0,001 | clairement meilleur |
| 35/60 | 0,13 | pas encore significatif |

**Combien de matchs faut-il ?** Pour détecter un écart de 10 points (60 % contre 50 %) avec un seuil de 5 %, il faut de l'ordre de $n \approx \left(\frac{1{,}645}{2 \times 0{,}1}\right)^2 \approx 70$ matchs, et le double pour une détection fiable. C'est pourquoi les tests à 2 ou 8 matchs du 18 octobre ne suffisaient pas.

**Grouper par paires.** Sur une même carte, on joue un match de chaque côté (A et B). Une paire finit 2-0, 1-1 ou 0-2. Ça neutralise l'avantage de côté, qui est fort sur certaines cartes (swirl : 77 % côté A contre 36 % côté B avant nos changements). Le test se fait alors sur les paires 2-0 contre 0-2.

**De la victoire par match à la victoire par série.** Nos matchs classés sont des séries de 5 parties. Si on gagne une partie avec probabilité $p$, on gagne la série avec probabilité

$$P_{\text{série}} = \sum_{k=3}^{5} \binom{5}{k} p^k (1-p)^{5-k}$$

Avec $p = 0{,}55$, ça donne 59 % ; avec $p = 0{,}60$, 68 % ; avec $p = 0{,}70$, 84 %. Un petit gain par partie s'amplifie sur une série.

**L'apprentissage automatique n'est pas obligatoire.** Le fichier `train_rl.py` du dépôt de Pantheon ne contient que des lettres de « a » à « z ». L'équipe a gagné avec un système de notes écrit à la main, validé par ces tests. La rigueur de la mesure compte plus que la sophistication de l'optimiseur.

---

## 2. Mieux décider pendant la partie

Plusieurs décisions du bot sont aujourd'hui des seuils fixes. Ce sont des problèmes mathématiques connus, qu'on peut résoudre de façon approchée à chaque tour.

### 2.1 Quand déposer : un problème d'arrêt optimal

**Aujourd'hui** (`bot.cpp`), on dépose si le sac atteint `depGems = 44` gems, ou `depMidGems = 22` quand un autel est à moins de `depMidDist = 30` cases. Sur elkring, le réglage `altarWatch = 9` faisait renoncer au dépôt si un ennemi avait été vu près des autels. Résultat : des sacs de 200 à 300 gems jamais déposés.

**L'idée :** à chaque tour, comparer l'espérance des deux choix. Avec un sac de $G$ gems :

$$E[\text{continuer}] = g_{\text{camp}} - p_{\text{mort}} \cdot (G + g_{\text{camp}})$$

$$E[\text{déposer}] = - \text{coût}(d_{\text{autel}} + \lceil G/10 \rceil)$$

- $g_{\text{camp}}$ : les gems du prochain camp ;
- $p_{\text{mort}}$ : la probabilité de mourir avant le prochain dépôt. Elle dépend des PV, des ennemis vus et de la distance. **Si un champion ennemi nous tue, il récupère tout le sac** ; si c'est un camp, les gems sont perdues ;
- le coût du dépôt : le trajet jusqu'à l'autel plus la canalisation, qui dure $\lceil G/10 \rceil$ tours, convertis en gems perdues au rythme habituel de farm (gems par round).

On dépose dès que $E[\text{déposer}] > E[\text{continuer}]$. Le seuil devient alors automatiquement :
- **bas** quand le danger est grand ou l'autel proche ;
- **haut** quand on est en sécurité et loin de l'autel ;
- **immédiat** si le sac suffit à atteindre 1000 (déjà prévu dans le code).

**Pourquoi commencer par là :** ça touche directement le score, c'est la cause démontrée de nos défaites sur elkring, et ça se teste carte par carte avec nos outils (`work/alex-tests/grid.sh`).

### 2.2 Qui va sur quel camp : un problème d'affectation

**Aujourd'hui**, chaque carte choisit entre « toute l'équipe sur une même cible » (`squad = true`) et « chacun pour soi ». Les deux ont échoué sur corners, ambush et stampede.

**Ce que font les experts :** sur expanse, issac et ren enchaînent les petits camps proches pendant que cassi et stellar vont ensemble sur les gros camps à 120 gems.

**La formulation :** avec $N$ champions et $M$ camps disponibles, on cherche l'affectation $x_{ij} \in \{0,1\}$ qui maximise

$$\sum_{i,j} x_{ij} \cdot \frac{\text{gems}_j}{t_{ij}}$$

($t_{ij}$ = trajet + temps pour tuer le camp $j$ avec le champion $i$), sous les contraintes :

- un champion fait une seule chose à la fois : $\sum_j x_{ij} \le 1$ ;
- un camp trop fort exige un groupe : $\sum_{i} x_{ij} \cdot \text{dps}_i \cdot \text{pv}_i \ge \text{force}_j$ ;
- cassi et issac restent proches (ils meurent ensemble) ;
- éviter les camps dans les zones dangereuses (`dangerFactor`).

Sans la contrainte de groupe, c'est le **problème d'affectation** classique, résolu par l'**algorithme hongrois**. Avec elle, un **glouton** donne en pratique de bons résultats : on affecte d'abord les gros camps aux groupes capables de les tenir, puis les petits camps aux champions restants. Avec au plus 5 champions, le calcul est négligeable.

### 2.3 L'ordre des camps : une tournée sous contrainte de temps

Choisir la suite de camps qui maximise les gems par round, sachant que :

- chaque camp réapparaît 40 rounds (loup) ou 60 rounds (élan) après sa capture ;
- la capture demande 5 rounds sur place ;
- les trajets se lisent dans un champ de distances (`bc::distance_field`).

C'est une variante du **problème d'orientation** (*orienteering problem*, cousin du voyageur de commerce avec fenêtres de temps). Le problème exact est trop coûteux, mais une **recherche limitée aux 3 ou 4 prochains camps** (au plus quelques milliers de combinaisons) tient dans le budget de calcul. C'est la version calculée des `cycle` que nous copions aujourd'hui à la main sur les replays d'experts.

### 2.4 Engager ou fuir : les lois de Lanchester

**Aujourd'hui**, `breakRatio` quitte un combat quand

$$\frac{\sum_{\text{nous}} \text{PV} \times \text{dps}}{\sum_{\text{eux}} \text{PV} \times \text{dps}} \times \text{stance} < \text{breakRatio}$$

C'est déjà une approximation de la **loi quadratique de Lanchester**, le modèle classique des combats où chaque unité peut viser n'importe quel ennemi : la force d'un camp grandit comme le **carré** de ses effectifs. Combattre à 4 contre 3, ce n'est pas « un peu mieux », c'est nettement mieux.

**Améliorations possibles :**
- compter les **étourdissements** (ryth, cassi, ren, tavi, prism : un tour sans agir pour la cible) et les **boucliers** (varg) dans les dégâts effectifs ;
- compter **cassi et issac comme un seul corps** pour la mort ;
- ajouter le **gain espéré** au calcul : un ennemi tué nous donne ses gems et 50 gold. Un combat légèrement défavorable peut valoir le coup contre un porteur de 150 gems, et un combat favorable ne vaut rien contre un adversaire au sac vide.

### 2.5 Tuer d'un coup : coordonner les sorts

Un sort par champion et par tour, 8 tours de recharge. Si stellar ($2 \times \text{focus}$), cassi ($2 \times \text{focus}$) et un étourdissement (ryth, ren ou tavi) visent **la même cible au même tour**, les dégâts cumulés peuvent dépasser ses PV avant qu'elle se replie (un rappel demande 5 tours et est annulé par les dégâts).

Le problème : choisir la cible $k$ qui maximise

$$\mathbb{1}\left[\sum_{i \in \text{portée}} \text{dégâts}_i \ge \text{PV}_k\right] \cdot (\text{gems}_k + 50\ \text{gold})$$

puis l'annoncer aux coéquipiers via **un octet de la mémoire partagée** (8 octets disponibles). L'équipe Pantheon, gagnante de l'édition précédente, coordonnait ainsi ses tirs pour détruire une cible avant toute réparation.

### 2.6 La contrainte de calcul

Toutes ces décisions doivent tenir dans **100 000 unités de fuel par tour** en C++ (le premier tour en a deux fois plus, la phase de draft dix fois plus). On utilise donc :

- des **versions approchées** (glouton, recherche limitée) plutôt que des solveurs exacts ;
- les **opérations sur bitboards** du SDK (`bc::bitboard`, `bc::distance_field`), qui traitent toute la carte d'un coup ;
- la **phase de draft** pour les calculs lourds sur la carte (elle voit la carte entière), avec les résultats transmis par les 1024 octets de mémoire de draft ;
- les fichiers `team-*.fuel` des replays pour vérifier qu'on reste sous le budget.

---

## Feuille de route proposée

| Priorité | Chantier | Outils mathématiques | Effort | Comment le valider |
|---|---|---|---|---|
| 0 | **Outil de test statistique** : 17 cartes, deux côtés, adversaires variés (anciennes `wolves-vXX`), résultats par paire, valeur p, probabilité de série | test binomial, loi binomiale | faible à moyen | prérequis de tout le reste |
| 1 | Décision de dépôt par espérance | arrêt optimal, espérance | moyen | séries locales carte par carte, puis serveur |
| 2 | Coordination des sorts sur une cible tuable | maximisation discrète, mémoire partagée | moyen | nombre de kills et de gems volées par partie |
| 3 | Affectation des camps entre champions | problème d'affectation (glouton ou hongrois) | moyen à gros | captures au round 100, 200 et 300 contre les replays d'experts |
| 4 | Engagement selon Lanchester avec gain espéré | lois de Lanchester | moyen | morts par partie, combats gagnés |
| 5 | Réglage automatique de 5 à 10 paramètres par carte | SPSA ou CMA-ES, critère prudent | moyen, **après** de meilleurs adversaires locaux | validation serveur obligatoire |

Chaque chantier se fait sur une branche dédiée, avec la même méthode qu'avant : une variante à la fois, des tests contre plusieurs adversaires des deux côtés, puis le serveur.
