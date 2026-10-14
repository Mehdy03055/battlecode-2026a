# Vérifications — 15 octobre 2026

## Version proposée pour un premier test serveur

- CLI officiel `cambc==2.1.6` dans `.venv`, WASI SDK 33 sur macOS ARM64.
- Compilation WASM réussie. Le compilateur signale un argument inutilisé `-mllvm -wasm-use-legacy-eh=false`.
- Série `20261014T233054680274Z` : **69/72 victoires**, toutes à 1000 gemmes ou plus. Les 9 cartes officielles sont jouées en A et B : 18/18 contre le starter, 51/54 contre nos trois références locales.
- Série de contrôle `20261014T233214323049Z` : **17/18** contre `wolves-mixed`, sur les mêmes 9 cartes en A et B, avec les sources du candidat inchangées. Cette quatrième composition n'a pas servi à régler la dernière correction de navigation, mais partage une grande partie de notre moteur ; elle ne constitue pas une validation indépendante forte.
- Sur ces 90 matchs complets : zéro faute moteur, zéro exception interceptée dans stdout, aucun score nul, aucune partie arrivée à 2000 tours. Contrôle automatique par `scripts/check_benchmark.py`.
- Les snapshots, empreintes de source/cartes et logs détaillés sont conservés dans `replays/benchmarks/`. Résultats et tableaux exportés dans `docs/research/benchmarks/`.
- `git diff --check` et syntaxe Python des scripts vérifiées.

ZIP proposé : `outputs/hidden-wolves-2026a-v1.zip`, 9924 octets. SHA-256 : `7b691608530eb10c38818d65ebbdd460995071520533c8a2c5bd0565d426cc34`. Il contient seulement les sept fichiers de source du bot. L'intégrité ZIP est vérifiée.

Le chemin ZIP est donné relativement au dossier de cette conversation ; il n'est pas versionné dans ce dépôt. L'identité source exacte figure dans les manifestes JSON ; le code a été testé avant son commit Git.

## Ce qui reste à démontrer

Aucun de ces adversaires locaux n'est le code privé de hello, Mite ou Univardisty. Les défaites restantes indiquent respectivement pertes en combat, sac non déposé à temps et cadence de collecte insuffisante. Lire `docs/research/EVALUATION-LOCALE.md` pour le détail.

Le bot n'a pas encore été téléversé au moment de cette validation. Le site indique que le nouvel envoi devient immédiatement actif dans le classement. La réussite d'une compilation locale ne confirme pas encore la compilation sur le serveur. Le ZIP et la version seront associés à tout test serveur ultérieur.

## Chaîne initiale

Les SDK, starters des quatre langages et les neuf cartes ont été récupérés via les outils officiels. Seul notre bot C++ est compilé et évalué ; les starters des autres langages ne sont pas validés ici. Les ressources officielles conservent leurs licences.
