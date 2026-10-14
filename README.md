# Hidden Wolves — Battlecode 2026a

Bot C++ pour Hidden Wolves ESILV : farm coordonné, sélection de sorts, navigation, retour aux autels et achats comparés sur le pool officiel. Le starter officiel reste intact. Lire `docs/BOT.md` et l'analyse des replays pour comprendre les décisions et leurs limites.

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
- `docs/BOT.md` : stratégie actuelle, protocole et limites de validation.
- `docs/research/ADVERSAIRES-2026A.md` : pourquoi des équipes gagnent ou perdent, avec mesures et liens de replays.
- `docs/COMPRENDRE.md` : synthèse française et priorités de développement.
- `docs/official/GameRules.md` : règles complètes et champions.
- `docs/official/BotAPICpp.md` : référence C++ complète.
- `docs/SOURCES.md` : provenance et date des ressources.
- `docs/research/ANALYSE.md` : recherche sur les anciennes compétitions et plan expérimental.
- `docs/research/CATALOGUE.md` : sources et niveau de consultation ; manifests JSON pour les rapports et dépôts.

## Préparer une soumission

```sh
cambc bundle hidden-wolves -o submissions
```

Téléverser le ZIP obtenu depuis la page Submissions, ou utiliser explicitement `cambc login` puis `cambc submit hidden-wolves`. La préparation du dépôt ne soumet aucun bot au concours. Les ZIP, replays, caches, environnements et secrets ne sont pas versionnés.

## Travail en équipe

Créer une branche par amélioration et comparer aux références locales avant une pull request. Le starter est un test de régression ; il ne représente pas le niveau des équipes en tête. Conserver les starters comme références. Noter carte, position A/B et score pour chaque expérience. Les ressources officielles gardent leurs mentions de licence ; aucune licence nouvelle n'est appliquée à leur contenu.
