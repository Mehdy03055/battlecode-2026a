# Contrôle de combat à poursuite bornée — 15 octobre 2026

## Pourquoi ce contrôle

Les anciens proxies de burst peuvent poursuivre jusqu'au spawn adverse et y immobiliser plusieurs champions pendant des centaines de tours. Une esquive qui déclenche ce comportement peut paraître forte sans améliorer le jeu contre un adversaire qui reprend son farm. Ce nouveau contrôle teste cette explication. Il n'est pas un bot adverse récupéré sur le serveur et ne représente pas toutes les stratégies des leaders.

Le bot `wolves-leashed-burst-v5` est une copie séparée de `wolves-burst-caster-v1`. La composition, les objets, le focus partagé, les compétences et la politique de farm de base restent ceux de ce proxy. Le terrain de navigation et les conditions de poursuite changent. Aucun fichier de v2, d'un candidat combiné ou d'un ancien proxy n'est modifié.

## Règles fixées avant mesure

Les constantes suivantes ont été annoncées à l'agent principal après compilation et avant le premier match. Elles n'ont pas été ajustées à la lecture des résultats.

1. Le spawn ennemi et son périmètre de six cases sont exclus de toute navigation, farm compris.
2. Une poursuite dure au plus douze tours et reste à huit cases de son origine et douze de l'objectif de camp proche. Si aucun objectif proche n'existe, l'origine sert aussi d'objectif.
3. Trois tours immobile hors de portée d'attaque arrêtent la poursuite. Les anciennes dernières positions partagées ne prolongent pas sa durée.
4. Après un arrêt, douze tours sont réservés à la logique ordinaire de farm, de combat défensif et de dépôt.
5. Porter au moins vingt-quatre gemmes, ou assez pour gagner en les déposant, donne la priorité à la logique de dépôt.

Le rendez-vous initial/périodique de l'ancien proxy est conservé. Le périmètre du spawn peut aussi empêcher l'exploitation de camps proches du spawn adverse ; ce contrôle n'est donc pas une ablation pure de la seule durée de poursuite. La règle est volontairement stable et n'est pas optimisée contre un candidat particulier.

- Source de départ : `2498e533583dc23e794582938fd11102d9705e7766c3729d6eec38619c9760f6`.
- Source du contrôle figé : `89f847b6ce2977ef18a930f28110b4e357d890a78e7729047f7f8939d2e7763d`.
- WASM compilé/injecté : `2f8f0c7928bb7bff2ca5bff356556924eb8cbdbc96e1f293cac3ed8b22988bc3`.

## Comparaison sur neuf cartes et deux côtés

Les colonnes donnent les victoires du candidat évalué contre le même contrôle figé. Le contrôle apparaît lui-même comme `candidate` dans les JSON : il faut donc inverser leur champ `win` pour lire ce tableau.

| Carte | V2 | Investissement + esquive v5 | Hub v6 |
| --- | ---: | ---: | ---: |
| Collision | 1/2 | 1/2 | 1/2 |
| Corners | 0/2 | 0/2 | 0/2 |
| Elkring | 0/2 | 0/2 | 0/2 |
| Expanse | 2/2 | 2/2 | 2/2 |
| Interlock | 0/2 | 0/2 | 0/2 |
| Lanes | 2/2 | 2/2 | 1/2 |
| Monolith | 0/2 | 0/2 | 0/2 |
| Packs | 2/2 | 1/2 | 2/2 |
| Rows | 2/2 | 2/2 | 2/2 |
| **Total** | **9/18** | **8/18** | **8/18** |

V2 et combined ont dix-sept issues identiques. Sur packs côté A, V2 gagne 1014:904 ; combined perd 776:1032. Il n'y a pas de gain de victoire confirmé par ce contrôle pour l'ajout de l'esquive à l'investissement.

Hub conserve les deux victoires de packs, mais perd lanes côté B 980:1002, où v2 gagnait 1028:730. Sur corners, hub obtient 720 et 384 gemmes contre 1008, contre 0/0 pour v2 et 0/22 pour combined : le score augmente, les deux défaites restent présentes. Ces prototypes ne sont pas promus sur cette base.

| Candidat évalué | Source SHA256 | Matrice |
| --- | --- | --- |
| V2 `hidden-wolves` | `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd` | `20261015T082645774459Z` |
| `wolves-combined-v5` | `7d5ad71e039274f31fdc9c7b110324f679dc7d27d6ba42aeb79ecd7525d7df6e` | `20261015T082719243703Z` |
| `wolves-hub-v6` | `3b736ad8d997e919404587f7e153225b40f05d4d9de3a1f3ecf3db20054f1b8f` | `20261015T082906968081Z` |

Chaque dossier `replays/benchmarks/<matrice>/results.json` contient les empreintes source/WASM/SDK/CMake/cartes et confirme `inputs_stable: true`. Les 54 matchs complets ont zéro faute moteur et zéro exception interceptée, des deux côtés ; `scripts/check_benchmark.py` passe pour chaque matrice. Les résultats exacts, résumés de benchmark et résumés du décodage officiel sont aussi copiés dans `docs/research/benchmarks/<matrice>-results.json`, `<matrice>-summary.md` et `<matrice>-official-analysis-summary.json` ; aucun asset du visualiseur ni replay n'y est copié.

## Inspection officielle et portée

Les 54 replays sont décodés avec `scripts/inspect_replay.mjs`. Aucun `FuelExhausted` n'y apparaît. Le contrôle a zéro `Turn rollover` ; v2 en produit trois sur corners (Ryth aux tours 375/377 côté A ; Tavi au tour 282 côté B). Combined n'en produit aucun dans ses 18 rencontres. Hub produit 20 rollovers, tous au tour 1 : quatre champions de chaque côté sur expanse et six de chaque côté sur lanes. Ce coût d'initialisation est distinct d'une faute moteur ou d'une exception ; il ne faut pas revendiquer une absence générale de reprise de frame pour v2 ou hub. Aucun rollover de hub n'est observé sur corners dans cette cohorte.

Sur les deux corners contre v2, aucun champion du contrôle ne passe à six cases ou moins des positions initiales des champions adverses : distances minimales observées 13 et 9. Il réalise 21 et 19 captures, puis gagne, au lieu d'attendre au spawn adverse. Cette observation complète la règle statique qui exclut l'intégralité du spawn et de sa marge ; elle ne mesure pas chaque activation individuelle de poursuite, car aucun journal de poursuite instrumenté n'a été ajouté au bot figé.

Les analyses JSON sont dans `work/leashed-v5-v2/`, `work/leashed-v5-combined/` et `work/leashed-v5-hub/` du workspace parent. Le contrôle ne prouve pas que l'esquive n'a aucune valeur ; il montre que son fort bilan contre les anciens poursuivants ne suffit pas à établir cette valeur. Les résultats serveur de la release v2 restent **0/30**. Aucun de ces nouveaux prototypes n'a été envoyé au serveur par cette tâche.
