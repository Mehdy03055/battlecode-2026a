# Validation serveur — Hidden Wolves v1

15 octobre 2026. Envoi et défis explicitement autorisés par l’utilisateur.

Source : commit `a43dd761908a71514731fff2e00e9576b7d20dcc`. Version serveur v1, soumission `2cfe04ac-7914-4669-aca1-24dc04448edd`. SHA-256 du ZIP : `7b691608530eb10c38818d65ebbdd460995071520533c8a2c5bd0565d426cc34`.

**Résultat : 0/30 cartes gagnées contre hello, Mite et Univardisty of Shingtonwash.** Deux lots de cinq par équipe couvrent les neuf cartes ; collision est rejouée à l’identique. Il s’agit donc de 27 configurations différentes, avec trois répétitions déterministes. Nos adversaires locaux anciens ne prédisaient pas le niveau des véritables équipes.

Le premier lot utilise les bots courants ; le second sélectionne le bot du premier défi via « Previous match ». Les six défis sont non classés et n’affectent pas l’Elo. L’envoi active aussi le bot pour les matchs classés automatiques.

| Carte | hello : score et tours | Mite : score et tours | Univardisty : score et tours |
| --- | --- | --- | --- |
| collision | [22:1008, 430 tours](https://2026a.battlecode.co.uk/game/visualiser/efffa8e4-900e-40d2-b021-465dbccbf6d1) | [0:1010, 462 tours](https://2026a.battlecode.co.uk/game/visualiser/f3005fd0-9971-42ca-8902-2952e7bd9f1c) | [22:1020, 469 tours](https://2026a.battlecode.co.uk/game/visualiser/f98076e1-6b0d-4fd4-bebf-41982f01117b) |
| corners | [0:1030, 425 tours](https://2026a.battlecode.co.uk/game/visualiser/bb9974a2-6014-45d3-9825-ee055aa81579) | [0:1034, 330 tours](https://2026a.battlecode.co.uk/game/visualiser/98acf195-1d47-4508-8e98-0441ec019bdf) | [48:1012, 333 tours](https://2026a.battlecode.co.uk/game/visualiser/bee8e277-1f95-4957-84c6-55c76aa1e225) |
| elkring | [108:1008, 455 tours](https://2026a.battlecode.co.uk/game/visualiser/b95b98f5-d7fa-4f7a-b7a0-4b8cbd62af8c) | [72:1026, 473 tours](https://2026a.battlecode.co.uk/game/visualiser/226b22ba-83d7-4620-9ef7-e74d3b7776cf) | [0:1008, 369 tours](https://2026a.battlecode.co.uk/game/visualiser/7881bae5-640c-448e-9dbf-2879f23a9130) |
| expanse | [536:1010, 362 tours](https://2026a.battlecode.co.uk/game/visualiser/9f92fc9b-b6d1-466b-9a95-b9cae7874827) | [702:1016, 373 tours](https://2026a.battlecode.co.uk/game/visualiser/6374c6d3-2174-461b-a7ed-c142bed81e40) | [654:1016, 352 tours](https://2026a.battlecode.co.uk/game/visualiser/0dc8ce92-9708-48ff-a18a-873a0e6fbaf8) |
| interlock | [22:1088, 375 tours](https://2026a.battlecode.co.uk/game/visualiser/23a0d241-ca8f-408e-a1e0-e6dd092dc03e) | [232:1008, 401 tours](https://2026a.battlecode.co.uk/game/visualiser/8edd6681-3158-4e18-b29c-d3740d89f2af) | [22:1036, 334 tours](https://2026a.battlecode.co.uk/game/visualiser/7253898c-5831-4688-9a3e-93e14aa6084e) |
| lanes | [610:1022, 350 tours](https://2026a.battlecode.co.uk/game/visualiser/a49fda7c-c03d-41b1-843b-24c6bd7fac60) | [524:1016, 361 tours](https://2026a.battlecode.co.uk/game/visualiser/331cdeb5-18e1-4c2c-9aae-d5e1552aabea) | [454:1002, 363 tours](https://2026a.battlecode.co.uk/game/visualiser/b9a5158d-834c-4d24-bdcc-14b3ca19e565) |
| monolith | [322:1004, 411 tours](https://2026a.battlecode.co.uk/game/visualiser/aded3bdc-5856-49c5-9856-ab256a63ebf2) | [198:1010, 366 tours](https://2026a.battlecode.co.uk/game/visualiser/e88d9d33-6290-47e5-9604-d67bb0f04494) | [242:1004, 423 tours](https://2026a.battlecode.co.uk/game/visualiser/dd705e03-d934-4055-aa94-ecfd646d655e) |
| packs | [308:1004, 394 tours](https://2026a.battlecode.co.uk/game/visualiser/77bf02d5-d906-4da3-9faa-5903488eac54) | [396:1008, 402 tours](https://2026a.battlecode.co.uk/game/visualiser/a94552ea-7def-4d8f-86a8-ccf821c5de5d) | [444:1000, 410 tours](https://2026a.battlecode.co.uk/game/visualiser/a3a801fe-3037-430b-8772-c99034eec573) |
| rows | [231:1023, 366 tours](https://2026a.battlecode.co.uk/game/visualiser/6428a21b-cd19-4836-a1a1-c883d90c121e) | [330:1056, 433 tours](https://2026a.battlecode.co.uk/game/visualiser/967f431f-57c9-4d52-a868-a616c5b2bb8a) | [396:1056, 439 tours](https://2026a.battlecode.co.uk/game/visualiser/7720c3a7-675a-44c4-b13f-192137d573a2) |

## Ce que les premiers états extraits établissent

Nos 30 bundles contiennent le replay public et nos propres diagnostics. Les 30 stdout sont vides : aucune exception capturée n’y apparaît. Les snapshots du parseur officiel permettent une analyse de collecte, morts, canaux et positions. Un second décodage complet vérifie aussi les raisons de fin de tour, sans les inférer des logs.

**Calcul enregistré : notre bot a 59 671 fins de tour `Yielded`, zéro `FuelExhausted` et zéro `Turn rollover` sur les 30 archives.** Les adversaires ont 57 946 `Yielded`, zéro `FuelExhausted` et 17 événements distincts `Turn rollover` : hello quatre, Mite neuf, Univardisty quatre. Les noms et valeurs des raisons sont contrôlés contre l'énumération du décodeur officiel ; les rollovers ne sont pas assimilés aux raisons `FuelExhausted`. Aucun événement de ces deux types n'est enregistré pour notre équipe. Une garde interne fondée sur le budget, un trajet inutile ou une attente restent possibles et doivent être mesurés séparément.

Preuves : `analysis/FUEL-30.json`, `analysis/FUEL-30.csv` et les événements par champion dans `analysis/validated-turns/`, sous le dossier local `outputs/battlecode-server-v1/`. Les empreintes du CLI, du moteur WASM, du décodeur et de l'adaptateur identifient cette extraction. Les totaux incluent les trois collisions rejouées et ne constituent pas 30 observations indépendantes.

- **Collision contre Univardisty :** 20 morts de corps contre zéro, 218 gemmes acquises dont 196 perdues, six captures contre 32. La survie et le contrôle du combat dominent le déficit.
- **Corners contre Univardisty :** 21 morts de corps contre zéro, 192 gemmes acquises dont 144 perdues, quatre captures contre 21. Le premier combat décisif se déroule aux tours 23–44. Tavi n’a plus que 20/750 PV au tour 30.
- **Expanse contre Univardisty :** aucune mort des deux côtés, 16 captures contre 23, 724 gemmes acquises contre 1064. Ici, le déficit de cadence existe indépendamment du combat.
- **Rows contre Univardisty :** première capture au tour 135 contre 31, sept captures contre 17. Cassi, Issac et Stellar attaquent séparément, pendant que Tavi et Varg se déplacent jusqu’à la moitié ennemie sans farm précoce. Le coût de la dispersion est visible avant toute panne de dépôt.

Les morts comptent les corps : la mort liée de Cassi/Issac apparaît deux fois. Les nombres de gemmes acquises, déposées, portées et perdues sont contrôlés par conservation dans l’extraction des replays.

[L'audit économique d'Expanse](ECONOMIE-SERVEUR-EXPANSE.md) détaille les rotations, achats, rappels et rôles face aux trois équipes. Il distingue le déficit de ressources, les sacs non déposés et le contrôle local d'un changement d'ordre d'action.

## Adapter les tests et le bot

La composition courante d’Univardisty sur notre replay corners est **Willow, Ren, Ryth, Varg, Tavi**. Elle diffère du replay historique analysé plus tôt : reprendre une ancienne composition comme description de leur bot actuel serait incorrect. Leur ordre d’action observé commence par Ryth, puis Willow, Ren, Varg, Tavi, même si Ryth est le troisième choix.

Les tests locaux ajoutent deux adversaires figés de notre propre code : caster avec contrôles concentrés et groupe avec soigneur. Contre v1 sur collision/corners/lanes en A/B, ils font tomber ses résultats à 3/6 et 1/6 respectivement, sans défaut ou erreur interceptée. Ils reproduisent des pressions crédibles ; ils ne sont pas les codes privés des équipes adverses.

La suite porte sur la coopération entre farmers, le coût réel des trajets, la première capture, la menace des sorts à quatre cases et la protection des porteurs. Les modifications qui dégradent les parties complètes sont écartées même si leur mécanisme paraît plausible.

Les données brutes et JSON temporels sont livrés dans le dossier `outputs/battlecode-server-v1/` de cette conversation. Les fichiers ont été téléchargés via les liens du site, puis analysés hors navigateur avec le moteur officiel ; aucun accès au code ou aux diagnostics privés des adversaires.
