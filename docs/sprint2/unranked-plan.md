# Plan des groupes non classés (Sprint 2)

Préparé le 21/10 à 11h20 (heure de Paris) dans la session cloud ; mis à jour le 21/10 à 23h55 (quota, jeux ciblés, notes de soumission) et le 22/10 à 00h30 (quota glissant, jeu 3). Protocole : `docs/sprint2/JOURNAL.md`, partie 4.

**Quota : 50 groupes sur une fenêtre glissante de 24 heures** (chaque groupe est rendu 24 heures après sa création ; corrigé le 22/10 à 00h30). Un passage complet (jeux 1 et 2) prend 16 groupes ; un jeu ciblé 5 à 8. Budget type d'une journée : jeux 1 et 2 pour un candidat (16) + deux ou trois jeux ciblés (15 à 24) + une réserve de 10.

## Les 8 adversaires

Équipes classées entre 1 500 et 1 900 le 21/10 à 11h20 (heure de Paris), actives (plus de 1 100 parties, pas provisoires), aux drafts variés. Classement et rating à ce moment-là.

| # | Équipe | Rang | Rating | Champions les plus joués | Identifiant |
|---|---|---|---|---|---|
| 1 | Micron | 271 | 1 569 | C&I, HoR, Vendetta | `695ddbdf-afd9-43bf-9988-2a98fdb0f750` |
| 2 | Palestine 🇵🇸 | 244 | 1 589 | Stellar, C&I, Ren | `c877bb23-a84a-4989-bd01-a88511d92cae` |
| 3 | Live Love Larp | 173 | 1 648 | HoR, Ren, Stellar | `292625c5-0f3a-49f0-a08a-9757b8f58658` |
| 4 | NotSoLonely | 140 | 1 679 | C&I, Ren, Stellar | `d9124ac1-e2c0-40ca-ba01-6297618af1dd` |
| 5 | Antifreeze | 110 | 1 715 | HoR, Marcella, Vesper | `2de3fa1c-2f18-4911-9d0d-c282886b9b34` |
| 6 | EggsAfter11AM | 85 | 1 753 | HoR, Ren, Stellar | `d4f3c646-d772-4f2c-805f-2d1e35337946` |
| 7 | Serious-Wyso | 61 | 1 793 | Vesper, Tavi, Ryth | `0c75a4f1-2e92-48e4-b1c1-384ddad80450` |
| 8 | bbl | 40 | 1 848 | Stellar, Tavi, C&I | `58cf3e57-7f17-4712-903c-88b3a27eb79d` |

## Les cartes et les côtés

- Jeu 1 : `00rushbait_v2,00rows,01gold_rush,01corridors,01big_world`
- Jeu 2 : `00ambush,00corners,00elkring,01shortcut,01fracture`
- Côtés : équipes impaires (1, 3, 5, 7) `a,b,a,b,a` ; équipes paires (2, 4, 6, 8) `b,a,b,a,b`. Chaque carte est ainsi jouée 4 fois de chaque côté.

## Les commandes (16 groupes par version)

Depuis un PC connecté (`cambc login`), à la racine du dépôt :

```sh
for t in 695ddbdf-afd9-43bf-9988-2a98fdb0f750 292625c5-0f3a-49f0-a08a-9757b8f58658 2de3fa1c-2f18-4911-9d0d-c282886b9b34 0c75a4f1-2e92-48e4-b1c1-384ddad80450; do
  cambc match-groups create $t --maps 00rushbait_v2,00rows,01gold_rush,01corridors,01big_world --sides a,b,a,b,a
  cambc match-groups create $t --maps 00ambush,00corners,00elkring,01shortcut,01fracture --sides a,b,a,b,a
done
for t in c877bb23-a84a-4989-bd01-a88511d92cae d9124ac1-e2c0-40ca-ba01-6297618af1dd d4f3c646-d772-4f2c-805f-2d1e35337946 58cf3e57-7f17-4712-903c-88b3a27eb79d; do
  cambc match-groups create $t --maps 00rushbait_v2,00rows,01gold_rush,01corridors,01big_world --sides b,a,b,a,b
  cambc match-groups create $t --maps 00ambush,00corners,00elkring,01shortcut,01fracture --sides b,a,b,a,b
done
```

Vérifier d'abord le nom des cartes avec `cambc maps list` (le catalogue de l'API les écrit avec des `_`, les fichiers téléchargés avec des `-`). Les groupes se jouent avec la soumission **active** au moment où ils passent : ne pas soumettre de candidat tant que les 16 groupes de la référence ne sont pas terminés.

## Lire les résultats

API publique : `/api/v1/match-groups?scope=all&team=0de32b86-5bad-4f5a-be64-a729408f1f35`, puis `/match-groups/<id>`. Pour chaque groupe : la `version` de l'adversaire (écarter la paire si elle a changé entre la référence et le candidat), le résultat et le score de chaque partie. Comparaison partie par partie (même adversaire, même carte, même côté) : test des signes sur les parties qui changent, et écart de gemmes.

## Jeu 3 (fiches à cycle, 22/10)

- Jeu 3 : `00packs,00collision,00contest,00swirl,00monolith`, mêmes équipes et mêmes côtés que les jeux 1 et 2 (équipes impaires `a,b,a,b,a`, paires `b,a,b,a,b`) ; référence jouée avec v65, puis le candidat (`tune-recall-c`).

## Jeux ciblés par carte (changement limité à une ou deux cartes)

Pour tester un changement qui ne touche qu'une ou deux cartes, sans dépenser 16 groupes : **la même carte cinq fois contre une équipe, côtés alternés**, puis la même chose contre d'autres équipes du tableau. Chaque groupe donne 5 parties sur la carte visée ; avec les 5 premières équipes (1 à 5), 25 parties pour 5 groupes ; avec les 8, 40 parties pour 8 groupes.

```sh
M=00elkring   # carte visée (nom de `cambc maps list`)
for t in 695ddbdf-afd9-43bf-9988-2a98fdb0f750 292625c5-0f3a-49f0-a08a-9757b8f58658 2de3fa1c-2f18-4911-9d0d-c282886b9b34; do   # équipes 1, 3, 5
  cambc match-groups create $t --maps $M,$M,$M,$M,$M --sides a,b,a,b,a
done
for t in c877bb23-a84a-4989-bd01-a88511d92cae d9124ac1-e2c0-40ca-ba01-6297618af1dd; do   # équipes 2, 4
  cambc match-groups create $t --maps $M,$M,$M,$M,$M --sides b,a,b,a,b
done
```

- **Deux cartes** (par exemple 00elkring et 00corners) : `--maps M1,M2,M1,M2,M1` avec les mêmes côtés ; sur 5 équipes, 15 parties sur M1 et 10 sur M2. Pour équilibrer, inverser l'ordre pour les équipes paires (`--maps M2,M1,M2,M1,M2`).
- **À vérifier au premier groupe** : que le site accepte une carte répétée dans `--maps`. Sinon, un jeu ciblé devient « la carte visée + 4 cartes de contrôle inchangées » (par exemple `--maps 00elkring,00swirl,00eight,00expanse,00interlock`), et seule la carte visée compte.
- **Une référence par jeu ciblé** : le même jeu (mêmes équipes, mêmes côtés, même ordre) joué avec la version active avant le changement, sauf si cette version a déjà ces parties. Deux passages = 10 groupes pour 25 paires.
- **Lecture** : `python3 scripts/sprint2/unranked.py --since <début de la référence> --split <heure de soumission du candidat> [--split2 <fin du candidat>]`. Le k-ième match d'une équipe sur une carte et un côté est apparié au k-ième de l'autre passage. Les fenêtres de temps ne doivent contenir que ce jeu : un jeu 2 joué dans la même fenêtre aurait aussi des parties sur 00elkring.
- **Lecture d'un jeu ciblé** : 25 paires donnent p < 0,05 au test des signes à partir de 18 meilleures contre 7 pires ; on lit aussi l'écart de gemmes médian.

## Notes de soumission

Chaque livraison vient avec la commande de paquet et une note d'une ligne en anglais (bot, commit, contenu, raison), que Dorian colle sur le site en soumettant le ZIP à la main :

```sh
cambc bundle BOT --output work/submit/BOT.zip
```

Exemple (v65) : `tune-recall 36fcf02: v62 + camp awake state from the engine, retreat out of reach then recall, elk groups in waves; deaths to camps halved locally.`

## Jeu 4 « loups » (cartes à loups, 23/10, E41)

- Jeu 4 : `00rows,00collision,00monolith,00gemfight,01gold_rush` : les cartes à loups (les experts y prennent 50 % ou plus de leurs gemmes sur des groupes à loups, `docs/sprint2/data/map-types.txt`) où `tune-wolf` change le jeu. 00lanes (44 %) en est retirée : les binômes y coûtent 35 % de nos gemmes en local (E40), `tune-wolf` y joue comme la version active. Mêmes équipes et mêmes côtés que les jeux 1 à 3 : équipes impaires `a,b,a,b,a`, paires `b,a,b,a,b` ; chaque carte est jouée 4 fois de chaque côté (8 groupes, 40 parties).
- Deux passages : d'abord avec la version active (référence), puis, une fois les 8 groupes terminés, avec `tune-wolf` soumis. Ne rien soumettre entre-temps.

```sh
W=00rows,00collision,00monolith,00gemfight,01gold_rush
for t in 695ddbdf-afd9-43bf-9988-2a98fdb0f750 292625c5-0f3a-49f0-a08a-9757b8f58658 2de3fa1c-2f18-4911-9d0d-c282886b9b34 0c75a4f1-2e92-48e4-b1c1-384ddad80450; do   # équipes 1, 3, 5, 7
  cambc match-groups create $t --maps $W --sides a,b,a,b,a
done
for t in c877bb23-a84a-4989-bd01-a88511d92cae d9124ac1-e2c0-40ca-ba01-6297618af1dd d4f3c646-d772-4f2c-805f-2d1e35337946 58cf3e57-7f17-4712-903c-88b3a27eb79d; do   # équipes 2, 4, 6, 8
  cambc match-groups create $t --maps $W --sides b,a,b,a,b
done
```

- Lecture : `python3 scripts/sprint2/unranked.py --since <début de la référence> --split <heure de soumission de tune-wolf>` (paires par équipe, carte et côté ; écarter une équipe dont la version a changé entre les deux passages).

## Jeu 5 (cristaux de téléportation, 23/10 au soir)

- Cartes : `00road_of_riches,01shortcut,01concentrated_wealth,01starvation,00great_wall` (les 5 cartes où `tune-tp` gagne le plus de rounds de marche, `docs/sprint2/JOURNAL.md`, E47) ; les 8 équipes du tableau, côtés `a,b,a,b,a` (équipes 1, 3, 5, 7) et `b,a,b,a,b` (2, 4, 6, 8) : 8 groupes, 40 parties.
- Deux passages : la version active d'abord (référence), puis `tune-tp` une fois soumis ; ne rien soumettre entre les deux. Lecture : `python3 scripts/sprint2/unranked.py --since <début de la référence> --split <heure de soumission de tune-tp>`.

```sh
T=00road_of_riches,01shortcut,01concentrated_wealth,01starvation,00great_wall
for t in 695ddbdf-afd9-43bf-9988-2a98fdb0f750 292625c5-0f3a-49f0-a08a-9757b8f58658 2de3fa1c-2f18-4911-9d0d-c282886b9b34 0c75a4f1-2e92-48e4-b1c1-384ddad80450; do
  cambc match-groups create $t --maps $T --sides a,b,a,b,a
done
for t in c877bb23-a84a-4989-bd01-a88511d92cae d9124ac1-e2c0-40ca-ba01-6297618af1dd d4f3c646-d772-4f2c-805f-2d1e35337946 58cf3e57-7f17-4712-903c-88b3a27eb79d; do
  cambc match-groups create $t --maps $T --sides b,a,b,a,b
done
```

## Jeu 6 « sac de Prism » (cartes où Prism perd le plus de gemmes au serveur, 23/10 au soir, E50)

- Jeu 6 : `00monolith,00elkring,01the_farm,01gold_rush,00collision` : les quatre pires cartes de Prism au serveur (v69 : 200, 194, 165 et 154 gemmes perdues par partie) plus 00collision. Mêmes équipes et mêmes côtés que les jeux 1 à 5 : équipes impaires `a,b,a,b,a`, paires `b,a,b,a,b` (8 groupes, 40 parties, chaque carte 4 fois de chaque côté).
- Deux passages, le 24/10 à partir de 11h (heure de Paris) : d'abord avec la version active (référence, 8 groupes), puis, une fois les 8 groupes terminés, avec `tune-prismsafe` soumis (8 groupes). Ne rien soumettre entre les deux. 00collision, 00monolith et 01gold_rush sont aussi dans le jeu 4 : si la version active est `tune-wolf` et que son passage du jeu 4 est déjà joué, ses parties sur ces trois cartes servent de référence en plus.

```sh
P=00monolith,00elkring,01the_farm,01gold_rush,00collision
for t in 695ddbdf-afd9-43bf-9988-2a98fdb0f750 292625c5-0f3a-49f0-a08a-9757b8f58658 2de3fa1c-2f18-4911-9d0d-c282886b9b34 0c75a4f1-2e92-48e4-b1c1-384ddad80450; do   # équipes 1, 3, 5, 7
  cambc match-groups create $t --maps $P --sides a,b,a,b,a
done
for t in c877bb23-a84a-4989-bd01-a88511d92cae d9124ac1-e2c0-40ca-ba01-6297618af1dd d4f3c646-d772-4f2c-805f-2d1e35337946 58cf3e57-7f17-4712-903c-88b3a27eb79d; do   # équipes 2, 4, 6, 8
  cambc match-groups create $t --maps $P --sides b,a,b,a,b
done
```

- Lecture : `python3 scripts/sprint2/unranked.py --since <début de la référence> --split <heure de soumission de tune-prismsafe>` (paires par équipe, carte et côté ; écarter une équipe dont la version a changé entre les deux passages). À lire en plus des victoires : les gemmes perdues par Prism à la mort et portées à la fin (résumés `.camstat`, ou la ligne `X` de `tune-prismsafe` dans `team-?.stdout` des replays).
- Quota : 16 groupes pour les deux passages (fenêtre glissante de 24 heures, 50 groupes) ; avec le jeu 5 (cristaux), 32 groupes en tout si les deux sont joués le 24/10.
