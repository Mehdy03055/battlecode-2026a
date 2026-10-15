# Hidden Wolves — Battlecode 2026a

**Dernier résultat serveur documenté : v1 perd les 30 parties contre hello, Mite et Univardisty of Shingtonwash.** Les six défis non classés couvrent 27 couples adversaire/carte distincts ; collision est rejouée pour chaque équipe avec les mêmes résultats. Les victoires locales antérieures ne prédisaient pas ce niveau. Voir [les replays et l'analyse serveur](docs/research/SERVEUR-V1.md).

La **v2 locale est préparée, pas encore envoyée** : coalition persistante sur les groupes adaptés, un capturateur, rotation locale et priorité aux dernières gemmes nécessaires. Elle gagne22/36 contre nos deux adversaires coordonnés contre20/36 pour v1 ; ce progrès ne démontre pas encore une victoire contre les leaders. [Version exacte, validation et ZIP](docs/research/RELEASE-V2.md).

La v1 testée est le commit `a43dd761908a71514731fff2e00e9576b7d20dcc`. Les modifications ultérieures doivent être validées séparément. Les replays montrent une dispersion des farmers, des retards de capture et des pertes face aux sorts adverses ; une meilleure composition seule ne suffit pas à expliquer ni à corriger cet écart.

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

Téléverser le ZIP obtenu depuis la page Submissions, ou utiliser explicitement `cambc login` puis `cambc submit hidden-wolves`. La v1 a déjà été soumise et testée ; cette commande prépare un nouvel envoi à identifier séparément. Un envoi active le bot pour le classement automatique. Les ZIP, replays, caches, environnements et secrets ne sont pas versionnés.

## Travail en équipe

Créer une branche par amélioration et comparer aux références locales avant une pull request. Le starter est un test de régression ; il ne représente pas le niveau des équipes en tête. Conserver les starters comme références. Noter carte, position A/B et score pour chaque expérience. Les ressources officielles gardent leurs mentions de licence ; aucune licence nouvelle n'est appliquée à leur contenu.
