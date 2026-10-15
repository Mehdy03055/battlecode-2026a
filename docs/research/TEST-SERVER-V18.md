# Test de la soumission serveur v18 — 15 octobre 2026

La v18 active a été téléchargée depuis la page officielle Submissions, sans réenvoi ni changement de version. Son archive est identique aux sources locales `wolves-v32`, commit `4161ce6`. Elle est figée dans `bots/wolves-server-v18/src` ; la v17 téléchargée est conservée dans `bots/wolves-server-v17/src`.

## Ce que change Claude

La v18 rétablit les grands sacs sur Expanse : seuil de dépôt 120 gemmes, dépôt intermédiaire à partir de 60 dans un rayon de 15. Les autres cartes gardent les seuils v17 de 44/22/30. Les décisions de combat restent celles de la v17. Le nombre local v32 ne doit pas être confondu avec le numéro serveur v18.

## Résultats locaux

90 parties complètes, neuf cartes, deux positions A/B, sources et binaires figés. Aucun plantage moteur, aucune exception journalisée, aucun blocage 0:0.

| Adversaire local | Victoires v18 |
| --- | ---: |
| Source exacte de la v17 active précédente | 9/18 |
| Candidate expérimentale `wolves-escape-v1` | 6/18 |
| Modèle économique difficile | 15/18 |
| Modèle de poursuite difficile | 18/18 |
| Bot inactif, contrôle d’exécution et de cadence | 18/18 |

Le total 66/90 mélange des références de forces différentes : il ne mesure pas une probabilité de gagner contre les leaders. Les deux modèles ne sont pas le code privé des équipes du ladder. La v17 avait également 33/36 contre ces mêmes modèles : pas de progrès global établi sur ce contrôle.

Sur Expanse contre le bot inactif, v18 finit aux rounds 368/393, contre 385/374 pour v17. Le côté A gagne 17 rounds, le côté B en perd 19. Le résultat dépend donc du côté et ne constitue pas une accélération générale. Contre v17, les huit autres cartes produisent des résultats miroir : le 9/18 n’établit pas une meilleure stratégie.

L’inspection du moteur officiel sur les 18 confrontations v18/v17 relève zéro événement explicite `FuelExhausted`, mais 73 changements de tour implicites pour chaque version. Il reste donc une limite de continuité des calculs ; zéro exception ne signifie pas zéro débordement de tour.

## Vérification serveur

Avant le premier match classé v18 observé : 1 570 Elo, rang 110, 57 victoires et 49 défaites affichés vers 19:18 CEST. Ces résultats appartiennent aux versions antérieures et ne sont pas attribués à v18.

Les derniers défis v17 contre les leaders donnent 5/55. Le défi supplémentaire de contrôle contre Fish (`0d4fb793-21ac-4a38-bdfa-5a54d9ec52d7`) donne 1/5 et répète cinq situations déjà couvertes. Le quota de défis est épuisé ; la page annonce un réapprovisionnement après 19:21 CEST. Les matchs classés automatiques restent distincts des défis non classés.

Premier groupe classé v18 vérifié sur la fiche officielle : victoire **3–2 contre FF15**, le 15 octobre à 19:20 CEST. La fiche affiche explicitement « Bot version 18 ». Elo exact : 1 570,4556 → 1 573,5204 (**+3,0648**), affiché 1 574.

| Carte | V18 | FF15 | Résultat v18 |
| --- | ---: | ---: | --- |
| monolith | 878 | 1 032 | Défaite |
| collision | 1 032 | 66 | Victoire |
| expanse | 1 002 | 978 | Victoire |
| lanes | 756 | 1 022 | Défaite |
| rows | 1 056 | 792 | Victoire |

Zéro faute moteur dans les cinq matchs. FF15 était à 1 567,52 Elo avant le groupe ; ce résultat contre un adversaire de niveau voisin ne prouve pas que v18 bat les leaders. [Fiche officielle du groupe classé](https://2026a.battlecode.co.uk/game/match-groups/45fd65c4-b495-428d-a4cc-e056eaf78f7c).

### Comparaison contrôlée contre Fish

V18 contre la même version de Fish que le défi v17 de contrôle, sur les mêmes cinq cartes : **1–4**. Le site confirme « Bot version 18 ». Les quatre défaites ont exactement les mêmes scores et durées que v17 : collision 154:1028 (574), corners 22:1000 (406), elkring 288:1008 (400), interlock 218:1044 (425). Expanse passe de 1 034:914 au round 385 à 1 036:914 au round 368 : **17 rounds gagnés**, sans changement de vainqueur.

Ce test officiel confirme une accélération sur Expanse dans cette situation, mais aucune correction des quatre défaites de combat. [Défi v18 contre Fish](https://2026a.battlecode.co.uk/game/match-groups/b60c682a-20a1-42e9-8807-97d246cf250a).

## Preuves reproductibles

- `docs/research/benchmarks/server-v18/provenance.json` : soumission, archive, commit et copie figée.
- `docs/research/benchmarks/server-v18/results.json` : 90 résultats, empreintes des sources, binaires et cartes.
- `docs/research/benchmarks/server-v18/budget-summary.json` : comptabilité des tours du moteur officiel.

Commande de reproduction :

```sh
python3 scripts/benchmark.py wolves-server-v18 wolves-server-v17 wolves-escape-v1 hard-model-economic hard-model-focus-leashed idle --jobs 6
```
