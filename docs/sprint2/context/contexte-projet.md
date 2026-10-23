# Contexte du projet : Cambridge Battlecode 2026a (Hidden Wolves)

À lire au début de chaque conversation de ce projet. Mis à jour le 19/10/2026 au soir.

## Balance change du 20/10 au matin
- Un patch d'équilibrage est actif à partir du 20/10 au matin : gemmes des camps divisées par environ 3 (loup 22 → 4, élan 36 → 15, amas 24 → 7 ; monolithe inchangé à 200), or divisé par 2, kill à 100 or, élan à portée 4, monolithe à portée 5, nouveau camp golem, wards rechargées en 10 rounds, Altar Lock à 5 coups, nerfs de C&I, Stellar, Varg, Ren et Ryth.
- Analyse complète, lignes du bot à changer et plan : `claude/balance-change-20-10.md`.
- **Tout ce qui est daté d'avant le 20/10 décrit l'ancien équilibrage** : les chiffres de méta ci-dessous, `claude/meta-cartes-15-17.md` (les plans R1/R2 sur les loups et S1 à 4 cases ne tiennent plus) et `claude/maths-strategie-propositions.md` (les seuils EOQ sont à diviser par environ 3). Pour la méta, ne garder que les parties d'après le patch (`meta.py build --since ...`).

## L'équipe et les dépôts
- Équipe **ESILV - Hidden Wolves**, Cambridge Battlecode 2026a (moteur 0.0.3, SDK `cambc` 2.2.5 avant le patch). On travaille en français ; les messages de commit sont en anglais.
- Dépôt du bot : GitHub `Mehdy03055/battlecode-2026a`. Sur le PC de Dorian : `C:\Dev\a4_esilv\cambridge battlecode\battlecode-2026a`.
- Dépôt de données de méta (privé, créé par Dorian, coéquipiers invités) : `battlecode-meta-data`, cloné **à côté** du dépôt du bot, jamais dedans.
- Le guide de référence du dépôt est `CLAUDE.md` à sa racine : à lire avant toute modification. Autres documents : `ETAT-BOT-V59.md` (état du bot, résultats serveur par carte), `MATHS-STRATEGIE.md` (idées et tests statistiques), `docs/maps/new/<map>.txt` (plans des cartes), `docs/official/` (règles et API C++, à réexporter après le patch).

## Le bot actif
- `bots/wolves-alex`. Depuis le 19/10 à 20h09 (heure de Paris), le serveur joue le commit `53792dc` de Dorian : la v59 (`9ade46a`) plus les tactiques de rushbait-v2 et de swirl (branche `dorian-maps-15-17`, fusionnée dans `main` par la PR #4, `471bd9a`). Détails et suivi dans `claude/meta-cartes-15-17.md`. Il est issu de `wolves-v68`. Les anciens `bots/wolves-vXX` sont de l'historique : ne pas les modifier.
- Comportement par carte : `src/tactics.cpp` + `src/maps/<map>.h`, draft dans `src/draft.cpp`, scripts experts dans `src/script_data.h` (généré). Un changement = une carte, testé avec `scripts/gauntlet.py` ; le serveur tranche (≈ 51 % de victoires en ligne contre 88 % en local).
- **Le moteur est déterministe** : mêmes bots, même carte, même côté donnent la même partie. Une seule paire par adversaire et par carte suffit (`--pairs 1`), contrairement à ce que dit la docstring de `scripts/gauntlet.py`. `wolves-v63` et `wolves-v68` jouent aussi les mêmes parties sur certaines cartes. Comparer deux versions partie par partie.

## Outil de méta par carte (`scripts/meta`)
- Ajouté par Dorian le 19/10 (commit `e21f599`, fusionné dans `main` par la PR #3). Python standard uniquement. Mode d'emploi complet : `scripts/meta/README.md`.
- Ce qu'il calcule, carte par carte, à partir des parties classées et de leurs résumés officiels (`.camstat`) : drafts et champions (victoires et écart à l'attendu d'après l'Elo), objets achetés, cristaux de téléportation, Altar Locks, wards, cohésion (groupé, par paires, dispersé), rythme, dépôts de gemmes.
- Utilisation courante : `python scripts/meta/meta.py sync` (la première fois avec le chemin du clone de `battlecode-meta-data`). `sync` récupère les données des autres, partage les siennes, puis reconstruit `work/meta/meta.html` (interface), `meta_feed.json` (pour les agents) et `meta_feed.h` (pour le bot).
- Ajouter des données (une personne à la fois, quota d'environ 1200 résumés par heure) : `catalog`, `sync`, `console --limit 600` (script à coller dans la console Chrome connectée au site), puis `sync`.
- Juger un choix sur l'écart à l'attendu (« vs attendu ») et sur la taille d'échantillon, pas sur le taux de victoire brut.
- `store.py` ne garde du `patchId` que la partie avant « : » : après le patch, filtrer par date (`--since`) si la version ne change pas.
- Ne jamais mettre `meta.sqlite` ni un cookie dans le dépôt de données.
- Une version partagée de l'interface existe en artifact (privée à Dorian) : https://claude.ai/artifact/UY63QnbXm2fPVsbRTMnStY

## Premiers constats (19/10, avant le patch : 16 225 parties cataloguées, 903 résumés)
- Sur nos 300 parties analysées : 47 % de victoires. Nous n'achetons jamais d'Altar Lock ni de téléportation, alors que nos adversaires achètent 4,8 locks par partie (1,4 posés). Nous capturons moins (17 contre 21,5) et plus tard (première capture au round 37 contre 31), mais mourons moins (5 contre 7).
- Équipes du haut du classement : 63 % de jeu dispersé, 24 % groupé, 13 % par paires ; 0,32 cristal de téléportation utilisé par partie.
- Par champion et par round, nous mourons 1,5 à 3 fois plus souvent que les gagnants du haut sur 12 cartes sur 16 (voir `claude/maths-strategie-propositions.md`). Avec le kill à 100 or, ce défaut coûte deux fois plus après le patch.

## Règles Git et soumission
- Ne jamais commit, push, soumettre (`cambc submit`) ni supprimer de fichiers sans accord explicite. La soumission remplace le bot de l'équipe : à décider en équipe.
- Les expériences vont sur une branche puis en PR ; l'auteur fusionne lui-même sa PR (comme Alex pour les PR #1 et #2).
- Ne jamais commit de `.zip`, de replays `.repl26a` ni `.vscode/`.

## Notes techniques pour Claude
- Quand la conversation est reliée au PC de Dorian, le dépôt est monté dans la VM sous `~/mnt/battlecode-2026a`. Ne jamais y écrire `work/meta/meta.sqlite` (lecture seule : `sqlite3` avec `mode=ro`).
- La VM ne peut supprimer des fichiers qu'une fois la suppression autorisée par Dorian (Git en a besoin pour ses fichiers de verrou). Les commits marchent alors depuis la VM : `git -c core.autocrlf=true`, auteur `ikseno <dorian.courcelle@gmail.com>`.
- Ni la VM ni le conteneur n'atteignent GitHub ou le site du jeu (erreur 403) : push, PR, `cambc` et `scripts/api` se lancent sur le PC de Dorian, par des scripts PowerShell dans `work/` (ignoré par Git). Tester ces scripts avec `pwsh` et de faux `git`/`gh`/`cambc` avant de les donner.
- Vue depuis la VM, Git affiche des fichiers « modifiés » qui ne diffèrent que par les fins de ligne Windows : vérifier avec `git -c core.autocrlf=true status`.
- `cambc maps pull` renvoie une erreur HTTP 303 (corrigé dans la prochaine version de `cambc`) : télécharger les cartes à la main depuis le site, dans `work/pool`. Pour l'instant, seules rushbait-v2 et swirl y sont.
- Compiler sans `cambc` : WASI SDK 33 et `cmake/CMakeLists.txt` du dépôt (`-DBOT_DIR=... -DBC_SDK=<repo>/sdk`).
- Scripts d'analyse du patch dans `work/balance/` du dépôt (ignoré par Git ; la VM ne garde rien entre deux sessions) : `balance.py` (potentiel par carte), `groups.py` (groupes classés), `loops.py` (boucles de camps), `champs.py` (stats des champions).
