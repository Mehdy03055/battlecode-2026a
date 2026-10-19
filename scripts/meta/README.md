# Méta par carte

Cet outil récupère les matchs classés du site, calcule la méta de chaque carte et l'affiche dans une interface. Il couvre :

- le choix des champions ;
- les objets achetés ;
- les stratégies jouées ;
- l'usage des téléportations.

Il produit aussi un fichier que le bot peut inclure pour adapter ses drafts et ses réglages carte par carte.

Il n'utilise que la bibliothèque standard de Python (3.9 ou plus récent). Il n'y a rien à installer. Tout ce qu'il écrit va dans `work/meta/`, qui est ignoré par Git.

## D'où viennent les données

| Donnée | Source | Connexion au site |
|---|---|---|
| Matchs, cartes, drafts dans l'ordre de pick, scores, ratings | API publique (`/api/v1/match-groups`) | non |
| Objets, consommables (cristaux et parchemins TP, verrous d'autel, control wards), kills, morts, or, dégâts, captures, dépôts, avec le round et la position | **résumés officiels des matchs** (`.camstat`) | oui |

Les résumés sont les fichiers du bouton « Summary » d'une page de match, et ceux des ZIP de la page *Match Database*. `camstat.py` est une réécriture en Python du décodeur du site. Il fait les mêmes vérifications, en particulier la somme SHA-256 et la lecture complète de chaque section, et il renvoie les mêmes champs que le bouton « Download JSON ». Un résumé pèse environ 45 Ko. Pas besoin de replay ni du visualiseur de cambc.

Le site limite les téléchargements de résumés à **1 200 par heure et par compte** (rafale de 100). L'outil respecte cette limite tout seul.

## Utilisation

Lancer les commandes depuis la racine du dépôt. Sous Windows, remplacer `python` par `py` si besoin.

### 1. Le catalogue, public

```sh
python scripts/meta/meta.py catalog --hours 12 --min-rating 1700
```

Cette commande parcourt les groupes de matchs classés des 12 dernières heures. Elle garde ceux où **les deux équipes** ont au moins 1 700 de rating, puis récupère le détail de chacun : 5 matchs par groupe. Les matchs de notre équipe sont toujours gardés, quel que soit leur rating (`--our-team`, par défaut « Hidden Wolves »).

Pour donner un ordre de grandeur, il y a environ 2 800 groupes de ce niveau en 12 heures, soit 14 000 matchs. La commande est incrémentale : relancée, elle ne retélécharge pas ce qu'elle a déjà.

### 2. Les résumés, en étant connecté

Il y a trois façons de les récupérer, au choix.

**A. Script pour la console du navigateur (recommandé, aucun mot de passe ni cookie à copier).**

```sh
python scripts/meta/meta.py console --limit 600
```

1. La commande écrit `work/meta/download_summaries.js`.
2. Ouvrir https://2026a.battlecode.co.uk en étant connecté, ouvrir la console (F12, onglet Console), coller le contenu du fichier et appuyer sur Entrée.
3. Laisser l'onglet ouvert. 600 résumés prennent environ 25 minutes. Le navigateur enregistre un fichier `summaries-AAAAMMJJ-HHMM.bin` dans Téléchargements, plus un fichier `-partN` tous les 300 résumés. Autoriser les téléchargements multiples si Chrome le demande.
4. Importer :

```sh
python scripts/meta/meta.py import "~/Downloads/summaries-*.bin"
```

Les matchs de notre équipe passent en premier, puis les mieux classés.

**B. Téléchargement direct avec le cookie de session.**

```sh
python scripts/meta/meta.py fetch --cookie-file work/meta/cookie.txt --limit 600
```

Pour remplir `work/meta/cookie.txt` :

1. Dans Chrome, connecté au site, ouvrir F12 puis l'onglet Network.
2. Recharger la page et cliquer sur une requête vers `/api/v1/...`.
3. Dans *Request Headers*, copier la valeur de `Cookie` et la coller seule dans le fichier.

Ce cookie donne accès à ton compte : ne le partage pas et ne le versionne pas. `work/` est ignoré par Git. La session expire : refaire la manipulation si la commande répond « Not signed in ». La variable d'environnement `BC_COOKIE` marche aussi.

**C. ZIP de la page Match Database.** On peut aussi télécharger un ZIP de la page https://2026a.battlecode.co.uk/game/match-database, colonne *Summaries*, puis lancer `python scripts/meta/meta.py import summaries-2026-10-18-part1.zip`. Chaque partie fait environ 240 Mo pour 10 000 matchs de tous niveaux. Seuls les matchs présents dans le catalogue sont gardés ; `--all` garde aussi les autres, mais sans équipes ni ratings. C'est utile pour des statistiques tous niveaux, beaucoup moins pour la méta du haut du classement.

### 3. L'interface et le flux pour le bot

```sh
python scripts/meta/meta.py build
```

Elle écrit trois choses dans `work/meta/` :

- **`meta.html`** : l'interface. C'est un seul fichier, à ouvrir dans le navigateur, qui marche sans serveur et hors ligne.
- **`meta_feed.json`** : pour chaque carte, la composition de référence et la plus jouée, les champions, les achats des gagnants, les TP, la cohésion, la taille des dépôts et l'ouverture.
- **`meta_feed.h`** : la même chose pour le bot en C++. Voir plus bas.

### Routine

```sh
python scripts/meta/meta.py update --cookie-file work/meta/cookie.txt
```

Enchaîne catalogue, résumés (s'il y a un cookie) et build. Sans cookie, faire `console` puis `import` à la main. `python scripts/meta/meta.py status` montre ce que contient la base.

## Travailler à plusieurs

L'équipe partage ses données par un **dépôt GitHub privé dédié**, distinct du dépôt du bot. Il n'y a rien à installer, puisque vous avez déjà git. `sync` fait lui-même le `pull`, le commit et le `push`.

Chacun garde sa base locale (`work/meta/meta.sqlite`). Seuls deux types de fichiers passent par le dépôt :
- des **paquets** de résumés : des ZIP qui ne changent plus une fois créés ;
- le **catalogue** de chacun : drafts et résultats de tous les matchs qu'il connaît.

Chaque membre écrit seulement ses propres fichiers, donc deux `push` ne peuvent pas entrer en conflit. Avec un seul `sync`, tout le monde a les mêmes données et la même interface.

### Mise en place, une fois

1. **Une personne crée le dépôt :** sur https://github.com/new, un dépôt **privé**, par exemple `battlecode-meta-data`, sans README. Elle invite les autres membres dans *Settings*, *Collaborators*.
2. **Chacun le clone à côté du dépôt du bot**, pas dedans :
   ```
   cd "C:\Dev\a4_esilv\cambridge battlecode"
   git clone https://github.com/<compte>/battlecode-meta-data.git
   ```
3. **Chacun lance un premier `sync`** depuis le dépôt du bot, en donnant le chemin du clone. Le chemin est retenu ensuite :
   ```
   python scripts/meta/meta.py sync "C:\Dev\a4_esilv\cambridge battlecode\battlecode-meta-data"
   ```

### Au quotidien

- **Récupérer les données de l'équipe :** `python scripts/meta/meta.py sync`, puis ouvrir `work/meta/meta.html`. La même interface est aussi copiée dans le clone, mais elle n'est pas versionnée.
- **Télécharger de nouveaux résumés**, une personne à la fois :
  1. `python scripts/meta/meta.py catalog`
  2. `python scripts/meta/meta.py sync` : récupère d'abord les paquets des autres, pour ne pas retélécharger leurs matchs.
  3. `python scripts/meta/meta.py console --limit 600`, puis coller le script dans Chrome.
  4. `python scripts/meta/meta.py sync` : importe les `summaries-*.bin` de tes Téléchargements, crée un paquet et le pousse sur GitHub.

`sync` fait quatre choses, dans l'ordre :
1. `git pull`, puis import des fichiers du script console présents dans les Téléchargements (`--downloads` pour un autre dossier) ;
2. import des catalogues (`catalogue/`) et des paquets (`paquets/`) des autres ;
3. création d'un paquet avec les résumés que personne n'a encore partagés, mise à jour de son propre catalogue, puis commit et `git push` ;
4. reconstruction de `meta.html`, `meta_feed.json` et `meta_feed.h`, dans `work/meta/` et dans le clone. Ces fichiers ne sont pas versionnés : un `.gitignore` les exclut.

Chaque paquet porte un nom du type `20261019-160058-dorian-903.zip` : date, auteur et nombre de résumés. L'auteur vaut `--name`, sinon le nom d'utilisateur Windows, et il est retenu après la première fois. Pour donner un ordre de grandeur : 900 résumés font un paquet d'environ 18 Mo et le catalogue de 16 000 matchs environ 1,2 Mo. GitHub refuse les fichiers de plus de 100 Mo, et un paquet contient au plus 1 000 résumés, soit environ 20 Mo.

**Sans GitHub :** `sync` marche avec n'importe quel dossier partagé synchronisé, par exemple un dossier de Google Drive pour ordinateur. Il ne lance alors aucune commande git (`--no-git` pour l'imposer).

### Règles

- **Ne jamais mettre `meta.sqlite` ni `cookie.txt` dans le dépôt de données.** La base est propre à chacun, et le cookie donne accès à ton compte.
- **Ne pas modifier, renommer ni supprimer les paquets.**
- **Un seul téléchargement de résumés à la fois dans l'équipe.** La page *Match Database* du site parle d'un « quota d'équipe » : les 1 200 téléchargements par heure sont probablement partagés. Toujours faire un `sync` avant `console`.
- **Si le `push` échoue** (pas de réseau, droits manquants), les fichiers restent dans le clone : le `sync` suivant les poussera.

## Lire l'interface

**Filtres :**
- *Niveau* : les deux équipes au-dessus d'un rating.
- *Période* : les dernières heures du jeu de données.
- *Échantillon min.* : en dessous, les lignes sont estompées.

**Mesures :**
- **Victoires** : survoler la case donne l'intervalle de confiance à 95 %.
- **vs attendu** : victoires moins victoires prévues par les deux ratings (formule Elo), en points. C'est la colonne à regarder pour juger un choix, parce qu'elle corrige le fait que les meilleures équipes jouent souvent les mêmes champions.

**Onglets :**
- **Champions** : pick, victoires, premier pick, ordre moyen. Sur « Toutes les cartes », s'y ajoutent le tableau des cartes et une matrice champion × carte.
- **Compositions** : équipes complètes dans leur ordre de pick habituel, et duos.
- **Objets** (résumés) : pour chaque champion, la répartition des shards par famille et par stat, l'ordre des emblèmes, les dix premiers shards et le round du premier achat.
- **Stratégies** (résumés) : la cohésion, le combat et les dépôts, puis le rythme des gagnants contre celui des perdants, et les ouvertures sur une mini-carte. Les seuils sont modifiables dans `build.py` (`THRESHOLDS`) :
  - Cohésion : calculée à partir de la position des champions tous les 10 rounds, que donnent leurs wards (posées à 2 cases au plus) et leurs gemmes. « Groupés » : en moyenne au moins 70 % de l'équipe à 5 cases les uns des autres. « Binômes » : sinon, au moins 60 % des champions ont un allié à 5 cases. « Dispersés » : le reste. Les équipes qui ne posent pas de wards ne sont pas classées.
  - Combat : part des dégâts faits aux champions. Agressif à partir de 25 % ou de 10 kills, farm sous 8 % avec au plus 2 kills.
  - Dépôts : gemmes par dépôt. Petits sous 45, gros sacs au-dessus de 100.
- **TP & consommables** (résumés) : cristaux et parchemins de téléportation achetés et utilisés, verrous d'autel, control wards, et si les équipes qui s'en servent gagnent plus.
- **Équipes** : qui joue la carte, avec sa composition habituelle.
- **Nous** : nos résultats et nos compositions face à la méta. Avec des résumés, s'y ajoute notre jeu face à celui des gagnants.

Les ouvertures sont ramenées au point de vue du spawn A : une partie jouée côté B est retournée par la symétrie de la carte. La géométrie vient de `docs/maps/new/<carte>.txt`. Si une carte a été modifiée depuis, l'outil s'en aperçoit en comparant avec les positions des résumés, et reconstruit la géométrie à partir de ces positions.

## Brancher le flux sur le bot

`meta_feed.h` reconnaît les cartes comme `tactics.cpp` et les scripts : par la taille, le nombre de groupes et l'empreinte de `mapfp.h`. Exemple dans `draft.cpp` :

```cpp
#include "meta_feed.h"
// ...
if (const auto* m = meta_feed::find(w, h, groups, mapFingerprint()))
    for (int i = 0; i < m->nDraft; ++i) order.push_back(m->draft[i]);   // composition de référence
```

Pour l'écrire directement dans un bot : `python scripts/meta/meta.py build --feed-out bots/wolves-alex/src/meta_feed.h`. Il apprend des équipes à 1 800 de rating ou plus ; `--feed-min-rating` change ce seuil.

Comme pour tout changement (voir `CLAUDE.md`) : brancher une carte à la fois, tester des deux côtés, confirmer sur le serveur. La composition de référence est celle qui gagne le plus au-dessus de ce que prévoit le rating, sur assez de parties. Ce n'est pas une garantie qu'elle convienne à notre bot.

## Pour un agent ou un script : `meta_feed.json`

`CLAUDE.md` rappelle aux agents (Claude Code…) de faire un `sync` avant de travailler sur une carte, puis de lire `work/meta/meta_feed.json` : l'interface HTML est faite pour les humains. Le fichier ne prend en compte que les équipes à `--feed-min-rating` (1 800 par défaut) ou plus.

```
{"generated": "2026-10-19 13:54 UTC", "minRating": 1800, "maps": [
  {"map": "corners", "w": 71, "h": 71, "groups": 30, "fp": 3130106,   // reconnaissance de la carte, comme tactics.cpp
   "sample": 629,                          // parties d'équipes à 1 800 ou plus sur cette carte
   "draft": ["Stellar", "Cassi & Issac", …], "draftIds": [4, 3, …],   // composition de référence, dans l'ordre de pick
   "draftGames": 51, "draftWin": 0.96, "draftVsExpected": 0.45,
   "popular": […], "popularGames": 741, "popularWin": 0.49,          // composition la plus jouée
   "champions": [{"champion": "Stellar", "pick": 0.95, "win": 0.49, "vsExpected": -0.014, "n": 1592}, …],
   "style": {                              // gagnants seulement, parties avec résumé
     "sample": 40, "squad": 0.62,          // part moyenne de l'équipe dans son plus grand groupe
     "depositGems": 55, "tpCrystals": 0.6, "tpScrolls": 0, "altarLocks": 1.2,
     "firstCapture": 23, "pace": [44, 132, …],   // gemmes déposées aux rounds 100, 200, 300, 400, 500, 750, 1000, 1500, 2000
     "opening": {"groups": [6, 0, 2], "share": 0.4, "centres": [[9, 15], …]},   // vu depuis le spawn A
     "builds": {"Stellar": {"sample": 40, "shards": [["Power Shard of Focus", 0.8], …],
                            "firstEmblems": ["Power Emblem of Focus", …], "tpCrystals": 0.5}, …}}}, …]}
```

Les ID de draft suivent `cambc::champion_draft` : 0 Ryth, 1 Vesper Vale, 2 Vendetta, 3 Cassi & Issac, 4 Stellar, 5 Prism, 6 Marcella, 7 Willow, 8 Ren, 9 Varg, 10 Tavi, 11 Heart of Ruin. Ce dernier n'existe pas encore dans notre SDK.

## Limites

- **Champions inconnus de notre SDK.** Le site connaît déjà un douzième champion, *Heart of Ruin*, et deux consommables absents de notre SDK : *Control Ward* et *Teleport Scroll*. L'interface les affiche. `meta_feed.h` ignore Heart of Ruin et le signale en commentaire.
- **Ce qui n'est pas mesuré.** Les recalls, les dashs et les sorts ne figurent pas dans les résumés.
- **Taille des échantillons.** Une carte reçoit environ 1/17 des matchs. 600 résumés font donc environ 35 matchs par carte : assez pour les tendances, pas pour trancher entre deux builds proches. Accumuler plusieurs récupérations.
- **Erreurs 401 passagères.** Le site renvoie parfois 401 pendant quelques secondes, même connecté. L'outil attend et réessaie avant d'abandonner.

## Fichiers

| Fichier | Rôle |
|---|---|
| `meta.py` | commandes `catalog`, `fetch`, `console`, `import`, `build`, `update`, `sync`, `status` |
| `api.py` | client HTTP : limites de débit, réessais, cookie |
| `camstat.py` | décodeur des résumés `.camstat` |
| `features.py` | extraction par match : achats, consommables, captures, dépôts, kills, rythme |
| `store.py` | base SQLite `work/meta/meta.sqlite` (catalogue, résumés, caractéristiques) |
| `build.py` | agrégats, interface, flux JSON et C++ |
| `viewer.html` | modèle de l'interface (les données y sont injectées par `build`) |

L'outil reprend des idées des outils existants. De `scripts/api/` (Alex) : le client de l'API publique et le script à coller dans la console pour les téléchargements qui demandent une connexion. Des `scripts/topdb_*` (Mehdy) : l'analyse par carte et la génération de plans pour le bot. Il les complète sans les remplacer : les replays complets et leur décodage restent utiles pour revoir une partie action par action.
