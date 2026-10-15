# Vérifications — 15 octobre 2026

## Candidate v2 préparée, pas encore soumise

Le bot principal `bots/hidden-wolves` contient maintenant la coalition persistante validée, avec un capturateur par groupe, une attente des réapparitions locales et une valeur de récompense limitée aux gemmes nécessaires pour finir. Le draft reste celui de v1 ; les cartes dispersées conservent son farm solo. La v1 exacte est archivée dans `bots/wolves-release-v1`.

- Sources : `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd` ; WASM compilé identique au candidat figé testé.
- 22/36 contre les deux adversaires locaux coordonnés, contre20/36 pour v1 ; 11/18 directement contre v1.
- 85/90 contre les anciennes références et le starter, contre86/90 pour v1. Ces références ont25 exceptions interceptées : cette série sert surtout de contrôle de régression.
- Aucune faute moteur ni exception de la candidate sur ces144 rencontres complètes. Les16 rencontres ciblées supplémentaires sur rows sont également sans erreur de la candidate.
- Sur le cas rows B contre v1, le dépôt gagnant passe du tour675 au502 ; le détour par les monolithes disparaît.

Ces gains locaux restent modestes et ne comblent pas à eux seuls l'écart avec les leaders. [Release et limites](research/RELEASE-V2.md), [expérience endgame](research/COALITION-ENDGAME-V2-2026-10-15.md), [revue](research/REVIEW-COALITION-V2.md). La prochaine preuve nécessaire est une confrontation datée au serveur.

## Résultat serveur v1 : 0/30

La v1 a été compilée et exécutée sur le serveur, puis a perdu **30/30 parties** contre hello, Mite et Univardisty of Shingtonwash dans six défis non classés. Les neuf cartes sont couvertes pour chaque adversaire ; trois replays collision répètent les mêmes résultats, soit **27 couples adversaire/carte distincts**. Le candidat joue en A dans ces replays : cette série ne couvre pas les deux côtés comme les tests locaux. Lire [SERVEUR-V1.md](research/SERVEUR-V1.md) pour les scores et les liens publics.

Les anciennes victoires locales vérifiaient le fonctionnement contre nos références, mais n'établissaient pas le niveau compétitif. Les replays réels montrent des retards de première capture, une dispersion des champions et une survie insuffisante. Les modifications de code postérieures à la v1 restent à évaluer ; leurs résultats ne peuvent pas être attribués à la version soumise.

| Identité de la v1 | Valeur vérifiée |
| --- | --- |
| Commit source | `a43dd761908a71514731fff2e00e9576b7d20dcc` |
| SHA-256 des sources, méthode du benchmark | `55d4986567f7c0f8b860b78b5365c0da53daee97b0897c68af451cbeb5176677` |
| Soumission serveur | `2cfe04ac-7914-4669-aca1-24dc04448edd` |
| ZIP soumis | `hidden-wolves-2026a-v1.zip`, 9924 octets |
| SHA-256 du ZIP | `7b691608530eb10c38818d65ebbdd460995071520533c8a2c5bd0565d426cc34` |

Le manifeste, les 30 ZIP et l'analyse hors réseau sont conservés dans le dossier `outputs/battlecode-server-v1/` de la conversation, à côté du dépôt. `analysis/MATCHES-30.csv`, `analysis/MATCHES-30.json` et `analysis/VALIDATION.json` donnent les mesures et leur provenance ; `analysis/validated/` contient les événements et états temporels. Ces fichiers locaux ne sont pas inclus dans le dépôt Git.

Le parseur [inspect_replay.mjs](../scripts/inspect_replay.mjs) utilise le moteur WASM et les décodeurs du visualiseur officiel déjà installés avec `cambc 2.1.6`. Les 30 scores/tours concordent avec le manifeste relevé dans le navigateur ; les géométries concordent avec le pool officiel. Conservation des gemmes et correspondance morts observées/KDA vérifiées pour les 60 équipes. Les empreintes du CLI, du moteur, des décodeurs et de l'adaptateur sont enregistrées ; aucun asset officiel n'est redistribué.

Les 30 fichiers stdout de notre équipe sont vides. Le contrôle de calcul repose désormais aussi sur les événements officiels de fin de tour, et pas sur cette absence de logs. Le parseur vérifie les noms et valeurs de l'énumération installée (`Yielded=0`, `FuelExhausted=1`) et les libellés `End turn`/`Turn rollover` ; il refuse une raison champion inconnue ou manquante.

| Événements sur les 30 archives | Notre équipe A | Adversaires B |
| --- | ---: | ---: |
| Fins de tour champion `Yielded` | 59 671 | 57 946 |
| Fins de tour champion `FuelExhausted` | 0 | 0 |
| Événements distincts `Turn rollover` | 0 | 17 |

Aucun épuisement de fuel ni rollover de notre bot n'est donc **enregistré dans ces replays**. Cela n'exclut pas qu'une garde interne sur le budget ait supprimé une action, ni les pertes de temps dues aux trajets, soins ou choix d'objectifs. Les 17 rollovers adverses sont conservés séparément : quatre chez hello, neuf chez Mite et quatre chez Univardisty. Ils ne sont pas renommés en `FuelExhausted`. Les trois collisions répétées restent incluses dans ces totaux descriptifs.

Les compteurs par équipe/champion, événements et empreintes du décodeur figurent dans `analysis/FUEL-30.json`, `analysis/FUEL-30.csv` et `analysis/validated-turns/`. Le décodage des 30 archives et les vérifications de scores/cartes/conservation ont été rejoués avec cette version du parseur. Les diagnostics internes des adversaires ne sont pas disponibles. Les morts comptent les corps, y compris les deux membres liés Cassi/Issac.

## Historique local avant la soumission v1

- CLI officiel `cambc==2.1.6` dans `.venv`, WASI SDK 33 sur macOS ARM64.
- Compilation WASM réussie. Le compilateur signale un argument inutilisé `-mllvm -wasm-use-legacy-eh=false`.
- Série `20261014T233054680274Z` : **69/72 victoires**, toutes à 1000 gemmes ou plus. Les 9 cartes officielles sont jouées en A et B : 18/18 contre le starter, 51/54 contre nos trois références locales.
- Série de contrôle `20261014T233214323049Z` : **17/18** contre `wolves-mixed`, sur les mêmes 9 cartes en A et B, avec les sources du candidat inchangées. Cette quatrième composition n'a pas servi à régler la dernière correction de navigation, mais partage une grande partie de notre moteur ; elle ne constitue pas une validation indépendante forte.
- Sur ces 90 matchs complets : zéro faute moteur, zéro exception interceptée dans stdout, aucun score nul, aucune partie arrivée à 2000 tours. Contrôle automatique par `scripts/check_benchmark.py`.
- Les snapshots, empreintes de source/cartes et logs détaillés sont conservés dans `replays/benchmarks/`. Résultats et tableaux exportés dans `docs/research/benchmarks/`.
- `git diff --check` et syntaxe Python des scripts vérifiées.

ZIP ensuite soumis : `outputs/hidden-wolves-2026a-v1.zip`, identifié dans le tableau ci-dessus. Il contient seulement les sept fichiers de source du bot. L'intégrité ZIP est vérifiée.

Le chemin ZIP est donné relativement au dossier de cette conversation ; il n'est pas versionné dans ce dépôt. L'identité source exacte figure dans les manifestes JSON ; le code a été testé avant son commit Git.

## Ce qui reste à démontrer après ces tests

Aucun de ces adversaires locaux n'est le code privé de hello, Mite ou Univardisty. Les trois défaites de la série locale de 72 matchs indiquaient respectivement pertes en combat, sac non déposé à temps et cadence de collecte insuffisante. Elles ne décrivent pas à elles seules les trente défaites serveur. Lire [EVALUATION-LOCALE.md](research/EVALUATION-LOCALE.md) pour conserver la distinction.

Toute correction doit améliorer les cas problématiques sans réintroduire les blocages locaux, puis être confrontée aux équipes réelles sur plusieurs cartes et, lorsque possible, des deux côtés. Une compilation réussie et une nouvelle hausse contre nos variantes ne suffisent pas à conclure que l'écart serveur est comblé. Chaque résultat doit rester associé à son ZIP et à son identité source.

## Chaîne initiale

Les SDK, starters des quatre langages et les neuf cartes ont été récupérés via les outils officiels. Seul notre bot C++ est compilé et évalué ; les starters des autres langages ne sont pas validés ici. Les ressources officielles conservent leurs licences.
