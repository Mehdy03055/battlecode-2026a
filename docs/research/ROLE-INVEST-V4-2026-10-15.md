# Rôle Varg et investissement après dépôt — v4 locale, 15 octobre 2026

## Version et limites

Le candidat figé est `bots/wolves-role-invest-v4`. Il part de `wolves-rotation-role-v3` (`73ea0fe83c9c00de3046589292abdf2f8b2d425b2f7847eda1558648b7ffa5d8`). La release serveur `hidden-wolves` reste la v2 (`3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`), inchangée.

Le candidat v4 n'a pas été soumis. Les résultats serveur de v2 restent0/30. Les adversaires de laboratoire sont nos programmes locaux ; ils ne sont pas les bots des leaders. L'objectif de victoire en350–375 tours sur rows sans pression n'est pas atteint : les rencontres simples terminent aux tours430/444.

## Mutation isolée et raison

Le replay réel de v2 sur rows montre Varg terminer avec1080or et aucun objet. V3 lui attribue désormais le premier groupe de loups, tandis que les quatre autres travaillent les deux autres groupes. Son cycle de dépôt offre un endroit précis pour investir sans abandonner un combat.

Le diff v3→v4 ajoute onze lignes : seul le Varg ayant un rôle dédié rappelle immédiatement après un dépôt, lorsque son sac est vide, qu'il est adjacent à un autel, qu'il possède150or avant son premier emblème ou300or ensuite, et qu'aucun ennemi n'est visible. Un camp endommagé infligeant des dégâts à portée3 empêche ce rappel. Les achats, compétences, statistiques de départ, affectations et autres champions sont inchangés.

La restriction à l'autel distingue cette expérience d'un rappel universel qui pouvait interrompre le combat d'un groupe. Aucun ticket de rappel supplémentaire ni changement du protocole de huit octets n'est ajouté.

## Preuve d'investissement et cadence

Les14 premiers matchs complets sur rows sont extraits par `scripts/inspect_replay.mjs`, avec le visualiseur et le décodeur officiels.

| Mesure contre v2 / proxies, sans pression | V3 côtéA | V4 côtéA | V3 côtéB | V4 côtéB |
| --- | ---: | ---: | ---: | ---: |
| Tour de victoire | 450 | 430 | 475 | 444 |
| Or dépensé par Varg | 540 | 1890 | 1080 | 1350 |
| Or restant à Varg | 1350 | 0 | 540 | 540 |
| Gemmes déposées par Varg | 462 | 462 | 396 | 462 |
| Morts de Varg | 0 | 0 | 0 | 0 |

Le temps de fin diminue de4,4% côtéA et6,5% côtéB. Le candidat bat aussi V3 dans les deux confrontations directes1056:924. Ce sont des effets locaux mesurés, pas une preuve de supériorité contre les équipes du classement.

Varg réalise son premier achat au53 : force50→80 et PV maximum1000→1400. CôtéA il achète encore aux tours191,309,417 et atteint365 de force ; côtéB aux207 et336, atteignant260. Aucun gain de stat n'est injecté artificiellement.

Les trois groupes sont conservés. CôtéA, captures réparties7/5/5,17 captures en430 tours ; côtéB7/5/5,17 captures en444. Les premiers passages restent30:g0,61:g2,96:g4 côtéA et30:g1,60:g3,94:g5 côtéB. Les14 replays du candidat indiquent zéro `FuelExhausted` et zéro reprise de frame au tour suivant.

La formation des quatre autres reste un facteur limitant : côtéA, ses captures des deux groupes ont lieu aux61,96,145,192,220,277,297,355,399,426, soit environ41 tours par capture après la première. Le rappel/achat de Varg accélère sa progression mais ne suffit pas à produire le rythme de350–375 tours demandé.

## Validations figées

| Cohorte | V3 | V4 | Dossier v4 |
| --- | ---: | ---: | --- |
| Rows ×2 côtés ×7 opposants, dont V3 | — | 14/14 | `20261015T055449888133Z` |
| 9 cartes ×2 côtés ×v2 et2 proxies | 32/54 | 32/54 | `20261015T081124070007Z` |
| 9 cartes ×2 côtés ×4 anciennes références et starter | 86/90 | 86/90 | `20261015T081226311389Z` |

Les14 rencontres ciblées recoupent certaines configurations globales et ne sont pas des échantillons indépendants supplémentaires. Les54 rencontres de V3 proviennent de `20261015T055332237863Z`, ses90 rencontres de `20261015T055402772043Z`.

Aucune victoire ne devient une défaite, ni l'inverse, entre V3 et V4 dans les144 configurations globales appariées. Le gain démontré porte sur la cadence et les achats de rows, pas sur le nombre global de victoires. Contre les deux proxies :22/36 pour V3 et V4 ; contre v2 :10/18.

Pour le candidat : zéro faute moteur, zéro exception interceptée, zéro stagnation0:0 dans les trois matrices. `scripts/check_benchmark.py` passe. Les deux côtés des14 et54 rencontres ont zéro faute/exception. Dans les90 rencontres d'anciennes références, les adversaires produisent26 exceptions interceptées, avec zéro faute moteur : ce contrôle est moins probant que les comparaisons directes propres. Tous les fichiers de résultats portent `inputs_stable: true` et les empreintes des sources, WASM, SDK, CMake et cartes.

Les défaites fortes persistantes incluent collision, interlock et certains côtés de corners/lanes. Le financement d'un farmer ne corrige pas le focus adverse, les contrôles et les engagements trop coûteux.

## Empreintes et bundle concret

- Sources v4 SHA256 : `ba9931ba81eaa76876bda13118eba02a7fef6773b1fee674c043f220e88f14da`.
- WASM compilé/injecté SHA256 : `5bac235264acb7d4fdba6b033290689ff3fe72ab80645f999ff64ff2bebc5dc5`.
- Bundle local : `submissions/role-invest-v4-candidate/wolves-role-invest-v4.zip`,12518octets.
- Bundle SHA256 : `bdfdb24e4c6c3d1d520dd945035d4266ae97b1a19efed86e78bb1eea55f64f0f`.

Les sept fichiers source du ZIP ont été comparés octet pour octet aux sources testées. Ce bundle est un candidat concret de revue, non envoyé. Sa promotion et tout test serveur restent à décider par l'agent principal avec l'autorisation utilisateur appropriée.
