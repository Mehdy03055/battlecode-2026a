# Hidden Wolves — Battlecode 2026a

**Candidate v3 prête, pas encore envoyée : 52/72 victoires contre 38/72 pour v2 sur les mêmes quatre contrôles locaux, les neuf cartes et les deux côtés. Sept cartes progressent, deux restent stables en nombre de victoires ; quatre configurations individuelles régressent.** Le ZIP testé contient les sources de `wolves-candidate-v3-final`. [Release et limites](docs/research/RELEASE-V3.md).

**La v2 est envoyée, compilée et active. Elle perd encore les 30 défis contre hello, Mite et Univardisty of Shingtonwash.** Les versions adverses sont reprises des matchs v1 pour isoler notre changement. Les six défis couvrent les neuf cartes, soit 27 couples adversaire/carte et trois répétitions collision. [Résultats et replays v2](docs/research/SERVEUR-V2.md).

La coopération améliore nettement **rows** : première capture au tour 30 contre 135 avec v1 ; zéro mort dans les trois nouveaux replays. Les scores passent de 231 à 726 contre hello, 330 à 726 contre Mite et 396 à 858 contre Univardisty, mais restent insuffisants. Les autres cartes n'ont pas de gain de score. La v1 était aussi à 0/30 contre ces versions. [Historique v1](docs/research/SERVEUR-V1.md).

La source v2 soumise est le commit `2468b569c107057c5e6b2a9a186f9c1e7fe504e5`, SHA source `3e4f02a8…`. Le bot principal garde ce code ; les futures expériences restent séparées. [Identité de la release et validation locale](docs/research/RELEASE-V2.md).

Bot expérimental C++ pour Hidden Wolves ESILV. Les starters officiels restent intacts. [La validation](docs/VALIDATION.md) distingue sources testées, tests locaux et preuves serveur ; [BOT.md](docs/BOT.md) décrit les mécanismes et les hypothèses à vérifier.

## Installation

Python 3 et Git sont nécessaires. Depuis la racine du dépôt :

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
cambc init --yes
```

Sous Windows, activer avec `.venv\Scripts\Activate.ps1` dans PowerShell. Le CLI télécharge WASI SDK, CMake et Ninja. `init --yes` installe les SDK et exemples des quatre langages ; notre bot principal est en C++. Les sources existantes sont préservées lors d'un refresh.

## Compiler et tester

```sh
cambc build hidden-wolves
cambc run hidden-wolves starter-cpp --rounds 50
cambc run hidden-wolves starter-cpp --view
cambc run starter-cpp hidden-wolves --map maps/lanes.map26a --view
cambc maps pull
python3 scripts/benchmark.py hidden-wolves starter-cpp --jobs 4
python3 scripts/benchmark.py hidden-wolves wolves-meta wolves-leader wolves-economy --jobs 4
```

Le test de 50 rounds vérifie l'exécution, pas la qualité de la stratégie. Évaluer ensuite sur les 9 cartes, dans les deux positions A/B, avec des matchs complets. Les replays locaux sont dans `replays/` et s'ouvrent avec `cambc view chemin/du/replay.repl26a`.

## Organisation

- `bots/hidden-wolves/src/bot.cpp` : décisions de chaque champion.
- `bots/hidden-wolves/src/draft.cpp` : sélection des champions.
- `bots/starter-*` : références officielles pour comparaison.
- `sdk/`, `cmake/`, `cambc.toml` : fichiers fournis par CAMBC 2.1.6.
- `maps/` : les 9 cartes téléchargées le 15 octobre 2026.
- `docs/BOT.md` : mécanismes du bot, historique v1 et limites de validation.
- `docs/VALIDATION.md` : résultat serveur v1, provenance et tests locaux historiques.
- `docs/research/SERVEUR-V1.md` : les 30 résultats réels, replays et causes observées.
- `docs/research/ADVERSAIRES-2026A.md` : pourquoi des équipes gagnent ou perdent, avec mesures et liens de replays.
- `docs/COMPRENDRE.md` : synthèse française et priorités de développement.
- `docs/official/GameRules.md` : règles complètes et champions.
- `docs/official/BotAPICpp.md` : référence C++ complète.
- `docs/SOURCES.md` : provenance et date des ressources.
- `docs/research/ANALYSE.md` : recherche sur les anciennes compétitions et plan expérimental.
- `docs/research/CATALOGUE.md` : sources et niveau de consultation ; manifests JSON pour les rapports et dépôts.

## Préparer une soumission

```sh
cambc bundle hidden-wolves --output submissions/hidden-wolves-2026a-v2.zip
```

Téléverser le ZIP obtenu depuis la page Submissions, ou utiliser explicitement `cambc login` puis `cambc submit hidden-wolves`. La v2 est déjà soumise et testée ; cette commande prépare un nouveau ZIP à identifier séparément. Un envoi active le bot pour le classement automatique. Les ZIP, replays, caches, environnements et secrets ne sont pas versionnés.

## Travail en équipe

Créer une branche par amélioration et comparer aux références locales avant une pull request. Le starter est un test de régression ; il ne représente pas le niveau des équipes en tête. Conserver les starters comme références. Noter carte, position A/B et score pour chaque expérience. Les ressources officielles gardent leurs mentions de licence ; aucune licence nouvelle n'est appliquée à leur contenu.
