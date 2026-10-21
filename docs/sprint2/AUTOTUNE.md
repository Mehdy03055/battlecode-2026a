# Réglage automatique sur un champ calibré (Sprint 2, à partir du 21/10 après-midi)

Consigne pour la session cloud. Elle complète `docs/sprint2/REPRISE.md` (mêmes règles : un changement = une carte, journal dans `docs/sprint2/JOURNAL.md`, rien n'est soumis sans l'accord de Dorian).

## Pourquoi

Le non classé du 21/10 a montré deux défauts du protocole actuel :

1. **Le champ local est trop facile et mal orienté.** Il prédisait de gros gains du candidat 1 sur 00corners, 00elkring et 01corridors ; le serveur n'en a montré aucun (00corners 0/8 → 0/8, 00elkring 1/8 → 1/8 avec un écart de gemmes pire, −396 → −792 ; 01corridors 1/8 → 1/8). Inversement, il sous-estimait 00rows et 01fracture.
2. **Les réglages sont faits à la main**, une idée à la fois, alors que les boutons continus de `Tactics` (seuils de dépôt, de fuite, d'engagement…) se prêtent à une recherche automatique.

On corrige dans cet ordre : données des meilleures équipes → imitateurs → champ calibré → réglage automatique → validation serveur.

## 1. Les données (déjà là)

- `docs/sprint2/data/experts/<carte>.txt` : pour chaque carte du pool, les parties du patch 1.0.2 gagnées par une équipe classée ≥ 1850 (16 à 50 par carte, 50 sur les 10 cartes faibles), lues dans les résumés officiels :
  - équipes et drafts gagnants ;
  - **rythme** (médianes) des gagnants, de leurs adversaires et de nous (nos parties classées en v62, gagnées et perdues) : première capture, captures avant 300 et 600, gemmes capturées avant 600, morts, dépôts, taille médiane des dépôts ;
  - par groupe de camps (repère du spawn A, comme `cycle` et `spawnA`) : part des parties où les gagnants le prennent, captures par partie, round de la première capture, gemmes par capture ;
  - ouvertures (ordre des 5 premiers groupes pris) et boucles les plus fréquentes, avec la ligne `cycle` prête à coller.
- `docs/sprint2/data/experts/experts.json` : la même chose pour les scripts.
- `docs/sprint2/data/experts/games.json.gz` : chaque partie experte (captures `[round, groupe, gemmes]`, dépôts `[round, gemmes]`, draft, équipe).
- Dans chaque `<carte>.txt`, nos propres parties sont listées une par une sous le tableau de rythme : classées en v62, et non classées contre les 8 équipes du plan (`unranked v60`, `unranked v62`), avec score, première capture, captures avant 600 et morts des deux côtés.
- `docs/sprint2/data/experts/meta-top.json`, `meta-unranked.json` : équipes, classements et drafts de chaque partie analysée (à passer à `experts.py --meta`).
- `docs/sprint2/data/server/unranked-v60.txt`, `unranked-v62.txt` : les résultats de ces 160 parties (adversaire, carte, côté, gemmes, drafts). **C'est la vérité terrain du calibrage.**
- `scripts/sprint2/experts.py` refait ces fichiers à partir de nouveaux résumés (`.bin` du navigateur, voir sa docstring).
- `docs/sprint2/data/experts/OVERVIEW.txt` : une ligne par carte, rythme des experts contre le nôtre (parties classées v62, non classées v60 et v62).

Échantillon du 21/10 : 1 089 résumés (930 parties classées du patch 1.0.2 gagnées par des équipes ≥ 1850 ou jouées par nous, et 159 de nos 160 parties non classées).

### Premiers constats (médianes, nos parties non classées en v62 contre les 8 équipes du plan)

| Carte | Gemmes capturées avant le round 600, experts / nous | Captures en tout, experts / nous | Ce qui cloche |
|---|---|---|---|
| 01corridors | 287 / 53 | 30 / 8 | on ne farme presque pas ; les experts prennent g1 (58 gemmes) en boucle avec g6 et g5, et déposent par 58 |
| 00corners | 379 / 134 | 56 / 20 | première capture au round 48 (experts : 25), 12 morts (4) ; boucles expertes g26-g27, g18-g6, g18-g16 |
| 00elkring | 583 / 374 | 43 / 24 | bon début, puis on s'arrête : 12 dépôts contre 29 ; ouverture experte g0-g2-g4-g9 dans 34 parties sur 50 |
| 01big_world | 390 / 192 | 48 / 42 | dépôts de 15 gemmes (experts : 36) |
| 00rushbait_v2 | 320 / 215 | 55 / 26 | 8 captures avant 600 (26) |
| 01fracture | 318 / 218 | 56 / 48 | dépôts de 22 (44) |
| 01shortcut | 370 / 254 | 40 / 34 | 13 morts (7) |
| 01gold_rush | 132 / 165 | 44 / 54 | rythme correct, 15 morts (6) : la carte se perd au combat |
| 00ambush | 279 / 247 | 27 / 23 | proche des experts ; 1 victoire sur 8 |
| 00rows | 356 / 328 | 53 / 53 | rattrapé par v62 (4 victoires sur 8) |

Lecture : sur 01corridors, 00corners et 00elkring, le défaut est économique (on capture deux à quatre fois moins), pas tactique. C'est là que les boucles et les tailles de dépôt des experts ont le plus à apporter, avant tout réglage fin des combats. Sur 01gold_rush et 01shortcut, ce sont les morts : les boutons de combat (`escapeHp`, `breakRatio`, `engage`) sont la bonne cible.

## 2. Des imitateurs experts par carte

Pour chacune des 10 cartes faibles (en commençant par 00corners, 00elkring, 01corridors), construire avec `scripts/sprint2/variant.py` un ou deux bots `tune-exp-<carte>-<k>` qui jouent comme les gagnants :

- `--draft` : le draft gagnant le plus fréquent du fichier expert (et un 2e bot avec le 2e draft s'il pèse au moins 20 %) ;
- `--cycle` + `--spawn-a` + `--set sym=` : la boucle la plus fréquente (ligne « cycle for a Tactics file ») ou, mieux, l'ordre des groupes par round de première capture ; `--set squad=true` si les gagnants prennent les gros groupes à plusieurs ;
- `--set depGems=` : la taille médiane des dépôts des gagnants (`depMidGems` à la moitié) ;
- vérifier en local que l'imitateur reproduit à peu près le rythme expert (captures avant 600, gemmes avant 600, morts). Un imitateur qui n'atteint pas le rythme expert est un adversaire trop facile : le dire dans le journal.

Ces imitateurs servent deux fois : comme **adversaires** du champ calibré, et comme **candidats** (copier les gagnants est une idée à tester en soi).

## 3. Le champ calibré

But : un champ local dont les écarts entre deux versions du bot prédisent les écarts du serveur.

- Adversaires candidats : les imitateurs existants (`tune-imit-*`), les nouveaux `tune-exp-*`, les anciens bots les plus durs (`wolves-v66`, `wolves-v68`, `hard-model-*`).
- Calibrage sur les 10 cartes du plan non classé : jouer `tune-ref` (= v60) et `tune-cand1` (= v62) contre chaque adversaire, sur chaque carte, des deux côtés. Pour chaque adversaire et chaque carte on a ainsi l'écart local v60 → v62 (victoires et écart de gemmes). Côté serveur, l'écart v60 → v62 par carte vient des 70 paires de `unranked-v60.txt` / `unranked-v62.txt`.
- Choisir des poids positifs par adversaire (moindres carrés non négatifs, ou simplement garder les adversaires dont l'écart va dans le sens du serveur) pour que :
  1. le signe de l'écart local par carte soit celui du serveur sur au moins 8 cartes sur 10, **en particulier nul ou négatif sur 00corners, 00elkring, 01corridors** ;
  2. la corrélation de rang (Spearman) entre écarts locaux et écarts serveur par carte soit d'au moins 0,6 ;
  3. le taux de victoire local de v62 soit proche de celui du serveur contre ces équipes (22/80, soit 28 %), et pas de 70 % comme aujourd'hui.
- **Contrôle hors échantillon** : calibrer sur les 5 cartes d'un des deux ensembles du plan, vérifier les critères sur les 5 autres. Si le champ calibré échoue hors échantillon, le dire et ne pas l'utiliser pour conclure.
- Écrire le champ retenu (adversaires et poids) dans `docs/sprint2/data/field-calibrated.txt` et une section du journal avec le tableau carte par carte : écart serveur, écart champ ancien, écart champ calibré.

## 4. Le réglage automatique

Par carte, sur le champ calibré, en partant du meilleur bot actuel sur cette carte (v62, ou cand2b si validé) :

- **Boutons continus** (via `--set`) : `depGems` [10, 60], `depMidGems` [5, 40], `lowHp` [0,2, 0,5], `escapeHp` [0,25, 0,6], `engage` [1,0, 2,0], `breakRatio` [0,35, 0,8], `midFactor` [0,6, 1,6], `dangerFactor` [0,2, 1,0]. Travailler en coordonnées normalisées [0, 1].
- **Choix discrets** (boucle extérieure, 3 à 6 combinaisons) : draft parmi les 2 ou 3 drafts gagnants de la carte et le nôtre, boucle parmi les 2 ou 3 boucles expertes et la nôtre, `squad` oui ou non.
- **Méthode : SPSA** (perturbation simultanée), qui ne coûte que deux évaluations par itération quel que soit le nombre de boutons : à l'itération k, tirer un vecteur ±1, évaluer θ + c·Δ et θ − c·Δ sur **exactement les mêmes parties** (mêmes adversaires, mêmes côtés : le moteur est déterministe, c'est une comparaison appariée), avancer θ dans le sens du meilleur. Pas : c ≈ 0,1 puis décroissant, a choisi pour bouger d'environ 0,05 par itération au début. 20 à 30 itérations par carte et par choix discret.
- **Objectif** : moyenne pondérée (poids du champ) de victoire + 0,5 × écart de gemmes / 1000, plafonné. L'écart de gemmes lisse l'objectif : une seule partie qui bascule ne doit pas suffire à faire bouger θ.
- **Garde-fous contre le sur-apprentissage** (le moteur est déterministe, donc un petit changement fait basculer des parties de façon chaotique) :
  - à la fin, évaluer θ* et 4 voisins (θ* ± 0,03 sur deux boutons tirés au hasard) : on ne garde θ* que si les voisins font aussi mieux que le départ ;
  - évaluer θ* sur un **champ de contrôle** jamais utilisé pendant le réglage (les adversaires écartés au calibrage, et l'autre côté si on n'a joué qu'un côté) : test des signes apparié, p < 0,05 contre le départ ;
  - chaque carte est réglée séparément (`variant.py --map`), donc aucune autre carte ne bouge ; le vérifier en rejouant 2 cartes non touchées.
- Budget indicatif : ~16 parties par évaluation × 2 × 25 itérations ≈ 800 parties par carte et par choix discret, environ 10 minutes sur 4 cœurs. Ordre : 00corners, 00elkring, 01corridors, puis 01big_world, 00ambush, 01shortcut, 01gold_rush, 00rushbait_v2, 01fracture, 00rows.
- Écrire `scripts/sprint2/spsa.py` (bibliothèque standard), qui s'appuie sur `variant.py` et `paired.py`, et journaliser chaque carte : départ, θ*, objectif, voisins, champ de contrôle, décision.

## 5. Validation sur le serveur

- Un candidat regroupe les cartes dont le réglage a passé les garde-fous. Il est construit avec `variant.py`, comparé en local au bot actif sur les 35 cartes (aucune carte non touchée ne doit changer), puis proposé à Dorian.
- Après soumission par Dorian : relancer les mêmes 16 groupes non classés que pour v60 et v62 (`docs/sprint2/unranked-plan.md`), apparier avec v62, test des signes. Garder le candidat si p < 0,05 en sa faveur, sinon revenir au précédent.
- Mettre à jour le calibrage du champ avec ces nouvelles parties serveur (chaque validation ajoute un point).

## Ce que la session cloud doit livrer

1. `docs/sprint2/data/field-calibrated.txt` et la section du journal sur le calibrage (critères 1 à 3, hors échantillon).
2. Les imitateurs `tune-exp-*` et une ligne par imitateur sur son rythme comparé au rythme expert.
3. `scripts/sprint2/spsa.py` et une section du journal par carte réglée.
4. Un candidat prêt (`work/submit/<nom>.zip`) et la liste des cartes qu'il change, pour l'accord de Dorian.
