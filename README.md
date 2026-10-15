# Hidden Wolves — Battlecode 2026a

Le travail de Claude est conservé dans `bots/wolves-v4` et son historique Git. Sa dernière série récupérée, v11, perd les 60 défis contre six équipes du haut du classement. [Résultats serveur récupérés](docs/research/benchmarks/claude-v11-public-results.json).

La candidate retenue est **`bots/wolves-v14`**. La campagne de **4 032 configurations locales** compare v11, v12, v13 et v14 sur 56 modèles adverses : v14 gagne **803/1 008**, contre **766/1 008** pour v11, avec zéro exception interceptée pour v14. Sur les profils réservés, les deux sont à **204/252** : le gain contre de nouveaux adversaires n'est donc pas démontré. Les contre-bots plus difficiles donnent **24/36** à v14 contre **17/36** à v11. Ces programmes locaux ne sont pas le code privé des leaders. [Résultats, méthode et limites](docs/research/RECOVERY-V12.md).

Les anciennes soumissions v1/v2/v3 restent conservées. `bots/hidden-wolves` contient la v2 historique ; ne pas l'utiliser par erreur pour préparer le candidat v14.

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
cambc build wolves-v14
cambc run wolves-v14 starter-cpp --rounds 50
cambc run wolves-v14 starter-cpp --view
cambc run starter-cpp hidden-wolves --map maps/lanes.map26a --view
cambc maps pull
python3 scripts/benchmark.py hidden-wolves starter-cpp --jobs 4
python3 scripts/benchmark.py hidden-wolves wolves-meta wolves-leader wolves-economy --jobs 4
```

Le test de 50 rounds vérifie l'exécution, pas la qualité de la stratégie. Évaluer ensuite sur les 9 cartes, dans les deux positions A/B, avec des matchs complets. Les replays locaux sont dans `replays/` et s'ouvrent avec `cambc view chemin/du/replay.repl26a`.

## Organisation

- `bots/wolves-v14/src/bot.cpp` : candidat corrigé ; `src/rows/` conserve la politique spécialisée.
- `bots/wolves-v4/src/bot.cpp` : code récupéré de Claude, conservé pour les comparaisons.
- `bots/hidden-wolves/src/bot.cpp` : version v2 historique.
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
cambc bundle wolves-v14 --output submissions/hidden-wolves-2026a-v14.zip
```

Téléverser le ZIP obtenu depuis la page Submissions, ou utiliser explicitement `cambc login` puis `cambc submit wolves-v14`. Le candidat v14 est préparé localement ; sa compilation locale ne prouve pas son niveau face aux leaders réels. Un envoi active le bot pour le classement automatique. Les ZIP, replays, caches, environnements et secrets ne sont pas versionnés.

## Travail en équipe

Créer une branche par amélioration et comparer aux références locales avant une pull request. Le starter est un test de régression ; il ne représente pas le niveau des équipes en tête. Conserver les starters comme références. Noter carte, position A/B et score pour chaque expérience. Les ressources officielles gardent leurs mentions de licence ; aucune licence nouvelle n'est appliquée à leur contenu.
