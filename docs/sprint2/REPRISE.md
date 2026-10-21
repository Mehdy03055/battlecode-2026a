# Reprise dans une session Claude Code cloud : optimisation du Sprint 2

Consigne pour la session cloud qui reprend le travail commencé le 21/10 au matin par la session de bureau de Dorian. Lire en entier avant de commencer. On travaille en français ; les messages de commit sont en anglais.

## Le but

Améliorer le bot sur **nos 10 cartes les plus faibles** avant le **verrouillage du Sprint 2, samedi 24/10 à 23h59 BST (00h59 heure de Paris)**. Pour chaque carte : proposer les idées qui ont le plus de potentiel, les essayer en local, puis contre de vrais bots en non classé. Tenir un journal clair : l'équipe doit pouvoir s'y retrouver.

## Ce qui est déjà fait (lire dans cet ordre)

1. `docs/sprint2/JOURNAL.md` : le journal. Parties 0 à 4 remplies : les patchs et ce qu'ils impliquent, la méta du patch 1.0.2, nos 10 cartes faibles, la vérification de la reconnaissance des cartes, le banc d'essai et le protocole non classé. **Tu continues ce fichier** (parties 5 et 6, et le résumé de la partie 0).
2. `docs/official/patch-notes-1.0.x.md` : le texte des patchs 1.0.0, 1.0.1 et 1.0.2.
3. `docs/sprint2/data/` : `weak.txt` (nos cartes classées), `ours.txt` (nos parties par carte et par patch), `meta.txt` (champions et compositions par carte en 1.0.2), `patches.txt`.
4. `docs/sprint2/context/` : `contexte-projet.md` (équipe, règles, outils) et `balance-change-20-10.md` (analyse de l'équilibrage du 20/10).
5. `CLAUDE.md` à la racine : le guide du dépôt. Attention, certaines parties datent d'avant le patch (moteur 0.0.3, SDK 2.2.5).

## Installer (une fois par session)

```sh
bash scripts/cloud/setup.sh
```

Le script installe `cambc` 3.0.4 (moteur 1.0.2, comme le serveur), télécharge sa chaîne de compilation avec curl (le client HTTPS de `cambc` refuse le certificat du proxy de la session), rafraîchit le SDK (3.0.4 : `sdk/` et `cambc.toml` changent dans ta copie, c'est normal) et copie les 35 cartes du pool (`maps/pool-2026-10-21/`) dans `work/pool/`. Il compile `bots/tune-ref` et joue une partie de contrôle. S'il échoue, corrige-le et note-le dans le journal.

Si `pip install cambc` ne passe pas, c'est que l'environnement n'autorise pas pypi.org et files.pythonhosted.org : demande à Dorian d'ajouter ces domaines (et github.com, objects.githubusercontent.com, release-assets.githubusercontent.com, 2026a.battlecode.co.uk) aux domaines autorisés de l'environnement cloud.

## Les bots

- `bots/tune-ref` : **la référence**, copie exacte du bot du serveur (v60, commit `53792dc`). Toute variante se compare à lui.
- `bots/tune-balance` : `tune-ref` plus les corrections mécaniques du patch (seuils de dépôt ÷ 2,75, table des stats des champions, portée réelle des camps dans `tileDanger`, croissance de l'or deux fois plus lente, dernier dépôt calculé selon la distance à l'autel). Écrite le 20/10, **jamais testée sous 1.0.2** : à mesurer en premier.
- `bots/tune-probe` : `tune-ref` qui affiche, au draft, la fiche de tactiques et le draft choisis (dans `team-a.stdout` du replay).
- `bots/tune-mapdump` : extrait une carte au format de `docs/maps/v100/`.
- Adversaires locaux : `wolves-v68`, `wolves-v14`, `hard-model-economic`, `hard-model-focus-leashed`, `camper`. Ils datent de l'ancienne économie.

Les dossiers `bots/tune-*` sont ignorés par Git (`.gitignore`) : ajoute les nouveaux avec `git add -f`.

## Méthode

### Le moteur est déterministe

Mêmes bots, même carte, même côté donnent la même partie. Une seule paire (côté A et côté B) par adversaire et par carte suffit ; répéter ne donne que des copies. Pour avoir plus de signal, on ajoute des **adversaires**, pas des répétitions. On compare une variante à `tune-ref` partie par partie.

Outil : `python3 scripts/gauntlet.py run BOT --opponents ... --maps ... --pairs 1 --jobs 2 --tag NOM`, puis `python3 scripts/gauntlet.py report work/gauntlet/A work/gauntlet/B`. Les noms de cartes sont ceux de `work/pool/` (par exemple `01gold_rush`). Compte 3 à 7 s par partie sur 2 cœurs, soit environ 500 parties par heure : choisis tes séries en conséquence.

### Renforcer le champ local (à faire d'abord)

Les adversaires locaux ne jouent ni Heart of Ruin, ni Vesper Vale, ni Vendetta, alors que la méta du patch 1.0.2 en est pleine (voir `docs/sprint2/data/meta.txt`). Crée 3 ou 4 « imitateurs » : des copies de `tune-ref` dont `preferred()` (`src/draft.cpp`) renvoie toujours une composition de la méta, par exemple :
- `tune-imit-hor` : Heart of Ruin, Ren, Ryth, Stellar, Marcella ;
- `tune-imit-str` : Vesper Vale, Vendetta, Marcella, Heart of Ruin, Ryth ;
- `tune-imit-classic` : Ryth, Stellar, Ren, Varg, Heart of Ruin.

Pour les cartes à 3 ou 4 champions, le draft s'arrête aux premiers de la liste.

Champ de test d'une carte : ces imitateurs, plus `wolves-v68` et `hard-model-economic`, des deux côtés, soit 10 à 12 parties par variante et par carte.

### Mesures

- Victoires, et surtout **l'écart de gemmes en fin de partie** (`gems` − `opp_gems` dans `results.jsonl`), bien plus sensible. Beaucoup de parties vont au round 2000 : le score à la fin compte.
- Une variante est **gardée** si, sur sa carte, elle n'a pas moins de victoires que `tune-ref` et si son écart de gemmes médian est meilleur, avec plus de parties améliorées que dégradées (test des signes). Les changements restent limités à une carte (`src/maps/<carte>.h`, une entrée dans `tactics.cpp` ou `draft.cpp`).
- Avant toute soumission : le candidat contre `tune-ref` sur les **35 cartes** avec le champ complet, pour vérifier qu'aucune autre carte ne régresse.

## Les idées à tester (du plus prometteur au moins sûr)

Idées générales :
1. **G1 : corrections mécaniques** (`tune-balance`). À mesurer d'abord sur les 10 cartes ; si elles aident, elles deviennent la base des variantes.
2. **G2 : moderniser le draft** carte par carte, avec les signaux de `meta.txt` en 1.0.2 : Vesper Vale (+7 à 1 700 ou plus, +15 à 1 900 ou plus), Vendetta (+9, +11), Marcella (+3, +5), Willow (+4, +8) ; Stellar et Ren sont sous l'attendu. Notre draft par défaut (C&I, Varg, Stellar, Tavi, Ren) est en décalage avec la méta. Le bot a déjà des plans d'achat pour Vesper, Vendetta et Marcella.
3. **G3 : jouer Heart of Ruin** (91 % des drafts à 1 900 ou plus). Le bot ne sait pas s'en servir : son S2 est un `ability_dash` (dash de 2 cases qui inflige 1,5 × Focus et étourdit à 1 case de l'arrivée), que `castAbilities()` n'utilise pas pour faire des dégâts ; son passif (+50 % de dégâts à 0 PV) va contre notre repli à 55 % de vie. C'est un changement global (`bot.cpp`), à signaler à l'équipe. Gros potentiel, mais plus long.

Idées par carte (voir `docs/sprint2/JOURNAL.md`, partie 3, et `docs/maps/v100/<carte>.txt`) :
- **00rushbait_v2** (−50) : la fiche vise nos 5 loups, qui ne valent plus que 4 gemmes (plus des amas) ; viser les élans g11, g13, g15, g17 ; seuils de dépôt 88/44 → environ 30/15.
- **00rows** (−40) : le bot dense de `src/rows/` prend la main (50×50, 9 groupes) ; l'essayer **désactivé**, pour que le bot normal joue avec la fiche `rows`. Puis le draft.
- **01gold_rush** (−31, 63 % des parties au round 2000) : carte inconnue du bot. La méta y joue Vesper, Marcella et Heart of Ruin (+41), et Vendetta (+29).
- **01corridors** (−21, 44 % au round 2000), **01big_world** (−18, l'échantillon le plus fiable : 54 parties), **01shortcut** (−12, 52 % au round 2000), **01fracture** (−11) : cartes inconnues ; créer une fiche (`squad`, `cycle` sur les meilleurs groupes, avec `scripts/balance/loops.py` et `groups.py` adaptés à `docs/maps/v100/`) et un draft.
- **00ambush** (−17), **00corners** (−16), **00elkring** (−15) : fiches existantes, écrites pour l'ancienne économie (amas ajoutés depuis) ; revoir les boucles et le draft.
- **00monolith** (pas dans les 10, mais cassée) : 20 groupes au lieu de 22, donc ni fiche ni draft spécifiques ; corriger la reconnaissance dans `tactics.cpp` et `draft.cpp`.

## Tester contre de vrais bots (non classé)

Le protocole est dans le journal, partie 4. En bref : **quota de 50 groupes non classés** ; 16 groupes (8 équipes classées entre 1 500 et 1 900 × 2 jeux de 5 cartes, côtés imposés) pour la référence v60, puis les mêmes 16 groupes pour chaque candidat soumis (deux candidats au plus).

- **On ne soumet qu'un candidat qui gagne en local, un à la fois, et après l'accord de Dorian dans le chat.** La soumission remplace aussi notre bot en classé. Revenir à la meilleure version si le candidat perd.
- `cambc login`, `cambc submit` et `cambc match-groups create` passeront peut-être pas depuis le cloud (même problème de certificat que pour les téléchargements). Essaie ; si ça échoue, prépare le ZIP (`cambc bundle BOT --output work/submit/BOT.zip`, hors de Git) et un plan de groupes (`docs/sprint2/unranked-plan.md` : identifiants d'équipes, cartes, côtés), et demande à Dorian de soumettre et de lancer les groupes depuis son PC (`cambc match-groups create TEAM_ID --maps ... --sides ...`) ou depuis sa session de bureau.
- Résultats : API publique (`/api/v1/match-groups?scope=all&team=0de32b86-5bad-4f5a-be64-a729408f1f35`, puis `/match-groups/<id>`). Vérifier la `version` des adversaires dans chaque groupe et écarter les paires où elle a changé.

## Rafraîchir la méta

```sh
python3 scripts/sprint2/fetch_catalog.py --since 2026-10-21T05:20:00Z --out work/sprint2/catalog.json
python3 scripts/sprint2/catalog_report.py work/sprint2/catalog.json --patch 1.0.2 --out docs/sprint2/data
```

API publique, sans connexion. Le patch peut encore changer : regarde `docs/sprint2/data/patches.txt` après chaque rafraîchissement, et relis les patch notes du site si un nouveau `patchId` apparaît. Les résumés détaillés (`.camstat` : objets, morts, captures) demandent d'être connecté : à demander à Dorian si besoin.

## Le journal

Dans `docs/sprint2/JOURNAL.md` :
- **Partie 0** : le résumé, toujours à jour (ce qui est fait, ce qui tourne, la prochaine étape).
- **Partie 5** : une entrée par essai, toujours le même modèle :

```
### E07 · 01gold_rush · draft Vesper, Marcella, HoR (22/10 14h10)
- Hypothèse : …
- Changement : bots/tune-gold-draft (src/draft.cpp, une ligne) ; diff : …
- Mesure : 12 parties contre tune-ref (champ : …) ; victoires 7 → 9 ; écart de gemmes médian −120 → +80 ; 8 meilleures, 2 pires, 2 identiques (p = 0,11).
- Décision : gardée / rejetée / à retester, et pourquoi.
```

- **Partie 6** : les décisions et les soumissions (version, heure, contenu, résultats en non classé et en classé).

Pousse sur la branche `claude/sprint2-cloud` après chaque série d'essais : l'équipe suit le travail par là. Ne pousse jamais sur `main`. Ne mets ni `.zip`, ni replays, ni `work/` dans Git.

## Calendrier

- Mercredi 21/10 : installation, champ local renforcé, G1 et G2 mesurés sur les 10 cartes.
- Jeudi 22/10 : idées par carte, premier candidat ; référence non classée (16 groupes) dès que le plan est prêt.
- Vendredi 23/10 : candidat 1 en non classé ; candidat 2 si besoin.
- Samedi 24/10 : soumission finale décidée avec l'équipe, **avant 23h59 BST**.
