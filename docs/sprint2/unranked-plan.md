# Plan des groupes non classés (Sprint 2)

Préparé le 21/10 à 13h30 (heure de Paris) dans la session cloud. Protocole : `docs/sprint2/JOURNAL.md`, partie 4. Quota : 50 groupes ; ce plan en utilise 16 par version (référence v60, puis chaque candidat), soit 48 pour la référence et deux candidats.

## Les 8 adversaires

Équipes classées entre 1 500 et 1 900 le 21/10 à 11h (heure de Paris), actives (plus de 1 100 parties, pas provisoires), aux drafts variés. Classement et rating à ce moment-là ; `delta7d` = progression sur 7 jours.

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
