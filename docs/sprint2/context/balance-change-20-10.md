# Balance change du 20/10/2026 : ce qui change pour nous

Analyse du 19/10 au soir, pour Dorian, avant l'activation du patch le 20/10 au matin. Elle porte sur le bot du serveur (`bots/wolves-alex`, commit `53792dc`), les 17 cartes de `docs/maps/new/` et la base de méta (16 225 parties, toutes d'avant le patch). Scripts de calcul dans `work/balance/` du dépôt (ignoré par Git) : `balance.py`, `groups.py`, `loops.py`, `champs.py`, à lancer sur `docs/maps/new`. Aucun fichier suivi par Git n'a été modifié.

## Premiers résultats sur le serveur (20/10, 03h00-06h00 UTC)

Patch `1.0.0` (le `patchId` commence par `1.0.0:`), 4 025 parties classées dans `work/meta/meta.sqlite` (catalogue du 20/10 à 06h13 UTC). Script : `python work/balance/post_patch.py`, sortie complète dans `work/balance/post_patch-0600.txt`.

- **Nouveau pool de 21 cartes** : les anciennes, préfixées `00` (00ambush, 00collision, 00contest, 00corners, 00eight, 00elkring, 00expanse, 00fragment, 00interlock, 00lanes, 00monolith ; plus de rows, packs, pilgrimage, rushbait-v2, stampede, swirl), et 10 nouvelles en `01` : 01big_world, 01boss_battle, 01broken_curve, 01concentrated_wealth, 01corridors, 01elk_arena, 01fracture, 01gold_rush, 01hooks, 01islands. Le bot ne connaît pas les `01` : il y joue les réglages par défaut et le draft général (C&I, Varg, Stellar, Tavi, Ren). Le pool a changé avant l'équilibrage : à 02h50 UTC, des parties en `0.0.3` se jouaient déjà sur 01hooks et 01concentrated_wealth.
- **Un nouveau champion**, absent des notes de patch et du SDK 2.2.5 : identifiant de draft 11, choisi dans 3 à 5 % des drafts, plutôt gagnant (+2 à +40 points vs attendu, n = 7 à 19 par carte).
- **Nous : 50 victoires sur 90, pour 44,9 attendues (+6 points, ±5).** Le bot actuel ne s'est pas effondré. Échantillons de 2 à 9 parties par carte, trop petits pour juger une carte.
- **Ma projection de durée était trop pessimiste.** Sur les anciennes cartes, la durée médiane a été multipliée par environ 2,1 (projection : environ 3) : ambush 1 410 rounds, collision 1 354, corners 1 132, eight 1 262, elkring 933, expanse 1 184, interlock 1 460, lanes 1 138, monolith 1 250. Les équipes capturent une plus grande part du potentiel, et la plupart des parties se finissent encore à 1 000 gemmes. Vont au round 2000 : 00contest (80 % des parties), 01boss_battle (83 %, gagnant médian à 0 gemme : l'or départage), 01gold_rush (53 %), 00fragment (36 %), 01corridors (24 %), 01elk_arena (18 %). Les points 2 et 9 ci-dessous restent vrais, mais pour 6 cartes sur 21, pas 10 sur 17.
- **Méta : rien n'a encore bougé.** C&I, Stellar, Ren, Varg et Ryth restent dans 75 à 98 % des drafts, à ±3 points de l'attendu : les équipes n'ont pas encore adapté leurs bots. Premiers signaux, à confirmer : **Tavi est en dessous presque partout** (−17 sur 01fracture, −14 sur 00expanse, −12 sur 01big_world, n ≈ 110-130), et il est dans notre draft général. Marcella et le nouveau champion sont au-dessus sur beaucoup de cartes, mais avec n = 10 à 20. Prism est en dessous (−15 à −38).

Préparé ce matin (ignoré par Git) : `bots/tune-ref` (copie exacte du bot du serveur, `471bd9a`), `bots/tune-balance` (points 1 à 7 et 9 de la partie 5, plus la portée des camps dans le bouclier de Varg et dans le retour au spawn ; vérifié à la compilation contre le SDK 2.2.5), `bots/tune-mapdump` (extracteur de cartes : golems, réglages du moteur, stats des champions), `work/balance/matin.ps1` (mise à jour de `cambc`, `maps pull`, extraction des cartes, catalogue, gauntlet `tune-ref` contre `tune-balance` sur le nouveau pool), `work/balance/post_patch.py`.

## En bref (analyse du 19/10, avant le patch)

1. **Les gemmes sont divisées par 3, l'or par 2.** Loup 22 → 4 gemmes, élan 36 → 15, amas de gemmes 24 → 7 ; le monolithe garde ses 200 gemmes. Sur une carte, le potentiel de gemmes tombe à 22-42 % de l'actuel (100 % sur contest).
2. **La course à 1 000 devient une partie au round 2000.** Au rythme médian actuel, 7 cartes sur 17 n'atteignent plus 1 000 gemmes avant le round 2000, et 3 autres y arrivent entre les rounds 1 930 et 1 970. Ce qui compte : les gemmes tributées au round 2000, puis l'or gagné, puis les kills. Les gemmes portées à la fin ne comptent pas.
3. **Les loups ne valent presque plus que de l'or** (4 gemmes pour 1 350 PV). Les élans, les amas de gemmes et les monolithes deviennent les cibles. Nos boucles sur les loups (rushbait-v2, swirl, packs, collision) et les scripts experts (rows, expanse, lanes, monolith), enregistrés sur des courses à loups, sont à refaire.
4. **Plus de tir sans risque** : les élans frappent à 4 cases (la portée des sorts), le monolithe à 5. Le plan S1 de stampede (tirer sur le troupeau à 4 cases) ne marche plus. Le monolithe doit maintenant être tanké.
5. **Un kill rapporte 100 or** : 2,5 loups, ou 5 amas d'or (avant : 0,55 loup). Nous mourons 1,5 à 3 fois plus que le haut du classement : chaque mort nous coûte maintenant deux fois plus.
6. **Notre draft perd le plus** : C&I, Stellar, Varg, Ren et Ryth sont tous nerfés. Mais ce sont aussi les piliers de la méta : on ne change le draft qu'avec des données d'après le patch.
7. **Dans le code** : des seuils de gemmes calibrés sur l'ancienne économie (44, 22, 88), une table de stats des champions écrite en dur, une portée des camps fixée à 3, une croissance de l'or trop optimiste. Tout est listé plus bas, avec les lignes à changer.

---

## 1. L'économie, carte par carte

Potentiel de gemmes de toute la carte : somme, sur les groupes, de gemmes / réapparition. « Projection » : durée médiane d'aujourd'hui × ancien potentiel / nouveau, c'est-à-dire en capturant la même part du potentiel qu'aujourd'hui. Les nerfs des champions rallongent encore ; une meilleure rotation des camps raccourcit (un rythme deux fois meilleur divise la projection par 2).

| Carte | Gemmes/round, avant → après | Durée médiane aujourd'hui | Projection |
|---|---|---|---|
| rows | 12,9 → 4,6 (35 %) | 380 | 1 074 |
| monolith | 16,3 → 5,7 (35 %) | 436 | 1 246 |
| elkring | 6,0 → 2,5 (42 %) | 576 | 1 382 |
| corners | 17,1 → 5,7 (34 %) | 535 | 1 596 |
| expanse | 18,7 → 5,9 (32 %) | 506 | 1 604 |
| ambush | 11,9 → 4,1 (35 %) | 590 | 1 695 |
| swirl | 31,0 → 9,6 (31 %) | 582 | 1 873 |
| eight | 10,1 → 3,3 (33 %) | 639 | 1 936 |
| stampede | 6,0 → 2,2 (37 %) | 714 | 1 947 |
| packs | 8,7 → 2,4 (27 %) | 533 | 1 969 |
| contest | 2,7 → 2,7 (100 %) | 2 000 (53 % des parties) | 2 000 |
| lanes | 20,1 → 4,5 (22 %) | 459 | 2 050 |
| interlock | 8,1 → 2,6 (32 %) | 662 | 2 062 |
| rushbait-v2 | 10,3 → 3,0 (29 %) | 658 | 2 259 |
| collision | 10,4 → 3,3 (32 %) | 735 | 2 316 |
| fragment | 3,7 → 0,95 (26 %) | 747 | 2 894 |
| pilgrimage | 8,8 → 2,5 (28 %) | 816 | 2 895 |

L'or tombe à 47-57 % (67 % sur contest). Les parties durent 2 à 3 fois plus longtemps : l'or gagné sur une partie entière augmente, et les champions finissent plus forts qu'aujourd'hui. En fin de partie, ce n'est plus la vitesse de kill qui limite, mais la réapparition des camps qu'on contrôle.

## 2. Les camps

| Camp | PV | Force | Portée | Gemmes | Or | Réapparition | Gemmes / 1 000 PV | Gemmes / round de réapparition |
|---|---|---|---|---|---|---|---|---|
| Loup | 1 350 | 20 | 3 | 22 → **4** | 90 → 40 | 40 | 16 → 3 | 0,55 → 0,10 |
| Élan | 2 400 | 60 | 3 → **4** | 36 → **15** | 160 → 90 | 60 | 15 → 6,3 | 0,60 → 0,25 |
| Amas de gemmes | 500 | 0 | – | 24 → **7** | 0 | 50 | 48 → 14 | 0,48 → 0,14 |
| Amas d'or | 500 | 0 | – | 0 | 35 → 20 | 50 | – | – |
| Monolithe | 20 000 | 200 | 3 → **5** | 200 | 300 | 150 | 10 | 1,33 |
| Golem (nouveau) | 5 000 | 120 | 4 | 36 | 160 | 80 | 7,2 | 0,45 |

- **Loups** : le pire camp en gemmes, mais toujours le plus sûr (20 de force). Utile tôt, ou pour l'or.
- **Élans** : 67 % des gemmes de rushbait-v2, 62 % de swirl, 75-78 % de collision, corners, eight et interlock. Ils frappent maintenant à 4 cases : aucun lanceur de sorts n'est hors de portée.
- **Amas de gemmes** : le meilleur rapport gemmes/PV, sans aucun risque, mais petits (7).
- **Monolithe** : inchangé en gemmes, donc il pèse 3 fois plus : 58 % des gemmes de rows (le groupe g6, deux monolithes et deux amas, 414 gemmes), 47 % de monolith, 100 % de contest. Il frappe à 5 cases, au-delà de toute attaque : il faut un tank qui encaisse 200 par tour (environ 57 tours pour 5 champions de base à 350 de dégâts par tour, soit plus de 11 000 dégâts).
- **Golem** : aucun sur les 17 cartes actuelles, donc de nouvelles cartes ou des cartes modifiées arrivent sans doute. C'est un demi-monolithe : 36 gemmes toutes les 80 rounds, la meilleure source après le monolithe. Il n'existe pas dans l'enum `camp_type` du SDK 2.2.5, mais le bot lit ses stats auprès du moteur (`base_stats()` appelle `sdk_camp_design`) : il devrait le traiter comme un camp ordinaire. À vérifier avec le nouveau SDK.

**Boucles de camps** (calculateur grossier `work/balance/loops.py` : 260 de dégâts d'équipe, sans combats ni dépôts ; utile pour comparer, pas comme chiffres absolus) :

| Carte | Boucle | Gemmes/round avant → après |
|---|---|---|
| rushbait-v2 | nos 5 loups (cycle actuel de `rushbait.h`) | 1,31 → 0,24 |
| rushbait-v2 | nos élans g11 → g13 → g15 | 1,25 → 0,52 |
| swirl | g18 → g10 → g11 (cycle actuel de `swirl.h`) | 1,96 → 0,56 |
| swirl | g6 ↔ g13 (KKgg et GKK, à 18 et 21 pas) | 2,77 → 1,10 |

Une boucle sur les loups garde 18 à 29 % de son rendement, une boucle sur les élans environ 40 %. Sur rushbait-v2, l'ordre s'inverse : les loups battaient les élans, les élans valent maintenant le double.

## 3. Les champions

« DPS camp » : force + sorts / 8 + force / 8 pour un reset d'attaque (Varg : splash ×2 sur les camps groupés). « Par shard » : DPS gagné par shard de la meilleure statistique.

| Champion | DPS camp | PV | DPS par shard | Avec 15 shards |
|---|---|---|---|---|
| Cassi | 47,5 (=) | 700 → **600** | 3,75 → 3,25 (−13 %) | −7 % |
| Issac | 45 (=) | 900 | 5,3 → **3,4 (−37 %)** | −24 % |
| Stellar | 77,5 → 66 (**−15 %**) | 750 | 4,25 → 3,8 | −13 % |
| Varg | 112 → 90 (**−20 %**) | 1 000 | = | −8 % |
| Ren | 56 → 51 (−9 %) | 900 | = | −4 % |
| Ryth | 69 → 63 (−8 %) | 1 200 | = | −4 % |
| Tavi | 67 → 68 (=) ; étourdissement 220 → 140 | 750 | = | = |
| Prism | 60 (=) + 1 de Focus par gemme portée | 700 (PV/shard 75 → 60) | 3,5 → 2,5 | −13 % sans sac |
| Marcella | 63 → 66 ; + 2 or par gemme tributée | 1 200 | = (Focus/shard 10 → 15) | +2 % |
| Willow | 51 → 62 (**+22 %**) ; soin 315 → 360 | 700 | = | +11 % |
| Vesper Vale | 51 → 56 (+11 %) ; or +33 % | 900 | = | +4 % |
| Vendetta | 79 (=) | 800 | 5,6 → 6,75 (**+20 %**) | +10 % |

- **Notre cœur de draft est nerfé** (C&I, Stellar, Varg, Ren, Ryth). C&I perd surtout en fin de partie (Issac −37 % par shard), alors que les parties s'allongent.
- **Prism** devient une porteuse : avec 50 gemmes, son sort étourdissant passe de 135 à 195 (270 avec 100). Elle doit porter le sac sans mourir : le tueur prend le sac.
- **Marcella** : si elle tribute les gemmes de l'équipe, 2 or par gemme. Un monolithe tributé lui rapporte 400 or. Sur contest, où l'or gagné départage 23 % des parties, c'est énorme. À vérifier : le texte ne dit pas si les gemmes tributées par ses alliés comptent.
- **Willow** (soin de 360 tous les 8 tours) et les tanks (Ryth, Marcella : 1 200 PV, Marcella insensible aux étourdissements) prennent de la valeur sur les cartes à monolithe. Willow faisait déjà +23 points vs attendu sur ambush (n = 48).

## 4. Système

- **Kill : 100 or.** Les combats deviennent la première source d'or relative, pour le haut du classement (16 kills par partie sur swirl). Pour nous, c'est surtout un coût : réduire nos morts devient le levier n°1 (voir `claude/maths-strategie-propositions.md`).
- **Wards : 10 rounds de recharge.** Une ward devient un poste d'observation fixe. Le bot vérifie déjà `ward_cooldown()` avant de poser (`capture()`), et les scripts rattrapent l'échec : rien ne casse. Les adversaires nous suivront moins bien dans les buissons.
- **Altar Lock : 5 coups au lieu de 3** (10 or). Un verrou posé sur l'autel adverse pendant ses derniers tributs, en fin de partie, peut décider du score au round 2000. En défense, le bot ne fait frapper le verrou que par le porteur : 5 tours seul.

---

## 5. Ce qui casse dans notre bot

Lu sur `main` (`471bd9a`). Le bot lit déjà auprès du moteur les gemmes et l'or des groupes (`gem_value()`, `gold_value()`), les PV, la force et la portée des camps (`base_stats()`), les stats des champions en jeu (`me.strength()`, `damage_amount()` des sorts), l'or des kills, la recharge des wards et les PV des verrous. Ce qui suit ne se met pas à jour tout seul.

| # | Où | Problème | Correction proposée |
|---|---|---|---|
| 1 | `maps/tactics.h` l. 12 : `depGems = 44, depMidGems = 22` | Seuils de dépôt en gemmes : avec 3 fois moins de gemmes par round, le porteur garde son sac 3 fois plus longtemps. La formule EOQ dit Q* ∝ r (gemmes par round). | 16 et 8 (×0,36) |
| 2 | `maps/rushbait.h` l. 21-23 : 88 / 44 / 15 | 88 gemmes = 22 loups : le sac n'est presque jamais déposé, et il est perdu à la mort | à refaire avec le nouveau cycle (point 8) ; départ proposé 30 / 15 / 20 |
| 3 | `maps/expanse.h` l. 8 : 120 / 60 | idem | 44 / 22 |
| 4 | `bot.cpp` l. 1426 (`fightEnemies`), 1572 (`assist`), 1852, 1857 (`shopping && gems >= 44`) | « Gros sac » fixé à 44 : avec un sac de 30 gemmes (deux élans), le bot se bat comme s'il n'avait rien | un seul paramètre `P_BIG_BAG = 16` |
| 5 | `bot.cpp` l. 44-70 : `baseDps()`, `baseHealth()` | Anciennes stats : les DPS des alliés (`campDps`, utilisés par `pickGroup` et le ralliement) sont surestimés | varg 92, stellar 88,4, tavi 68,1, ren 50,6, ryth 63,1, marcella 65,6, vesper 56,25, willow 61,9 (cassi, issac, vendetta, prism inchangés) ; `baseHealth` : cassi 600 |
| 6 | `bot.cpp` l. 464 : `campDps` × (1 + min(2, round/350)) | Croissance par l'or calibrée sur l'ancien revenu : avec deux fois moins d'or, l'équipe est jugée capable d'encaisser des camps trop forts | round/700 |
| 7 | `bot.cpp` l. 484 (`tileDanger`), l. 1099-1100 (anneau de ralliement de `farm()`) | Portée des camps fixée à 3 : un élan (4), un golem (4) ou le monolithe (5) frappent des cases jugées sûres | ajouter `range = c.attack_range()` à `CampView` et l'utiliser |
| 8 | `maps/rushbait.h`, `swirl.h`, `packs.h`, `collision.h` : `cycle` | Boucles sur les loups (voir la partie 2) | rushbait : élans g11 → g13 → g15 (→ g17), dépôt à l'autel du bas ; swirl : tester g6 ↔ g13 ; packs : ajouter les élans g6 ; collision : à recalculer |
| 9 | `bot.cpp` l. 1857 : `round > 1940` | Le dernier dépôt ne tient pas compte de la distance, alors que presque toutes les parties iront au round 2000 | déposer dès que `round + dAltar + (gems + 9) / 10 + 15 >= 2000` |
| 10 | `bot.cpp` l. 844 : `goldW` = 0,1875, réduit aux rounds 300 et 600 | L'or fait maintenant 65 % de la valeur d'un loup (43 % avant), et le calendrier suppose des parties de 600 rounds | tester 0,1875 contre 0,08, et un calendrier étiré (900 / 1 800) |
| 11 | `script_data.h` (rows, expanse ×2, lanes, monolith) | Courses enregistrées sur les loups (rows : 77 % des gemmes étaient des loups, lanes 82 %, monolith 61 %). Le premier achat (entre les rounds 17 et 272 selon le champion) échouera, faute d'or, et le champion repassera au bot normal ; avant, il rejoue à l'aveugle des déplacements prévus pour l'ancienne économie | option `P_SCRIPTS` (scripts et draft associé) ; comparer avec et sans |
| 12 | `deposit()` l. 1212-1231 | Verrou à 5 coups : seul le porteur le frappe | les alliés à 3 cases frappent aussi (plus tard) |

Les points 1 à 7 et 9 sont mécaniques et sans ambiguïté. Les points 8, 10 et 11 demandent des tests.

## 6. Ce que ça change dans nos chantiers

- **`claude/meta-cartes-15-17.md`** :
  - rushbait-v2 : R1 et R2 (squad sur nos 5 loups, dépôts à 88/44) deviennent mauvais. La squad reste, mais sur nos élans. Le correctif du blocage au spawn (R3) reste valable ;
  - stampede : S1 (troupeau à 4 cases) est mort : les élans frappent à 4. Le troupeau vaut 132 gemmes au lieu de 360, mais il reste la seule source de gemmes. S4 (sacs partagés, retour par notre moitié) et S5 (or aux lanceurs) restent valables ;
  - swirl : W1 (g18 → g10 → g11) garde 29 % de son rendement ; regarder g6 et g13.
- **`claude/maths-strategie-propositions.md`** :
  - EOQ : la formule tient, mais r est divisé par environ 3, donc Q* aussi. Les chiffres du tableau sont d'avant le patch ;
  - le calculateur de cycles (chantier 4) devient prioritaire : toutes les boucles sont à refaire, et l'économie est maintenant limitée par la réapparition ;
  - gauntlet apparié (chantier 1) : la mesure continue devient « gemmes tributées au round 2000 », plus le round de victoire.
- **Méta** : les 16 225 parties de la base sont d'avant le patch. `store.py` ne garde du `patchId` que la partie avant « : » : si le patch ne change pas cette partie, filtrer par date avec `meta.py build --since 2026-10-20T..`. Juger les drafts sur les parties d'après le patch seulement, vers 24 h après.

## 7. Plan proposé

**Ce soir, sans le nouveau moteur** : préparer une branche `balance-20-10` avec les points 1 à 7 et 9, et la compiler. Ne rien conclure d'un gauntlet sur le moteur actuel : il joue l'ancien équilibrage.

**Demain matin, dès la sortie du nouveau `cambc`** :
1. `pip install -U cambc` ; lire les notes de version (version du SDK, golem dans `camp_type`, faut-il resoumettre). Recompiler `53792dc` telle quelle et jouer une partie par carte : elle sert de référence et montre si quelque chose plante.
2. Gauntlet apparié, branche contre référence, 17 cartes, une paire, en comparant les gemmes au round 2000 partie par partie.
3. Carte par carte ensuite : les cycles (rushbait-v2, swirl, packs, collision), les scripts avec et sans, `goldW`.
4. Soumission décidée en équipe. Puis la méta d'après le patch (`--since`), et le draft après environ 24 h.

**Plus tard** : fin de partie (au round 2000, en tête : on dépose et on évite les combats ; derrière : verrous sur l'autel adverse et vols de sacs, avec `global_submitted_gems(team::enemy)`), Marcella comme banquière sur contest, Prism porteuse sur stampede, Willow sur les cartes à monolithe, plan d'achats d'Issac (santé plutôt que force).

## Inconnues

- Est-ce que le serveur recompile les bots avec le nouveau SDK, ou faut-il resoumettre ?
- Marcella : 2 or par gemme qu'elle tribute, ou par gemme tributée par l'équipe ?
- L'or d'assistance (`assist_gold`) et le revenu passif (`passive_gold`) ne sont pas dans la liste : sans doute inchangés.
- Où apparaissent les golems : nouvelles cartes, ou cartes actuelles modifiées ? Une carte modifiée change de nombre de groupes, et notre reconnaissance (largeur, hauteur, groupes) retombe alors sur les réglages par défaut.
