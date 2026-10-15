# Expériences économiques et composition — 15 octobre 2026

La version serveur v1 reste au commit `a43dd76`. Ces expériences sont locales ; aucun résultat ci-dessous ne remplace les 30 défaites contre les équipes réelles.

## Contrôles figés

Les deux nouveaux adversaires sont nos propres programmes. `wolves-burst-caster-v1` concentre les contrôles de Ryth, Stellar, Prism, Ren et Tavi ; `wolves-burst-opponent` ajoute les soins de Willow à Ren, Ryth, Varg et Tavi. Leurs rendez-vous et leurs cibles partagées exercent une pression de groupe ; ils ne sont pas les sources privées des équipes du serveur.

Empreintes des sources : caster `2498e533583dc23e794582938fd11102d9705e7766c3729d6eec38619c9760f6`, sustain `91b7f0630e4a7766b62b7a681488009d8e9eb5eece7acf8e8e56b6f18c577993`. Ils restent moins efficaces en farm que les meilleurs adversaires réels. Les résultats déterministes ne représentent pas des échantillons statistiques indépendants.

## Matrices complètes

Toutes les séries jouent les neuf cartes officielles des deux côtés. Le contrôle v1 contre les deux adversaires couvre 36 rencontres. Chaque candidat ajoute 18 rencontres directes contre v1.

| Candidat | Contre caster | Contre sustain | Contre v1 | Exceptions interceptées du candidat |
| --- | ---: | ---: | ---: | ---: |
| v1 | 11/18 | 9/18 | — | 0 |
| Économie isolée | 9/18 | 11/18 | 9/18 | 1 |
| Composition avec soigneur, farm v1 | 7/18 | 11/18 | 10/18 | 1 |

La priorité à l'or et les retours pour acheter les premiers emblems améliorent certaines cartes, sans gain global contre les deux contrôles (20/36 comme v1). La composition avec Willow améliore certains combats contre le groupe avec soigneur, mais recule contre le groupe de lanceurs de sorts (18/36 au total). **Aucune fusion globale n'est justifiée par ces deux matrices.** Les variantes comportant une exception ne sont pas des versions soumissibles.

L'économie isolée garde le calcul de distance de v1 ; elle monte la valeur de l'or avant dix achats, ne facture pas un détour à l'autel aux groupes sans gemmes et rappelle un champion sans gemmes pour dépenser 150 puis au moins300 or. Elle met aussi en cache la liste des camps dans la retraite.

La composition isolée choisit Willow, Ren, Ryth, Varg et Tavi, avec priorité au contrôle de Ryth puis au soin. Willow soigne un allié visible à portée lorsque le soin utilisable atteint55% de sa valeur complète. Le farm et les réservations restent ceux de v1. Les objets privilégient le Focus pour les champions dont les sorts en dépendent.

Ces changements ne démontrent pas qu'une composition est intrinsèquement meilleure : leur efficacité dépend des trajets, de la coopération et de l'emploi des compétences.

## Reproduction

- Contrôle v1 : `20261015T034605251349Z`, 36 rencontres.
- Économie : `20261015T034521712605Z`, 54 rencontres, source `7f65b3f79be4ac844280922a473324e7a7527673bc54c3c42fe6236b35cb9170`.
- Soigneur : `20261015T034718129566Z`, 54 rencontres ; empreinte complète dans le JSON.

Les résultats et tableaux sont copiés dans `docs/research/benchmarks/`. Les replays et snapshots détaillés restent dans `replays/benchmarks/`, ignoré par Git.

Le script enregistre désormais aussi les SHA des modules WASM et du SDK/CMake, puis vérifie que sources et modules sont restés identiques pendant toute la matrice. Les nouvelles séries de schéma2 vérifient le nombre attendu de matchs et cette stabilité avant validation ; les anciens résultats gardent leur schéma historique.
