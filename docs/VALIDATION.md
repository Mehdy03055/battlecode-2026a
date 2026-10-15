# Vérifications — 15 octobre 2026

## V2 soumise et testée : 0/30, gain limité à rows

La v2 du commit `2468b569c107057c5e6b2a9a186f9c1e7fe504e5` est la soumission active `d44b187b-33e5-4aff-841d-93332b65e455`, état **Ready** vérifié après les matchs. ZIP `hidden-wolves-2026a-v2.zip` de 11915 octets, SHA `ef1315a99a4a8ee8f54311ef5733f77eeab970121dc93fdfaec3c9605dd84fd0`. Sources `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`, WASM `1fe1662a5db771e7886de07434892ba15ea8e43c26209453a2d97d17736be3de`.

Les 30 nouveaux défis sont tous perdus, avec notre équipe en A, en réutilisant les versions adverses via **Previous match**. Les neuf cartes sont couvertes pour chacun des trois adversaires ; collision est répétée, soit 27 paires distinctes. L'envoi a été explicitement autorisé ; il active aussi les matchs classés automatiques. Les six défis sont non classés et n'affectent pas l'Elo.

Sur rows, première capture 135→30 dans les trois comparaisons ; morts 4/8/5→0/0/0. Les scores déposés passent de 231/330/396 à 726/726/858. Sur les autres cartes, le score final ne progresse pas. Les durées et les trajectoires ne sont pas toutes identiques : corners contre Univardisty finit au 374 plutôt qu'au 333, sans gain de score.

Les 30 ZIP sont téléchargés et contrôlés : intégrité valide, stdout de notre équipe vide. Les 30 replays sont décodés avec le moteur officiel ; géométries, scores/tours et conservation des gemmes/morts concordent. Le décodeur officiel enregistre 59438 fins de tour **Yielded**, aucune **FuelExhausted** ni **Turn rollover** pour notre équipe. Il ne faut donc pas attribuer ces défaites à des suspensions de fuel observées. [Analyse et comparaisons](research/SERVEUR-V2.md).

Avant envoi, le même SHA source/WASM a terminé 144 matchs locaux complets sans faute ni exception de la candidate : 33/54 contre v1 et les deux références coordonnées, 85/90 contre starter et anciennes références. Sur les 36 matchs contre références coordonnées, 22 victoires contre 20 pour v1. Les anciennes références ont 25 exceptions dans la série 90 ; ces taux ne prédisaient pas le niveau réel.

[Release v2](research/RELEASE-V2.md), [coalition](research/COALITION-V2-2026-10-15.md), [fin de partie](research/COALITION-ENDGAME-V2-2026-10-15.md) et [revue](research/REVIEW-COALITION-V2.md) conservent les mécanismes et les limites. La v1 exacte reste dans `bots/wolves-release-v1`.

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
