# Journal d'optimisation, Sprint 2 (21 au 24/10/2026)

Tenu par Claude pour Dorian et l'équipe. Les entrées sont datées (heure de Paris). Le résumé de la partie 0 est tenu à jour ; le détail des essais est dans la partie 5, une entrée par essai.

Échéance : **verrouillage du Sprint 2 le samedi 24/10 à 23h59 BST** (00h59 heure de Paris).

## 0. Où on en est

- 21/10 09h16 : demande de Dorian. Lire les patchs, étudier la méta, puis optimiser nos 10 cartes les plus faibles, en local et en non classé contre de vrais bots.
- Bot en ligne : v60 (commit `53792dc`, identique à `bots/tune-ref`), active sur le serveur. Elo 1 594, 237e (+94 sur 7 jours) le matin ; 1 597, 235e à 11h20.
- 21/10 10h15 : parties 1 à 3 faites (patchs, méta, 10 cartes faibles) par la session de bureau. La suite (parties 4 à 6 : banc d'essai, idées, tests locaux et non classés) part dans une session Claude Code cloud, sur la branche `claude/sprint2-cloud`, avec `docs/sprint2/REPRISE.md` comme consigne. **Le journal vivant est `docs/sprint2/JOURNAL.md` sur cette branche.**
- 21/10 10h20 : session cloud démarrée sur `claude/sprint2-cloud`. `scripts/cloud/setup.sh` passe du premier coup (cambc 3.0.4, moteur 1.0.2) ; les 35 cartes que `cambc init` retélécharge sont identiques à `maps/pool-2026-10-21/`. La machine a 4 cœurs : **420 parties en 11 min** (environ 2 300 parties par heure).
- 21/10 11h05 : champ local renforcé (4 imitateurs de la méta, partie 5, E01). Référence `tune-ref` : 242 victoires sur 420 (58 %) contre ce champ, au lieu de 73 % contre l'ancien. **G1 (`tune-balance`) est neutre** (243/420, E02) : on garde `tune-ref` comme base. **00rows sans le bot dense : 11/12 au lieu de 4/12** (E03), gardé.
- 21/10 12h00 : **le draft est le levier** (E04, E09) : le noyau de Force de la méta (Vesper Vale, Vendetta, avec Marcella, Ryth, Varg) bat notre draft de lanceurs sur nos cartes faibles, confirmé sur un second champ indépendant (190/240 contre 148/240). Les réglages génériques de `Tactics` n'apportent rien (E07). 00rushbait_v2 : viser les élans au lieu des loups (E05). 00monolith : reconnaissance rétablie (E06).
- 21/10 12h35 : **candidat 1 prêt** (`bots/tune-cand1`, E10) : 287/420 contre 242 sur le champ principal, 325/420 contre 291 sur le champ indépendant ; sur nos 10 cartes faibles, 67 → 105 et 74 → 110 victoires. Changements limités à ces cartes (draft, fiche rushbait, bot dense de rows coupé).
- 21/10 13h00 : le draft vvm gagne aussi en local sur les 25 autres cartes, contre tous les adversaires, y compris ceux qui ne sont pas des clones (E11). **Candidat 2** (`bots/tune-cand2`, E12) = candidat 1 + vvm sur 11 cartes où le serveur ne nous favorise pas déjà : 317/420 et 358/420. Nos bonnes cartes du serveur ne sont pas touchées.
- 21/10 13h30 : **méta rafraîchie** (API publique) : 36 455 parties classées de 1.0.2 (20 515 drafts à 1 700 ou plus, 4 125 à 1 900 ou plus), **toujours le patch 1.0.2** (un seul `patchId`, pas de 1.0.3). Les conclusions tiennent avec des écarts plus petits : Vesper Vale et Vendetta à +5,4 à 1 700 ou plus ; HoR dans 90 % des drafts à 1 900 ou plus mais à l'attendu ; Stellar et Ren dessous (partie 2). Nos 985 parties classées depuis le 20/10 : **mêmes 10 cartes faibles** (01starfish à égalité avec 01fracture, sur 11 parties seulement ; partie 3).
- 21/10 14h05 : **vérification des drafts des candidats sur le serveur** (E13) : sur 19 des 21 cartes au draft changé, les équipes à 1 700 ou plus qui jouent Vesper + Vendetta sont à l'attendu ou au-dessus. **Contredites : 01big_world** (−15 ± 9 en regroupant par équipe, n = 104, 27 équipes) et, faiblement, 01islands (−2 ± 8, n = 97). Corrections : 01big_world en Varg, C&I, Vendetta, Ryth, Tavi (Vendetta + C&I + Varg à +28 au serveur) ; 01islands en Ryth, Vendetta, C&I, Ren, Varg. En local : **candidat 1b** 289/420 et 325/420 (candidat 1 : 287 et 325) ; **candidat 2b** 321 et 358 (candidat 2 : 317 et 358). `tune-cand1` et `tune-cand2` sont gardés tels quels ; les candidats proposés sont désormais **1b et 2b**.
- 21/10 16h00 → 19h15 (consigne `AUTOTUNE.md`, partie 7) : **imitateurs experts** (E14) : ils atteignent le rythme des équipes ≥ 1850 sur 00elkring et s'en approchent sur 00corners, 00rows, 00rushbait_v2, mais échouent sur 01corridors ; comme candidats, ils perdent nettement face à v62. **Champ calibré** (E15) : 9/10 et Spearman +0,65 dans l'échantillon, mais **échec hors échantillon** (3/5 dans les deux sens, 6/10 en retirant une carte à la fois) et v62 y gagne 92 % (serveur 30 %) : non validé. **SPSA** (E16) sur 9 cartes : **aucun réglage ne passe les garde-fous** (champ de contrôle, p < 0,05) ; 00rows arrêté (pause).
- **Candidat proposé : `tune-cand1b`** (E17) = v62 + draft corrigé sur **01big_world seulement** (appuyé par la méta du serveur) ; `work/submit/tune-cand1b.zip`. Rien n'est soumis.
- 21/10 19h55 : **demande de Dorian sur les élans, les amas et le monolithe** (partie 8). Étape 0 (E18) : outils prêts ; chez les experts, 65 % des gemmes viennent des groupes à élans. En local (indicatif), v62 prend déjà autant d'élans que les experts : l'écart pourrait être le volume et les combats plutôt que le choix des groupes, **à vérifier sur nos résumés du serveur**. **Deux nouvelles cartes au pool : 00gemfight et 00gem_fields** (amas et élans), inconnues de notre bot.
- 21/10 20h10 : complément de Dorian (2e hypothèse : organisation et temps morts). `experts.py` mesure maintenant le **temps farmé** (E19, poussé). Diagnostic local indicatif (E20) : la marche prend 64 % du temps sur 01corridors, l'aide aux alliés 15 % sur 00corners, et chaque champion revient 6 à 9 fois par partie vers une cible quittée moins de 30 rounds plus tôt. Drafts proposés pour 00gemfight et 00gem_fields d'après le serveur (E21).
- 21/10 20h15 : **étape 0 conclue au serveur** (E22) : notre part d'élans est bonne (hypothèse 1 infirmée sur 6 des 10 cartes faibles) ; **le temps farmé est l'écart** (hypothèse 2 confirmée : 8 à 27 % de rounds actifs contre 20 à 36 % pour les experts et plus que nous chez nos propres adversaires). Précisions de Dorian traitées (E23) : vrais demi-tours (17 à 58 par champion et par partie en local), appels à l'aide périmés (2 à 5 % du temps), trace compacte (3 000 de carburant par ligne, 56 Ko par partie, pas d'effet systématique mais elle fait dévier les parties comme tout changement de binaire), script de téléchargement des replays non classés.
- 21/10 20h30 : **correctifs rapides (a)** (E24) : le bot fait ce qui est voulu (beaucoup moins de demi-tours), **mais le temps farmé ne monte pas**, et l'engagement strict le fait baisser (le champion garde des cibles lointaines). Les demi-tours ne sont pas la cause principale du temps perdu. Pas de candidat (a) en l'état.
- 21/10 21h15 : **décision de Dorian : du changement ce soir.** 21h50 : **`tune-gems` prêt** (E25, **changement global de `bot.cpp`, à signaler à l'équipe**) : priorité aux groupes avec amas de gemmes ou élans (`P_GEM_PRIO` = 3), élans en binôme (filtre de survie : alliés engagés + un partenaire ; le mêlée prend l'élan, les tireurs restent derrière ; portée réelle des camps), hystérésis, **37 fiches** générées depuis les experts (boucle G/K, dépôts, draft sans HoR ; draft v62 gardé sur nos 8 bonnes cartes, E21 sur les 2 nouvelles), trace compacte partout. Local (fonctionnement) : 37/37 fiches reconnues, pas de nouvelle erreur, pas de blocage, 94 % des gemmes sur des groupes G/K, moins de morts ; **mais 18 % de gemmes ramassées en moins que v62 contre v62** (13 cartes à plus de 20 % de moins, 01corridors surtout) : à regarder en premier au serveur. ZIP `work/submit/tune-gems.zip` envoyé à Dorian ; **retour à v62 : `cambc submit tune-cand1`** ; règles de décision et scripts de demain matin dans E25.
- 21/10 22h05 : **Heart of Ruin dans `tune-gems`** (E26, demande de Dorian de 21h30) : dash qui choisit sa case d'arrivée (amas détruits, élans éveillés étourdis, engagement seulement si l'équipe suit ou si le dash tue, fuite), plus de dash pour marcher, repli à 30 %, bouclier après l'engagement ; drafté en premier sur 00gem_fields, 00gemfight, 00packs, 01shortcut, 00reverse_spiral ; contre lui : le finir ou l'éviter, ne pas rester collés quand son dash est prêt. Local : 169 amas détruits par dash en 10 parties, rien ne casse. **ZIP à soumettre : `work/submit/tune-gems-hor.zip`** (remplace `tune-gems.zip`).
- 21/10 23h15 : **`tune-gems2`** (E27, observation de Dorian sur 00ambush) : vérifié en local qu'**un élan entamé garde ses PV** ; repli hors de portée puis rappel aussitôt, seuil de départ calculé (plancher 30 %), élans par vagues, relais ; drafts v62. Au passage, **v62 prenait tout camp entamé pour un camp éveillé** (un camp garde ses dégâts en se rendormant) : corrigé avec `is_awake()`. Local : rappels coupés par un camp ≈ 0 (0,3 par partie), morts face aux camps 2,6 par partie contre 5,7, mais pas encore d'élan plus tôt (premier élan round 111 contre 74). Objets Home pas faits. Script d'étude des retours au spawn des experts prêt (`recall_study.py`, à partir des résumés : le CLI 3.0.4 n'exporte pas les replays). À valider en non classé (jeu 2) avant tout classé.
- 21/10 23h45 : **décision de Dorian (23h20)** : ni `tune-gems` ni `tune-gems2` au serveur (perte de gemmes en local, 12 meilleures / 23 pires en non classé). **Candidat `tune-recall`** (E28) = v62 + camp éveillé lu dans le moteur + repli hors de portée puis rappel (couverture par un allié mêlée plus près) + seuil calculé (30 % face aux camps, 55 % face aux champions) + élans par vagues, relais, escouade qui reste sur l'élan entamé ; **changement global**. Local contre v62 : 95 % des rappels aboutissent (procless 95 %), morts face aux camps 2,9 contre 5,7, morts 17,6 contre 20,1, 2,3 élans avant 300 contre 2,0, gemmes 862 contre 892 (−3 %, dans le bruit). ZIP `work/submit/tune-recall.zip` ; retour : `cambc submit tune-cand1`.
- 21/10 23h55 : **v65 (`tune-recall`) active depuis 23h41.** Jeu 2 en non classé (E29) : **neutre contre v62** (35 paires, 16 meilleures / 19 pires, p ≈ 0,37 ; victoires 9 → 8), **nettement meilleur que v63** (`tune-gems`, 27 / 12, p ≈ 0,01) ; 01fracture 5 / 2, **00elkring 1 / 6**, 00corners toujours 0 victoire. Règle de E28 : **on garde v65** et on ajuste carte par carte. Quota non classé : 50 groupes par jour (remise à zéro à 23h50) ; jeux ciblés par carte ajoutés au plan ; chaque livraison vient avec `cambc bundle` et une note d'une ligne en anglais. Lecture du classé de la nuit prête (`ranked_window.py`, écart-type regroupé par équipe).
- 22/10 00h30 : **jeu 1 avec v65** : 21 meilleures / 14 pires contre v62 ; jeux 1 et 2 réunis : 70 paires, 37 / 33, victoires 21 → 21 ; 01big_world 6 / 1, **00elkring et 00rows 1 / 6**. Défaut de v65 trouvé : `refresh()` ne marque pas éveillé un camp qu'on vient de frapper, alors que le repli de v65 repose sur cet état (E30). **Livraison `tune-recall-c`** (`3c3f683`) : correction + fiches 00packs (anneau sur les amas du centre), 00collision (élans d'abord ; recule en local, 694 contre 766 gemmes) et 00contest (plus d'amas d'or en boucle) ; `tune-recall-b` (comportement de v62 sur 00rows et 00elkring) en réserve. Proposition monolithe pour 00contest dans E30, non codée. Quota non classé : fenêtre glissante de 24 heures.
- 22/10 00h45 : **`tune-recall-c` sans la fiche 00collision** (`e3598e2`, ZIP `tune-recall-c-e3598e2.zip` ; l'ancien ZIP ne doit pas être soumis). Diagnostic de la session de bureau (E31) : les camps ne sont plus le problème ; **on perd les combats contre les champions** (00elkring 9 morts par partie contre 3,6 pour procless, 00corners 13,5-16,1 contre 3,8). Dans le code, au contact, `fightBack` ne fuit que sous un produit PV × puissance de 0,6 × bonus de posture, soit vers 0,44 : le bot reste dans des combats perdus. Proposition de décrochage (rapports séparés à 5 cases, ennemis gardés en mémoire 3 rounds, sortie anticipée par les PV) dans E31, non codée.
- 22/10 00h55 : **`tune-fight` codé (décrochage demandé), pire en local** (E32) : contre v62, morts face aux champions 14,6 → 16,8 par partie, kills 11,2 → 8,2, victoires 35 → 24 sur 74 ; 55 % de ses morts arrivent dans les 8 rounds qui suivent un décrochage (le poursuivant frappe celui qui part). Les deux moitiés (décrochage seul, engagement seul) dégradent chacune. **Non livré** ; ZIP prêt si Dorian veut le serveur malgré tout. Pistes : décrocher avant le contact seulement, retirer le bonus de posture au contact, garder le soutien de v62.
- 23/10 11h20 : **v66 (`tune-recall-c`) active depuis le 22/10 00h40**. Classé (E33) : 1 030 parties, **−0,3 ± 1,8** pour 100 contre l'attendu ; **v66 − v62 : +1,2 ± 3,7, neutre** (à heures égales +1,8 ± 4,7) ; 01big_world 28 victoires sur 28 ; en bas 00lanes −35, 00collision −26, 00interlock −22. **Trois nouvelles cartes au pool** (00great_wall, 00lost_world, 00road_of_riches), inconnues du bot. Replays : nous perdons l'exécution des combats, pas les décisions d'entrer ou de sortir (seuils abandonnés). Plans A (« Prism porteur », risque élevé) et B (concentration des coups, risque moyen, recommandé d'abord) dans E33.
- 23/10 11h35 : **nouvelle référence non classée** : 5 des 8 équipes du plan ont changé de bot ; les 16 groupes joués ce matin avec v66 (jeu 3 : 4/40 ; jeu ciblé : 3/40) servent de référence aux candidats (E35). **`tune-focus`** (`002c3fc`) livré : cible commune dans l'octet 6 ; en local, 80 % des coups sur la cible commune, escouades qui retrouvent leur cible, morts face aux champions 3,92 contre 4,26 pour 10 combats, kills inchangés.
- 23/10 11h45 : **`tune-prism` livré en deux constructions** (E36 ; sur `tune-focus` et sur v66) : Prism drafté en premier partout, Santé seulement, prend les captures et garde ses gemmes jusqu'à 300, la victoire ou la fin ; les autres déposent par petits paquets. Local : sac moyen de 201-210 gemmes au plus par partie, Prism meurt moins que les autres (1,3-1,6 contre 1,8-2,0 par champion). Aucune API ne permet de passer des gemmes à un allié. Remarque : sur 01boss_battle, en local, v66 ne dépose presque rien (v62 : 574) : à examiner.
- **Prochaine étape** : Dorian teste `tune-focus` sur les 16 groupes de référence, puis `tune-prism` (sur `tune-focus` s'il marche, sinon `tune-prism-v66`).
- 23/10 15h00 : **cartes à loups** (partie 9, E37 à E41). Classement des 37 cartes d'après les experts : **loups** 00rows, 00gemfight, 00monolith, 00collision, 01gold_rush, 00lanes ; mixtes 00quadrants, 00pilgrimage, 01yellow_brick_road, 01starfish, 00reverse_spiral, 00split, 00expanse, 00swirl ; élans ailleurs (`docs/sprint2/data/map-types.txt`). Un groupe loups + amas rend presque autant qu'un élan par round de champion pour quatre fois moins de dégâts. Au serveur, 00collision et 00monolith se perdent aux combats, 00rows au rythme. **`tune-wolf`** (`1da72e3`, sur `tune-pf-los`) : meutes à un ou deux champions, dégâts loup après loup, pas de ralliement pour un troisième, dépôts à la taille des experts, sur 5 cartes (00lanes retirée, elle recule) ; local **26 → 33 victoires sur 40** sur ces cartes (marges 28 / 12, p ≈ 0,006, gemmes +10 %), Prism ne coûte rien (variante sans Prism : 33 aussi). Les autres cartes ne peuvent pas rester identiques à la partie près (tout changement du code déplace le carburant), contrôle statistique neutre. Jeu non classé 4 « loups » prêt (E41).
- 23/10 20h45 : **cristaux de téléportation** (partie 10, E42 à E47), sur `tune-pf-los`. cambc 3.0.5, pool de 40 cartes (3 nouvelles extraites), **classé en patch 1.0.3**. Analyse des 40 cartes (`docs/sprint2/data/tp-shortcuts.txt`) : 26 cartes ont des raccourcis utiles (01shortcut jusqu'à 98 rounds, 00road_of_riches 118, 01corridors 28 à chaque mur) ; des groupes ne s'atteignent que par saut (01islands 30 sur 46, 01fracture et 00ambush 2). Script de console prêt pour les cristaux de prism best girl et des 5 suivantes (454 parties, E43). **`tune-tp`** (achat après la boutique, saut quand il gagne plus de 6 rounds, personne à 7 cases, pas en capture) : environ 9 sauts et 200 rounds de marche gagnés par partie sur ces cartes ; local : victoires égales, écart de gemmes meilleur 115 / 86 (p = 0,02), face-à-face 29 / 52. La fuite à travers un mur (`tune-tp-flee`) ne sert presque jamais (10 sauts en 260 parties) ; un seuil de 12 est moins bon. **Livraison : `cambc bundle tune-tp --output work/submit/tune-tp-d9ec761.zip`**, jeu 5 non classé ciblé (8 groupes) dans `unranked-plan.md`.

- 23/10 21h25 : **sac de Prism** (partie 11, E48 à E50, base `tune-wolf`). En local contre 4 puis 8 adversaires (592 parties), Prism meurt 3,4 fois par défaite et y perd 109 gemmes (serveur : 2,7 et 111) ; il entre dans le contact en bonne santé et meurt **rattrapé en reculant** (`fallback`, 2 à 4 ennemis, souvent étourdi), ou pendant un tribut. Variante gardée **a** (dépôt dès 60 gemmes si un ennemi a été vu dans les 15 derniers rounds) : morts à gros sac 108 → 47, mais **aucune variante ne gagne au total** (a : 418 → 417 victoires contre `tune-wolf`, marge −13 par partie) ; b (recul à 100 gemmes) −14 victoires ; c (plafond 200) protège peu. **Candidat `tune-prismsafe` (`7ac206a`)**, à tester au jeu 6 le 24/10 à 11h.

## 1. Les patchs 1.0.0 à 1.0.2 et ce qu'ils changent

Sources : pages *Patch notes* du site (1.0.0 « Week 2 » et 1.0.1 publiées le 20/10, 1.0.2 le 21/10 à 03h32, heure de Paris).

### Ce qui a changé

**1.0.0 (20/10)** : l'équilibrage analysé dans `claude/balance-change-20-10.md` (gemmes divisées par environ 3, or par 2, kill à 100 or, élan à portée 4, monolithe à portée 5, golem, wards rechargées en 10 rounds, Altar Lock à 5 coups), plus trois points absents de la liste reçue le 19/10 :
- **amas de gemmes et amas d'or : 500 → 120 PV.** Les concepteurs annoncent qu'ils régleront la valeur des groupes en ajoutant des amas, qui se nettoient presque sans effort ;
- **un 12e champion, Heart of Ruin** : mêlée, 1 000 PV ; S1 bouclier de 1,5 × Focus pendant 5 tours ; S2 dash de 2 cases qui inflige des dégâts et étourdit tout ce qui est à 1 case de l'arrivée ; passif : jusqu'à +50 % de dégâts selon les PV perdus ;
- **SDK** : nouvelles valeurs d'enum (golem, Heart of Ruin) et nouvelle structure `ability_dash`. Notre v60 compile toujours sur le serveur (elle est « Active »), et elle compile aussi avec le SDK 3.0.4 en local.

**1.0.1 (20/10, 21h)** : nerf d'urgence de Heart of Ruin, « près de 100 % d'utilisation en haut du classement » (Force par shard 5 → 4, Focus par shard 15 → 12). Un bot qui ne compile plus a 24 h de grâce, puis perd ses parties classées.

**1.0.2 (21/10, 03h32)** :
- **Stellar** : PV 750 → 650 (65 par shard au lieu de 75), Focus 85 → 70 (7 par shard au lieu de 9). Depuis le 19/10, son Focus est passé de 100 à 70 (−30 %) ;
- **Ren** : dégâts de l'étourdissement 1,25 → 0,75 × Focus ;
- **Heart of Ruin** : Force 40 → 30 (3,5 par shard), dégâts du dash 1,75 → 1,5 × Focus ;
- PV en hausse pour les champions de Force : Vesper Vale 1 000 PV et 55 de Force, Vendetta 1 000 PV, Tavi 900 PV et 110 de Focus ;
- **Prism** : 1,5 de Focus par gemme portée.

### Les champions après 1.0.2

DPS sur camp à base égale (Force + sorts / 8 + Force / 8 avec un reset d'attaque), avant objets :

| Champion | 19/10 | 21/10 | Écart | Remarque |
|---|---|---|---|---|
| Stellar | 77,5 | 59,8 | **−23 %** | 650 PV, le plus fragile avec Cassi |
| Ren | 55,6 | 44,4 | **−20 %** | étourdissement à 75 dégâts |
| Varg (camps groupés) | 112 | 90 | −20 % | |
| Ryth | 69 | 63 | −8 % | |
| C&I | 92,5 | 92,5 | = | gagnent moins par shard (Issac −37 %) |
| Tavi | 67 | 70 | +4 % | 900 PV, étourdissement à 154 |
| Marcella | 63 | 66 | +4 % | 1 200 PV, 2 or par gemme tributée |
| Vesper Vale | 51 | 62 | **+22 %** | 1 000 PV, tir à 3 cases, +33 % d'or |
| Willow | 51 | 62 | **+22 %** | soin de 360 tous les 8 tours |
| Vendetta | 79 | 79 | = | 1 000 PV, 6 de Force par shard |
| Prism | 60 | 60 + 0,47 par gemme | | 40 gemmes portées : 79 |
| Heart of Ruin | – | 49 + passif | | jusqu'à +50 % blessé, dash qui étourdit en zone |

### Ce que ça implique

1. **Notre draft repose sur les deux champions les plus nerfés.** Stellar est dans tous nos drafts et Ren dans la plupart. Les lanceurs de sorts perdent leur avance ; les champions de Force (Vesper Vale, Vendetta, Tavi) et le soin de Willow remontent. Il faut réévaluer le draft carte par carte, avec les parties d'après 1.0.2.
2. **Heart of Ruin domine la méta depuis le 20/10.** Notre bot ne sait pas le jouer : il ne lit pas `ability_dash` comme un sort de dégâts, et son repli à 55 % de vie va à l'encontre du passif. À tester, mais seulement si les données le montrent encore dominant après 1.0.2.
3. **Les amas à 120 PV** rendent les groupes riches en amas très rentables : peu de dégâts à faire, peu de risque. Les nouvelles cartes (`01*`) en contiennent sans doute beaucoup.
4. **Les combats rapportent** (100 or le kill) et les champions de Force tiennent mieux ; nous mourons déjà 1,5 à 3 fois plus que le haut du classement.
5. **Le pool compte maintenant 35 cartes** : les 20 anciennes (`00*`, y compris rushbait-v2, swirl, stampede, rows, packs, pilgrimage, plus quadrants, reverse_spiral et split) et 15 nouvelles (`01*`). Les échantillons par carte sont donc deux fois plus petits qu'au Sprint 1.

## 2. La méta (21/10, 10h ; mise à jour à 13h30)

### Données

- **Mise à jour du 21/10 à 13h30** (heure de Paris), depuis la session cloud, API publique sans connexion (`scripts/sprint2/fetch_catalog.py`, 6 requêtes en parallèle au plus) : tous les groupes classés terminés depuis le 21/10 07h20 (11 786 groupes), détail des 7 291 groupes où les deux équipes ont au moins 1 450, soit **36 455 parties de 1.0.2** (du 21/10 07h20 à 13h10). **Un seul `patchId`** : `1.0.2:ff41468c…:1`, le même que ce matin ; pas de 1.0.3. Fichier `work/sprint2/catalog.json` (hors Git), rapport dans `docs/sprint2/data/meta.txt` et `patches.txt`.
- Nos propres parties, toutes versions : `fetch_catalog.py --team` (nouvelle option : ne liste que nos groupes), 985 parties classées depuis le 20/10 04h00 (`work/sprint2/ours-catalog.json`), rapport dans `docs/sprint2/data/ours.txt` et `weak.txt`. (Sans cela, `catalog_report.py` sur le catalogue 1.0.2 ne verrait que nos 170 parties de 1.0.2.)
- Export de ce matin (pour mémoire) : 21/10 à 09h50, par le navigateur connecté. Tous les groupes classés terminés depuis le 20/10 à 04h00 (59 499 groupes, 698 équipes), détail pour les 36 801 groupes à 1 450 ou plus et tous les nôtres : 183 975 parties, dont 15 095 seulement en 1.0.2 (2 h 20 de jeu). Parties par patch : 0.0.3 jusqu'au 20/10 à 04h50 (6 740), 1.0.0 du 20/10 05h00 à 20h20 (95 190), 1.0.1 jusqu'au 21/10 07h10 (66 950). Fichier `work/sprint2/catalog-2026-10-21.json` sur le PC de Dorian.
- « vs attendu » : victoires moins victoires prévues par les deux ratings (Elo), pour 100 parties. C'est le chiffre à juger, pas le taux de victoire brut. Les écarts-types ci-dessous supposent les parties indépendantes ; les 5 parties d'un groupe opposent les mêmes équipes et une équipe joue souvent le même draft, donc l'incertitude réelle est un peu plus grande (voir partie 5, E13).

### Ce que jouent les équipes fortes en 1.0.2 (mise à jour de 13h30)

| Champion | ≥ 1 700 : présence | vs attendu | ≥ 1 900 : présence | vs attendu | Ce matin (≥ 1 700 / ≥ 1 900) |
|---|---|---|---|---|---|
| Ryth | 63 % | −0,1 ± 0,4 | 63 % | −0,5 ± 1,0 | −0 / −1 |
| Stellar | 63 % | −2,7 ± 0,4 | 50 % | −4,9 ± 1,1 | −3 / −5 |
| Ren | 62 % | −2,0 ± 0,4 | 58 % | −3,1 ± 1,0 | −2 / −3 |
| Heart of Ruin | 60 % | −0,7 ± 0,4 | **90 %** | −0,5 ± 0,8 | −2 / −0 |
| Varg | 47 % | −0,7 ± 0,5 | 27 % | −1,2 ± 1,5 | −1 / −1 |
| C&I | 34 % | −0,3 ± 0,6 | 19 % | +0,1 ± 1,8 | +0 / −1 |
| Marcella | 30 % | +2,4 ± 0,6 | 50 % | +3,6 ± 1,1 | +3 / +5 |
| **Vesper Vale** | 28 % | **+5,4 ± 0,7** | 33 % | **+8,2 ± 1,3** | +7 / +15 |
| **Vendetta** | 23 % | **+5,4 ± 0,7** | 30 % | **+4,5 ± 1,4** | +9 / +11 |
| Tavi | 20 % | +1,3 ± 0,8 | 14 % | +0,9 ± 2,1 | +3 / +3 |
| Willow | 10 % | +3,0 ± 1,1 | 7 % | +8,0 ± 2,9 | +4 / +8 |
| Prism | 7 % | −0,7 ± 1,3 | 3 % | −5,5 ± 4,1 | +2 / −3 |

(**20 515 drafts à 1 700 ou plus** (142 équipes) et **4 125 à 1 900 ou plus** (33 équipes), contre 8 570 et 1 640 ce matin.)

- Les conclusions de ce matin tiennent, avec des écarts plus petits : **Vesper Vale et Vendetta restent les champions les plus au-dessus de l'attendu** (+5,4 chacun à 1 700 ou plus ; Vesper +8,2 et Willow +8,0 à 1 900 ou plus). Les +15 et +11 de ce matin à 1 900 ou plus venaient d'un petit échantillon.
- **Heart of Ruin est dans 90 % des drafts à 1 900 ou plus**, mais à l'attendu (−0,5) : il ne fait pas gagner plus que le rating ne le prévoit.
- Stellar et Ren restent sous l'attendu (−2,7 et −2,0 à 1 700 ; −4,9 et −3,1 à 1 900). Marcella monte (50 % des drafts à 1 900, +3,6).
- C&I est à 34 % (19 % en haut) contre 90 % au Sprint 1. Notre draft habituel (C&I, Varg, Stellar, Tavi, Ren) reste en décalage ; les candidats (partie 5) passent au noyau Vesper Vale + Vendetta sur nos cartes faibles.

## 3. Nos 10 cartes les plus faibles

Nos parties classées depuis le 20/10 04h00 (v60 partout ; 30 parties de 0.0.3, 460 de 1.0.0, 320 de 1.0.1, 175 de 1.0.2), cartes classées par vs attendu. Mise à jour du 21/10 à 13h30 : **985 parties, 489 victoires pour 492,0 attendues (−0,3 ± 1,6)** (ce matin : 880 parties, −0,2 ± 1,7). En 1.0.2 seul : 175 parties, à l'attendu (+1,8 ± 3,8 sur les 170 du catalogue). Le bot est à son niveau en moyenne, mais certaines cartes nous coûtent cher. Détail par patch dans `docs/sprint2/data/ours.txt`, classement complet dans `weak.txt`.

| # | Carte | Parties (dont 1.0.2) | vs attendu | Ce matin | Écart de gemmes médian | Ce que jouent les forts (1.0.2, ≥ 1 700, vs attendu) |
|---|---|---|---|---|---|---|
| 1 | 00rushbait_v2 | 14 (6) | **−50** ± 13 | −50 (n = 10) | −684 | Vendetta +12, Willow +11, Vesper +9, Marcella +6 ; HoR −4, Ren −5 |
| 2 | 00rows | 16 (7) | **−44** ± 12 | −40 (10) | −714 | Vendetta +7, Ryth +3, Varg +3 ; Vesper −10, Tavi −17 |
| 3 | 01gold_rush | 35 (7) | **−30** ± 8 | −31 (32) | −303 | 59 % au round 2000 ; Vesper +21, Vendetta +20 ; Ren −10, Stellar −7 |
| 4 | 01corridors | 36 (2) | **−22** ± 8 | −21 (35) | −472 | 43 % au round 2000 ; Vesper +10, Varg +3 ; Vendetta −4, Tavi −6 |
| 5 | 00corners | 41 (5) | **−18** ± 8 | −16 (38) | −485 | Prism +15, Tavi +7, C&I +4, Vesper +4 |
| 6 | 01shortcut | 15 (5) | **−17** ± 13 | −12 (13) | −184 | 52 % au round 2000 ; Vesper +10, Vendetta +8 ; C&I −10 |
| 7 | 01big_world | 59 (8) | **−16** ± 7 | −18 (54) | −226 | Varg +4, C&I +4, Tavi +3 ; Vesper −2, Willow −7 |
| 8 | 00ambush | 38 (5) | **−16** ± 8 | −17 (36) | −133 | Vesper +15, Willow +10, Vendetta +8 ; Tavi −8, Stellar −7 |
| 9 | 00elkring | 35 (2) | **−16** ± 8 | −15 (34) | −286 | Vendetta +11, Vesper +7 ; Stellar −4 |
| 10 | 01fracture | 30 (4) | **−13** ± 9 | −11 (28) | −201 | Willow +10, Vendetta +5, Varg +4, Vesper +4 ; Prism −26 |
| 10 bis | 01starfish | 11 (3) | −13 ± 15 | −5 (9) | −150 | Marcella +8, Willow +5 ; Varg −7 |

- **Ce sont toujours les mêmes 10 cartes**, presque dans le même ordre (00corners et 01shortcut remontent un peu). 01starfish arrive à égalité avec 01fracture (−13), mais sur 11 parties seulement (± 15) : on garde 01fracture, plus sûre (30 parties). En 1.0.2 seul, 4 à 8 parties par carte : trop peu pour reclasser.
- Suivantes : 01broken_curve (−9, n = 39), 00lanes (−6, n = 39), 01yellow_brick_road (−6, n = 16). Nos meilleures cartes : 00swirl (+38), 00pilgrimage (+35), 00eight (+34), 01boss_battle (+34), 00expanse (+21), 01starvation (+21), 00stampede (+19), 00interlock (+16), 00fragment (+15), 01elk_arena (+13), 00contest (+12).

Gauntlet local de référence (`tune-ref` contre `wolves-v68` et `hard-model-economic`, 35 cartes, 1 paire, moteur 1.0.2, cloud) : 102 victoires sur 140. Faibles aussi en local : 00rows (1/4), 01corridors (1/4), 00rushbait_v2 (2/4). Attention : `wolves-v68` joue exactement comme `tune-ref` sur certaines cartes (scores miroirs), et ces adversaires sont bien plus faibles que le ladder. Le champ local est renforcé en partie 5 (E01).

## 4. Banc d'essai

### Dans le cloud

- `bash scripts/cloud/setup.sh` : installe `cambc` 3.0.4 (moteur 1.0.2, le même que le serveur), télécharge sa chaîne de compilation avec curl, rafraîchit le SDK (3.0.4) et copie les 35 cartes du pool du 21/10 (`maps/pool-2026-10-21/`) dans `work/pool/`. Une partie dure 3 à 7 s sur 2 cœurs (environ 500 parties par heure).
- Pourquoi curl : le client HTTPS de `cambc` refuse le certificat du proxy de la session (`invalid peer certificate: UnknownIssuer`). Pour la même raison, `cambc login`, `maps pull`, `submit` et `match-groups` risquent d'échouer dans le cloud. Python, lui, passe (il utilise le magasin de certificats du système).
- Bots : `bots/tune-ref` (la v60 du serveur, référence de toute comparaison), `bots/tune-balance` (corrections mécaniques du patch, non validées sous 1.0.2), `bots/tune-mapdump` (extraction des cartes, avec golems et réglages du moteur).

### Mesure

- **Le moteur est déterministe** : mêmes bots, même carte, même côté donnent la même partie. On compare une variante à `tune-ref` partie par partie (même adversaire, même carte, même côté), avec une paire par adversaire et par carte.
- Mesures : victoire, et surtout l'écart de gemmes en fin de partie, bien plus sensible ; test des signes sur les parties qui changent.
- Le champ local (`wolves-v68`, `wolves-v14`, `hard-model-*`) date de l'ancienne économie et ne joue ni Heart of Ruin, ni Vesper, ni Vendetta. À compléter par des copies de `tune-ref` qui draftent les compositions de la méta (« imitateurs »).

### Non classé contre de vrais bots

Un match non classé se joue avec la soumission **active**, qui joue aussi le classé. Règle décidée avec Dorian : on ne soumet une variante que si elle gagne en local, une à la fois, et on revient à la meilleure version sinon.

Protocole :
0. **Quota : 50 groupes non classés pour l'équipe** (compteur du site le 21/10 à 10h : 0 utilisé sur 50, date de remise à zéro non affichée). Budget : 16 groupes pour la référence, puis 16 par candidat, soit deux candidats au plus.
1. **Référence d'abord** (v60 encore active) : 8 équipes fixes classées entre 1 500 et 1 900, et 2 jeux de 5 cartes (nos 10 cartes faibles), soit 16 groupes de 5 parties = 80 parties. Côtés imposés (`--sides`) : `a,b,a,b,a` pour une équipe sur deux et `b,a,b,a,b` pour les autres, pour que chaque carte soit jouée 4 fois de chaque côté.
2. Soumettre le candidat, puis rejouer **exactement** les mêmes 16 groupes (mêmes équipes, mêmes cartes) = 80 parties appariées.
3. Pourquoi 80 : en appariant, environ 30 % des parties changent de résultat, soit environ 24 parties discordantes. Si le candidat apporte +15 à +20 points, on attend environ 18 contre 6 : test des signes à p ≈ 0,01. Par carte (8 paires), on ne voit que les très gros écarts ; l'écart de gemmes sert alors de mesure continue.
4. Les adversaires peuvent resoumettre entre les deux passes : vérifier leur `version` dans le détail des groupes, et écarter les paires où elle a changé.

### Nos stratégies s'appliquent-elles encore après le renommage des cartes ? (vérifié le 21/10 à 10h30)

Le bot ne lit pas le nom de la carte. Il la reconnaît à sa **largeur, sa hauteur et son nombre de groupes de camps** (et, pour les scripts experts, à une empreinte des positions des camps). Le renommage seul ne change donc rien. Mais **toutes les anciennes cartes ont été retouchées** avec le patch 1.0.0 : des amas ajoutés dans les groupes (8 à 48 camps de plus par carte), quelques loups déplacés, 00expanse passée de 3 à 5 champions, 00monolith passée de 22 à 20 groupes. Nouvelles extractions : `docs/maps/v100/<carte>.txt` (même format que `docs/maps/new/`, plus les stats des camps et les réglages du moteur).

Test avec le code du serveur (`bots/tune-probe` = `tune-ref` + une ligne qui affiche, au draft, la fiche de tactiques choisie, le script reconnu et le draft obtenu), sur les 35 cartes :

| Carte | Fiche de tactiques | Draft | Script expert | Verdict |
|---|---|---|---|---|
| 00ambush, 00collision, 00contest, 00corners, 00eight, 00elkring, 00lanes, 00packs, 00rushbait_v2, 00stampede, 00swirl | la bonne | le bon | – | **OK** |
| 00expanse | expanse | général (C&I, Varg, Stellar, Tavi, Ren), 5 champions | **perdu** | à revoir |
| 00interlock | interlock2 (40×40, 14 groupes, comme avant 1.0.0) | le bon | – | OK |
| 00fragment, 00pilgrimage | aucune (comme avant) | le bon | – | OK |
| 00rows | rows, et **le bot dense de `rows/`** (écrit pour l'ancienne course aux loups) | C&I, Varg, Stellar, Tavi | **perdu** | à revoir (−40 vs attendu) |
| 00lanes | lanes | celui de `draft.cpp` (le script imposait Varg, C&I, Ryth, Stellar, Tavi) | **perdu** | à revoir |
| **00monolith** | **aucune** (20 groupes au lieu de 22) | **général** (au lieu de Ren, Varg, Vendetta, Ryth, C&I) | **perdu** | **à corriger** |
| 00quadrants, 00reverse_spiral, 00split et les 15 cartes `01` | aucune | général | – | normal : cartes inconnues du bot |

- **Les boucles (`cycle`) retrouvent toutes leurs groupes** sur les 7 cartes qui en ont (ambush, collision, contest, elkring, packs, rushbait_v2, swirl) : mêmes groupes, centres à 1 case près au plus. Mais leur valeur a changé ; par exemple, les loups de rushbait_v2 rapportent 4 gemmes (11 pour g4), la meute g18 de swirl 23.
- **Les 4 scripts experts (rows, expanse, lanes, monolith) ne s'appliquent plus nulle part** : leurs empreintes ne correspondent plus. Ces cartes jouent le bot adaptatif depuis le 20/10, avec un draft différent. C'est sans doute mieux que de rejouer des courses de l'ancienne économie, mais le draft n'a plus été choisi pour ces cartes.
- **00rows** passe par le bot dense de `src/rows/`, qui prend la main dès que la carte fait 50×50 avec 9 groupes. C'est notre deuxième carte la plus faible : essayer en priorité de le désactiver.
- Golems : seulement sur 00quadrants, 00reverse_spiral et 00split.

## 5. Les essais

Conventions. Champ de test (sauf mention contraire) : `tune-imit-hor`, `tune-imit-str`, `tune-imit-classic`, `tune-imit-van`, `wolves-v68`, `hard-model-economic`, une partie de chaque côté, soit **12 parties par carte**. Comparaison partie par partie avec `tune-ref` par `python3 scripts/sprint2/paired.py work/gauntlet/VARIANTE work/gauntlet/ref-all` : « + » = parties où la variante fait mieux (victoire au lieu de défaite, sinon meilleur écart de gemmes), « − » = moins bien, p = test des signes unilatéral. Les variantes d'une carte se créent avec `python3 scripts/sprint2/variant.py NOM --map CARTE [--draft ...] [--set cle=valeur ...] [--nodense]` (copie de `tune-ref`, changement limité à la carte).

### E01 · toutes les cartes · champ renforcé et référence (21/10 10h45)
- Hypothèse : le champ local (bots de l'ancienne économie) est trop faible et ne joue pas la méta ; des copies de `tune-ref` qui draftent les compositions de la méta 1.0.2 le rendent plus dur et plus réaliste.
- Changement : quatre imitateurs = `tune-ref` dont `preferred()` (`src/draft.cpp`) renvoie toujours la même composition (tronquée à 3 ou 4 champions selon la carte) :
  - `tune-imit-hor` : Heart of Ruin, Ren, Ryth, Stellar, Marcella ;
  - `tune-imit-str` : Vesper Vale, Vendetta, Marcella, Heart of Ruin, Ryth ;
  - `tune-imit-classic` : Ryth, Stellar, Ren, Varg, Heart of Ruin ;
  - `tune-imit-van` : Ryth, C&I, Stellar, Ren, Varg (la composition la plus jouée avant Heart of Ruin).
  Limite : notre bot ne lance pas le dash de Heart of Ruin, donc les imitateurs le jouent mal ; et ce sont des clones de notre bot (même jeu, autre draft).
- Mesure : `tune-ref` contre le champ, 35 cartes, 420 parties (`work/gauntlet/ref-all`) : **242 victoires (58 %)**. Les plus faibles en local : 00contest (2/12), 01corridors (4/12), 00rows (4/12), 01boss_battle, 01big_world, 00lanes (5/12). Parmi nos 10 cartes faibles du serveur : 00rows 4, 01corridors 4, 01big_world 5, 01gold_rush 7, 01shortcut 7, 00elkring 7, 00rushbait_v2 8, 00ambush 8, 00corners 8, 01fracture 9.
- Décision : champ adopté pour toutes les mesures. Les imitateurs sont dans Git (`git add -f`). Observation importante : **un petit changement de comportement fait basculer beaucoup de parties dans les deux sens** (effet papillon, E02) ; 12 parties par carte ne voient que les gros effets.

### E02 · toutes les cartes · G1, corrections mécaniques du patch (`tune-balance`) (21/10 11h00)
- Hypothèse : adapter le bot aux chiffres de 1.0.0 (seuils de dépôt ÷ 2,75, stats des champions, portée réelle des camps, or deux fois plus lent, dernier dépôt avant le round 2000) l'aide partout.
- Changement : `bots/tune-balance` (écrit le 20/10, diff global dans `bot.cpp`, `params.h`, `maps/tactics.h`, `maps/expanse.h`, `maps/rushbait.h`).
- Mesure : 420 parties contre `tune-ref` (`work/gauntlet/balance-all`) : victoires 242 → 243 ; écart de gemmes médian +74 → +90 ; 209 meilleures, 188 pires, 23 identiques (p = 0,16). Sur les 10 cartes faibles : 67 → 68 victoires. Par carte, rien de net (01the_farm 7 → 10, p = 0,02, mais 01starvation 9 → 5 et 01gold_rush 7 → 4).
- Décision : **rejetée comme base** (pas de gain mesurable, changement global). Les morceaux pourront être retestés carte par carte (par exemple les seuils de dépôt dans une fiche).

### E03 · 00rows · bot dense désactivé (21/10 11h05)
- Hypothèse : le bot dense de `src/rows/` a été écrit pour l'ancienne course aux loups ; depuis 1.0.0, les loups ne valent plus que 4 gemmes et le centre (2 monolithes + 10 amas, 470 gemmes) domine. Le bot adaptatif fera mieux avec la fiche `rows`.
- Changement : `bots/tune-rows-nodense` (`src/main.cpp`, une ligne : `denseRows = false`).
- Mesure : 12 parties contre `tune-ref` (`work/gauntlet/rows-nodense`) : **victoires 4 → 11** ; écart de gemmes médian −72 → +720 ; 12 meilleures, 0 pire (p = 0,0002). Battu seulement par `hard-model-economic` côté A (−786 → −19). Réserve : sur 00rows, les imitateurs jouent eux aussi le bot dense.
- Décision : **gardée** (candidat 1). Draft de rows à revoir ensuite (E04).

### E04 · 9 cartes faibles · recherche de draft (21/10 11h15)
- Hypothèse (G2) : notre draft (C&I, Varg, Stellar, Tavi, Ren) repose sur les champions nerfés ; les compositions de Force que la méta 1.0.2 sur-récompense (Vesper Vale, Vendetta, Marcella, Willow) iraient mieux.
- Changement : 8 bots `tune-d-*` = `tune-ref` avec une composition forcée sur toutes les cartes (les 3 ou 4 premiers sur les petites cartes) : `vvm` Vesper, Vendetta, Marcella, Ryth, Varg ; `vdw` Vendetta, Willow, Vesper, Ryth, Varg ; `vmh` Vesper, Marcella, HoR, Ryth, Vendetta ; `vtm` Vesper, Tavi, Marcella, Ryth, C&I ; `rvsm` Ryth, Vesper, Stellar, Marcella, Ren ; `rsmrv` Ryth, Stellar, Marcella, Ren, Varg ; `csrv` C&I, Stellar, Ren, Varg, Ryth ; `rcsrv` Ryth, C&I, Stellar, Ren, Varg.
- Mesure : 120 parties par composition sur les 10 cartes faibles, contre `tune-ref` (`work/gauntlet/d-*`, tableau : `python3 scripts/sprint2/board.py work/gauntlet/ref-all work/gauntlet/d-*`). 00rows est à part (le bot dense y joue encore, voir E03).

| Composition | Victoires (réf. 67/120) | Écart médian (réf. +56) | Meilleures / pires | p |
|---|---|---|---|---|
| **vdw** | **93** | +213 | 77 / 42 | **0,001** |
| **vvm** | **90** | +244 | 76 / 44 | **0,002** |
| rsmrv | 75 | +128 | 66 / 54 | 0,16 |
| vtm | 75 | +109 | 59 / 60 | 0,57 |
| vmh | 73 | +90 | 57 / 63 | 0,74 |
| csrv | 72 | +82 | 58 / 60 | 0,61 |
| rvsm | 71 | +90 | 57 / 62 | 0,71 |
| rcsrv | 64 | +32 | 55 / 63 | 0,80 |

  Par carte (victoires sur 12, référence → vvm / vdw) : 00ambush 8 → 11 / 8 ; 00corners 8 → 12 / 11 ; 00elkring 7 → 9 / 12 ; 00rushbait_v2 8 → 8 / 8 ; 01big_world 5 → 7 / 11 ; 01corridors 4 → 9 / 9 ; 01fracture 9 → 10 / 10 ; 01gold_rush 7 → 9 / 10 ; 01shortcut 7 → 11 / 9.
- Lecture : le noyau **Vesper Vale + Vendetta + Ryth + Varg** l'emporte nettement, avec Marcella ou Willow en cinquième. C'est cohérent avec la méta du serveur (Vesper +7 à +15, Vendetta +9 à +11, Willow +4 à +8). Les compositions de lanceurs (C&I, Stellar, Ren) ne battent pas la référence. Sur 00rushbait_v2, le draft ne change rien : le problème est ailleurs (E05).
- Décision : **à confirmer** sur un champ indépendant (`tune-imit-rsm`, `tune-imit-cvw`, `wolves-v14`, `hard-model-focus-leashed`, `camper`, `wolves-v66`), pour ne pas garder une composition chanceuse ; testées aussi sur les 25 autres cartes. Deux variantes d'ordre (`vvrw` Vesper, Vendetta, Ryth, Willow, Marcella ; `vvrv` Vendetta, Vesper, Ryth, Varg, Willow) pour les cartes à 3 et 4 champions.

### E05 · 00rushbait_v2 · viser les élans, seuils de dépôt (21/10 11h25)
- Hypothèse : depuis 1.0.0, nos 5 loups ne rapportent que 4 gemmes (11 pour g4) ; les 4 groupes d'élans de notre côté du mur (g11, g13, g15, g17 : élan + 2 amas, 22 à 29 gemmes) valent 5 à 7 fois plus. Les seuils de dépôt 88/44 datent de l'ancienne économie.
- Changement : 5 variantes de la fiche `rushbait` (`scripts/sprint2/variant.py`) : `rb-elk` cycle sur les élans (13,50 → 13,65) ; `rb-elk30` idem + dépôt à 30 gemmes (15 près de l'autel, à 20 cases) ; `rb-elkw` premier loup puis les élans, dépôt 44/22 ; `rb-dep30` les loups avec dépôt 30/15 ; `rb-free` sans escouade ni cycle, dépôt 30/15.
- Mesure : 12 parties chacune contre `tune-ref` (référence 8/12, écart médian +66) :

| Variante | Victoires | Écart médian | Meilleures / pires |
|---|---|---|---|
| **rb-elk30** | **11** | +268 | 9 / 3 |
| rb-free | 10 | +418 | 9 / 3 |
| rb-elkw | 9 | +210 | 9 / 3 |
| rb-elk | 8 | +184 | 6 / 6 |
| rb-dep30 | 5 | −52 | 3 / 9 |

- Lecture : les élans aident, surtout avec des dépôts plus fréquents ; baisser les seuils en restant sur les loups fait pire. Réserve : les imitateurs jouent l'ancienne fiche (loups), ils sont donc faibles sur cette carte.
- Décision : **rb-elk30 retenue pour le candidat 1**, à confirmer sur le champ indépendant.

### E06 · 00monolith · reconnaissance de la carte (21/10 11h30)
- Hypothèse : depuis 1.0.0, 00monolith a 20 groupes au lieu de 22 ; le bot ne la reconnaît plus et joue le draft général. La fiche `monolith` n'a aucun réglage : seul le draft change.
- Changement : `tune-mono-old` = le draft prévu pour la carte (Ren, Varg, Vendetta, Ryth, C&I) sur la clé 50×50 à 20 groupes ; `tune-mono-meta` = Ryth, Vendetta, C&I, Stellar, Ren (+50 en méta, n = 5).
- Mesure : 12 parties contre `tune-ref` (8/12, écart médian +149) : mono-old **11/12**, +356, 10 meilleures / 2 pires ; mono-meta 10/12, +384, 10 / 2.
- Décision : **mono-old retenue** (on rétablit le draft prévu). Ajouter aussi la clé à 20 groupes dans `tactics.cpp` ne change rien (fiche vide).

### E07 · 10 cartes faibles · balayage de réglages génériques (21/10 11h40)
- Hypothèse : sur les cartes inconnues du bot (fiche par défaut) et sur les fiches écrites pour l'ancienne économie, un réglage de `Tactics` mal adapté coûte des parties.
- Changement : 10 bots `tune-k-*`, chacun avec un seul réglage changé sur les 10 cartes faibles (par-dessus leur fiche actuelle) : `squad` (escouade) ; `nosquad` ; `dep30` (dépôt 30/15) ; `dep88` (88/44) ; `safe` (`breakRatio` 0,85, `stance` 1,0 : quitter les combats plus tôt) ; `bold` (`breakRatio` 0,4, `engage` 1,2) ; `mid05` (`midFactor` 0,5) ; `share` (`shareRewards`) ; `tank` (`teamTank`) ; `lowhp` (repli à 50 % de vie au lieu de 35 %).
- Mesure : 120 parties chacun contre `tune-ref` (référence 67/120) : share 74 (51 meilleures / 47 pires, p = 0,38) ; dep88 69 ; safe 68 ; dep30 65 ; bold 64 ; lowhp 60 ; nosquad 60 ; mid05 58 ; squad **52** ; tank **50**. Sur 00rows rien ne bouge (le bot dense ignore la fiche). Seuls signaux par carte : 00rushbait_v2 sans escouade 11/12 (11 meilleures / 1 pire, comme `rb-free` en E05) ; `squad` coûte cher sur les cartes `01` (01gold_rush 7 → 2, 01big_world 5 → 1) ; `teamTank` s'effondre sur 01fracture (0/12) et 00corners (1/12).
- Décision : **aucun réglage générique retenu**. Les fiches actuelles et les valeurs par défaut sont à garder ; le levier est le draft (E04). Pour 00rushbait_v2, deux options équivalentes (élans + dépôt 30 en escouade, ou sans escouade) : départage sur le champ indépendant.

### E08 · 00rows · draft sans le bot dense (21/10 11h42)
- Hypothèse : une fois le bot dense coupé (E03), le draft de rows (C&I, Varg, Stellar, Tavi) n'est peut-être plus le bon.
- Changement : par-dessus `tune-rows-nodense` : `vvm` Vesper, Vendetta, Marcella, Ryth ; `csrv` C&I, Stellar, Ren, Varg (+36 en méta) ; `vvmh` Vesper, Vendetta, Marcella, HoR ; `rcsv` Ryth, C&I, Stellar, Varg.
- Mesure : 12 parties chacune contre `tune-rows-nodense` (11/12, écart médian +720) : vvm 12/12 (5 meilleures / 7 pires) ; rcsv 11/12 (3 / 9) ; csrv 10/12 (9 / 3) ; vvmh 10/12 (2 / 10).
- Décision : **on garde le draft actuel** sur 00rows (pas de gain net ; Vesper est à −11 sur cette carte au serveur).

### E09 · 10 cartes faibles · confirmation sur un champ indépendant (21/10 12h00)
- Hypothèse : les gains de E03 à E06 ne sont pas des coups de chance propres au champ qui a servi à les choisir.
- Changement : nouveau champ, jamais utilisé pour choisir : `tune-imit-rsm` (Ryth, Stellar, Marcella, Ren, Varg), `tune-imit-cvw` (Vendetta, C&I, Willow, Ren, Varg), `wolves-v14`, `hard-model-focus-leashed`, `camper`, `wolves-v66`. `tune-ref` y gagne 291 parties sur 420 (69 %, `work/gauntlet/href-all`).
- Mesure (12 parties par carte, contre `tune-ref` sur ce champ) :
  - draft `vvm` sur les 10 cartes : **100/120 contre 74** (81 meilleures / 37 pires, p < 0,001) ; `vdw` : 92/120 (79 / 39). Les deux champs réunis, sur les 9 cartes hors rows : vvm 190/240, vdw 185/240, référence 148/240. Par carte, vvm est devant ou à égalité partout sauf 00elkring (vdw 23/24 contre 19/24) ; 01big_world : vdw 20, vvm 18, à égalité en parties améliorées.
  - 00rows : avec le bot dense, aucun draft n'aide (vvm 5/12, vdw 5/12, référence 6/12) ; la version sans bot dense est mesurée sur ce champ dans le contrôle du candidat (E10).
  - 00rushbait_v2 (référence 6/12 sur ce champ, 8/12 sur l'autre) : élans + dépôt 30 seul **12/12** (11 / 1) ; sans escouade seul 9/12 ; **élans + dépôt 30 + draft vvm (Vesper, Vendetta, Marcella, Ryth) : 12/12 sur chaque champ, 24 meilleures / 0 pire** ; sans escouade + vvm : 24/24 aussi.
- Décision : **gardées pour le candidat 1** : vvm sur 00ambush, 00corners, 01gold_rush, 01corridors, 01big_world, 01shortcut, 01fracture et 00rushbait_v2 (avec les élans et le dépôt à 30) ; vdw sur 00elkring ; draft prévu rétabli sur 00monolith ; bot dense coupé sur 00rows (draft inchangé).

### E10 · 35 cartes · contrôle du candidat 1 (21/10 12h35)
- Hypothèse : le candidat 1 (`bots/tune-cand1`) gagne sur les cartes visées sans rien casser ailleurs.
- Changement : `bots/tune-cand1` = `tune-ref` + les changements gardés, écrits à la main (pas les blocs générés) :
  - `src/main.cpp` : bot dense de rows coupé (E03) ;
  - `src/draft.cpp` : vvm (Vesper Vale, Vendetta, Marcella, Ryth, Varg) sur 00corners, 00ambush, 01gold_rush, 01corridors, 01big_world, 01shortcut, 01fracture et 00rushbait_v2 (4 premiers) ; vdw (Vendetta, Willow, Vesper Vale, Ryth, Varg) sur 00elkring ; clé 50×50 à 20 groupes pour 00monolith (draft prévu) ;
  - `src/maps/rushbait.h` : cycle sur les élans (13,50 → 13,65), dépôt 30 / 15 à 20 cases (E05).
- Mesure : 35 cartes, les deux champs, 840 parties (`work/gauntlet/c1-all`, `work/gauntlet/hc1-all`) :

| Champ | `tune-ref` | candidat 1 | Meilleures / pires / identiques | p |
|---|---|---|---|---|
| principal | 242/420 | **287/420** | 124 / 34 / 262 | < 0,001 |
| indépendant | 291/420 | **325/420** | 113 / 51 / 256 | < 0,001 |

  Les 10 cartes faibles (victoires sur 12, principal puis indépendant, référence → candidat) :

| Carte | Principal | Indépendant |
|---|---|---|
| 00rushbait_v2 | 8 → 12 | 6 → 12 |
| 00rows | 4 → 11 | 6 → 12 |
| 01gold_rush | 7 → 9 | 10 → 11 |
| 01corridors | 4 → 9 | 5 → 11 |
| 01big_world | 5 → 8 | 7 → 11 |
| 00ambush | 8 → 11 | 8 → 10 |
| 00corners | 8 → 12 | 8 → 12 |
| 00elkring | 7 → 12 | 9 → 11 |
| 01shortcut | 7 → 11 | 8 → 9 |
| 01fracture | 9 → 10 | 7 → 11 |
| **Total** | **67 → 105** | **74 → 110** |

  00monolith : 8 → 9 et 9 → 11. Sur les 24 autres cartes, la plupart des parties sont identiques ; quelques-unes basculent dans les deux sens (00contest 2 → 6 sur le principal, 00expanse 10 → 7 sur l'indépendant, 00split −1 sur chaque), sans tendance : le binaire change, et avec lui des détails (carburant) qui suffisent à dévier une partie.
- Décision : **candidat 1 prêt** (`work/submit/tune-cand1.zip`, hors Git). À soumettre seulement après l'accord de Dorian, et après les 16 groupes non classés de la référence (partie 6).

### E13 · cartes au draft changé · vérification sur le serveur, correction de 01big_world et 01islands (21/10 14h05)
- Hypothèse : le local favorise peut-être le noyau Vesper Vale + Vendetta plus que le serveur. Sur chaque carte où un candidat change le draft, les parties classées de 1.0.2 doivent au moins ne pas le contredire.
- Données : catalogue de 13h30 (36 455 parties de 1.0.2), drafts des équipes à 1 700 ou plus, `python3 scripts/sprint2/comp_check.py work/sprint2/catalog.json` (sortie complète dans `docs/sprint2/data/comp_check.txt`). vs attendu ± 1 écart-type binomial ; entre crochets, l'écart-type quand on regroupe les parties par équipe (une équipe joue souvent le même draft, les 5 parties d'un groupe opposent les mêmes équipes) : c'est le plus honnête des deux. « autres drafts » = les drafts de la carte sans Vesper + Vendetta.

| Carte (candidat) | Vesper + Vendetta : n, vs attendu | autres drafts | Vendetta + Willow + Vesper : n, vs attendu | composition exacte du candidat : n |
|---|---|---|---|---|
| 00ambush (1) | 98 (24 éq.) : +11 ± 5 [± 6] | −2 ± 2 | 12 (4 éq.) : −8 ± 14 [± 22] | 0 |
| 00corners (1) | 77 (20 éq.) : +6 ± 6 [± 7] | −1 ± 2 | 21 (4 éq.) : −12 ± 11 [± 15] | 0 |
| 00elkring (1, vdw) | 80 (20 éq.) : +11 ± 6 [± 5] | −2 ± 2 | 24 (5 éq.) : +25 ± 10 [± 13] | 6 |
| 00monolith (1, draft prévu sans Vesper) | 79 (21 éq.) : +9 ± 6 [± 9] | −1 ± 2 | 14 (3 éq.) : +0 ± 13 [± 18] | 6 |
| 00rushbait_v2 (1) | 75 (18 éq.) : +11 ± 6 [± 7] | −2 ± 2 | 6 (1 éq.) : +50 ± 20 [± 50] | 2 |
| 01big_world (1) | 104 (27 éq.) : −15 ± 5 [± 9] | +3 ± 2 | 22 (6 éq.) : −31 ± 11 [± 19] | 0 |
| 01corridors (1) | 72 (22 éq.) : +12 ± 6 [± 7] | −1 ± 2 | 14 (5 éq.) : −14 ± 13 [± 21] | 0 |
| 01fracture (1) | 96 (25 éq.) : +2 ± 5 [± 8] | −0 ± 2 | 19 (6 éq.) : +18 ± 11 [± 16] | 0 |
| 01gold_rush (1) | 45 (13 éq.) : +29 ± 7 [± 11] | −2 ± 2 | 0 | 4 |
| 01shortcut (1) | 67 (18 éq.) : +10 ± 6 [± 8] | −2 ± 2 | 5 (1 éq.) : +10 ± 22 [± 10] | 6 |
| 00collision (2) | 52 (14 éq.) : +22 ± 7 [± 10] | −2 ± 2 | 0 | 4 |
| 00lanes (2) | 92 (25 éq.) : +9 ± 5 [± 7] | −2 ± 2 | 20 (5 éq.) : −10 ± 11 [± 20] | 0 |
| 00packs (2) | 56 (15 éq.) : +2 ± 7 [± 6] | +0 ± 2 | 0 | 6 |
| 00quadrants (2) | 91 (22 éq.) : +1 ± 5 [± 5] | −0 ± 2 | 19 (3 éq.) : −2 ± 11 [± 9] | 0 |
| 00reverse_spiral (2) | 63 (18 éq.) : +8 ± 6 [± 9] | −1 ± 2 | 3 (1 éq.) : −18 ± 29 [± 18] | 2 |
| 00split (2) | 108 (25 éq.) : +2 ± 5 [± 6] | −0 ± 2 | 16 (5 éq.) : −0 ± 12 [± 11] | 0 |
| 01broken_curve (2) | 52 (13 éq.) : +18 ± 7 [± 8] | −2 ± 2 | 0 | 4 |
| 01concentrated_wealth (2) | 89 (22 éq.) : +3 ± 5 [± 6] | −0 ± 2 | 11 (4 éq.) : +22 ± 15 [± 20] | 0 |
| 01hooks (2) | 69 (15 éq.) : +16 ± 6 [± 8] | −2 ± 2 | 7 (1 éq.) : +50 ± 19 [± 50] | 3 |
| 01islands (2) | 97 (22 éq.) : −2 ± 5 [± 8] | −0 ± 2 | 16 (5 éq.) : −12 ± 12 [± 19] | 0 |
| 01starfish (2) | 118 (20 éq.) : +5 ± 5 [± 8] | −1 ± 2 | 31 (4 éq.) : +21 ± 9 [± 15] | 0 |

- Lecture :
  - **Le serveur ne contredit pas le local sur 19 des 21 cartes** : Vesper + Vendetta y est au-dessus de l'attendu, nettement sur 00ambush (+11), 00elkring (+11), 00rushbait_v2 (+11), 01corridors (+12), 01gold_rush (+29), 01shortcut (+10), 00collision (+22), 01broken_curve (+18), 01hooks (+16), 00lanes (+9). Ailleurs on est autour de zéro (00packs, 00quadrants, 00split, 01fracture, 01concentrated_wealth, 01starfish : +1 à +5). 00elkring (vdw) : Vendetta + Willow + Vesper à +25 ± 10 (n = 24). 00monolith : le candidat y joue le draft prévu sans Vesper (Ren, Varg, Vendetta, Ryth, C&I) : +33 ± 20 sur n = 6 seulement, sans contradiction.
  - **Contredites (vs attendu négatif avec n ≥ 20)** : **01big_world** (candidat 1) : Vesper + Vendetta à **−15 ± 5** (± 9 regroupé par équipe), n = 104, 27 équipes, contre +3 pour les autres drafts ; −18 avec Marcella (n = 50), −24 sans HoR (n = 55) ; 6 des 8 équipes qui le jouent le plus y sont négatives. Les champions pris un par un y sont neutres (Vesper −2, Vendetta 0) : c'est l'association qui perd. Et **01islands** (candidat 2) : −2 ± 5 (± 8), n = 97 : négatif mais compatible avec zéro, contradiction faible.
  - Vendetta + Willow + Vesper est négatif avec n ≥ 20 sur 00corners (−12 ± 11, 4 équipes), 00lanes (−10 ± 11, 5 équipes) et 01big_world (−31 ± 11) ; les candidats ne jouent ce trio que sur 00elkring, où il est à +25.
  - Personne ne joue exactement notre composition de 5 champions (n = 0) : le serveur ne peut juger que le noyau.
- Changement (correction proposée, rien n'est soumis ; `tune-cand1` et `tune-cand2` ne sont pas modifiés) :
  - **01big_world** : Varg, C&I, Vendetta, Ryth, Tavi au lieu de vvm. Au serveur, Vendetta + C&I + Varg est à **+28 ± 14** (regroupé, n = 36, 9 équipes) contre −2 pour les autres ; la composition entière Ryth, Vendetta, C&I, Varg, Tavi à +50 (n = 11, 2 équipes). En local, sur 01big_world seule (24 parties, les deux champs, victoires) : référence 12, vvm 19, Ryth/Vendetta/C&I/Varg/Tavi 21 (dans cet ordre : 16 meilleures / 8 pires contre la référence ; dans l'ordre Varg, C&I, Vendetta, Ryth, Tavi : 21, 19 / 5), Ryth/Vendetta/C&I/Ren/Varg 20. Retenu : l'ordre Varg, C&I, Vendetta, Ryth, Tavi.
  - **01islands** : Ryth, Vendetta, C&I, Ren, Varg au lieu de vvm. Au serveur, Vendetta + C&I + Varg à +39 ± 22 (n = 18). En local sur 01islands (24 parties) : référence 16, vvm 19, Ryth/Vendetta/C&I/Ren/Varg 21, Ryth/Vesper/Vendetta/Varg/Tavi 23 (écartée : elle reste dans la famille Vesper + Vendetta, à −0 ± 20 au serveur avec Ryth et Varg).
  - `bots/tune-cand1b` = candidat 1 avec la correction de 01big_world ; `bots/tune-cand2b` = candidat 2 avec les deux corrections (`src/draft.cpp`, une ligne par carte).
- Mesure : 35 cartes, les deux champs, comme E10 et E12 (`work/gauntlet/c1b-all`, `hc1b-all`, `c2b-all`, `hc2b-all`) :

| Champ | `tune-ref` | cand. 1 | **cand. 1b** | cand. 2 | **cand. 2b** |
|---|---|---|---|---|---|
| principal | 242/420 | 287 | **289** | 317 | **321** |
| indépendant | 291/420 | 325 | **325** | 358 | **358** |

  Seules les cartes corrigées changent (parties identiques sur les 33 autres). 01big_world : 8 → 10 (8 meilleures / 4 pires) sur le principal, 11 → 11 (7 / 5) sur l'indépendant ; 01islands : 9 → 11 (7 / 5) et 10 → 10 (6 / 6).
- Décision : **corrections retenues** : en local elles sont neutres à légèrement meilleures, et elles ne vont plus contre le serveur. `tune-cand1b` et `tune-cand2b` remplacent `tune-cand1` et `tune-cand2` comme candidats proposés (`work/submit/tune-cand1b.zip`, `tune-cand2b.zip`, hors Git). Rien n'est soumis.

## 6. Décisions et soumissions

Chaque livraison : `cambc bundle BOT --output work/submit/BOT.zip` et une note d'une ligne en anglais (bot, commit, contenu, raison), que Dorian colle sur le site en soumettant le ZIP à la main (E29).

| Date | Version | Contenu | Local | Non classé | Classé |
|---|---|---|---|---|---|
| 19/10 18h09 UTC | v60 (`53792dc`, = `tune-ref`) | bot du serveur au début du sprint | référence (E01) | 16 groupes à lancer (plan prêt) | Elo 1 594 le 21/10 |
| – | candidat 1 (`tune-cand1`) | E10 | 287 vs 242 et 325 vs 291 sur 420 | en attente de l'accord de Dorian | – |
| – | candidat 2 (`tune-cand2`) | E12 (= candidat 1 + vvm sur 11 cartes) | 317 vs 242 et 358 vs 291 sur 420 | après le candidat 1 | – |
| – | **candidat 1b** (`tune-cand1b`) | E13 : candidat 1, 01big_world en Varg, C&I, Vendetta, Ryth, Tavi | 289 vs 242 et 325 vs 291 | **remplace le candidat 1** ; en attente de l'accord de Dorian | – |
| – | **candidat 2b** (`tune-cand2b`) | E13 : candidat 2, 01big_world corrigée, 01islands en Ryth, Vendetta, C&I, Ren, Varg | 321 vs 242 et 358 vs 291 | remplace le candidat 2 ; après le candidat 1b | – |
| 21/10 13h29 | **v62 = `tune-cand1`** | candidat 1 soumis | voir candidat 1 | jeux 1 et 2 joués (`unranked-v62.txt`) | référence de v63 et v65 |
| 21/10 19h15 | **candidat proposé : `tune-cand1b`** | E17 : v62 + 01big_world en Varg, C&I, Vendetta, Ryth, Tavi (une seule carte) | 34 cartes identiques à v62, 01big_world 8 → 10 et 11 → 11 | à décider par Dorian | – |
| 21/10 21h50 | **v63 = `tune-gems`** (décision de Dorian) | E25 : priorité G/K (`P_GEM_PRIO` 3), binômes sur les élans, portée réelle, hystérésis, 37 fiches experts, trace ; **changement global** | fonctionnement vérifié (37/37 fiches, pas de nouvelle erreur) ; gemmes ramassées 734 contre 892 pour v62 (indicatif) | **perdante contre v62** (12 meilleures / 23 pires) | soumission par Dorian ; retour : `cambc submit tune-cand1` |
| 21/10 22h05 | **`tune-gems` + Heart of Ruin** (`tune-gems-hor.zip`) | E26 : dash de Heart of Ruin, draft HoR d'abord sur 5 cartes d'amas, jeu contre lui ; **changement global** | fonctionnement vérifié (169 amas détruits par dash en 10 parties, pas de nouvelle erreur) | comme E25 | non soumis (décision du 21/10 23h20) |
| 21/10 23h15 | `tune-gems2` (`tune-gems2.zip`) | E27 : drafts v62, `is_awake`, repli hors de portée puis rappel, seuil calculé, élans par vagues ; **changement global** | rappels coupés par un camp 0,3 par partie, morts face aux camps 2,6 contre 5,7 ; premier élan plus tard que v62 | jeu 2 d'abord (00ambush…) | pas de classé avant le non classé |
| 21/10 23h41 | **v65 = `tune-recall`** (`36fcf02`, `tune-recall.zip`) | E28 : v62 + `is_awake` + repli puis rappel + seuil calculé + élans par vagues ; **changement global** | 95 % des rappels aboutissent, morts face aux camps 2,9 contre 5,7, gemmes 862 contre 892 | **jeu 2 : neutre contre v62** (16 / 19, victoires 9 → 8), meilleur que v63 (27 / 12) ; jeu 1 : 21 / 14 ; jeux 1 et 2 : 37 / 33, victoires 21 → 21 | **active** ; gardée (règle E28) ; retour : `cambc submit tune-cand1` |
| 22/10 00h30 | **`tune-recall-c`** (`3c3f683`, `tune-recall-c.zip`) | E30 : v65 + `refresh()` marque éveillé un camp frappé + fiches 00packs, 00collision, 00contest | 34 autres cartes identiques à la version sans fiches ; 00packs 27 captures du centre contre 20 ; 00collision 694 contre 766 gemmes ; 00contest 300 contre 0 | jeu 3 + jeu ciblé 00rows / 00elkring, contre v65 | note : `tune-recall-c 3c3f683: v65 + camps marked awake after our own hits (refresh), centre-cluster ring on 00packs, elk-first ring on 00collision, no gold loop on 00contest.` |
| 22/10 00h45 | **v66 = `tune-recall-c`** (`e3598e2`, `tune-recall-c-e3598e2.zip`) | E31 : comme E30 sans la fiche 00collision (fiche de v65) | 00collision identique à v65 + correction, 36 autres cartes identiques à E30 | jeu 3 + jeu ciblé 00rows / 00elkring (lancés le 23/10) ; **classé : −0,3 ± 1,8 sur 1 030 parties, v66 − v62 +1,2 ± 3,7** | note : `tune-recall-c e3598e2: v65 + camps marked awake after our own hits (refresh), centre-cluster ring on 00packs, no gold loop on 00contest.` |
| 23/10 11h35 | `tune-focus` (`002c3fc`, `tune-focus-002c3fc.zip`) | E35 : v66 + cible commune (octet 6 = 250 + k) ; **changement global** | 80 % des coups sur la cible commune ; morts face aux champions 3,92 contre 4,26 pour 10 combats ; kills inchangés | les 16 groupes de référence de v66 | note : `tune-focus 002c3fc: v66 + shared focus target in byte 6 (250 + enemy index) written by the first champion in contact with an ally near; squad targets kept and given back.` |
| 23/10 11h45 | `tune-prism` / `tune-prism-v66` (`61599bd`) | E36 : Prism porteur, sur `tune-focus` / sur v66 ; **changement global** | sac moyen 201 / 210 gemmes au plus ; Prism meurt moins que les autres ; 720 / 703 gemmes déposées contre 670 | les 16 groupes de référence de v66 | notes dans E36 |
| 23/10 15h00 | `tune-wolf` (`1da72e3`, `tune-wolf-1da72e3.zip`) | E40 : `tune-pf-los` + meutes à un ou deux champions, modèle séquentiel, pas de ralliement pour un troisième, dépôts des experts, sur 00rows, 00collision, 00monolith, 00gemfight, 01gold_rush | sur ces 5 cartes 26 → 33 / 40, marges 28 / 12 (p ≈ 0,006), gemmes +10 % ; 31 autres cartes : bruit (199 → 194) | jeu 4 « loups » (E41), après sa référence | note dans E40 ; réserve `tune-wolf-np` (sans Prism sur ces cartes) |
| 22/10 00h55 | `tune-fight` (`2c0304e`, `tune-fight-2c0304e.zip`) | E32 : `tune-recall-c` + décrochage 1,0 / 0,9, engagement 1,3 / 1,15, sortie sur deux tours de dégâts ; **changement global** | **pire** : morts face aux champions 16,8 contre 14,6, kills 8,2 contre 11,2, victoires 24 contre 35 sur 74 | – | **non livré** (proposition : ne pas le tester tel quel) |

### E11 · 25 autres cartes · le draft vvm ailleurs (21/10 12h45)
- Hypothèse : si le noyau Vesper Vale + Vendetta l'emporte sur nos cartes faibles, il l'emporte peut-être ailleurs.
- Changement : `tune-d-vvm` et `tune-d-vdw` (E04) sur les 25 cartes hors des 10 faibles, les deux champs.
- Mesure (victoires sur 300, contre `tune-ref`) : champ principal **vvm 239 contre 175** (208 meilleures / 84 pires), vdw 220 ; champ indépendant **vvm 262 contre 217** (193 / 98), vdw 246. vvm recule sur deux champs à la fois seulement sur 00pilgrimage (18/24 contre 21), 01yellow_brick_road (15 contre 17) et 01the_farm (17 contre 17, mais 12 pires / 8 meilleures). Par carte, les deux champs réunis (sur 24, référence → vvm) : 00collision 17 → 22, 00contest 10 → 19, 00eight 17 → 18, 00expanse 17 → 21, 00fragment 14 → 22, 00interlock 19 → 22, 00lanes 12 → 22, 00monolith 17 → 23, 00packs 16 → 19, 00quadrants 12 → 20, 00reverse_spiral 15 → 18, 00split 16 → 22, 00stampede 16 → 18, 00swirl 19 → 21, 01boss_battle 13 → 22, 01broken_curve 13 → 22, 01concentrated_wealth 13 → 19, 01elk_arena 16 → 22, 01hooks 17 → 21, 01islands 16 → 19, 01starfish 13 → 18, 01starvation 19 → 21.
- Lecture : l'avantage est général en local. Mais le champ local, ce sont nos clones avec des drafts variés : il est possible qu'il favorise ce draft plus que le serveur. Sur nos bonnes cartes du serveur (00swirl +34, 00eight +34, 00pilgrimage +33, 00expanse +23, 00fragment +18, 00interlock +16, 01boss_battle +36, 01elk_arena +15, 00contest +15), on ne touche à rien tant que le non classé n'a pas confirmé.
- Biais du champ ? Gain de vvm par adversaire, toutes cartes sauf rows, les deux champs (victoires sur 68, référence → vvm) : `wolves-v66` 40 → 54, `wolves-v68` 39 → 50, `wolves-v14` 59 → 66, `hard-model-economic` 62 → 66, `hard-model-focus-leashed` 67 → 68, `camper` 68 → 68 ; imitateurs : classic 41 → 57, van 34 → 55, hor 38 → 55, rsm 27 → 51, cvw 24 → 50, et **str (qui joue lui-même Vesper, Vendetta, Marcella) 24 → 42**. Le gain vaut contre tous les adversaires, pas seulement contre les drafts de lanceurs.
- Décision : **candidat 2** (`bots/tune-cand2`) = candidat 1 + vvm sur les 11 cartes où le serveur ne nous favorise pas déjà (vs attendu ≤ +7) et où le gain local cumulé est d'au moins 3 parties sur 24 : 00collision, 00lanes, 00packs, 00quadrants, 00reverse_spiral, 00split, 01broken_curve, 01concentrated_wealth, 01hooks, 01islands, 01starfish. À soumettre seulement si le candidat 1 se confirme en non classé.

### E12 · 35 cartes · contrôle du candidat 2 (21/10 13h00)
- Hypothèse : étendre vvm aux 11 cartes de E11 ajoute des victoires sans toucher au reste.
- Changement : `bots/tune-cand2` = candidat 1 + vvm sur 00collision, 00lanes, 00packs, 00quadrants, 00reverse_spiral, 00split, 01broken_curve, 01concentrated_wealth, 01hooks, 01islands, 01starfish (`src/draft.cpp` seulement).
- Mesure : 35 cartes, les deux champs (`work/gauntlet/c2-all`, `work/gauntlet/hc2-all`) :

| Champ | `tune-ref` | candidat 1 | candidat 2 | Candidat 2 contre candidat 1 : meilleures / pires |
|---|---|---|---|---|
| principal | 242/420 | 287/420 | **317/420** | 94 / 36 |
| indépendant | 291/420 | 325/420 | **358/420** | 92 / 37 |

  Les parties des 24 cartes inchangées sont identiques à celles du candidat 1. Sur les 11 cartes ajoutées (victoires sur 24, candidat 1 → candidat 2) : 00collision 17 → 22, 00lanes 12 → 21, 00packs 16 → 19, 00quadrants 13 → 21, 00reverse_spiral 15 → 18, 00split 14 → 22, 01broken_curve 13 → 22, 01concentrated_wealth 13 → 19, 01hooks 17 → 21, 01islands 16 → 19, 01starfish 13 → 18.
- Décision : **candidat 2 prêt** (`work/submit/tune-cand2.zip`, hors Git). Ordre proposé : référence en non classé, puis candidat 1, puis candidat 2 si le candidat 1 se confirme (partie 6).

## 7. Réglage automatique sur un champ calibré (consigne `docs/sprint2/AUTOTUNE.md`, à partir du 21/10 après-midi)

Contexte : le non classé du 21/10 (v60 puis v62 = `tune-cand1`, 16 groupes chacun, 70 paires appariées) n'a montré aucun des gains prévus en local sur 00corners, 00elkring et 01corridors. Données des équipes ≥ 1850 dans `docs/sprint2/data/experts/`. Outils ajoutés : `scripts/sprint2/pace.py` (rythme d'une partie locale, mêmes définitions que `experts.py`), `server_pairs.py` (vérité terrain serveur), `make_imitators.py`, `calibrate.py`, `spsa.py`.

### E14 · imitateurs experts (21/10 16h00)
- Hypothèse : des bots qui jouent comme les gagnants (draft, boucle, taille de dépôt) sont des adversaires plus réalistes, et peut-être de meilleurs candidats.
- Changement, d'abord à la main sur 3 cartes (`variant.py`, base `tune-ref`), deux bots par carte : `-1` escouade + boucle experte (`cycleRing`, groupes dans l'ordre des premières captures des experts) ; `-2` sans escouade. Les deux avec le draft expert le plus fréquent (compté comme un ensemble ; aucun ne dépasse 20 % sauf sur 01corridors, 24 %) et la taille de dépôt médiane des experts (`depMidGems` à la moitié). Remarque : dans notre bot, `cycle` n'agit qu'avec `squad=true`.

| Imitateur (12 parties, champ principal) | Gemmes < 600 (experts) | Captures < 600 (experts) | Morts (experts) | Victoires |
|---|---|---|---|---|
| `tune-exp-corners-1` (Ryth, Marcella, Prism, Ren, HoR ; g6 g18 g16 g26 g27 ; dépôt 22) | 269 (379) | 17 (26) | 5 (4) | 8/12 |
| `tune-exp-corners-2` | 195 | 15 | 11 | 6/12 |
| `tune-exp-elkring-1` (HoR, Vesper, Ryth, Marcella, Vendetta ; g0 g2 g4 g9 g6 g7 ; dépôt 30) | **528 (583)** | 24 (26) | 4 (5) | 10/12 |
| `tune-exp-elkring-2` | 385 | 17 | 5 | 3/12 |
| `tune-exp-corridors-1` (même draft ; g1 g6 g5 g7 ; dépôt 58) | **24 (287)** | 2 (10) | 4 (6) | 0/12 |
| `tune-exp-corridors-2` | 32 | 3 | 4 | 7/12 |

- Puis sur les 10 cartes du plan, réglages tirés automatiquement de `experts.json` (`scripts/sprint2/make_imitators.py` : groupes capturés au moins 4 fois par partie, dans l'ordre de leur première capture, 6 au plus ; draft expert le plus fréquent ; dépôt médian) : `tune-exp-1` (escouade + boucle) et `tune-exp-2` (sans escouade), bot dense de rows coupé. Rythme (médianes sur 12 parties, champ principal ; entre parenthèses les victoires) :

| Carte | Experts : gemmes < 600 / captures < 600 / morts | exp-1 | exp-2 | v62 (même champ) |
|---|---|---|---|---|
| 00corners | 379 / 26 / 4 | 275 / 20 / 4 (8/12) | 184 / 13 / 11 (7/12) | 220 / 14 / 5 (12/12) |
| 00elkring | 583 / 26 / 5 | 583 / 26 / 1 (11/12) | 363 / 16 / 8 (2/12) | 572 / 25 / 3 (12/12) |
| 01corridors | 287 / 10 / 6 | 58 / 1 / 6 (0/12) | 32 / 4 / 4 (10/12) | 16 / 2 / 1 (9/12) |
| 00rushbait_v2 | 320 / 26 / 4 | 265 / 25 / 4 (9/12) | 193 / 16 / 4 (11/12) | 280 / 11 / 3 (12/12) |
| 00rows | 356 / 20 / 1 | 303 / 16 / 2 (10/12) | 181 / 11 / 0 (10/12) | 309 / 17 / 0 (11/12) |
| 01gold_rush | 132 / 11 / 6 | 220 / 20 / 15 (5/12) | 176 / 16 / 14 (10/12) | 198 / 18 / 9 (9/12) |
| 01big_world | 390 / 22 / 0 | 279 / 14 / 3 (8/12) | 181 / 16 / 5 (8/12) | 169 / 16 / 3 (8/12) |
| 00ambush | 279 / 7 / 3 | 142 / 4 / 9 (7/12) | 101 / 3 / 6 (3/12) | 214 / 6 / 2 (11/12) |
| 01shortcut | 370 / 16 / 7 | 241 / 11 / 11 (6/12) | 231 / 10 / 15 (9/12) | 305 / 13 / 9 (11/12) |
| 01fracture | 318 / 26 / 4 | 127 / 8 / 16 (0/12) | 163 / 16 / 6 (7/12) | 213 / 18 / 2 (10/12) |

- Lecture : `tune-exp-1` atteint le rythme expert sur **00elkring** (583 gemmes avant 600 comme les experts) et s'en approche sur 00rows, 00rushbait_v2 et 00corners (70 à 85 %) ; il en est loin sur 00ambush, 01fracture, 01big_world et 01shortcut, et **échoue complètement sur 01corridors** (58 contre 287). Sur 01corridors, chaque groupe est dans un couloir vertical aux murs percés de trous qu'on ne franchit qu'en dash, et la rangée centrale est partagée par les deux équipes : notre bot ne prend presque jamais g1 (2 élans + 4 amas, 58 gemmes, 8,4 captures par partie chez les experts) et se contente des loups g5, g6, g7. C'est une limite de notre moteur de décision sur cette carte, pas un réglage : **sur 01corridors, nos imitateurs sont des adversaires trop faciles.** Sur 01gold_rush, les imitateurs capturent plus que les experts mais meurent 2 à 3 fois plus.
- Comme candidats (« copier les gagnants »), face aux mêmes adversaires que v62, ils perdent nettement : `tune-exp-1` 64/120 contre 105/120 pour v62 (21 parties meilleures, 99 pires), `tune-exp-2` 77/120 (26 / 94). Les drafts experts reposent sur Heart of Ruin, dont notre bot ne lance pas le dash. **Rejetés comme candidats** ; gardés comme adversaires.

### E15 · le champ calibré (21/10 16h15)
- Méthode (`scripts/sprint2/calibrate.py`, sortie complète dans `docs/sprint2/data/field-calibrated.txt`) : pour chaque adversaire et chaque carte, écart local v62 − v60 (score = victoire + 0,5 × écart de gemmes / 1000, moyenne des deux côtés), à comparer à l'écart du serveur sur les 70 paires (`scripts/sprint2/server_pairs.py`). Un champ = un sous-ensemble d'adversaires à poids égaux (tous les sous-ensembles d'au moins 3 parmi 14 sont essayés ; choix : accord des classes, puis Spearman, puis taux de victoire). Classes : « + » au-delà de +0,15, « 0 » entre −0,15 et +0,15, « − » en dessous ; sur les cartes « 0 » du serveur, le local doit être « 0 » ou « − ». Adversaires : les 12 des deux champs habituels, `tune-exp-1` et `tune-exp-2`.
- Écart du serveur v60 → v62 (victoires sur 7 paires ; écart de score) : 00rows 0 → 4 (+0,99) ; 01fracture 1 → 4 (+0,57) ; 01gold_rush 0 → 3 (+0,53) ; 00rushbait_v2 0 → 2 (+0,51) ; 01shortcut 1 → 3 (+0,35) ; 00ambush 0 → 1 (+0,22) ; 01corridors 1 → 1 (+0,12) ; 00corners 0 → 0 (+0,08) ; 01big_world 2 → 2 (+0,02) ; 00elkring 1 → 1 (−0,02).

| Carte | Serveur | Champ ancien (14 adversaires) | Champ calibré (5 adversaires, choisi sur les 10 cartes) | Prédiction hors échantillon (choisi sur les 9 autres cartes) |
|---|---|---|---|---|
| 00rushbait_v2 | +0,51 (+) | +0,58 (+) | +0,24 (+) | +0,24 (+) ✓ |
| 00rows | +0,99 (+) | +0,96 (+) | +0,89 (+) | +0,89 (+) ✓ |
| 01gold_rush | +0,53 (+) | +0,31 (+) | +0,39 (+) | +0,39 (+) ✓ |
| 01corridors | +0,12 (0) | +0,73 (+) ✗ | +0,58 (+) ✗ | +0,58 (+) ✗ |
| 01big_world | +0,02 (0) | +0,37 (+) ✗ | +0,15 (0) | +0,19 (+) ✗ |
| 00ambush | +0,21 (+) | +0,28 (+) | +0,27 (+) | +0,27 (+) ✓ |
| 00corners | +0,08 (0) | +0,52 (+) ✗ | +0,13 (0) | +0,88 (+) ✗ |
| 00elkring | −0,02 (0) | +0,33 (+) ✗ | +0,12 (0) | +0,33 (+) ✗ |
| 01shortcut | +0,35 (+) | +0,47 (+) | +0,49 (+) | +0,49 (+) ✓ |
| 01fracture | +0,57 (+) | +0,27 (+) | +0,27 (+) | +0,27 (+) ✓ |

- Critères :
  1. accord des classes : champ ancien 6/10 ; champ calibré **9/10 dans l'échantillon** ;
  2. Spearman : champ ancien +0,10 ; champ calibré **+0,65 dans l'échantillon** ;
  3. taux de victoire local de v62 : 89 % (ancien), **92 %** (calibré), contre **30 %** au serveur. Aucun sous-ensemble ne s'en approche : v62 gagne de 70 à 100 % de ses parties contre chacun des 14 adversaires.
- **Contrôle hors échantillon : échec.** Champ choisi sur le jeu 1 (00rushbait_v2, 00rows, 01gold_rush, 01corridors, 01big_world) → `tune-exp-1`, `wolves-v66`, `wolves-v68` : 5/5 dans l'échantillon, **3/5 sur le jeu 2** (gains vus à tort sur 00corners et 00elkring), Spearman +0,10. Choisi sur le jeu 2 → `hard-model-focus-leashed`, `tune-imit-classic`, `wolves-v14`, `wolves-v66` : 5/5 dans l'échantillon, **3/5 sur le jeu 1** (gains vus à tort sur 01corridors et 01big_world). En retirant une carte à la fois : **6/10**, et les 4 erreurs sont les 4 cartes où le serveur ne voit rien : le champ prédit « v62 meilleure » partout, comme le ferait un prédicteur constant (6/10 aussi).
- Lecture : tous nos adversaires locaux sont bien plus faibles que les 8 équipes du plan (v62 les bat à 70-100 %), et ils partagent notre moteur de combat ; ils récompensent le draft vvm partout. Ce qui fait perdre v62 au serveur sur 00corners, 00elkring et 01corridors (contre des équipes qui jouent HoR et se battent mieux) n'existe pas dans le champ local.
- Décision : **le champ calibré n'est pas validé et ne sert pas à conclure.** Il est écrit dans `docs/sprint2/data/field-calibrated.txt` avec ce verdict en tête. SPSA (E16) l'utilise quand même comme champ de réglage, puisqu'on n'a pas mieux, avec les garde-fous du plan (voisins, champ de contrôle des 9 autres adversaires) ; tout résultat reste une hypothèse à valider au serveur.

### E16 · 10 cartes faibles · réglage automatique SPSA des boutons continus (21/10 16h15 → 19h05)
- Hypothèse : les boutons continus de `Tactics` (seuils de dépôt, de repli, d'engagement, de fuite, facteurs de farm et de danger) sont mal réglés pour 1.0.2 ; une recherche automatique trouve mieux que la valeur actuelle de v62.
- Méthode (`scripts/sprint2/spsa.py`, `docs/sprint2/AUTOTUNE.md` section 4) : départ = v62 (`tune-cand1`) sur chaque carte ; 8 boutons en coordonnées [0, 1] (`depGems` [10, 60], `depMidGems` [5, 40], `lowHp` [0,2, 0,5], `escapeHp` [0,25, 0,6], `engage` [1, 2], `breakRatio` [0,35, 0,8], `midFactor` [0,6, 1,6], `dangerFactor` [0,2, 1,0], élargis pour contenir la valeur de départ) ; 25 itérations, chacune θ + cΔ et θ − cΔ sur exactement les mêmes 10 parties (5 adversaires du champ de E15, deux côtés) ; objectif = victoire + 0,5 × écart de gemmes / 1000. Chaque variante ne change que la carte réglée (`variant.py`), en recompilation incrémentale (5 s). Pas de choix discrets (draft, boucle, escouade) : les imitateurs de E14 ont montré que les drafts et boucles des experts font perdre notre bot.
- Garde-fous (fixés avant de lancer) : θ* doit battre θ0 sur le champ de réglage, ses 4 voisins (± 0,03 sur deux boutons) aussi, et sur le **champ de contrôle** (les 9 autres adversaires, jamais utilisés pendant le réglage, 18 parties) le test des signes apparié θ* contre θ0 doit donner p < 0,05.
- Mesure (détail dans `docs/sprint2/data/spsa-v62.txt`, journaux complets dans `work/spsa/`) :

| Carte | f réglage θ0 → θ* | Voisins > θ0 | Contrôle : victoires θ0 → θ* (sur 18) | Contrôle : meilleures / pires, p | Décision |
|---|---|---|---|---|---|
| 00corners | 1,237 → 1,362 | 4/4 | 18 → 17 | 10 / 8, 0,41 | rejeté |
| 00elkring | 1,254 → 1,214 | 0/4 | 17 → 14 | 4 / 13, 0,99 | rejeté |
| 01corridors | 1,028 → 1,175 | 4/4 | 15 → 16 | 9 / 9, 0,59 | rejeté |
| 01big_world | 1,053 → 1,041 | 1/4 | 12 → 13 | 6 / 3, 0,25 | rejeté |
| 00ambush | 1,284 → 1,296 | 4/4 | 15 → 13 | 6 / 12, 0,95 | rejeté |
| 01shortcut | 1,186 → 0,992 | 2/4 | 15 → 16 | 9 / 9, 0,59 | rejeté |
| 01gold_rush | 1,111 → 1,128 | 2/4 | 14 → 13 | 7 / 11, 0,88 | rejeté |
| 00rushbait_v2 | 1,074 → 1,185 | 4/4 | 18 → 18 | 12 / 6, 0,12 | rejeté (le plus proche) |
| 01fracture | 1,370 → 1,311 | 0/4 | 15 → 16 | 8 / 10, 0,76 | rejeté |
| 00rows | – | – | – | – | arrêté à l'itération 19 (pause demandée par Dorian) |

- Lecture : **aucune carte ne passe les garde-fous.** Sur 4 cartes, θ* fait mieux sur le champ de réglage avec des voisins cohérents (00corners, 01corridors, 00ambush, 00rushbait_v2), mais le gain ne se retrouve pas sur le champ de contrôle : c'est le bruit du champ de réglage qui a été optimisé. Le moteur est chaotique (un petit changement fait basculer des parties dans les deux sens), et l'effet de ces boutons est petit devant ce bruit : sur 18 parties de contrôle, il faudrait environ 13 contre 5 pour p < 0,05, ce que seul un changement de draft a donné jusqu'ici (E04, E09). Et même un gain local ne prouverait rien au serveur, puisque le champ n'est pas calibré (E15). 00rushbait_v2 (12 / 6) était prévu pour une seconde vérification contre des adversaires frais (`wolves-v63` à `v69`) ; elle n'a pas été lancée (pause).
- Décision : **aucun réglage SPSA retenu.** Coût : environ 3 h de calcul (≈ 5 800 parties). Pour progresser sur 00corners, 00elkring et 01corridors, le levier est dans le code (combat contre Heart of Ruin, prise de g1 dans les couloirs de 01corridors), pas dans ces boutons.

### E17 · candidat proposé : `tune-cand1b` (21/10 19h15)
- Le seul changement par rapport à v62 (= `tune-cand1`, active au serveur) qui s'appuie sur des données du serveur est la correction du draft de **01big_world** (E13) : Varg, C&I, Vendetta, Ryth, Tavi au lieu de Vesper, Vendetta, Marcella, Ryth, Varg. Au serveur, en 1.0.2, Vesper + Vendetta y est à −15 ± 9 (n = 104, 27 équipes) et Vendetta + C&I + Varg à +28 ± 14 (n = 36) ; v62 n'y a rien gagné en non classé contre v60 (2 → 2 victoires sur 7).
- **Cartes changées : 01big_world uniquement** (`src/draft.cpp`, une ligne). Contrôle 35 cartes (E13) : les parties des 34 autres cartes sont identiques à celles de v62 ; sur 01big_world, 8 → 10 victoires sur 12 (champ principal) et 11 → 11 (champ indépendant).
- ZIP prêt : `work/submit/tune-cand1b.zip` (hors Git), ou `cambc submit tune-cand1b` depuis cette branche. **Rien n'est soumis** : à décider par Dorian. Gain attendu modeste (une carte) ; validation au serveur avec le jeu 1 du plan non classé (01big_world y figure).
- `tune-cand2b` (vvm sur 11 cartes de plus, E12-E13) n'est pas proposé : il repose sur le champ local, dont E15 montre qu'il surestime les gains de vvm.

## 8. Élans, amas et monolithe (demande de Dorian du 21/10 au soir)

Demande : « On ne récupère jamais les amas de gemmes, alors qu'ils rapportent énormément […] On est bons pour cibler les loups, mais on n'attaque pas intelligemment les ressources en gemmes (amas et élans) […] Fais aussi un système qui focus les monolithes, avec un repli intelligent pour garder les gemmes. » Principe de mesure fixé par Dorian : **le serveur décide, le local vérifie** (budget local : 2 h au total, 15 min par variante ; les victoires locales ne servent jamais d'argument). Base : la version active, **v62 = `bots/tune-cand1`** (à 19h00, nos parties classées jouaient encore le draft vvm sur 01big_world : `tune-cand1b` n'a pas été soumis).

### E18 · étape 0, diagnostic : données prêtes, nos résumés manquent (21/10 19h55)
- Outils :
  - `scripts/sprint2/experts.py` découpe maintenant les gemmes capturées par **type de groupe** (élan+, loup+amas, loup, amas seuls, golem, monolithe ; type donné par le camp le plus fort du groupe, d'après `docs/maps/v100`), et relève les **dégâts reçus des camps et des champions** (`monsterDamageTaken`, `championDamageTaken` des résumés), pour les experts, leurs adversaires, nous et nos adversaires. Nouvelles sorties : une section par carte dans `<carte>.txt`, `types` dans `experts.json`, et `TYPES.txt`. Testé de bout en bout sur des résumés simulés (pas de résumé brut dans le cloud).
  - `scripts/sprint2/group_types.py` : tableau par carte (part des gemmes par type, gemmes et captures d'élans par partie, round de la première capture d'élan, gemmes avant 600, morts), experts dès maintenant, nous dès que `experts.json` contient nos parties découpées.
  - `scripts/sprint2/our_summaries.py` : nos parties classées depuis une date (API publique) → `meta-ours-<label>.json` et le script de téléchargement pour la console du navigateur ; `scripts/sprint2/map_games.py` : idem pour les parties des équipes fortes sur des cartes données.
- Experts (≥ 1850, 894 parties, `games.json.gz`) : **65 % des gemmes viennent des groupes à élans**, 15 % des loups + amas, 7 % des loups seuls, 7 % des monolithes, 6 % des amas seuls (le point 2 de la note de la session de bureau est confirmé). Élans : 100 % sur 00elkring, 95 % sur 00ambush, 88 % sur 00corners, 84 % sur 00rushbait_v2, 79 % sur 01corridors, 73 % sur 01fracture, 72 % sur 01big_world. Monolithe : 100 % sur 00contest, 50 % sur 01gold_rush (le reste : loup + amas), 20 % sur 01boss_battle, 19 % sur 00rows.
- Indicatif seulement (aucune partie lancée : parties locales déjà jouées par v62 contre le champ principal, `work/gauntlet/c1-all`) : en local, v62 tire déjà de ses groupes à élans la même part que les experts (00elkring 100 %, 00ambush 100 %, 00corners 97 %, 00rushbait_v2 99 %, 01corridors 89 %, 01fracture 64 %, 01big_world 69 %). Si c'est aussi vrai au serveur, l'hypothèse « on délaisse les élans » tombe et le problème est le **volume** (2 à 4 fois moins de captures que les experts au serveur, `OVERVIEW.txt`) et les combats, pas le choix des groupes. **À trancher sur nos résumés du serveur.**
- **Deux nouvelles cartes dans le pool (21/10 au soir, toujours le patch 1.0.2)** : **00gemfight** (30×30, 4 champions : un groupe central de 10 amas et 2 loups à 78 gemmes, 8 amas seuls à 7 gemmes, 2 élans à 22) et **00gem_fields** (50×40, 5 champions : deux groupes élan + 8 amas à 71 gemmes, 10 amas seuls à 7, loups + amas à 36, élan + 3 amas à 36). Elles sont déjà en classé (3 parties sur 40 dans les derniers groupes) ; notre bot ne les connaît pas (draft général, fiche par défaut). Extractions dans `docs/maps/v100/00gemfight.txt` et `00gem_fields.txt`, fichiers ajoutés à `maps/pool-2026-10-21/` (37 cartes ; les 35 autres sont inchangées).
- À faire par Dorian (navigateur connecté au site) :
  1. coller `docs/sprint2/data/experts/download-ours-ranked-v62.js` dans la console : nos **160 parties classées v62** depuis le 21/10 13h29 (36 cartes), en plus des 30 déjà analysées ;
  2. coller `docs/sprint2/data/experts/download-newmaps.js` : **33 parties** gagnées par des équipes ≥ 1800 sur 00gemfight (11) et 00gem_fields (22) ;
  3. relancer `experts.py` sur **tous** les résumés (ceux du 21/10 après-midi et les nouveaux), puis pousser `docs/sprint2/data/experts/` :
     `python3 scripts/sprint2/experts.py "~/Downloads/summaries-*.bin" --meta docs/sprint2/data/experts/meta-top.json docs/sprint2/data/experts/meta-unranked.json docs/sprint2/data/experts/meta-ours-ranked-v62.json docs/sprint2/data/experts/meta-newmaps.json`
- Temps local consommé : 0 partie (lectures de fichiers et API publique seulement ; 2 extractions de carte d'un round).
- Décision : **pas de code avant d'avoir nos résumés**, comme demandé. Avec eux : par carte, part des gemmes venant des élans (nous contre experts et contre nos adversaires), captures et gemmes avant 600, morts et dégâts reçus des camps, puis conclusion sur l'hypothèse de Dorian.

### E19 · mesure du temps farmé dans `experts.py` (21/10 20h00)
- Demande de Dorian (2e hypothèse, sans doute la principale) : les experts sont mieux organisés et farment sans temps mort ; nos champions hésitent entre les camps et font des allers-retours.
- Ajout à `scripts/sprint2/experts.py` (fonction `farm_time`, à partir des `championTimelines` des résumés : séries cumulées par champion, un échantillon par round) : un round est **actif** pour un champion s'il fait des dégâts aux camps ou aux champions, soigne, capture (avec les 5 rounds du compteur de capture qui précèdent) ou dépose (avec les rounds de canalisation qui précèdent). Par camp et par partie : part des rounds actifs (moyenne des champions), la même avant le round 600, plus longue période inactive (médiane des champions), nombre de périodes inactives d'au moins 30 rounds par champion, intervalle médian entre deux captures d'un même champion. Sorties : section « farmed time » de chaque `<carte>.txt`, `farm` dans `experts.json`, et **`FARM.txt`** (toutes les cartes, nos bonnes cartes du serveur marquées d'une étoile), pour les experts, leurs adversaires, nous et nos adversaires.
- Test : même résultat sur une partie locale lue au format des statistiques locales et convertie au format brut des résumés ; chaîne complète testée sur des résumés simulés. Ordre de grandeur (indicatif, une partie locale de v62 sur 00corners) : 18 % de rounds actifs par champion, plus longue période inactive de 110 rounds, 17 périodes inactives de 30 rounds ou plus par champion, 135 rounds entre deux captures. Marcher vers un camp compte comme inactif : la mesure vaut surtout en comparaison (experts contre nous, sur la même carte).
- La commande à relancer est celle de E18, inchangée.

### E20 · où passe le temps de nos champions : code et 10 parties locales regardées (21/10 20h05)
- Version active confirmée par Dorian : **v62** (`bots/tune-cand1`).
- Lecture du code de v62 (`bots/tune-cand1/src/bot.cpp`), à propos de la 2e hypothèse de Dorian :
  - `pickTarget` (l. 815) : hors escouade, la cible est réévaluée au moins tous les 6 rounds (`round - lastSelect < 6`), avec un bonus de constance `P_STICKY` de 1,25 seulement (`pickGroup`, l. 950) ; `farm()` abandonne un groupe après `P_RALLY_MAX` (8) rounds de ralliement sans renfort (`rallyFail`, ignoré 60 rounds) ; `tooStrong` attend des alliés devant un groupe dangereux ;
  - mémoire partagée (8 octets, tous utilisés) : octets 0 à 5 = cible ou état de chaque champion (groupe + 1, bits « absent » et « capture ») ; 6 = cible de l'escouade, ou case d'appel à l'aide (`callAllies`) ; 7 = annonce de capture. Les cibles des alliés servent déjà de réservation partielle (`committed` dans `pickGroup`), mais chacun garde sa propre vue (vision non partagée) de l'état des camps ;
  - `assist()` (l. 1569) : un champion sans gros sac part aider vers la case appelée (engagement 10 rounds, puis 3 de repos) : c'est du temps de farm perdu si l'appel est périmé.
- Diagnostic local (copie `bots/tune-dbg-trace` = v62 + une ligne de trace par champion et par round : mode, cible, gemmes ; jamais soumise ; 10 parties, 5 cartes × `tune-imit-str` et `wolves-v68`, notre bot côté A ; script `work/diag_trace.py`). **Indicatif seulement** :

| Carte | Marche | Attaque de camps | Combat | Aide (`assist`) | Mort | Attente de réapparition | Dépôt | Capture | Ralliement | Changements de cible / 100 rounds | Allers-retours (retour < 30 rounds) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 00corners | 19 % | 18 % | 12 % | **15 %** | 5 % | 1 % | 7 % | 4 % | 2 % | 3,2 | 57 |
| 00eight | 20 % | 24 % | 17 % | 0 % | 9 % | 2 % | 6 % | 4 % | 2 % | 3,7 | 85 |
| 00elkring | 12 % | 35 % | 7 % | 0 % | 3 % | 14 % | 12 % | 7 % | 1 % | 5,2 | 84 |
| 00swirl | 19 % | 23 % | 9 % | 0 % | 20 % | 8 % | 4 % | 3 % | 2 % | 4,2 | 87 |
| 01corridors | **64 %** | 9 % | 1 % | 4 % | 1 % | 3 % | 7 % | 1 % | 7 % | 3,1 | 78 |

  (part des rounds-champions ; allers-retours = retour vers une cible quittée moins de 30 rounds avant, pour 5 champions et 2 parties, soit 6 à 9 par champion et par partie). Temps farmé de ces parties (mesure de E19) : 8 à 10 % sur 01corridors (plus longue période inactive : plus de 500 rounds), 14 à 26 % sur 00corners, 32 à 34 % sur 00elkring.
- Lecture (à confirmer sur les résumés du serveur) : la marche domine sur 01corridors (couloirs fermés, voir E14) ; l'aide aux alliés coûte 15 % du temps sur 00corners ; les allers-retours existent partout, y compris sur nos bonnes cartes (00swirl, 00eight) ; l'attente de ralliement est faible (1 à 2 %, 7 % sur 01corridors). Sur 00swirl, 20 % du temps passé mort (contre `tune-imit-str`).
- Idée de mesure au serveur : nos replays du serveur gardent déjà la sortie du bot (lignes `STALL` et `F`). Une trace compacte du mode et de la cible (une ligne par champion et par round, environ 150 Ko par partie, sous la limite de 1 Mo) dans le candidat donnerait ce même tableau **au serveur**, à lire dans les replays des parties non classées.
- Temps local consommé : 10 parties (moins d'une minute de calcul).

### E21 · drafts proposés pour les nouvelles cartes 00gemfight et 00gem_fields (21/10 20h10)
- Données du serveur : toutes les parties classées depuis le 21/10 17h00 où les deux équipes ont au moins 1 450 (`fetch_catalog.py --since 2026-10-21T15:00:00Z`, 20 310 parties, dont **358 sur les deux nouvelles cartes**, patch 1.0.2) ; vs attendu ± 1 écart-type (binomial, parties supposées indépendantes : à lire comme un ordre de grandeur).
- **00gem_fields** (5 champions) : à 1 500 ou plus (340 drafts) : Ryth 75 % +2 ± 3, Stellar +1, Varg +2, C&I +3, Tavi **+6 ± 4**, Vesper +2, Marcella +1, Ren −3, HoR −4, Vendetta −2, Willow −11 ; à 1 700 ou plus (107 drafts) : Tavi +15 ± 10, Stellar +8, Varg +6, C&I +6, **Vendetta −11 ± 6**, Willow −11. Compositions : Ryth, C&I, Stellar, Ren, Tavi +23 (n = 11) ; Ryth, C&I, Stellar, Varg, Tavi +12 (n = 13). **Proposition : Ryth, C&I, Stellar, Varg, Tavi** (notre draft général avec Ryth au lieu de Ren).
- **00gemfight** (4 champions) : à 1 500 ou plus (288 drafts) : Ryth +2, Stellar 0, C&I +2, Marcella +5, Tavi +2, **Varg −7 ± 5**, Ren −5, Vendetta −5, HoR −1 ; à 1 700 ou plus (94 drafts) : HoR −9, Varg −7, Stellar +10, Tavi +30 ± 16. Compositions : Ryth, C&I, Stellar, Ren +7 (n = 21) ; Ryth, C&I, Stellar, Varg 0 (n = 18). Notre draft général y prend C&I, Varg, Stellar, Tavi. **Proposition : Ryth, C&I, Stellar, Tavi** (Ryth au lieu de Varg).
- Pas de draft vvm sur ces cartes : Vendetta y est sous l'attendu.
- Réserve : 2 h 30 de parties, échantillons petits ; à revoir avec plus de données avant la soumission. La boucle des experts (fiche) attend les résumés des 33 parties expertes (E18).
- Temps local : aucun.

### E22 · étape 0 conclue sur les données du serveur (21/10 20h15)
- Données (commit `49c9fd7`, poussé par Dorian) : `docs/sprint2/data/experts/TYPES.txt` et `FARM.txt`, avec nos **160 parties classées v62** (depuis le 21/10 13h29), nos 160 parties non classées (v60, v62) et les parties gagnées par les équipes ≥ 1850 (dont les nouvelles cartes). « Nos adversaires » = les équipes contre qui nous avons joué ces parties (rating 1 500 à 1 900 environ).
- Tableau (nous = v62, parties classées et non classées réunies, moyenne des médianes pondérée par le nombre de parties ; actif = part des rounds où un champion frappe, soigne, capture ou dépose, E19) :

| Carte | Élan+ experts / nous v62 | Monolithe experts / nous | Actif experts / nos adversaires / nous v62 | Périodes inactives ≥ 30 rounds par champion, experts / nous | Intervalle entre deux captures d'un champion, experts / nous | Parties v62 |
|---|---|---|---|---|---|---|
| 00rushbait_v2 | 84 % / 99 % | 0 % / 0 % | 33 % / 26 % / **16 %** | 8 / 13 | 60 / 125 | 11 |
| 00rows | 0 % / 0 % | 19 % / 0 % | 32 % / 27 % / **24 %** | 10 / 15 | 62 / 75 | 11 |
| 01gold_rush | 0 % / 0 % | 50 % / 16 % | 29 % / 23 % / **23 %** | 8 / 13 | 60 / 68 | 16 |
| 01corridors | 79 % / 88 % | 3 % / 0 % | 22 % / 13 % / **8 %** | 15 / 13 | 108 / 290 | 16 |
| 01big_world | 72 % / 63 % | 5 % / 6 % | 26 % / 18 % / **18 %** | 12 / 14 | 89 / 127 | 13 |
| 00ambush | 95 % / 100 % | 0 % / 0 % | 20 % / 16 % / **14 %** | 15 / 18 | 106 / 177 | 13 |
| 00corners | 88 % / 95 % | 0 % / 0 % | 34 % / 28 % / **15 %** | 5 / 12 | 52 / 182 | 16 |
| 00elkring | 100 % / 100 % | 0 % / 0 % | 36 % / 31 % / **27 %** | 4 / 6 | 57 / 84 | 13 |
| 01shortcut | 61 % / 39 % | 1 % / 0 % | 24 % / 15 % / **11 %** | 12 / 19 | 83 / 142 | 10 |
| 01fracture | 73 % / 63 % | 3 % / 0 % | 29 % / 21 % / **18 %** | 11 / 19 | 84 / 137 | 15 |
| *bonnes cartes* | | | | | | |
| 00swirl | 75 % / 55 % | 0 % / 0 % | 36 % / 17 % / **21 %** | 4 / 11 | 52 / 76 | 6 |
| 00eight | 76 % / 90 % | 0 % / 0 % | 31 % / 13 % / **24 %** | 6 / 9 | 80 / 124 | 6 |
| 00pilgrimage | 69 % / 32 % | 0 % / 0 % | 18 % / 11 % / **11 %** | 17 / 19 | 126 / 231 | 4 |
| 00expanse | 75 % / 63 % | 0 % / 0 % | 31 % / 25 % / **24 %** | 7 / 12 | 70 / 98 | 4 |
| 01boss_battle | 78 % / 74 % | 20 % / 23 % | 30 % / 14 % / **20 %** | 8 / 17 | 50 / 78 | 4 |
| 01elk_arena | 100 % / 100 % | 0 % / 0 % | 18 % / 10 % / **12 %** | 11 / 17 | 148 / 265 | 5 |

- **Hypothèse 1 (« on délaisse les élans et les amas ») : infirmée sur 6 des 10 cartes faibles.** Notre part d'élans est égale ou supérieure à celle des experts sur 00rushbait_v2, 01corridors, 00ambush, 00corners, 00elkring (et 00rows, 01gold_rush n'ont pas d'élans). Elle est plus faible sur 01shortcut (39 % contre 61 % : nous prenons 62 % de nos gemmes sur des amas seuls, contre 35 % pour les experts), 01fracture (63 % contre 73 % : plus de loups + amas) et 01big_world (63 % contre 72 %) ; sur nos bonnes cartes, 00pilgrimage (32 % contre 69 %) et 00swirl (55 % contre 75 %). Le monolithe : 16 % de nos gemmes sur 01gold_rush contre 50 % chez les experts, 0 % contre 19 % sur 00rows ; autant qu'eux sur 01boss_battle.
- **Hypothèse 2 (organisation, temps morts) : confirmée sur toutes les cartes.** Nos champions sont actifs 8 à 27 % des rounds, contre 20 à 36 % pour les experts, et **moins que nos propres adversaires dans les mêmes parties sur 8 des 10 cartes faibles** (à égalité sur 01gold_rush et 01big_world) : le défaut n'est pas seulement que les experts sont forts. L'intervalle entre deux captures d'un même champion est 1,2 à 3,5 fois plus long que chez les experts (00corners : 182 rounds contre 52 ; 01corridors : 290 contre 108 ; 00ambush : 177 contre 106), avec plus de périodes inactives de 30 rounds ou plus (sauf 01corridors). Même sur nos bonnes cartes, nous sommes sous le rythme expert (00swirl 21 % contre 36 %, 01boss_battle 20 % contre 30 %), mais au-dessus de nos adversaires sur 00swirl, 00eight, 01boss_battle et 01elk_arena : c'est là que nous gagnons.
- Dégâts reçus des camps (`TYPES.txt`) : du même ordre que les experts sur toutes les cartes (00corners 31 000 à 42 000 contre 33 000) ; les camps ne sont pas la cause des pertes de temps.
- **Décision : on suit le plan de Dorian pour l'hypothèse 2** : correctifs rapides (a) d'abord (engagement sur une cible, réservation des groupes, binômes sur les élans, portée réelle des camps), puis le planificateur (b) si le temps le permet (date limite : vendredi 23/10 midi), puis le monolithe (c) sur 00contest, 01gold_rush, 01boss_battle (et 00rows, où les experts en tirent 19 %). 01corridors est traité à part après (a) (déplacement et groupe g1, précision 3 de Dorian). Les amas seuls de 01shortcut (et 00packs, 00reverse_spiral) : à regarder après (a), l'écart y est de choix de groupes.
- Temps local consommé : aucun.

### E23 · demi-tours, appels à l'aide et coût de la trace compacte (21/10 20h20)
- **Précision 1 de Dorian (demi-tours).** `scripts/sprint2/diag_trace.py` sépare maintenant, à chaque changement de cible d'un champion :
  - les **changements normaux** : depuis le changement précédent, le champion a capturé, déposé (marche ou canalisation), été rappelé, soigné, s'est replié, est mort ou s'est battu ;
  - les **vrais demi-tours** : rien de tout cela entre les deux (il lâche une cible vers laquelle il marchait ou qu'il attaquait) ; parmi eux, les retours vers une cible quittée moins de 30 rounds avant ;
  - les **appels à l'aide** (épisodes du mode `assist`) **utiles** (un ennemi vu ou un combat pendant l'épisode ou dans les 5 rounds qui suivent) ou **périmés** (personne).
  Trace de diagnostic enrichie (`bots/tune-dbg-trace` : position et nombre d'ennemis vus), mêmes 10 parties locales que E20 (**indicatif**) :

| Carte | Changements normaux | Vrais demi-tours | dont retours < 30 rounds | Demi-tours par champion et par partie | Appels utiles / périmés | Rounds perdus en appels périmés |
|---|---|---|---|---|---|---|
| 00corners | 311 | 168 | 32 | 17 | 332 / 121 | 4,7 % |
| 00eight | 341 | 224 | 41 | 22 | – | – |
| 00elkring | 246 | 303 | 44 | 30 | – | – |
| 00swirl | 317 | 372 | 67 | 37 | – | – |
| 01corridors | 74 | 579 | 92 | 58 | 21 / 44 | 1,9 % |

  Lecture : les **vrais demi-tours** dépassent les changements normaux sur 00elkring, 00swirl et 01corridors (17 à 58 par champion et par partie) ; ils viennent de la réévaluation de la cible tous les 6 rounds et du choix de groupe qui change à mesure que le champion se déplace. Les appels à l'aide périmés coûtent 2 à 5 % du temps sur les cartes où ils servent (00corners, 01corridors). Sur 00elkring et 00swirl (escouade), la cible change avec celle de l'escouade.
- **Précision 2 (trace dans le candidat).** Trace compacte : une ligne `Q round rang mode cible x y ennemis` quand le mode ou la cible change, écrite en fin de tour (elle ne peut pas changer les décisions du tour) et seulement s'il reste plus de 2 000 de carburant (`bots/tune-trace`). Mesures :
  - **coût** : environ **3 000 unités de carburant par ligne** (`bots/tune-trace-fuel`, 74 750 lignes mesurées), soit 3 % du budget d'un tour, seulement sur les tours où le mode ou la cible change ; environ 1 800 lignes par partie pour 5 champions ; **au plus 56 Ko par partie** (limite : 1 Mo par équipe) ;
  - **déviation** (12 parties par carte contre le champ principal, appariées avec v62 sans trace) : 00interlock 11 parties identiques sur 12 ; **00corners, 00lanes et 00monolith : aucune partie identique** ; victoires 12 → 11, 5 → 7, 9 → 11, 9 → 9 ; au total 21 parties meilleures, 16 pires, 11 identiques (p = 0,26). La trace ne change pas les décisions du tour, mais elle change le binaire, et comme pour tout changement de code (E10), les parties dévient (le bot a 39 seuils sur le carburant restant). Pas d'effet systématique, mais **elle ne peut pas être « neutre partie par partie »** : les cartes justes changeront de toute façon avec les correctifs.
  - Proposition : **garder la trace compacte dans le candidat** ; elle donnera au serveur le tableau ci-dessus (modes, demi-tours, appels) pour les parties non classées.
- **Téléchargement des replays non classés** : `scripts/sprint2/unranked_replays.py list --since <heure du passage> --label <nom>` liste nos parties contre les 8 équipes du plan et écrit `docs/sprint2/data/server/download-replays-<nom>.js` (à coller dans la console, connecté ; il enregistre `replays-<nom>.bin`) ; `split ~/Downloads/replays-<nom>.bin --label <nom>` les range dans `work/sprint2/replays/<nom>/<carte>__<adversaire>__<côté>.repl26a`, que `diag_trace.py` lit (trace `Q`). Testé sur le passage v62 (80 parties, groupes lancés le 21/10 à 13h30, heure de Paris) : `download-replays-v62.js` est prêt (les replays de v62 n'ont que les lignes `STALL` et `F`, pas la trace compacte).
- Temps local consommé : 10 parties (trace enrichie) + 144 parties (déviation de la trace, 3 bots × 4 cartes × 12), environ 4 minutes de calcul.

### E24 · correctifs rapides (a) : le comportement voulu apparaît, pas le gain de temps farmé (21/10 20h30)
- **Changement global (`bot.cpp`), à signaler à l'équipe** ; base = v62 + trace compacte (`bots/tune-trace`). Variantes :
  - `tune-qf` : tout (a) : **portée réelle des camps** (`attack_range()` du camp, au lieu de 3, dans `tileDanger`, le bouclier, l'attente de ralliement et le repli) ; **engagement strict** (hors escouade, la cible est gardée tant qu'elle reste utilisable, au lieu d'être réévaluée tous les 6 rounds) ; **réservation** (`reservedBy` : un groupe tenu par un allié de rang inférieur qui peut le prendre seul n'est plus choisi par les autres) ; **binômes** (bonus × 1,5 pour rejoindre un allié qui attend devant un groupe qu'il ne peut pas prendre seul, patience de ralliement × 3 tant qu'un allié arrive) ;
  - pour séparer les effets : `tune-qf-range` (portée seule), `tune-qf-hyst` (portée + réservation + **hystérésis** : réévaluation tous les 6 rounds, mais la cible actuelle compte double, au lieu de × 1,25), `tune-qf-pair` (portée + binômes).
- Vérification locale (**indicative**, comportement seulement : 16 parties par bot, 4 cartes sans escouade × `tune-imit-str` et `wolves-v68` × 2 côtés ; médianes ; script `work/qf_compare.sh`) :

| Bot | 00corners : actif / gemmes < 600 / demi-tours | 01fracture | 00lanes | 00monolith |
|---|---|---|---|---|
| v62 + trace | 23 % / 288 / 17 | 18 % / 193 / 24 | 15 % / 234 / 21 | 26 % / 338 / 23 |
| `tune-qf-range` | 17 % / 248 / 19 | 19 % / 196 / 23 | 14 % / 191 / 19 | 24 % / 355 / 23 |
| `tune-qf-hyst` | 20 % / 263 / **10** | 18 % / 184 / **14** | 16 % / 183 / **14** | 21 % / 310 / **13** |
| `tune-qf-pair` | 21 % / 218 / 21 | 17 % / 178 / 36 | 15 % / 194 / 24 | 24 % / 340 / 26 |
| `tune-qf` (tout) | 17 % / **146** / **7** | 18 % / 171 / **8** | 16 % / **146** / **3** | 18 % / **234** / **6** |

  (actif = part des rounds actifs par champion, E19 ; demi-tours = vrais demi-tours par champion et par partie, E23.)
- Lecture :
  - le bot fait ce qu'on lui demande : l'engagement strict fait tomber les demi-tours de 17-24 à 3-8 par champion et par partie, l'hystérésis les divise par deux ;
  - **mais le temps farmé ne monte pas**, et l'engagement strict le fait baisser sur les 4 cartes (gemmes avant 600 : 288 → 146, 234 → 146, 338 → 234, 193 → 171) : la marche augmente (00corners 18 % → 24 % du temps, 01fracture 34 % → 46 %) ; le champion garde une cible lointaine alors qu'il découvre en route un groupe plus proche, ou que le sien est pris (il ne le voit qu'en arrivant). La réévaluation de v62 n'était donc pas que du bruit ;
  - la portée réelle et les binômes ne changent rien de visible ;
  - **conclusion : les demi-tours ne sont pas la cause principale du temps perdu.** Les rounds non actifs de v62 en local sont surtout de la marche (18 à 34 %), des combats et replis (15 à 20 %), l'aide aux alliés (5 à 13 %) et les dépôts (8 à 16 %) ; au serveur, contre des équipes plus fortes, la part des combats, des replis et des morts est sans doute plus grande, mais nous ne l'avons pas mesurée (les replays de v62 n'ont pas la trace des modes).
- Décision : **engagement strict rejeté** ; hystérésis, réservation, portée réelle et binômes : neutres en local (comportement correct, pas d'effet sur le temps farmé), à garder seulement si le serveur les justifie. Pas de candidat (a) en l'état. La suite est à décider avec Dorian (partie 0).
- Temps local consommé : 24 + 80 parties (environ 3 minutes de calcul).

### E25 · `tune-gems` : priorité aux amas de gemmes et aux élans, binômes, 37 fiches, trace (21/10 21h50)
- **Décision de Dorian (21/10 21h15), non négociable : du changement ce soir.** Base : v62 (`bots/tune-cand1`). Nouveau bot : `bots/tune-gems`. **Changement global (`bot.cpp`), à signaler à l'équipe.**
- Ce qui change dans `bot.cpp` (v62 → `tune-gems`) :
  1. **Priorité G/K** (`pickGroup`) : un groupe qui contient un amas de gemmes (G) ou un élan (K) a son score multiplié par **`P_GEM_PRIO`** (`params.h`, **3**) ; un groupe d'amas de gemmes seuls (aucun monstre qui frappe) une seconde fois (× 9). Un groupe de loups ou d'amas d'or n'est donc choisi que si aucun groupe G/K n'est atteignable à moins de 3 fois sa distance (le score reste divisé par la distance, l'attente et le temps de combat), ou si les groupes G/K sont tous en réapparition pour plus de 18 rounds (déjà exclus par `usable`). `P_GEM_PRIO = 1` rend le comportement de v62 sur ce point. Membres comptés à la construction du groupe (`is_gem_cluster()`, `is_elk()`).
  2. **Élans faisables** :
     - **portée réelle des camps** (`attack_range()` : loup 3, élan et golem 4, monolithe 5) dans `tileDanger`, le bouclier, l'attente de ralliement et le repli (les sites de E24 ; les lignes 1584/1595 citées sont la case d'appel à l'aide, 1199 l'autel, 1619 la trace STALL : rien à y changer) ;
     - **binôme** : pour un groupe d'élans, le filtre de survie compte **les alliés déjà engagés plus un seul partenaire** (au lieu de toute l'équipe supposée venir) ; la priorité × 3 ne s'applique à un groupe d'élans que si ce binôme le tient (sinon score de v62) ; l'appel passe par la mémoire partagée existante (l'octet du champion porte sa cible) : un allié de rang supérieur qui voit un allié de rang inférieur attendre devant un groupe qu'il ne tient pas seul reçoit un bonus × 1,5 **et garde sa part entière** (sinon il repartait vers un autre élan) ; le champion qui attend patiente 3 fois plus tant qu'un allié arrive (E24) ; la réservation de E24 est gardée ;
     - **le mêlée le plus solide prend l'élan** : un champion à distance ne réveille pas un groupe d'élans tant que son partenaire mêlée n'est pas à côté (il attend hors de portée) ; en combat, il se place à la limite de sa propre portée ;
     - **attente hors de vue** : sur 01corridors, l'anneau d'attente d'un groupe d'élans est hors du champ de vision ; le champion alternait « rally » et « travel » à chaque round. Il attend maintenant sur place (même patience).
  3. **Hystérésis** : la cible actuelle compte double (`P_STICKY` 1,25 → 2, comme `tune-qf-hyst` en E24 : demi-tours divisés par deux, neutre ailleurs). L'engagement strict reste rejeté (réévaluation tous les 6 rounds comme v62).
  4. **Trace compacte** sur toutes les cartes (`Q round rang mode cible x y ennemis`, une ligne quand le mode ou la cible change) et une ligne par partie `F fiche squad 0/1 cycle trouvés/listés dep N` (rang 0). Impression par `snprintf` + `fwrite` et seulement s'il reste plus de 12 000 de carburant : avec la marge de 2 000 de E23, la trace faisait couper des tours (00lanes 44 → 256 tours coupés dans les parties de E23, que j'avais manqué).
  5. Boucle des fiches **sans escouade** : les groupes de la boucle ont un score × 1,5 (`P_CYCLE_BONUS`) ; avec escouade, `squadTarget` la suit dans l'ordre (comme avant).
- **37 fiches** (`bots/tune-gems/src/maps/s2_<carte>.h`, aiguillage `maps/fiches.h`, reconnues par largeur, hauteur et nombre de groupes : 37 combinaisons uniques, 00monolith en 50x50x20), générées par `python3 scripts/sprint2/make_imitators.py --fiches tune-gems` depuis `docs/sprint2/data/experts/experts.json` et `games.json.gz` (vainqueurs ≥ 1850, patch 1.0.2), posées par-dessus la fiche v62 de la carte (les autres réglages de v62 restent) :
  - boucle (`cycle` + `cycleRing`, repère du spawn A des experts, `spawnA` et `sym` des experts) : nos groupes de notre moitié avec un G ou un K que les experts prennent au moins une fois par partie avec une première capture avant le round 450, dans l'ordre de leur ouverture la plus jouée puis de leur première capture ; loups et amas d'or seulement quand cette ouverture les prend entre deux groupes G/K ; 8 groupes au plus ;
  - escouade : inchangée (règle « dans le doute, garder ») : oui sur les 10 cartes qui l'avaient en v62 ;
  - dépôts : médiane des dépôts des experts (`depGems`), la moitié pour `depMidGems` ;
  - draft : la composition la plus jouée par les experts **sans Heart of Ruin**, champions rangés par fréquence, puis leurs autres champions, puis l'ordre général ; **draft v62 gardé sur nos 8 bonnes cartes** (00swirl, 00eight, 00pilgrimage, 00expanse, 00fragment, 00interlock, 01boss_battle, 01elk_arena) ; **drafts E21** sur 00gemfight et 00gem_fields (les 8 et 16 parties expertes sont dominées par HoR) ;
  - relecture à la main (`HAND` dans le script) : (a) composition vue moins de 3 fois (01starvation, 01concentrated_wealth) → champions les plus choisis par les experts ; (b) boucle limitée aux premières captures avant le round 450 (au lieu de 600 : les groupes tardifs envoyaient l'équipe à l'autre bout de la carte) ; (c) 00contest et 00stampede n'ont aucun groupe G/K pris avant 450 : boucle de v62 gardée ;
  - 00rows et 00lanes : le draft expert remplace celui des scripts enregistrés (`script_data.h`), qui ne se déclenchent donc plus sur ces cartes (le script exige la composition enregistrée) ; 00expanse garde son script (bonne carte, draft inchangé).

| Carte | Boucle (`cycleRing`, groupes et types) | Escouade | Dépôt (`depGems`/`depMidGems`) | Draft (5 premiers choix) | Source du draft |
|---|---|---|---|---|---|
| 00ambush | g11 GGKWg, g6 GKKg, g8 GG | oui | 37/18 | Ryth, Ren, Varg, Stellar, Marcella | experts (6/50 parties) |
| 00collision | g4 GWg, g6 GGW, g7 GGW, g14 Kg, g16 GKg | oui | 22/11 | Vesper, Ryth, Ren, Marcella, Stellar | experts (3/16 parties) |
| 00contest | (inchangée) | oui | 200/100 | Marcella, Ryth, Vesper, Vendetta, Ren | experts (7/15 parties) |
| 00corners | g22 Kg, g24 K, g18 GK, g16 Kg, g26 GKg | non | 22/11 | Ryth, Marcella, Vesper, Vendetta, Ren | experts (6/50 parties) |
| 00eight | g6 GW, g2 WWgg, g0 GKKg, g4 GGKKKg | oui | 34/17 | v62 (inchangé) | bonne carte : draft v62 |
| 00elkring | g0 GKg, g2 GKg, g4 GKg, g9 GKg, g6 GKg | oui | 22/11 | Ryth, Marcella, Vesper, Vendetta, Ren | experts (7/50 parties) |
| 00expanse | g2 Kgg, g6 GW, g22 GWWg | non | 15/7 | v62 (inchangé) | bonne carte : draft v62 |
| 00fragment | g0 GKWg | non | 26/13 | v62 (inchangé) | bonne carte : draft v62 |
| 00gem_fields | g0 G, g14 G, g8 G, g16 G, g5 GGGGGGGGK, g10 GGGK | non | 21/10 | HoR, Ryth, C&I, Stellar, Varg | HoR d'abord (E26), puis E21 (serveur ≥ 1 500) |
| 00gemfight | g17 G, g7 G, g10 G, g0 GGGGGGGGGGWW, g15 G | non | 27/13 | HoR, Ryth, C&I, Stellar, Tavi | HoR d'abord (E26), puis E21 (serveur ≥ 1 500) |
| 00interlock | g12 GW, g0 GKKg | oui | 37/18 | v62 (inchangé) | bonne carte : draft v62 |
| 00lanes | g30 GW, g34 GW, g36 Wg, g8 GK, g32 GW, g6 GK, g20 GK | non | 22/11 | Ryth, Vesper, Marcella, Vendetta, Ren | experts (4/16 parties) |
| 00monolith | g11 GKgg, g9 Wg, g19 GWWg, g7 W, g5 GW, g3 GWWg | non | 22/11 | Ryth, Vesper, Vendetta, Marcella, C&I | experts (4/16 parties) |
| 00packs | g2 GGGGggggg, g6 KKgg | oui | 28/14 | HoR, Ren, Stellar, Vesper, Marcella | HoR d'abord (E26), puis experts (5/16 parties) |
| 00pilgrimage | g10 GWWgg | non | 30/15 | v62 (inchangé) | bonne carte : draft v62 |
| 00quadrants | g13 GGGK, g17 W, g9 GGGW, g1 GGGGGGK, g5 GGGW, g7 GGGW, g11 GGGGGWW, g15 GGGGGGGGGGGGL | non | 36/18 | Ryth, Marcella, Vesper, Vendetta, Ren | experts (3/16 parties) |
| 00reverse_spiral | g12 G, g0 GGWW | non | 29/14 | HoR, Marcella, Vesper, Ryth, Stellar | HoR d'abord (E26), puis experts (5/16 parties) |
| 00rows | g2 GWWWgg, g4 GGWWW | non | 26/13 | Vendetta, Marcella, Vesper, Ryth, Varg | experts (9/50 parties) |
| 00rushbait_v2 | g4 GW, g11 GGK, g13 GKg, g15 GKg, g17 GGK | oui | 29/14 | Marcella, Vesper, Vendetta, Ryth, Stellar | experts (9/50 parties) |
| 00split | g2 GGKW, g4 Kggg, g12 GGGGL, g10 GGK, g22 G, g14 GGGW, g24 G, g15 GGGW | non | 29/14 | Ren, Ryth, Stellar, Varg, Marcella | experts (3/16 parties) |
| 00stampede | (inchangée) | oui | 80/40 | Marcella, Vesper, Ren, Vendetta, Ryth | experts (3/14 parties) |
| 00swirl | g10 Kggg | oui | 23/11 | v62 (inchangé) | bonne carte : draft v62 |
| 01big_world | g22 Kgg, g18 Wg, g12 GG, g20 Wg, g6 GKKWgg, g2 GGG, g4 GWWg | non | 36/18 | Varg, Ren, Ryth, C&I, Stellar | experts (6/50 parties) |
| 01boss_battle | g23 Kgg, g29 KWWggg, g6 KWgg, g21 KWgg, g8 KKgg, g17 KKgg, g27 KKKgggg, g0 KKKWggg | non | 135/67 | v62 (inchangé) | bonne carte : draft v62 |
| 01broken_curve | g14 GG, g20 Wg, g10 GKWgg, g6 GGKK, g2 GWWgg | non | 15/7 | Vesper, Vendetta, Stellar, Marcella, Varg | experts (3/16 parties) |
| 01concentrated_wealth | g1 GKg, g0 GGGGGGGGKgggggggggggg | non | 23/11 | Ryth, Ren, Marcella, Varg, Stellar | experts, champions les plus choisis (16 parties, aucune composition vue 3 fois) |
| 01corridors | g1 GGGGKK | non | 53/26 | Ryth, Marcella, Vesper, Vendetta, Ren | experts (12/50 parties) |
| 01elk_arena | g0 GGGGGGKK | non | 36/18 | v62 (inchangé) | bonne carte : draft v62 |
| 01fracture | g8 Kgg, g6 Wg, g10 GGWW, g12 GKWWgg, g16 GKg | non | 41/20 | Ryth, Ren, Varg, Stellar, Vendetta | experts (7/50 parties) |
| 01gold_rush | g13 GW, g9 GW | non | 11/5 | Vesper, Vendetta, Marcella, Ren, Stellar | experts (12/50 parties) |
| 01hooks | g4 GK, g2 GK | non | 22/11 | Marcella, Vesper, Ryth, Vendetta, Ren | experts (5/16 parties) |
| 01islands | g38 KKgg, g41 KKgg, g3 GGGGKK | non | 30/15 | Ryth, Marcella, Vendetta, Vesper, Ren | experts (4/16 parties) |
| 01shortcut | g4 GKgg, g10 GGG | non | 50/25 | HoR, Ryth, Marcella, Vesper, Vendetta | HoR d'abord (E26), puis experts (9/50 parties) |
| 01starfish | g2 GGGKK, g5 GWWg | non | 16/8 | Ryth, Marcella, Vesper, Vendetta, Ren | experts (5/16 parties) |
| 01starvation | g5 GGGG | non | 28/14 | Ren, Ryth, Stellar, C&I, Marcella | experts, champions les plus choisis (16 parties, aucune composition vue 3 fois) |
| 01the_farm | g0 GGWWg, g5 GW, g12 Kgg, g26 GG, g10 GGK, g7 GKKgg | non | 39/19 | Ren, Ryth, Vesper, Marcella, C&I | experts (4/16 parties) |
| 01yellow_brick_road | g26 GKWggg, g4 KKgg, g8 GWWg, g19 GW, g16 GGWWg, g22 GKgg | non | 22/11 | Ryth, Ren, C&I, Stellar, Varg | experts (3/16 parties) |

- Vérification locale (**fonctionnement seulement**, 45 min maximum : environ 30 min utilisées). 37 cartes × 2 côtés contre v62, référence v62 contre v62 sur les mêmes 74 parties (`python3 scripts/sprint2/gems_check.py work/gauntlet/gems-v5 work/gauntlet/gems-ref`, nouveau script) :

| | v62 contre v62 | `tune-gems` contre v62 |
|---|---|---|
| fiche reconnue (ligne `F`) | – | **37/37**, boucle trouvée sur la carte : 100 % des groupes listés |
| erreurs du bot | 26 (assist « engine error 5 », observe « error 98 ») | 17, **les mêmes deux classes** (déjà dans v62 ; à corriger plus tard) |
| tours coupés faute de carburant | 2 525 (01big_world 975) | 3 829 (01big_world 1 835 : marche plus longue sur 100x100 ; 00pilgrimage 450 contre 322) |
| champions bloqués (lignes STALL par partie) | 2 | 2 |
| cartes sans capture | 0 | 0 (01corridors : 10 captures par partie contre 19) |
| captures / gemmes ramassées par partie | 56 / 892 | 51 / **734** |
| part des gemmes venant de groupes G/K (amas seuls) | 85 % (9 %) | **94 % (14 %)** |
| part des rounds de champion où la cible est un groupe G/K | – | 82 % |
| rounds où deux champions visent le même groupe d'élans (binôme) | – | 686 par partie |
| morts par partie (dont près d'un groupe d'élans) | 20,1 (4,4) | **15,8 (3,3)** |

  - le bot fait ce qui est demandé : il va aux groupes G/K, les binômes se forment, pas de morts en série sur les élans au-delà de v62 (3,3 par partie près des élans contre 4,4 ; les cartes à élans où l'on meurt beaucoup le sont déjà en v62 : 01boss_battle 22,5 contre 21,5, 01starfish 18,5 contre 25,5) ;
  - **signal à surveiller : en local, `tune-gems` ramasse 18 % de gemmes de moins que v62** contre le même adversaire (2 parties par carte, donc très bruité carte par carte). Plus de 20 % de moins sur 13 cartes (00ambush 1 002 → 760, 00corners 900 → 500, 00interlock 815 → 618, 00lanes 833 → 428, 00pilgrimage 483 → 257, 00rushbait_v2 1 000 → 630, 01big_world 1 128 → 443, 01boss_battle 4 876 → 2 242, 01broken_curve 843 → 552, 01concentrated_wealth 947 → 685, 01corridors 506 → 178, 01fracture 1 056 → 482, 01gold_rush 638 → 473), plus de 20 % de plus sur 5 (00contest, 00gemfight 942 → 1 154, 00stampede, 01hooks 682 → 1 078, 01starvation). Le local ne prédit pas le serveur (E15) : c'est le serveur qui tranche, mais c'est la première chose à regarder ;
  - ablation sur 01corridors (gemmes par partie) : v62 506 ; `tune-gems` sans priorité (`P_GEM_PRIO = 1`) 339 ; avec priorité, avant la règle du binôme 126, après 178. La priorité y pousse vers des groupes de deux élans qu'un binôme ne tient pas. Le reste (portée, hystérésis, attente) coûte aussi. 01corridors reste à traiter à part (déplacement, groupe g1) ;
  - draft : la même version avec les drafts v62 partout (`bots/tune-gems-v62draft`, non livrée) ramasse **moins** au total (668 contre 734) : le draft expert n'est pas la cause globale (il coûte sur 00corners, 676 contre 500 avec le draft v62, et sur 00rushbait_v2).
- Livraison : **`work/submit/tune-gems.zip`** (remplacé par `tune-gems-hor.zip` en E26) (`cambc bundle tune-gems`, 137 Ko, hors Git), envoyé à Dorian ; source dans `bots/tune-gems` (suivi dans Git comme `tune-cand1`). Depuis son PC : `cambc submit tune-gems` (après `git pull`) ou envoi du ZIP sur le site.
- **Retour à v62** (une commande) : `cambc submit tune-cand1` (ou le ZIP `work/submit/tune-cand1.zip`, recréé par `cambc bundle tune-cand1 --output work/submit/tune-cand1.zip`). `bots/tune-cand1` = v62, intact.
- **Règles de décision (fixées avant la mesure)** :
  - **retour à v62** si casse visible (erreurs nouvelles, tours coupés au-delà de v62, champions bloqués, cartes sans capture), ou si le classé recule nettement (plus de 2 écarts-types sous v62, vs attendu, même plage horaire), ou si le non classé est négatif ;
  - **neutre** : on ajuste `P_GEM_PRIO`, le binôme et les fiches carte par carte, sans revenir en arrière ;
  - **positif** : on garde et on améliore carte par carte avec la trace.
- **Mesure demain matin** (Dorian lance, avec son accord ; heure de soumission = `T`, en UTC, format `2026-10-21T20:00:00Z`) :
  1. classé ce soir : `python3 scripts/sprint2/our_summaries.py --since T --label "ranked gems"` (liste + `download-ours-ranked-gems.js` à coller dans la console du site, connecté) ; même chose pour v62 à la même plage horaire de la veille (`--since ... --until ... --label "ranked v62 soir"`) ; vs attendu par carte et total ;
  2. replays avec la trace : `python3 scripts/sprint2/unranked_replays.py list --since T --label gems-ranked --kind ranked`, puis coller `docs/sprint2/data/server/download-replays-gems-ranked.js`, puis `python3 scripts/sprint2/unranked_replays.py split ~/Downloads/replays-gems-ranked.bin --label gems-ranked` ; même chose avec `--kind unranked --label gems-unranked` après les 16 groupes ;
  3. répartition du temps (trace) : `python3 scripts/sprint2/diag_trace.py work/sprint2/replays/gems-ranked` (et `gems-unranked`) : part des modes, demi-tours, appels à l'aide ;
  4. part des gemmes par type de groupe et temps farmé : `python3 scripts/sprint2/experts.py "~/Downloads/summaries-*.bin" --meta docs/sprint2/data/experts/meta-top.json docs/sprint2/data/experts/meta-unranked.json docs/sprint2/data/experts/meta-ours-ranked-v62.json docs/sprint2/data/experts/meta-newmaps.json docs/sprint2/data/experts/meta-ours-ranked-gems.json`, puis `python3 scripts/sprint2/group_types.py` (TYPES, FARM : gemmes des amas et des élans, temps farmé, captures et gemmes avant 600, morts ; comparaison avec v62 et les experts) ;
  5. non classé : les 16 groupes de `docs/sprint2/unranked-plan.md`, puis `python3 scripts/sprint2/unranked.py --since <début des groupes v62> --split T` : paires (adversaire, carte, côté) avec `docs/sprint2/data/server/unranked-v62.txt`, en retirant les paires où l'adversaire a changé de version (versions visibles sur le site, connecté).
- Temps local consommé : 6 séries de 74 parties et 4 ablations de 12 à 24 parties (environ 30 minutes de calcul en tout).

### E26 · Heart of Ruin : jouer son dash, le drafter sur 5 cartes d'amas, jouer contre lui (21/10 22h05)
- Demande de Dorian (21/10 21h30), dans `tune-gems` (nouveau ZIP : `work/submit/tune-gems-hor.zip`). Faits vérifiés dans le SDK 3.0.4 (`sdk/cpp/cambc.h`) : `ability_dash` porte `range` (2), `radius` (rayon de Chebyshev autour de la case d'arrivée, 1 = les 8 voisins), `modifier` (dégâts = Focus × modifier) et `duration` (tours d'étourdissement) ; `damage_amount()` inclut les dégâts d'arrivée et le passif de Heart of Ruin ; `valid_tiles()` ne donne que la portée (ni occupation ni chemin : le moteur refuse un dash illégal, l'appel à `use` est protégé). Ren a aussi un dash, sans dégâts ni étourdissement : seul un dash qui frappe (`modifier > 0` ou `duration > 0`) est traité comme une attaque, celui de Ren reste un déplacement.
- **Changement global (`bot.cpp`)** :
  1. **dash dans `castAbilities`** : chaque case libre à portée est évaluée :
     - camps du groupe visé ou éveillés à 1 case : dégâts utiles, **+150 par amas de gemmes détruit**, étourdissement d'un monstre éveillé qui frappe (force × 2 × tours) ;
     - ennemis touchés : dégâts × 1,6 + étourdissement (60 + force) s'il n'est pas déjà étourdi, +400 (+ 4 par gemme portée) s'il meurt ; **engagement seulement si le dash tue ou si un allié peut frapper un ennemi touché au tour suivant**, et jamais seul (aucun allié à 3 cases) avec deux ennemis ou plus debout à 3 cases ;
     - fuite : sous 30 % de vie avec un ennemi au contact, une case qui gagne au moins 2 cases de distance ;
     - seuil de 80 pour ne pas gaspiller la recharge de 8 tours ;
     - pour Heart of Ruin, **`stepTo` ne dépense plus le dash pour marcher**, sauf en repli, fuite, recul ou rappel, ou sur un long trajet (10 cases ou plus) sans camp ni ennemi en vue.
  2. `baseDps` 66 (Force 30 avec un passif moyen de +20 %, dash 1,5 × Focus sur environ 2 camps toutes les 8 tours) et `baseHealth` 1 150 (1 000 + bouclier) ; **repli à 30 % de vie** (et à 30 % au lieu de 45 % avec un ennemi proche) tant qu'il porte moins de 30 gemmes, sinon les seuils habituels (55 %) ; **bouclier** : sa valeur double dans les 2 tours qui suivent un dash d'engagement.
  3. **Draft** : Heart of Ruin en premier sur 00gem_fields, 00gemfight, 00packs, 01shortcut, 00reverse_spiral (`HOR_FIRST` dans `make_imitators.py`), puis le draft de la fiche. Ailleurs : rien, en attendant le serveur.
  4. **Contre lui** : `focusScore` le prend en priorité sous 350 PV (le finir) et le repousse sinon (× 1,35 : ne pas le laisser blessé, son passif monte) ; `tileDanger` ajoute 0,8 par allié à 1 case quand un Heart of Ruin ennemi est à 3 cases ou moins avec un dash prêt dans 1 tour ou moins (recharge de l'ennemi lue par `cooldown()` ; si l'API refuse, le dash est supposé prêt) : les déplacements prudents évitent de rester collés.
- Au passage : le générateur de fiches départageait les égalités selon le hachage de Python (deux exécutions ne donnaient pas le même ordre). Il départage maintenant par nom (sortie identique avec `PYTHONHASHSEED` 1 et 2). Effet sur les 5 premiers choix : **00collision** (Vesper, Ryth, Ren, Marcella, Stellar au lieu de Ryth, Ren, Vesper, Marcella, Stellar) et **00corners** (Ryth, Marcella, Vesper, Vendetta, Ren au lieu de Ryth, Ren, Marcella, Prism, Stellar : deux compositions à égalité, 6 parties chacune) ; ailleurs, l'ordre des remplaçants seulement. Tableau de E25 mis à jour.
- Trace : une ligne `D round rang x y amas_détruits camps_étourdis ennemis_touchés` par dash.
- Vérification locale (**fonctionnement**, 37 cartes × 2 côtés contre v62, puis `tune-gems` contre lui-même sur les 5 cartes à Heart of Ruin ; environ 3 minutes de calcul) :
  - **le dash part sur les amas** : 169 amas détruits par dash en 10 parties (00packs 53, 00gem_fields 38, 00reverse_spiral 33, 01shortcut 30, 00gemfight 15) ; 149 dashs sur 309 en détruisent au moins un ;
  - **sur les élans éveillés** : 56 dashs étourdissent au moins un monstre éveillé (67 monstres en tout) ;
  - **en engagement suivi** : 94 dashs touchent des ennemis (112 touchés), tous avec un allié à portée de frappe ou un ennemi tué (règle du code) ;
  - **rien ne casse** : pas de nouvelle erreur (toujours les deux classes de v62 : assist « engine error 5 », 17 fois sur 00gemfight, et observe « error 98 » ; à corriger demain), tours coupés au niveau de E25 (3 989 contre 3 829), lignes STALL 3 par partie (2 avant), aucune carte sans capture, total des gemmes ramassées inchangé (734) ; en miroir (Heart of Ruin des deux côtés), pas de nouvelle erreur ;
  - sur les 5 cartes (gemmes par partie, v62 → `tune-gems` E25 → avec Heart of Ruin, 2 parties chacune, donc bruité) : 00gem_fields 1 056 → 1 027 → 900 ; 00gemfight 942 → 1 154 → 876 ; 00packs 863 → 1 009 → 1 056 ; 00reverse_spiral 585 → 484 → 685 ; 01shortcut 1 112 → 922 → 820. La décision se prend au serveur.
- Mesure au serveur : comme E25 ; en plus, sur les 5 cartes, compter les lignes `D` des replays (amas détruits par dash, engagements) et comparer le vs attendu par carte avec E25 (Heart of Ruin est à −1 dans la méta ; le gain attendu vient des amas).
- Point 4 fait ce soir en version simple (pas de suivi de la position de l'ennemi d'un tour à l'autre : la recharge lue suffit si l'API la donne pour un ennemi visible) ; à vérifier dans les replays : nos champions s'écartent-ils quand un Heart of Ruin approche ?

### E27 · `tune-gems2` : user les élans par vagues, sortir de portée puis rappeler (21/10 23h15)
- Observation de Dorian dans les replays des meilleures équipes sur 00ambush : elles attaquent un élan dès le début ; le champion bas s'écarte, rappelle juste à temps, revient soigné ; l'élan s'use et tombe vite (boule de neige). Nous, on les envoie à l'abattoir.
- **Vérifié d'abord en local** (une partie, `bots/tune-probe-elk` : PV de chaque élan vu, à chaque round) : **un élan entamé puis laissé seul garde ses PV**. L'élan en (55,34) est à 2 045 PV au round 241 et à 2 045 au round 378, puis 1 555 et 1 275 au fil des passages ; aucune remontée de PV, ni hors de vue ni sous nos yeux. Les vagues sont donc possibles.
- **Découverte en route (changement global)** : v62 jugeait un camp « éveillé » quand il n'avait pas tous ses PV. Comme un camp entamé garde ses dégâts en se rendormant, un camp entamé passait pour éveillé jusqu'à sa mort : danger des cases (`tileDanger`), repli et attente faussés. Sur 01broken_curve, un champion est resté 150 rounds en repli à 3 cases d'un monolithe endormi. `tune-gems2` lit l'état du moteur (`camp.is_awake()`, champ `awake` de `CampView`) partout où v62 testait `hp < maxHp` (14 endroits).
- `bots/tune-gems2` = `tune-gems` (E25 et E26 : priorité G/K, binômes, fiches, Heart of Ruin, trace) **avec les drafts de v62 partout** (les fiches gardent leur boucle et leurs dépôts ; Heart of Ruin n'est donc pas drafté). Changements dans `bot.cpp` :
  1. **repli** : un champion à portée (+1) d'un camp éveillé ou d'un ennemi sort d'abord de cette portée (case la plus proche hors de portée, 8 cases au plus), puis **rappelle aussitôt** (dès qu'il est à plus de 5 cases du spawn) ; jamais de rappel à portée d'un camp éveillé. Un coup de camp n'empêche plus le rappel une fois sorti (v62 comptait tout coup des 2 derniers rounds comme un ennemi caché et rentrait à pied) : seul un coup qu'aucun camp éveillé ni ennemi visible n'explique compte encore ;
  2. **seuil calculé** : on part quand les PV ne couvrent plus la sortie de portée (`exitNeed` : force des camps éveillés à portée × pas pour sortir × 1,2 + 60 ; un élan au contact : 60 × 4 × 1,2 + 60 = 348) ; plancher de 30 % (`P_LOW_HP_FLOOR`) au lieu de 55 % fixe (`P_LOW_HP`), et la règle des 45 % avec un ennemi proche reste ;
  3. **élans par vagues** (`pickGroup`) : un groupe d'élans (aucun monstre plus fort qu'un élan) que l'équipe ne tue pas d'une traite est faisable en vagues : nombre d'allers-retours = dégâts à encaisser / (60 % de la vie du groupe de champions), au plus `P_MAX_WAVES` = 4 ; chaque aller-retour de plus coûte 6 + la distance du spawn au groupe (rappel, soin, retour à pied), ce qui favorise les élans proches du spawn en début de partie. Dans `farm()`, pas d'attente de renforts pour un tel groupe ;
  4. **relais** : chacun part sur son propre seuil ; les autres restent tant que leurs PV couvrent leur sortie (l'élan frappe le plus proche), et la cible reste collante (× 2) ;
  5. **objets Home** : **pas fait** ; c'était « seulement si 1 à 4 marchent », et le point 3 ne donne pas encore d'élan plus tôt (ci-dessous).
  - Traces : `R round rang start PV x y` (rappel lancé), `R round rang done|cut PV x y camps_éveillés_à_portée ennemis_vus` (rappel arrivé ou interrompu).
- Vérification locale (**fonctionnement**, 37 cartes × 2 côtés contre v62 ; `gems_check.py` a maintenant les colonnes campD, recall, cut, cutC, 1stK, K<300) :

| | v62 contre v62 | `tune-gems` (E25) | `tune-gems2` | sans vagues | plancher 55 % |
|---|---|---|---|---|---|
| rappels lancés par partie | – | – | 57 | 45 | 61 |
| rappels interrompus (dont avec un camp éveillé à portée) | – | – | 1,3 (**0,3**) | 0,8 (0,2) | 1,5 (0,3) |
| morts face aux camps par partie | 5,7 | 3,3* | **2,6** | 3,0 | 2,5 |
| morts par partie | 20,1 | 15,8 | 20,1 | 22,1 | 21,5 |
| premier élan capturé (médiane des parties qui en prennent) | round 74 | – | 111 | 136 | 119 |
| captures d'élans avant le round 300 par partie | 2,0 | – | 1,8 | 1,5 | 1,7 |
| gemmes ramassées par partie | 892 | 734 | 718 | 613 | 682 |
| erreurs du bot (74 parties) | 26 | 17 | **1** | 30 | 57 |

  (* E25 : morts près d'un groupe d'élans.)
  - points 1 et 2 : **ils marchent** (rappels coupés par un camp : 0,3 par partie sur 57 ; morts face aux camps divisées par plus de 2 par rapport à v62) ;
  - point 3 : les vagues aident par rapport à leur absence (premier élan 111 contre 136, 1,8 élan avant 300 contre 1,5, 718 gemmes contre 613), mais **pas encore la boule de neige** : en local, le premier élan tombe plus tard qu'en v62 (111 contre 74) et le total reste sous v62, comme `tune-gems` (E25). Sur 00ambush (squad), la cible commune change pendant les vagues (les champions repartent vers le groupe suivant de la boucle) ;
  - le plancher à 30 % fait mieux que 55 % ;
  - 01broken_curve : 662 gemmes (843 en v62, 139 avant la lecture de l'état éveillé) ;
  - erreurs : la classe « assist, engine error 5 » ne sort plus qu'une fois sur 74 parties (17 à 35 avant) ; elle revient dans les ablations : elle dépend de la partie, pas d'un changement précis. À corriger à part.
- **Étude des retours au spawn** (point 6) : `python3 scripts/sprint2/recall_study.py`. Le CLI 3.0.4 n'exporte pas les replays, et `scripts/topdb_decode.mjs` ne lit plus son visualiseur (« Unsupported official snapshot decoder layout »). Mais **les résumés suffisent** : `healingReceived` (cumulé) saute au round exact de l'arrivée au spawn (vérifié sur nos parties locales : +560 au round 61, rappel arrivé au round 61 dans la trace `R`), et `monsterDamageTaken` donne chaque coup de camp. Par retour : vie perdue à l'arrivée (part de la vie de base, avant objets), rounds entre le dernier coup de camp et l'arrivée (5 à 8 = sortie de portée puis rappel aussitôt), retours par élan capturé, premier élan, élans avant 300.
  - Téléchargement (50 parties expertes d'00ambush, `games.json.gz`) : `python3 scripts/sprint2/recall_study.py list --map 00ambush --label ambush-top` (fait) → coller `docs/sprint2/data/experts/download-summaries-ambush-top.js` dans la console du site (connecté) ; les replays (pour les regarder avec `cambc view`) : `download-replays-ambush-top.js`.
  - Analyse : `python3 scripts/sprint2/recall_study.py analyse "~/Downloads/summaries-ambush-top*.bin" --map 00ambush --local work/gauntlet/gems-ref work/gauntlet/g2-v2 --out docs/sprint2/data/experts/RECALL-00ambush.txt`.
  - Nos parties locales sur 00ambush (`RECALL-00ambush-local.txt`) : v62 rentre avec **82 %** de sa vie de base perdue (médiane ; Vendetta 90 %), 47 % des retours dans les 8 rounds après le dernier coup, 47 % après plus de 15 (marche) ; `tune-gems2` : 67 %, 51 % et 35 %. Les chiffres des experts diront où placer le seuil (point 2) et combien d'allers-retours par élan viser (point 3).
- Livraison : `work/submit/tune-gems2.zip` (hors Git), source `bots/tune-gems2`. **Pas encore à soumettre en classé** : d'abord le jeu 2 en non classé (00ambush, 00corners, 00elkring, 01shortcut, 01fracture ; `docs/sprint2/unranked-plan.md`) contre la référence, avec les mêmes règles de décision que E25. La lecture de l'état éveillé (`is_awake`) mérite d'être reprise dans le candidat qui sera soumis, quel qu'il soit.
- Temps local : une partie sonde, 4 séries de 74 parties (environ 7 minutes de calcul).

### E28 · `tune-recall` : v62 + camp éveillé lu dans le moteur + repli puis rappel + élans par vagues (21/10 23h45)
- **Décision de Dorian (21/10 23h20)** : `tune-gems2` n'est pas testé au serveur (sa base `tune-gems` perd des gemmes en local, 718 contre 892, et a perdu en non classé : 12 meilleures / 23 pires). Il reste environ 10 groupes non classés : un seul passage du jeu 2, pour `tune-recall`. Pas de téléchargement de résumés experts : Dorian a décodé 16 parties de procless (2 150, 15 victoires) sur 00ambush sur son PC (adaptateur du décodeur pour le visualiseur de cambc 3.0.4).
- **Repères procless (00ambush, patch 1.0.2)** :
  - aucun élan ne regagne de PV en dormant ;
  - avant le round 300 : 6,5 élans tués par partie (ses adversaires 4,8), 90 rounds par élan à 2 ou 3 champions, 62 % des élans finis par un champion revenu d'un rappel ; 0,31 mort par champion et par partie (adversaires 1,02) ;
  - rappel à 28 % de PV en médiane (quartiles 15 % et 51 %), 4 rounds après la dernière frappe, 95 % des rappels aboutissent ;
  - élan vivant : rappel hors de portée (326 cas) ou à portée avec un coéquipier plus près de l'élan (121), presque jamais seul à portée (20) ; élan mort : rappel sur place pendant qu'un coéquipier capture (323) ;
  - 51 rounds en médiane entre le retour et la frappe suivante sur un camp.
- `bots/tune-recall` = **v62 (`tune-cand1` : drafts, fiches, priorité des groupes) plus seulement** ce qui suit. **Changement global (`bot.cpp`), à signaler à l'équipe** :
  1. **camp éveillé lu dans le moteur** (`camp.is_awake()`, champ `awake` de `CampView`) aux 9 endroits où v62 testait `hp < maxHp` (danger des cases, choix des cibles et des sorts, bouclier, attente de renforts, repli, traces) ; les distances de v62 (3) y sont gardées ; seul le repli utilise la portée réelle du camp (`attack_range()`) ;
  2. **repli** : sortir de portée + 1 de tout camp éveillé et des ennemis (case la plus proche hors de portée, 8 cases au plus), puis **rappel aussitôt** (comme v62, dès 7 cases du spawn) ; rappel permis à portée si un allié **couvre** : mêlée, vivant, pas en rappel, au-dessus de 50 % de vie et au moins 2 cases plus près du camp (avec « simplement plus près », 4,6 rappels coupés par un camp par partie au premier essai, 1,8 ensuite) ; élan mort et allié qui capture : aucun camp éveillé, donc rappel sur place. Un coup de camp n'empêche plus le rappel une fois sorti de portée (seul un coup qu'aucun camp éveillé ni ennemi visible n'explique compte encore comme un ennemi caché) ;
  3. **seuil** : face aux camps seuls, départ quand les PV ne couvrent plus la sortie de portée (force des camps éveillés à portée × pas pour sortir × 1,2 + 60 ; 348 pour un élan au contact), avec un plancher à 30 % (`P_LOW_HP_FLOOR` ; procless : 28 %) ; **55 % (Varg 70 %) gardés dès qu'un ennemi est à 6 cases ou a été vu à 12 cases dans les 10 derniers rounds** ;
  4. **élans par vagues** (`pickGroup`) : un groupe d'élans (aucun monstre plus fort) que l'équipe ne tue pas d'une traite est faisable en `P_MAX_WAVES` = 4 allers-retours au plus (dégâts à encaisser / 60 % de la vie de la partie), chaque aller-retour de plus coûtant `P_WAVE_TRIP` = 50 rounds ; dans `farm()`, pas d'attente de renforts pour un tel groupe ;
  5. **relais et retour au même élan** : un groupe d'élans entamé et vivant vaut le double dans `pickGroup` (on y revient après le rappel, les autres restent) ; **en escouade, la cible commune reste sur un groupe d'élans entamé jusqu'à sa mort** (sauf groupe injoignable ou zone qu'on vient de fuir) ;
  6. trace `R` (rappel lancé avec le nombre de camps éveillés à portée ; arrivé ou coupé), pour la mesure ; aucune autre trace.
  Rien d'autre : pas de priorité G/K, pas de fiches s2, pas de Heart of Ruin, pas de trace `Q`.
- Vérification locale (**fonctionnement**, 37 cartes × 2 côtés contre v62, référence v62 contre v62 sur les mêmes parties ; environ 6 minutes de calcul, 3 séries) :

| | v62 | `tune-recall` |
|---|---|---|
| rappels lancés / aboutis | – | 64 par partie ; **95 %** aboutissent (procless 95 %) : 97 % des rappels hors de portée, 81 % des rappels couverts |
| rappels coupés par partie (dont un camp éveillé à portée) | – | 2,8 (**1,8**, dont 1,3 venant de rappels couverts) |
| morts face aux camps par partie | 5,7 | **2,9** |
| morts par partie | 20,1 | **17,6** |
| premier élan capturé (médiane des parties qui en prennent) | round 74 | round 75 |
| captures d'élans avant le round 300 par partie | 2,0 | **2,3** |
| gemmes ramassées par partie | 892 | **862** (−3 % ; 905 dans la première série) |
| erreurs du bot (74 parties) | 26 | 16 (mêmes classes) |
| parties identiques à v62 | – | 2 sur 74 (00contest) : tout changement de binaire fait dévier les parties (E23), et la lecture de l'état éveillé touche toutes les cartes |

  - Sur les 5 cartes du jeu 2 (gemmes par partie, v62 → `tune-recall`) : 00ambush 1 002 → 1 012, 00corners 900 → 894, 00elkring 902 → 1 034, 01fracture 1 056 → 844, 01shortcut 1 112 → 1 056 ; morts face aux camps, somme des 5 cartes, 6,5 → 5,5 par partie.
  - Sur 00ambush (`recall_study.py`, nos parties locales) : v62 rentre au spawn avec 82 % de sa vie de base perdue, 47 % des retours dans les 8 rounds après le dernier coup ; `tune-recall` : 64 %, 56 %. 2,45 retours par élan capturé (v62 1,82).
  - **Pas de baisse nette des gemmes** : −3 % sur une série, +1,5 % sur l'autre, dans le bruit de 2 parties par carte. Le gain visible est sur les morts (−12 %, dont face aux camps divisées par 2) ; l'effet boule de neige de procless (6,5 élans avant 300) n'est pas atteint en local (2,3, contre v62 qui y est déjà avec 2,0 : le champ local est v62).
- Livraison : **`work/submit/tune-recall.zip`** (113 Ko, hors Git) ; source `bots/tune-recall`. Soumission : `cambc submit tune-recall` ou le ZIP sur le site.
- **Retour à v62** : `cambc submit tune-cand1` (ou `cambc bundle tune-cand1 --output work/submit/tune-cand1.zip` puis le ZIP).
- **Règles de décision (fixées avant la mesure, celles de E25)** :
  - **retour à v62** si casse visible (erreurs nouvelles, champions bloqués, cartes sans capture, rappels coupés en série), ou si le classé recule nettement (plus de 2 écarts-types sous v62, vs attendu, même plage horaire), ou si le non classé est négatif ;
  - **neutre** : on ajuste carte par carte (seuil, nombre de vagues, couverture) sans revenir en arrière ;
  - **positif** : on garde et on améliore carte par carte.
- **Mesure** : Dorian soumet, puis lance le jeu 2 (8 groupes, mêmes équipes et mêmes côtés que `docs/sprint2/unranked-plan.md`) ; comparaison partie par partie avec v62 (`unranked-v62.txt`) et v63 : `python3 scripts/sprint2/unranked.py --since <début des groupes v62> --split <heure de soumission de tune-recall>` (paires adversaire, carte, côté ; retirer les paires où l'adversaire a changé de version). Les replays de nos parties donnent la trace `R` (`unranked_replays.py list --kind unranked`, puis `split`) : rappels aboutis et coupés.

### E29 · v65 (`tune-recall`) en ligne : jeu 2 neutre contre v62, net progrès sur v63 ; quota, jeux ciblés, notes de soumission, lecture du classé (21/10 23h55)
- **Versions du serveur** : v62 = `tune-cand1` (active depuis le 21/10 13h29) ; **v63 = `tune-gems`** (E25-E26), perdante en non classé contre v62 (12 meilleures / 23 pires) ; **v65 = `tune-recall`** (E28, commit `36fcf02`), **active depuis le 21/10 23h41**. (v64 : pas de résultat transmis ici.)
- **Jeu 2 en non classé avec v65** (00ambush, 00corners, 00elkring, 01shortcut, 01fracture ; 8 groupes, 40 parties, mêmes équipes, cartes et côtés ; résultats de Dorian, `work/sprint2/unranked-v65-set2-results.txt` sur son PC) :
  - **contre v62 : neutre**, 35 paires, 16 meilleures / 19 pires (p ≈ 0,37), victoires 9 → 8 ;
  - **contre v63 : nettement meilleur**, 27 meilleures / 12 pires (p ≈ 0,01) ;
  - par carte contre v62 :

| Carte | Meilleures / pires | Écart de gemmes, nous − eux (v62 → v65) | Remarque |
|---|---|---|---|
| 00elkring | **1 / 6** | −464 → −563 | recul |
| 01fracture | **5 / 2** | −88 → +84 | progrès |
| 00ambush | 3 / 4 | | neutre |
| 00corners | 4 / 3 | | toujours **0 victoire** |
| 01shortcut | 3 / 4 | | neutre |

  - Lecture : en local, v65 meurt deux fois moins face aux camps sans perdre de gemmes (E28) ; au serveur, contre de vrais adversaires, le gain ne se voit pas globalement. 01fracture progresse, 00elkring recule. Hypothèse seulement (le diagnostic vient des replays décodés) : sur 00elkring, toutes les gemmes viennent des élans (E22), donc tout changement du repli et des vagues y pèse le plus.
- **Décision (règle de E28, fixée avant la mesure)** : non classé neutre → **on garde v65 et on ajuste carte par carte**, sans revenir à v62.
- **Pas de changement de comportement ce soir** (consigne de Dorian). La session de bureau décode cette nuit les replays du jeu 2 (v62, v63, v65) et ceux de procless et de Fish sur 00elkring et 00corners ; elle enverra demain matin un diagnostic chiffré et **un seul** changement à faire (recul de v65 sur 00elkring, 0 victoire sur 00corners).
- **Quota non classé : 50 groupes par jour, remis à zéro à 23h50** (corrigé en E30 : fenêtre glissante de 24 heures). Dorian lance ce soir le jeu 1 avec v65 (8 groupes). `docs/sprint2/unranked-plan.md` est mis à jour :
  - budget d'une journée : jeux 1 et 2 pour un candidat (16 groupes), deux ou trois jeux ciblés (15 à 24), une réserve ;
  - **jeux ciblés par carte** : la même carte 5 fois contre une équipe, côtés alternés (`--maps M,M,M,M,M --sides a,b,a,b,a`, puis `b,a,b,a,b` pour les équipes paires), contre 5 équipes (25 parties, 5 groupes) ou 8 (40 parties) ; deux cartes : `M1,M2,M1,M2,M1`, ordre inversé pour les équipes paires ; à vérifier au premier groupe : que le site accepte une carte répétée (sinon carte visée + 4 cartes de contrôle) ; une référence jouée avec la version précédente sur le même jeu ; 25 paires donnent p < 0,05 à partir de 18 meilleures contre 7 pires ;
  - `scripts/sprint2/unranked.py` apparie maintenant aussi les cartes répétées (le k-ième match d'une équipe sur une carte et un côté avec le k-ième de l'autre passage) ; sans effet sur les jeux 1 et 2.
- **Notes de soumission** (nouvelle règle) : chaque livraison vient avec la commande `cambc bundle BOT --output work/submit/BOT.zip` et une note d'une ligne en anglais (bot, commit, contenu, raison) ; Dorian soumet le ZIP à la main sur le site avec cette note. Note de v65, a posteriori : `tune-recall 36fcf02: v62 + camp awake state from the engine, retreat out of reach then recall, elk groups in waves; deaths to camps halved locally.`
- **Lecture du classé de v65 (prête, à lancer quand Dorian le dira)** : `scripts/sprint2/ranked_window.py` (nouveau, API publique) : nos parties classées par fenêtre de version, victoires contre l'attendu Elo (1 / (1 + 10^((R_adv − R_nous) / 400)), sur les ratings d'avant le groupe), par carte et au total, avec deux écarts-types : binomial (parties indépendantes) et **regroupé par équipe adverse** (les 5 parties d'un groupe et les groupes contre la même équipe ne sont pas indépendants : √(T / (T − 1) × Σ_équipes (Σ résidus)²) / n). Compare la première fenêtre à chacune des autres (différence ± écart-type regroupé).
  - Plage horaire : v62 n'a joué que de jour (13h29 → soumission de v63), v65 cette nuit : **aucune heure commune**, l'option `--same-hours` ne garderait rien. Pour séparer l'effet de l'heure (adversaires différents la nuit), on ajoute v60 de nuit et de jour (v60 a joué deux nuits) :

```sh
python3 scripts/sprint2/ranked_window.py --label v65-night \
  --window v65=2026-10-21T21:41:00Z,<fin> \
  --window v62=2026-10-21T11:29:00Z,<soumission de v63, UTC> \
  --window v60-night=2026-10-20T21:41:00Z,2026-10-21T06:00:00Z \
  --window v60-day=2026-10-20T11:29:00Z,2026-10-20T20:00:00Z
```

    → `docs/sprint2/data/server/ranked-v65-night.txt` et `.json`. Lecture : v65 − v62 (± regroupé), à corriger de l'écart nuit − jour de v60. Demain en journée, la comparaison à heures égales devient possible (`--same-hours` avec v65 du 22/10 de jour contre v62 du 21/10).
  - Essai du script sur deux fenêtres de v62 (11h29-15h00 UTC et 15h00-19h00 UTC) : 105 et 120 parties, 21 équipes chacune, +2,4 ± 4,7 et −2,4 ± 5,2 pour 100 parties (regroupé) ; par carte, 1 à 5 parties par fenêtre : **une nuit ne dira presque rien carte par carte** (± 25 à 50), seulement au total.
- Temps local : aucun calcul.

### E30 · jeu 1 avec v65 ; défaut de `refresh()` ; `tune-recall-c` (correction + fiches 00packs, 00collision, 00contest) ; proposition monolithe (22/10 00h30)
- **Jeu 1 en non classé avec v65** (lancé le 21/10 à 23h52 ; résultats de Dorian, `work/sprint2/unranked-v65-set1-results.txt` sur son PC) : contre v62, 35 paires, **21 meilleures / 14 pires** ; avec le jeu 2 : **70 paires, 37 / 33, victoires 21 → 21**. Par carte (meilleures / pires) : 01big_world **6 / 1** (victoires 2 → 5, écart de gemmes −214 → +257), 01fracture 5 / 2, 01corridors 5 / 2, 01gold_rush 5 / 2, 00corners 4 / 3, 00rushbait_v2 4 / 3, 00ambush 3 / 4, 01shortcut 3 / 4, **00elkring 1 / 6**, **00rows 1 / 6** (victoires 4 → 2).
- **Quota non classé : fenêtre glissante de 24 heures** (chaque groupe est rendu 24 heures après sa création), et non une remise à zéro à heure fixe (correction de E29 ; `unranked-plan.md` corrigé).
- **`tune-recall-b`** (réserve, non livré) = un drapeau de `Tactics` (`recallV62`, mis sur 00rows et 00elkring) qui coupe tous les chemins de v65 : lecture de l'état éveillé (v62 : PV < max, y compris après nos attaques dans `refresh()`), repli hors de portée et couverture, seuil calculé, vagues, retour au même élan, escouade collée à l'élan entamé, traces `R`. Vérifié par relecture du diff complet avec v62 et par 4 parties de contrôle (rien ne casse).
  - Reproduction exacte de v62 partie par partie : **abandonnée** (décision de Dorian). Mesures avant l'arrêt : une version de v65 avec une instruction inutile rejoue 67 des 74 parties de v65 (le carburant fait dévier les autres) ; c'est ce contrôle qui a révélé une vraie différence, le défaut ci-dessous.
- **Défaut de v65 trouvé en route** : `refresh()` (appelé après nos attaques) relit les PV des camps mais pas leur état éveillé. En v62, un camp frappé dans le tour passait aussitôt « PV < max », donc éveillé ; en v65, il reste « endormi » jusqu'au tour suivant. Or le repli de v65 repose sur cet état (« jamais de rappel à portée d'un camp éveillé », « sortir de la portée des camps éveillés »). Un champion peut donc se croire à l'abri à côté d'un élan qu'il vient de frapper. En escouade, tout le monde frappe le même camp : c'est une explication possible du recul de v65 sur 00rows et 00elkring.
  - **Correction** (`tune-recall-c`) : un camp qui a perdu des PV pendant notre tour est marqué éveillé.
  - Effet local sur 00elkring et 00rows (12 parties par bot contre v62, `wolves-v68` et `tune-imit-str`) : rappels coupés 0,2 par partie pour v65 comme avec la correction ; morts face aux camps 0,5 pour les deux (v62 : 0,9). **En local, le défaut ne se voit pas** sur ces cartes ; la correction change pourtant 28 des 74 parties du contrôle à 37 cartes (c'est un vrai changement de comportement) : la mesure se fera au serveur, sur le jeu ciblé 00rows / 00elkring.
- **Fiches** (chacune ne touche qu'une carte ; d'après le replay classé 3057dfff de 00packs décodé par la session de bureau, et son audit des fiches à cycle) :
  - **00packs** : l'ancienne boucle {(8,2),(16,2),(11,17),(18,12)}, lue comme une liste de priorités, trouvait toujours un groupe de loups disponible : l'escouade n'allait jamais au centre (3057dfff : 0 capture du centre, 17 captures de loups pour 8 gemmes, 48 gemmes au round 300 ; l'adversaire : 29 captures du centre, 304 gemmes au round 300). Nouvelle boucle **en anneau** sur les deux groupes du centre, g2 (11,17) et g3 (19,13) (4 amas de gemmes et 5 amas d'or chacun, 28 gemmes, aucun monstre qui frappe, réapparition en 50 rounds), puis notre paire d'élans g6 (23,2), prise pendant que le centre réapparaît ; loups seulement par `pickGroup` quand rien de la boucle n'est disponible ;
  - **00collision** : anneau qui commence par nos groupes d'élans, du plus riche au plus pauvre, puis les deux groupes d'amas du centre : g16 (29,3) élan + amas, 22 gemmes ; g18 (36,3) trois élans + trois amas, 66 gemmes (usé par vagues) ; g14 (21,3) un élan, 15 gemmes ; g6 (24,18) 18 gemmes ; g4 (19,13) 11 gemmes. Tous sont de notre moitié (vérifié dans `docs/maps/v100/00collision.txt` et les données experts). Les experts ≥ 1850 font l'inverse : ils ouvrent sur g0-g2-g4-g6-g7 et prennent g14 au round 182, g16 au round 382 et g18 au round 850 ;
  - **00contest** : plus d'amas d'or dans la boucle (cycle vide ; l'escouade choisit ses groupes avec `pickGroup`). Rien d'autre (pas de focus monolithe, voir la proposition ci-dessous).
- Vérification locale (contre v62, 37 cartes × 2 côtés, plus 6 parties sur 00collision contre trois adversaires) :
  - **les 34 autres cartes rejouent exactement les 68 parties de la version sans les fiches** ;
  - 00packs (par partie) : captures du centre 20 → **27** (g2 11,5 → 14,5 ; g3 8,5 → 12,5), élans g6 2,5 → 6,5, loups 21,5 → 4 ; gemmes déposées 934 → 1 015 ; morts 12,5 → 12,5. (En local, v62 et v65 allaient déjà au centre ; c'est au serveur que l'escouade ne l'atteignait pas.)
  - 00collision, 2 parties : élans g16 1,5 → 4, g14 0,5 → 4, g18 1,5 → 1,5 ; groupes du centre g6 8 → 0,5, g4 8,5 → 4, loups g0 et g2 18 → 0 ; **gemmes déposées 860 → 587**. Sur 6 parties contre trois adversaires : 766 sans la fiche, **694 avec** (2 victoires contre 1), et 634 (0 victoire) avec l'ordre des experts (amas du centre puis élans). La boucle « élans d'abord » est gardée, comme demandé, mais **00collision recule en local** : à surveiller en premier dans le jeu 3 ;
  - 00contest, 2 parties : **300 gemmes déposées par partie contre 0** (un monolithe pris par chaque camp et par partie, sans code de focus), mais 49 morts contre 34,5.
- **Livraison** : `tune-recall-c` (commit `3c3f683`) :

```sh
cambc bundle tune-recall-c --output work/submit/tune-recall-c.zip
```

  Note : `tune-recall-c 3c3f683: v65 + camps marked awake after our own hits (refresh), centre-cluster ring on 00packs, elk-first ring on 00collision, no gold loop on 00contest.`
  Test au serveur : le jeu 3 (00packs, 00collision, 00contest, 00swirl, 00monolith) contre la référence v65 jouée ce soir, et un jeu ciblé 00rows / 00elkring, comparés à v65. Règles de décision de E25. **Retour à v65** : `cambc submit tune-recall` (ou `cambc bundle tune-recall --output work/submit/tune-recall.zip`) ; à v62 : `cambc submit tune-cand1`.
- **Proposition monolithe pour 00contest (non codée, à valider par Dorian)** :
  - Faits : les experts ≥ 1850 (1.0.2, 15 parties) prennent leur premier monolithe au round 966 en médiane (aucun avant 600), 5 par partie, 947 gemmes de monolithes par partie, 32 922 dégâts de camps encaissés par partie ; draft HoR, Vesper Vale, Ryth, Marcella, Vendetta. Le monolithe : 20 000 PV, 200 dégâts par tour sur le champion le plus proche, portée 5, réapparition 150 rounds. Notre fiche note qu'en v62 l'équipe saignait sur le monolithe puis se faisait chasser (77 morts, 0 / 4 contre v62 en local). Nos 2 parties classées de v62 : 0 gemme ; en local, `tune-recall-c` en prend déjà un par partie.
  - Ce qu'il faudrait : (1) **draft** de force sans HoR (Ryth, Marcella, Vesper Vale, Vendetta, Varg ; aujourd'hui 00contest suit l'ordre général C&I, Varg, Stellar, Tavi, Ren) ; (2) **or jusqu'au round 800 environ** (amas d'or par `pickGroup`, achats) ; (3) puis **l'escouade sur notre monolithe** g0 (17,31) quand le temps de mise à mort estimé (20 000 / dégâts de l'équipe présente) passe sous 30 rounds et qu'aucun ennemi n'a été vu à 15 cases depuis 20 rounds : un tank mêlée au contact (le plus proche prend tous les coups), les autres à 2-4 cases, jamais les plus proches ; **relais** : le tank sort et rappelle quand ses PV ne couvrent plus 6 pas × 200 (la sortie de portée d'un monolithe coûte 1 200 PV : le rappel « couvert » de v65 est la seule façon de partir), le suivant prend sa place ; (4) **abandon** dès qu'un ennemi apparaît à 12 cases (c'est quand l'équipe saigne qu'elle se fait chasser) ; (5) test par un jeu ciblé 00contest (5 parties contre 5 équipes) contre `tune-recall-c`.
- Temps local : environ 8 minutes (deux séries de 74 parties, 12 + 18 + 4 parties ciblées, contrôles du drapeau).

### E31 · `tune-recall-c` sans la fiche 00collision ; diagnostic des combats ; faisabilité du décrochage (22/10 00h45)
- **Livraison corrigée** (demande de Dorian) : la fiche 00collision de E30 est retirée (fiche de v65 remise : 587 gemmes contre 860 pour v62 en local, et les experts ouvrent sur les loups et les amas). Restent la correction de `refresh()` et les fiches 00packs et 00contest. Vérifié en local (74 parties contre v62) : 00collision rejoue exactement les parties de v65 + correction (2 / 2), les 36 autres cartes celles de la version précédente de `tune-recall-c` (72 / 72). Même retrait dans `tune-recall-b` (réserve).

```sh
cambc bundle tune-recall-c --output work/submit/tune-recall-c-e3598e2.zip
```

  Note : `tune-recall-c e3598e2: v65 + camps marked awake after our own hits (refresh), centre-cluster ring on 00packs, no gold loop on 00contest.`
  (Le ZIP de E30, `tune-recall-c.zip`, avec la fiche 00collision, est remplacé : ne pas le soumettre.) Le jeu 3 sert de référence pour 00collision. Proposition monolithe : décidée après le jeu 3.
- **Diagnostic de la session de bureau** (152 parties décodées : nos 120 du jeu 2 en v62, v63 et v65 ; procless 10 et Fish 6 sur 00elkring et 00corners) :
  - les camps ne sont plus le problème : 0,3 à 1,4 mort face aux camps par partie, 97-100 % des rappels aboutis, très peu lancés à portée d'un camp éveillé ; le recul de v65 sur 00elkring ne vient pas de `refresh()` (correction gardée) ;
  - **on perd les combats contre les champions** : morts face aux champions par partie, 00elkring 8,9-9,1 (procless 3,6, Fish 4,0), 00corners 13,5-16,1 (procless 3,8, Fish 9,2) ; 60-70 % de nos morts en plein combat, alliés à 5 cases, la plupart sans sous-nombre ; au moment de la mort, rapport local nous / eux à 5 cases de 0,66-0,86 en puissance (Force + Focus) et 0,52-0,73 en PV ; le champion qui meurt avait 75-80 % de sa vie 8 rounds avant ; procless ne meurt que piégé (PV locaux 0,19-0,22) ;
  - 00elkring : 55 % de nos morts face aux champions avec 20 gemmes ou plus (procless 25 %, Fish 21 %), 164-189 gemmes perdues par partie (procless 34) ;
  - 00corners : 6,5-8 élans avant le round 600 (procless 21) ; puissance moyenne par champion au round 600 : nous 171, adversaires 205-244 ; procless rappelle 70 fois par partie (nous 32-38).
- **Ce que fait le bot aujourd'hui en combat** (lecture du code de v65, identique à v62 sur ce point) :
  - le rapport est un **produit** (PV × puissance, Lanchester), puissance = Force + 0,4 × Focus ; **nos alliés comptent jusqu'à 6 cases, les ennemis jusqu'à 8** (`fightEnemies`) ;
  - **au contact (un ennemi peut nous frapper au tour suivant), c'est `fightBack` qui décide, avant `fightEnemies`** : il ne fuit que si le produit (à 6 cases) passe sous `callFlee` = 0,6, et ce produit est multiplié par le **bonus de posture** (× 1,35 pendant les 3 rounds qui suivent un engagement) : **la sortie effective est vers 0,44**. Le `breakRatio` (0,55, 0,85 sur 00corners et 00contest) ne s'applique qu'hors contact. La fuite par les PV (`escapeHp` 0,4) ne part qu'à 40 % de vie, trop tard quand le combat se joue en 8 rounds ;
  - au moment de nos morts, le produit des rapports du diagnostic vaut 0,66 × 0,52 ≈ 0,34 à 0,86 × 0,73 ≈ 0,63 : **en dessous de 0,6 dans la moitié basse, au-dessus dans la moitié haute**, donc avec le bonus de posture le bot reste au contact dans presque tous ces cas. C'est cohérent avec le diagnostic ;
  - engagement : `fightEnemies` engage si le produit (alliés à 4 cases) × posture ≥ `engage` 1,4, ou si un ennemi « tuable » est à portée et le produit ≥ 0,8, ou pour soutenir un allié au contact (rapport ≥ 0,7 autour de lui).
- **Faisabilité des seuils de Dorian (PV < 0,8 ou puissance < 0,9 à 5 cases ; pas d'engagement sous 1,1)** : **réalisable**, avec ces réserves :
  - **ce que le bot voit** : sa propre vision (8 cases, bloquée par les murs et les buissons), pas celle des alliés. Les alliés et les ennemis visibles à 5 cases donnent PV, Force et Focus exacts (`health()`, `strength()`, `focus()`). Un ennemi caché dans un buisson n'est pas compté : **le rapport vu par le bot est plus optimiste que celui des replays** (calculé avec tout le monde). D'où la proposition de garder en mémoire les ennemis vus il y a 3 rounds ou moins à 5 cases (dernière position, PV et puissance connus) ; aujourd'hui `sightings` ne garde que la position ;
  - « sauf si on tue un ennemi ce tour-ci » : faisable et plus juste qu'aujourd'hui (le test actuel est approximatif : PV ≤ 2 × Force + 2 × Focus) : `ability.damage_amount(cible)` donne les PV que le sort lui enlèverait (bouclier et réductions compris), plus la Force de l'attaque de base si elle est à portée ;
  - « repli vers les alliés ou rappel hors de portée » : `fallBack` existe (recul vers les alliés) ; le rappel est coupé par le moindre dégât et **les champions poursuivent** (les camps non) : un rappel ne réussit qu'à plus de portée + 2 cases de tout ennemi, après avoir rompu le contact. Proposition : reculer vers l'allié le plus proche ou vers le spawn, rappeler seulement une fois hors de vue ou à plus de 6 cases ;
  - « ne pas engager sous 1,1 » : facile (aujourd'hui 1,4 sur le produit, avec des exceptions « tuable » à 0,8 et « soutien » à 0,7, qui sont les vraies portes d'entrée).
- **Ma proposition** (un seul changement, global, dans `fightBack` et `fightEnemies`) :
  1. un seul calcul pour les deux chemins, **à 5 cases des deux côtés**, avec les ennemis vus dans les 3 derniers rounds encore comptés ;
  2. **rapports séparés**, PV et puissance (au lieu du produit) ; **décrochage si PV < 0,9 ou puissance < 1,0** vus par le bot (un cran au-dessus de 0,8 / 0,9, pour compenser les ennemis cachés), sans bonus de posture pour sortir ;
  3. exception : on reste si un ennemi meurt ce tour-ci (calcul exact avec `damage_amount`) ;
  4. **engagement à 1,1 sur les deux rapports** ; « tuable » et « soutien » soumis au même 1,1 ;
  5. **sortie anticipée par les PV** : partir quand nos PV ne couvrent pas deux tours des dégâts des ennemis qui nous ont à portée (au lieu de 40 % fixe) ; c'est la version « champions » du seuil calculé de E28, pour le « 75-80 % 8 rounds avant » ;
  6. traces : une ligne par décrochage (round, rang, rapports PV et puissance, ennemis vus, ennemis gardés en mémoire) pour compter les combats quittés et vérifier les seuils sur les replays.
  - À demander à la session de bureau pour régler 2 et 5 : les rapports PV et puissance **8 et 4 rounds avant** nos morts, et dans les combats que nous gagnons, pour placer le seuil là où il sépare les deux (les rapports à la mort disent où il est trop tard, pas où il fallait partir).
- **00elkring, fiche (b)** : « 20 gemmes ou plus et un ennemi vu récemment → déposer avant de reprendre le combat » : **réalisable tel quel** (`gem_count()`, `sightings` sur 30 rounds, `deposit()`) ; je proposerais « vu dans les 15 derniers rounds à 10 cases ou moins », et de ne pas l'appliquer si l'autel est derrière l'ennemi (le chemin de dépôt passerait par lui) : le bot connaît la distance à l'autel et la position de l'ennemi vu.
- Rien n'est codé pour (a) et (b).

### E32 · `tune-fight` (décrochage) codé : **pire en local**, non livré (22/10 00h55)
- **Rapports de la session de bureau** (replays décodés, 5 cases autour du champion, information complète ; v62 / v65 jeu 2, procless, Fish ; 00elkring et 00corners), médianes (quartiles) :
  - 8 rounds avant nos morts face aux champions : PV 0,83 / 0,76 (v62 / v65 ; 0,43-1,46), puissance 0,94 / 0,81 (0,59-1,31) ; 4 rounds avant : PV 0,62-0,64, puissance 0,77-0,83 ; à la mort : PV 0,45, puissance 0,72 ;
  - 8 rounds avant nos kills sans perte dans les 8 rounds : PV 2,4 / 2,1 (1,37-4,1), puissance 1,7 (1,15-2,6) ; procless et Fish : PV 2,25 (1,26-3,84), puissance 1,83 (1,1-2,93) ;
  - un quart de nos morts partait au-dessus de 1,3 en PV (combats favorables qui tournent).
- **`tune-fight`** (commit `2c0304e`) = `tune-recall-c` (`e3598e2`) + un seul changement global, comme demandé :
  1. bilan local à 5 cases des deux côtés, puissance = Force + Focus ; ennemis vus dans les 3 derniers rounds gardés en mémoire (position, PV, puissance) ;
  2. décrochage sous 1,0 en PV ou 0,9 en puissance, sans bonus de posture, dans `fightBack` (au contact) comme dans `fightEnemies` ; recul vers les alliés (`fallBack`) ; le rappel reste soumis à la règle existante (aucun ennemi à 7 cases ni vu à 8 cases dans les 4 derniers rounds), plus stricte que « hors de vue ou à plus de 6 cases » ;
  3. on reste si un ennemi meurt ce tour-ci (attaque de base + meilleur sort prêt, `damage_amount(cible)`) ;
  4. engagement à 1,3 en PV et 1,15 en puissance, y compris « tuable », « soutien » (bilan autour de l'allié au contact) et l'approche dans `fightBack` ;
  5. sortie anticipée quand deux tours des dégâts des ennemis qui nous ont à portée (2 × Force + 1,5 × Focus chacun) couvrent nos PV ;
  6. trace `B round rang rapportPV rapportPuissance ennemis_vus ennemis_en_mémoire dégâts_2_tours PV`.
- **Vérification locale** (74 parties contre v62, 37 cartes × 2 côtés ; plus 12 parties sur 00elkring et 00corners contre v62, `wolves-v68` et `tune-imit-str`) :

| Bot (74 parties contre v62) | Victoires | Morts face aux champions / partie | Kills / partie | Gemmes perdues / partie | Combats quittés / partie | Erreurs |
|---|---|---|---|---|---|---|
| v62 | 37 | 14,4 | 11,2 | 178 | – | 26 |
| `tune-recall-c` | 35 | **14,6** | **11,2** | 105 | – | 25 |
| **`tune-fight`** (demandé) | **24** | **16,8** | **8,2** | 116 | 84 | 100 |
| variante b : au contact, partir seulement sous 0,7 / 0,8 ou si deux tours tuent | 31 | 17,4 | 8,2 | 91 | 79 | 23 |
| ablation c : décrochage seul (engagement et soutien de v62) | 31 | 15,3 | 8,8 | 89 | 80 | 13 |
| ablation d : engagement seul (sortie de v62) | 34 | 16,6 | 8,6 | 88 | – | 44 |

  - Sur 00elkring et 00corners (4 parties contre v62) : `tune-recall-c` 7,5 morts face aux champions par partie et 12,2 kills ; `tune-fight` 13,8 et 6,0. Sur les 12 parties contre trois adversaires : 7,8 → 6,7 morts, mais 7,7 → 4,9 kills et 877 → 806 gemmes.
  - **55 % des morts face aux champions de `tune-fight` (678 sur 1 242) arrivent dans les 8 rounds qui suivent une décision de décrocher** : à vitesse égale, le poursuivant frappe celui qui part (ce que disait déjà le commentaire de v62). Le bot écrit en moyenne 377 lignes `B` par partie (84 épisodes) : 1,0 en PV déclenche très souvent, vu par le bot. Déclencheurs (lignes) : PV < 1,0 dans 83 %, puissance < 0,9 dans 69 %, deux tours de dégâts ≥ PV dans 7 %.
  - Les deux moitiés du changement dégradent chacune morts et kills ; le soutien à 1,3 / 1,15 laisse l'allié au contact seul (kills 11,2 → 8,6 avec l'engagement seul).
  - Erreurs : surtout la classe connue « assist, engine error 5 » (77 sur 00fragment dans une seule série ; elle varie de 13 à 100 d'une série à l'autre) ; une classe « engine error 97 : unit is not in vision » (observe, farm, refresh : 8 en tout) apparaît, à surveiller.
  - Réserve : le champ local est v62, qui ne décroche jamais ; contre lui, partir à rapport égal donne surtout des coups gratuits. Le serveur peut différer, mais la mesure visée (morts face aux champions) recule en local sur les deux champs.
- **Décision proposée** : **ne pas tester `tune-fight` tel quel** aux jeux 1 et 2. ZIP prêt si Dorian veut quand même le serveur : `work/submit/tune-fight-2c0304e.zip` (`cambc bundle tune-fight --output work/submit/tune-fight-2c0304e.zip`), note : `tune-fight 2c0304e: tune-recall-c + disengage below 1.0 health / 0.9 power ratio at 5 tiles, engage at 1.3 / 1.15, early exit on two turns of incoming damage (worse locally).`
- **Pistes** (à décider avec Dorian, non codées) :
  1. ne décrocher qu'**avant le contact** (ennemi à 3-5 cases, pas encore à portée + 1), là où partir ne coûte rien, et **ne plus engager** sous les seuils ; au contact, garder la règle de v62 mais **sans le bonus de posture** (sortie à 0,6 au lieu de 0,44) ;
  2. garder le soutien de v62 (0,7) : l'abandon de l'allié coûte plus cher que le combat ;
  3. la sortie anticipée « deux tours de dégâts » seule (elle vise le quart de morts parties au-dessus de 1,3) : 7 % des déclenchements, à mesurer isolément ;
  4. demander aux replays décodés **ce que fait procless quand le rapport baisse** : recule-t-il au contact, ou avant ? Combien de ses décrochages finissent en mort ?
- Temps local : environ 12 minutes (6 séries de 74 parties, 4 séries de 12).

### E33 · classé de v66 (`tune-recall-c`) ; trois nouvelles cartes ; plans « Prism porteur » et « concentration des coups » (23/10 11h20)
- **Réponse des replays sur le décrochage** (session de bureau, nos 80 parties du jeu 2 en v62 et v65, procless et Fish sur 00elkring et 00corners) : procless et Fish engagent autant de combats que nous (23 contre 21 au contact par partie), autant en infériorité de PV (43 % contre 47 %) et reculent autant (44 reculs avant le contact, 28 au contact). Mais pour 10 combats ils font 5,3 kills et 2,1 morts, nous environ 3 et 3,4 ; leurs reculs au contact finissent en mort 2,9 % du temps, les nôtres 5 %. **L'écart est dans l'exécution du combat et la puissance, pas dans la décision d'entrer ou de sortir** : la piste des seuils (E32) est abandonnée, `tune-fight` n'est pas soumis.
- **Versions** : **v66 = `tune-recall-c` (`e3598e2`), active depuis le 22/10 vers 00h40** (21/10 22h40 UTC).
- **Classé** (`python3 scripts/sprint2/ranked_window.py --label v66 --window v66=2026-10-21T22:40:00Z --window v65=2026-10-21T21:41:00Z,2026-10-21T22:40:00Z --window v62=2026-10-21T11:29:00Z,2026-10-21T19:50:00Z --window v66-22oct=… --window v66-23oct=…`, lu le 23/10 à 08h58 UTC ; `docs/sprint2/data/server/ranked-v66.txt` et `.json` ; fin de la fenêtre de v62 prise à 19h50 UTC, avant la livraison de `tune-gems` à 19h56, faute de l'heure exacte de soumission de v63) :

| Fenêtre | Parties | Équipes | Victoires | Attendues | vs attendu / 100 parties (± regroupé par équipe) |
|---|---|---|---|---|---|
| **v66** (21/10 22h40 → 23/10 08h58 UTC) | 1 030 | 99 | 512 | 515,5 | **−0,3 ± 1,8** |
| v66, 22/10 | 720 | 88 | 353 | 360,3 | −1,0 ± 2,1 |
| v66, 23/10 au matin | 310 | 42 | 159 | 155,2 | +1,2 ± 3,0 |
| v65 (1 heure) | 25 | 5 | 14 | 12,5 | +5,9 ± 12,1 |
| v62 (21/10 11h29 → 19h50 UTC) | 250 | 44 | 121 | 124,9 | −1,6 ± 3,2 |

  - **v66 − v62 : +1,2 ± 3,7 (neutre)** ; à heures égales (11 h à 19 h UTC, `--same-hours`, `ranked-v66-samehours.txt`) : 270 parties de v66 à +0,3 ± 3,4, **v66 − v62 = +1,8 ± 4,7**. v65 n'a joué qu'une heure en classé : rien à en dire.
  - Par carte (v66, 18 à 34 parties chacune, ± 9 à 13) : **01big_world +49,9 ± 9,9 (28 victoires sur 28)**, 01boss_battle +25,0, 01corridors +20,9, 01islands +20,1, 01fracture +18,9, 00expanse +16,5, 01the_farm +14,8 ; en bas : **00lanes −35,1 ± 11,5** (3 victoires sur 20), 00collision −26,1, 00interlock −22,0, 00stampede −20,4, 00reverse_spiral −19,8, 01hooks −19,3, 00gemfight −16,6, 01starfish −16,5, 00great_wall −15,0, 00elkring −14,6 ± 8,9, 00packs −14,3.
  - v66 − v62 par carte au-delà de 2 écarts-types (sur 39 cartes, environ 2 sont attendues par hasard) : 01big_world +57 ± 23, 01gold_rush +47 ± 22, 00interlock −52 ± 21, 01hooks −70 ± 28 (v62 n'y a que 5 à 10 parties). 00packs (nouvelle fiche) : +36 ± 26 contre v62, encore −14 ± 11 en absolu ; 00contest (sans amas d'or en boucle) : +27 ± 25 contre v62, −6 ± 11 en absolu.
- **Le pool compte 40 cartes** : trois nouvelles, jouées en classé depuis le 21/10 vers 23h00 UTC : **00great_wall** (20 parties de v66, −15,0 ± 12,0), **00lost_world** (18, −5,4 ± 12,8), **00road_of_riches** (24, +8,4 ± 10,5). Notre bot n'a ni fiche ni draft pour elles (ordre général, `Tactics` par défaut). `cambc maps list` demande une connexion : à télécharger par Dorian (`cambc maps pull`) pour les ajouter à `work/pool/` et `docs/maps/v100/`.

#### Plan A · « Prism porteur » (d'après « prism best girl », 2e du classement, 2 193)
- **Faits vérifiés** : Prism, mage à distance (portée 3), 700 PV (+75 par fragment de Santé), Force 35, Focus 80 ; sort 0 : 1,5 × Focus et 1 round d'étourdissement, portée 4 ; sort 1 : 1 × Focus en rayon 1, portée 4. **Le SDK 3.0.4 donne 1,5 Focus par gemme portée** (`prism_focus_per_gem = 1.5f`), alors que `GameRules.md` dit encore 0,2 : avec 300 gemmes, Focus ≈ 530 et sort 0 ≈ 800 dégâts. Les gemmes portées ne comptent qu'une fois déposées, et la mort les donne au tueur.
- **Ce qui change dans le code** (global) :
  1. `draft.cpp` : Prism en premier partout, puis Vesper Vale, Marcella, Ryth, Vendetta (sans Heart of Ruin : son dash n'existe que dans `tune-gems`, jamais validé au serveur) ; 3 champions : Prism, Vesper, Marcella ; 4 : + Ryth. Les drafts par carte de v62, les scripts enregistrés (00expanse) et les drafts E21 sont remplacés ;
  2. `shop()` : Prism n'achète que de la Santé (Durabilité, Puissance, Brute : fragments de Santé) ; les autres gardent leur plan ;
  3. dépôt : Prism garde ses gemmes jusqu'à environ 300, ou jusqu'à la fin (round ≥ 1 850, ou ses gemmes + celles de l'équipe atteignent 1 000), ou s'il est bas en vie à portée d'un autel ; les autres déposent par petits paquets (`depGems` 25, `depMidGems` 12 partout, au lieu de 44 / 22 et des valeurs des fiches) ;
  4. capture : Prism devient le capteur préféré (les récompenses vont aux alliés présents sur les cases : les autres s'écartent quand Prism capture), pour qu'il accumule les gemmes ;
  5. protection : Prism ne tient jamais le front (pas de tank, pas de cible dans les vagues d'élans), repli dès 60 % de vie avec un ennemi en vue, ne voyage pas seul ; son sort 0 est réservé aux champions (burst) ;
  6. pas de cristaux de téléportation dans la première version (environ 5 par partie chez eux : usage à étudier dans leurs replays).
- **Vérification locale** (fonctionnement) : trace par partie de Prism (gemmes portées, Focus, PV au round 300, 600, 900 ; morts avec plus de 100 gemmes ; gemmes perdues) ; tailles des dépôts des autres ; 37 cartes × 2 côtés contre v66 ; casse : Prism mort avec un gros sac, aucun dépôt avant la fin, erreurs.
- **Test au serveur** : jeux 1 et 2 contre v66 (16 groupes), règles de E25 ; si positif, classé.
- **Temps** : 4 à 5 heures de code et 30 minutes de vérification ; **risque élevé** : changement global du draft (perte des drafts qui marchent, par exemple 01big_world à 28 victoires sur 28 avec le draft de v62), stratégie à un seul porteur alors que **nous perdons nos combats** (5 % de nos reculs au contact finissent en mort) : un Prism avec 300 gemmes est la cible que l'adversaire veut. « prism best girl » le protège avec une exécution de combat meilleure que la nôtre. Variante moins risquée : Prism porteur seulement sur nos cartes négatives (00lanes, 00collision, 00interlock, 00stampede, 00reverse_spiral, 01hooks…), drafts de v66 ailleurs, testée par des jeux ciblés.

#### Plan B · concentration des coups en combat
- **Ce que fait le bot aujourd'hui** : chaque champion choisit sa cible seul, parmi les ennemis **à sa portée** (attaque de base) ou à 5-6 cases (sorts, approche), avec `focusScore` (PV × coefficient par type − 4 × gemmes portées). Deux alliés à des positions différentes frappent donc souvent deux ennemis différents. Un sort qui étourdit n'est pas lancé sur un ennemi déjà étourdi (valeur réduite), mais rien n'enchaîne les étourdissements d'un round à l'autre, et les sorts de dégâts partent sur la meilleure valeur immédiate.
- **Mémoire partagée** : 8 octets, tous utilisés (0 à 5 : un par champion ; 6 : cible d'escouade ou appel à l'aide ; 7 : annonce de capture). Une cible commune doit donc se **calculer de la même façon chez chaque allié** à partir de ce qu'il voit (dans un combat à 5 cases, les alliés voient en général les mêmes ennemis), sans échange ; ou l'octet 7 est partagé (annonce de capture sur 6 bits, l'indice de la cible commune, 0 à 5, sur les 2 bits libres ne suffit pas).
- **Ce qui change dans le code** (global, un seul changement) :
  1. **cible commune** : pour chaque ennemi à 6 cases, le **temps pour le tuer par les alliés qui peuvent l'atteindre au tour suivant** = PV / (somme des Forces des alliés à portée + 1 pas, plus les sorts prêts de chacun, connus par `ability.damage_amount(cible)` pour nous et par le Focus des alliés) ; cible = le plus petit temps, départage par l'identifiant de l'ennemi. `basicAttack`, `castAbilities` (sorts sur champions) et l'approche (`fightBack`, `fightEnemies`) visent cette cible tant qu'elle est atteignable, sinon la plus proche ;
  2. **étourdissements enchaînés** : pas d'étourdissement sur une cible déjà étourdie ou étourdie par un allié plus tôt dans le round (visible par `buffs().has_stun()`), sort gardé pour le round suivant si la cible commune n'est plus étourdie ;
  3. **burst gardé** : un sort de gros dégâts (au-dessus de 1,2 × Force) ne part sur un champion que s'il le tue ce tour-ci avec les coups prévus des alliés, ou si le combat dure depuis plus de 4 rounds (pour ne pas le garder indéfiniment) ;
  4. trace : une ligne par round de combat (cible commune, nombre d'alliés qui la frappent, étourdissement gardé ou lancé).
- **Vérification locale** : **kills et morts pour 10 combats** (le chiffre des replays : nous 3 / 3,4, procless 5,3 / 2,1), part des coups portés sur la cible commune, étourdissements perdus (sur une cible déjà étourdie), victoires, gemmes, erreurs ; 37 cartes × 2 côtés contre v66 et contre v62. Ici le champ local est utile : v62 et v66 restent au combat comme nous, donc l'exécution se compare à armes égales.
- **Test au serveur** : jeux 1 et 2 contre v66 (16 groupes), règles de E25.
- **Temps** : 2 à 3 heures de code et 30 minutes de vérification ; **risque moyen** : ne touche que le combat, garde les drafts et les fiches de v66 ; risque principal : un burst gardé trop longtemps ou une approche vers une cible commune hors de portée font perdre des coups (comme `tune-fight`, le local le montrera).
- **Recommandation** : **B d'abord** (un seul changement, mesurable en local à armes égales, vise directement l'écart trouvé par les replays : 5,3 kills et 2,1 morts pour 10 combats chez procless contre 3 et 3,4 chez nous) ; A ensuite, en variante ciblée sur nos cartes négatives, si B tient.

### E34 · usage proposé de la place libre en mémoire partagée : cible commune et repli groupé (23/10 11h40)
- **Place réellement libre** (code de v66, vérifié) :
  - **octet 6, valeurs 250 à 255** : la grille des appels à l'aide n'a jamais plus de 225 cellules sur les 37 cartes connues (01islands, 01big_world, 00corners, 00ambush), donc `cellule + 1` ne dépasse pas 226 ; l'expédition (`250 + autel`) est désactivée sur toutes les cartes. Pour l'assurer aussi sur les trois nouvelles cartes : limiter la grille à 249 cellules (`init()`). Mais c'est un **mode** de l'octet 6 : tant qu'un code 250+ y est écrit, la cible d'escouade ou l'appel à l'aide n'y sont plus ;
  - **octet 7, bit 6** : toujours à 0 (46 groupes au plus) ; `announceCapture` réécrit l'octet entier, il faudrait y préserver ce bit.
- **Ce que dit l'étude des meilleurs** : l'écart est dans l'exécution des combats (pour 10 combats, procless et Fish 5,3 kills et 2,1 morts, nous 3 et 3,4 ; mêmes décisions d'entrer et de sortir) ; 60-70 % de nos morts en plein combat avec des alliés à 5 cases, la plupart sans sous-nombre ; nos reculs au contact finissent en mort 5 % du temps, les leurs 2,9 %.
- **Proposition 1 · octet 6, valeurs 250 + k : la cible commune du combat** (k = 0 à 5, l'indice de l'ennemi dans `cambc::champions(team::enemy)`, qui donne tous les champions ennemis, même hors de vue : le même indice pour chaque allié ; 6 codes = les 6 corps ennemis possibles avec Cassi et Issac).
  - Qui écrit : le premier champion de l'équipe dans l'ordre de jeu (rang 0 d'abord) qui est au contact sans code valide, quand au moins deux alliés sont à 5 cases du combat ; il choisit l'ennemi que les alliés présents tuent le plus vite (PV / dégâts des alliés qui l'atteignent au tour suivant, sorts prêts compris). Tant que deux alliés ne sont pas là, l'octet garde l'appel à l'aide (la cellule) pour faire venir les autres.
  - Qui lit : chaque allié en combat frappe et lance ses sorts sur cette cible s'il l'atteint ; sinon il s'en approche ; s'il ne la voit pas, il garde son choix actuel.
  - Effacement : cible morte, hors de vue de tous, ou plus d'ennemi à 6 cases de celui qui efface ; il remet la cible d'escouade (que chaque allié garde en mémoire locale sur les cartes à escouade) ou 0.
  - Pourquoi c'est l'usage le plus utile : c'est la seule information de combat que la vision non partagée empêche de calculer pareil chez tous (positions et vues différentes), et elle vise l'écart mesuré : les dégâts répartis sur plusieurs ennemis au lieu d'un mort.
- **Proposition 2 · octet 7, bit 6 : le repli groupé**, valable seulement pendant qu'un code de cible commune est écrit. À 1, tous les alliés de ce combat partent au même tour, dans la même direction (vers le spawn ou l'allié le plus en retrait), et le code de cible est effacé. Déclencheur prudent (E32 a montré qu'un seuil de rapport fait mourir en fuyant) : un allié est mort dans ce combat et la cible commune n'est pas tuable dans les 2 rounds, ou le champion qui écrit ne couvre plus deux tours de dégâts. Vise les reculs au contact (5 % de morts contre 2,9 %) : un départ étalé laisse le dernier seul.
  - Autres usages du bit, jugés moins utiles : un signal « ennemi vu » sans position (les appels à l'aide portent déjà la cellule des combats) ; un « mode objectif » (engagement collectif sur le monolithe de 00contest, plan de E30), qui ne sert que sur 2 ou 3 cartes et pourrait réinterpréter le bit sur ces cartes seulement.
- Coûts et risques : sur les cartes à escouade, la cible d'escouade disparaît de l'octet 6 le temps du combat (restaurée de mémoire locale) ; un allié loin du combat ne reçoit plus la cellule une fois le code écrit (d'où la règle des deux alliés présents) ; le repli groupé peut faire fuir des combats gagnables : à mesurer séparément.
- Mise en œuvre proposée, un changement à la fois : (1) cible commune seule (le cœur du plan B de E33) ; (2) repli groupé ensuite. Vérification locale : kills et morts pour 10 combats, part des coups sur la cible commune, morts au cours d'un repli ; serveur : jeux 1 et 2 contre v66. Temps : 2 à 3 heures pour (1), 1 à 2 heures pour (2). Rien n'est codé.

### E35 · nouvelle référence non classée (v66) ; `tune-focus` : la cible commune (23/10 11h35)
- **Résultats de v66 en non classé ce matin** (16 groupes ; `unranked-v66-set3-results.txt`, `unranked-v66-rows-elk-results.txt` et la composition réelle des groupes dans `unranked-v66-groups.txt`, sur le PC de Dorian) : jeu 3 **4 victoires sur 40** (00packs 0/8, 214 gemmes contre 1 021 ; 00collision 0/8, 78 contre 1 057 ; 00contest 2/8 ; 00swirl 2/8 ; 00monolith 0/8) ; jeu ciblé (00rows, 00elkring, 00corners, 01corridors, 00rushbait_v2) **3 sur 40**. **5 des 8 équipes du plan ont changé de bot depuis mercredi** (Micron, Live Love Larp, NotSoLonely, Palestine, bbl ; inchangées : Antifreeze, Serious-Wyso, EggsAfter11AM) : on recule d'environ 150 gemmes par partie quelle que soit notre version, **la comparaison avec v62 et v65 ne tient plus**. Ces 16 groupes sont **la nouvelle référence** : chaque candidat sera joué sur exactement les mêmes (équipes, cartes, côtés).
- **Décision de Dorian** : deux candidats aujourd'hui, l'un après l'autre : `tune-focus` (la cible commune de E34, seule, sans le repli groupé), puis `tune-prism` (Prism porteur), construit sur `tune-focus` s'il marche, sinon sur v66.
- **`tune-focus`** (commit `002c3fc`) = v66 (`tune-recall-c`, `e3598e2`) + la cible commune, **changement global** :
  - **octet 6 = 250 + k**, k l'indice d'un corps ennemi dans la liste triée par identifiant de `cambc::champions(team::enemy)` (tous les ennemis, même hors de vue : la même liste chez chaque allié) ; la grille des appels à l'aide est limitée à 249 cellules (sans effet sur les 37 cartes connues, 225 au plus) ;
  - **qui écrit** : le premier champion de l'équipe dans l'ordre de jeu qui est au contact (un ennemi l'atteint au tour suivant ou il atteint un ennemi) **avec au moins un allié à 5 cases** (deux champions présents), sans code valide ; il choisit l'ennemi à 6 cases que les champions présents tuent le plus vite (PV / dégâts au tour suivant : Force + meilleur sort prêt estimé par le moteur pour lui, Force + 0,4 × Focus pour un allié à portée + 1), départage par `focusScore` ;
  - **qui lit** : l'attaque de base vise la cible commune si elle est à portée ; les sorts de dégâts et d'étourdissement lui donnent une valeur double ; dans `fightBack` et `fightEnemies`, l'approche et le soutien la visent quand elle est à 5-6 cases ; sinon chacun garde son choix ; la cible est suivie par identifiant (les ennemis morts sont retirés de la liste pendant le tour) ;
  - **changement de cible** au contact seulement si le moteur la dit morte ou si on ne l'a pas vue depuis 3 rounds ; **effacement** sans ennemi à 8 cases, quand elle est morte, ou quand on était au contact il y a moins de 8 rounds et que le code n'a pas changé depuis 6, ou quand le code a 20 rounds ; on remet alors la cible d'escouade (gardée en mémoire locale par chaque allié pendant le combat) ou 0 ; l'appel à l'aide n'écrase jamais un code ; l'expédition (`250 + autel`), coupée sur toutes les cartes, doit le rester ;
  - traces : `K round rang k` (code écrit), `C round rang valeur` (effacé, valeur rendue), `H round rang 0|1` (coup ou sort sur un champion, sur la cible commune ou non) ; mesure : `python3 scripts/sprint2/focus_check.py work/gauntlet/RUN …` (nouveau).
  - Premier essai : 106 écritures de code par partie, dont 2 904 réécritures de la même cible dans les 3 rounds (un champion qui venait de quitter le combat effaçait le code) et 1 490 changements de cible en moins de 3 rounds (une cible cachée à un combattant par un buisson) ; avec les règles ci-dessus : 67 écritures par partie, 638 et 901.
- **Vérification locale** (fonctionnement ; 37 cartes × 2 côtés contre v66, référence v66 contre v66 sur les mêmes parties) :

| | v66 contre v66 | `tune-focus` contre v66 |
|---|---|---|
| coups et sorts sur des champions qui vont à la cible commune | – | **80 %** (15 587) |
| combats d'équipe par partie | 36,4 | 35,4 |
| kills pour 10 combats | 3,29 | 3,27 |
| morts face aux champions pour 10 combats | 4,26 | **3,92** |
| gemmes déposées par partie | 670 | 719 |
| victoires (sur 74) | 37 | 43 |
| cartes à escouade : cible d'escouade rendue après un combat | – | **881 sur 881** effacements ; gemmes 665 → 753 par partie sur ces 10 cartes |
| erreurs du bot | 43 | 22, **mêmes classes** (« assist » engine error 5, « observe » error 98) |

  - Le mécanisme marche (80 % des coups sur la même cible, les escouades retrouvent leur cible) ; en local, contre v66 qui reste au combat comme nous, un peu moins de morts par combat (3,92 contre 4,26 pour 10 combats) et autant de kills : **pas l'écart de procless** (5,3 kills et 2,1 morts pour 10 combats). Le serveur décide.
- **Livraison** :

```sh
cambc bundle tune-focus --output work/submit/tune-focus-002c3fc.zip
```

  Note : `tune-focus 002c3fc: v66 + shared focus target in byte 6 (250 + enemy index) written by the first champion in contact with an ally near; squad targets kept and given back.`
  Test au serveur : les 16 groupes de référence de v66 (jeu 3 et jeu ciblé, mêmes équipes, cartes et côtés). Retour : `cambc submit tune-recall-c` (v66).
- Temps local : 3 séries de 74 parties (environ 5 minutes de calcul).

### E36 · `tune-prism` : Prism porteur, deux constructions (23/10 11h45)
- Demande de Dorian : « Prism porteur », d'après l'équipe « prism best girl » (2e du classement, 2 193, bot fixe depuis le 22/10 9h30), construit sur `tune-focus` s'il marche au serveur, sinon sur v66. Le résultat de `tune-focus` n'étant pas connu, **le même correctif est livré sur les deux bases** : `tune-prism` (sur `tune-focus`) et `tune-prism-v66` (sur v66, `tune-recall-c`) ; les deux diffs sont identiques à un commentaire près.
- **Passer des gemmes à un allié : impossible avec l'API** (le champion n'a que `submit_gems` à l'autel, l'achat, la vente, le rappel ; aucune fonction de don ou de transfert ; les règles non plus). Les récompenses d'une capture vont aux alliés présents sur les cases : **Prism se remplit en prenant les captures**.
- **SDK contre règles** : `GameRules.md` dit encore 0,2 Focus par gemme portée, le SDK 3.0.4 dit 1,5 (`prism_focus_per_gem`) ; mesuré en local : **1,57 Focus par gemme** (médiane, sacs de 50 gemmes ou plus). Focus le plus haut vu : 1 104 (635 gemmes, 01boss_battle).
- **Changements** (`P_PRISM_CARRY` = 1, `P_PRISM_BAG` = 300 dans `params.h` ; **changement global**) :
  1. draft : **Prism, Vesper Vale, Marcella, Vendetta, Ryth** sur toutes les cartes (tronqué par le nombre de champions ; pas de Heart of Ruin), à la place des drafts par carte et de ceux des scripts enregistrés (qui ne se déclenchent donc plus) ;
  2. boutique : Prism n'achète que de la Santé (Puissance, Durabilité, Brute) ;
  3. capture : Prism prend la capture quand il est à 5 cases au plus de plus que l'allié le mieux placé ;
  4. Prism ne dépose que si son tribut fait gagner, à 300 gemmes, ou assez tard pour marcher jusqu'à l'autel et faire le tribut (gemmes / 10 tours) avant le round 2 000, avec 60 rounds de marge ; bas en vie, il rentre (le rappel garde les gemmes) au lieu de déposer ;
  5. Prism avec 30 gemmes ou plus est traité comme Cassi en combat : il quitte un combat sauf victoire nette, n'engage pas une simple « cible tuable », fuit au contact sous 60 % de vie, rentre à 60 % ;
  6. les autres déposent par paquets de 30 au plus (12 près d'un autel) quand l'équipe a un Prism ;
  7. trace `P round rang gemmes Focus PV` tous les 100 rounds ; mesure : `python3 scripts/sprint2/prism_check.py work/gauntlet/RUN …` (nouveau).
- **Vérification locale** (fonctionnement ; 37 cartes × 2 côtés contre v66) :

| | v66 contre v66 | `tune-prism` (sur `tune-focus`) | `tune-prism-v66` |
|---|---|---|---|
| Prism drafté | – | 74 / 74 | 74 / 74 |
| plus gros sac de Prism par partie (moyenne) ; ≥ 200 gemmes | – | **201** ; 45 parties | **210** ; 43 parties |
| tributs de Prism : nombre, médiane, round médian | – | 78, **288 gemmes**, round 1 314 | 83, 230 gemmes, round 1 297 |
| morts par champion et par partie : Prism / les autres | – | **1,3 / 1,8** | **1,6 / 2,0** |
| gemmes perdues à la mort par partie : Prism / les autres | – | 37 / 31 | 54 / 88 |
| tributs des autres : par partie, médiane | 26,1, 22 gemmes | 18,3, 22 gemmes | 18,0, 22 gemmes |
| gemmes déposées par partie | 670 | 720 | 703 |
| victoires (sur 74) | 37 | 45 | 44 |
| erreurs du bot | 43 | 10 | 6 |

  - Prism porte plusieurs centaines de gemmes, ne meurt pas plus que les autres, dépose au plafond ou à la fin ; pas de nouvelle erreur.
  - **Remarque hors Prism** : sur 01boss_battle, en local, **v66 lui-même ne dépose presque rien** (0 et 19 gemmes à la fin, contre 574 et 511 pour v62 sur les mêmes parties) ; Prism y finit avec 635 gemmes non déposées. C'est un recul local de v65 / v66 sur cette carte (le classé de v66 y est pourtant à +25 ± 10) : à examiner à part, pas corrigé ici.
- **Livraison** :

```sh
cambc bundle tune-prism --output work/submit/tune-prism-61599bd.zip          # si tune-focus marche
cambc bundle tune-prism-v66 --output work/submit/tune-prism-v66-61599bd.zip  # sinon
```

  Notes : `tune-prism 61599bd: tune-focus + Prism carrier (drafted first, Health only, takes the captures, banks at 300 gems, the win or the end); others bank small bags.` et `tune-prism-v66 61599bd: v66 + Prism carrier (drafted first, Health only, takes the captures, banks at 300 gems, the win or the end); others bank small bags.`
  Test au serveur : les 16 groupes de référence de v66 ; retour : `cambc submit tune-recall-c` (v66).
- Temps local : 2 séries de 74 parties (environ 4 minutes de calcul).

## 9. Cartes à loups (demande de Dorian du 23/10 après-midi, base `tune-pf-los`)

### E37 · élans ou loups : classement des 37 cartes (23/10 14h20)
- **Méthode** (`python3 scripts/sprint2/map_types.py`, sortie `docs/sprint2/data/map-types.txt`) : part des gemmes des experts (gagnants ≥ 1 850, patch 1.0.2, `TYPES.txt`) prise sur des groupes à loups (loups + amas de gemmes, ou loups seuls) ; **« loups » à 40 % ou plus, « mixte » de 25 à 40 %**, sinon le type dominant. Nos parts : toutes les lignes « us ranked » de `TYPES.txt` réunies ; nos non classés : `unranked-v6*-results.txt`. Rendement : groupes de notre moitié (plus près de notre spawn à pied), temps de kill à 60 de dégâts par champion et par round, 5 rounds de capture, marche depuis le groupe voisin le plus proche (BFS, murs et trous), dégâts subis en tuant les monstres l'un après l'autre.
- **Cartes à loups (6)** : 00rows 81 %, 00gemfight 62 %, 00monolith 62 %, 00collision 51 %, 01gold_rush 50 % (le reste : monolithe), 00lanes 44 %. **Mixtes (8)** : 00quadrants 33 %, 00pilgrimage 31 %, 01yellow_brick_road 31 %, **01starfish 30 %**, 00reverse_spiral 29 %, **00split 28 %**, 00expanse 25 %, 00swirl 25 % (01starfish et 00split s'ajoutent à la liste de Dorian). Amas : 00packs (62 % d'amas seuls), 01starvation (50 %) ; monolithe : 00contest ; les 20 autres : élans.
- **Les loups des experts sont des loups avec amas** : 00rows 62 % (loups + amas) + 19 % (loups seuls) + 19 % monolithe ; 00monolith 51 + 11 ; 00collision 45 + 6 ; 01gold_rush 50 + 0 et **50 % sur le monolithe** ; 00lanes 30 + 14. Les loups seuls ne pèsent que sur 00rows (19 %) et 00lanes (14 %).
- **Rendement par type de groupe** (médiane sur les groupes de notre moitié, 37 cartes) :

| Type | Groupes | Gemmes / 1 000 PV | Gemmes / round de champion, seul | à deux | Dégâts subis / gemme, seul | à deux |
|---|---|---|---|---|---|---|
| loups seuls | 96 | 3,0 | 0,12 | 0,10 | 90 | 45 |
| loups + amas | 51 | 8,1 | 0,32 | 0,26 | **33** | 16 |
| élans | 129 | 8,8 | 0,40 | 0,35 | 128 | 64 |
| amas de gemmes seuls | 34 (+ 104 d'or seul) | – | 0,57 | 0,31 | 0 | 0 |
| golem | 4 | 18,4 | 0,85 | 0,80 | 96 | 48 |
| monolithe | 15 | 10,3 | 0,60 | 0,58 | 267 | 133 |

  - Un groupe loups + amas rapporte presque autant qu'un élan par round de champion (0,32 contre 0,40) pour **quatre fois moins de dégâts** : c'est un groupe à faire **seul** (à deux, chaque champion y gagne 20 % de moins, et les dégâts sont déjà faibles). Les loups seuls (0,12) ne valent le détour que sur le chemin.
  - Les élans : à deux, 11 % de rendement en moins pour moitié moins de dégâts.
- **Nous contre les experts** (parts de gemmes, `TYPES.txt`) : sur les cartes à loups, **notre part de loups n'est pas plus basse** : 00rows 100 % contre 81 %, 00collision 69 % contre 51 %, 01gold_rush 86 % contre 50 %, 00monolith 55 % contre 62 %. Ce qui manque : **le monolithe** (00rows 19 %, 01gold_rush 50 % chez les experts, 0 et 14 % chez nous) et **le volume** (00collision : 484 gemmes par partie classée de v66 contre 860 pour les experts ; 01gold_rush v62 688 contre 988). Sur 00packs nous prenons 52 % de loups seuls, les experts 13 % (62 % d'amas seuls) ; sur 00swirl et 00pilgrimage nous prenons plus de loups qu'eux (45 % contre 25 %, 68 % contre 31 %).
- **Non classés** (8 parties par version, v66 / v67 / v68) : 00rows 2 / 1 / 2 (≈ 790 gemmes contre 1 020), **00monolith 0 / 1 / 0 (385 à 656 contre ≈ 1 040)**, **00collision 0 / 0 / 0 (40 à 128 gemmes contre ≈ 1 030)** : sur 00collision, nous ne déposons presque rien.
- Lecture : sur les cartes à loups, ce n'est pas le choix des loups qui manque mais le rythme (00collision), le monolithe (00rows, 01gold_rush) et, sur 00monolith, la fiche (à vérifier, E38).

### E38 · diagnostic de 00collision, 00monolith, 00rows (et des trois autres cartes à loups) (23/10 14h25)
- **Reconnaissance** : `tactics.cpp` attend 00monolith à 22 groupes, la carte en a 20 depuis 1.0.0 : la fiche ne s'applique pas, **mais elle est vide** (aucun réglage) ; le draft de la clé à 20 groupes existe (E06) mais `tune-prism` / `tune-pf-los` draftent Prism partout. Rien n'est perdu par la reconnaissance. 00rows (50×50, 9) et 00collision (41×41, 20) sont reconnues ; 00gemfight (30×30, 19) et 01gold_rush (31×31, 15) n'ont pas de fiche ; les scripts enregistrés sont coupés avec le draft Prism.
- **Rythme local de `tune-pf-los`** (`python3 scripts/sprint2/wolf_pace.py work/gauntlet/wolf-base` : 6 cartes × 4 adversaires × 2 paires, médianes) contre les experts (`docs/sprint2/data/experts/<carte>.txt`) :

| Carte | 1re capture (nous / experts) | captures < 600 | gemmes < 600 | morts | dépôts (nombre, médiane) |
|---|---|---|---|---|---|
| 00rows | 34 / 34 | **15 / 20** | **264 / 356** | 0 / 1 | 32 × 19 / 30 × 26 |
| 00collision | 20 / 28 | 24 / 23 | 208 / 266 | 2 / 2 | 22 × 15 / 30 × 22 |
| 00monolith | 41 / 32 | **28 / 34** | **366 / 432** | 6 / 4 | 40 × 15 / 32 × 27 |
| 00gemfight | **62 / 30** | **18 / 26** | 536 / 464 | 5 / 3 | 18 × 30 / 28 × 26 |
| 01gold_rush | 30 / 74 | 18 / 11 | 198 / 132 | 5 / 6 | 28 × 11 / 31 × 11 |
| 00lanes | **80 / 48** | **17 / 40** | **241 / 417** | 7 / 6 | 42 × 22 / 47 × 22 |

  - En local (champ faible), le rythme est en retard de 20 à 30 % sur 00rows et 00monolith, de moitié sur 00lanes ; 00gemfight ouvre tard. 00collision et 01gold_rush suivent les experts.
  - **Groupes en parallèle** (deux captures consécutives trop rapprochées pour qu'une seule équipe ait marché de l'une à l'autre) : experts 00rows 24 %, 00collision 28 %, 01gold_rush 23 % (**une seule escouade qui boucle** : 00rows g0 → g2 → g4 toutes les 25 rounds, chaque groupe repris toutes les 71 rounds, 4 % de captures à moins de 3 rounds d'écart), mais **00monolith 61 %, 00lanes 56 %, 00gemfight 42 %** (équipes partagées) ; nous 18 %, 21 %, 23 %, 43 %, 32 %, 32 %.
  - Rounds perdus (trace I, 2 parties par carte contre v66) : 00collision ≈ 510 rounds de champion par partie à **attendre une réapparition** ; 00rows ≈ 130 de **ralliement** (le bot attend un 3e champion avant de réveiller 3 loups : son modèle de dégâts compte les 3 loups vivants jusqu'au bout, 60 × 4 050 / dps × 0,8, alors qu'ils meurent l'un après l'autre).
  - Les experts prennent le monolithe sur 00rows (19 %) et 01gold_rush (50 %) ; nous 0 et 75 gemmes par partie.
- **Au serveur, le problème de 00collision et 00monolith n'est pas le rythme** : non classé de v68, 00collision 0 / 8 avec **0 à 187 gemmes** (adversaires 864 à 1 101), 00monolith 0 / 8 (159 à 726) ; classé : 20 morts par partie sur 00collision contre 2 pour les experts (`experts/00collision.txt`), 14 sur 00monolith contre 4. **Nos champions se font tuer et perdent leur sac** (Prism porteur compris sur une carte à 3 champions). Sur 00rows (2 / 8, ≈ 790 contre 1 020 gemmes, morts faibles), c'est bien le rythme.

### E39 · ce qui marchait sur les loups avant le patch (23/10 14h28)
- Historique (`git log --until=2026-10-20`) : v31 « déposer après chaque capture comme les meilleurs » ; v35 (rows) le capteur rentre faire ses achats juste après la capture ; v40-v42 scripts enregistrés de course sur rows (Shawn, 351 rounds) ; v47 abandon d'une capture qui n'aboutit pas ; v50 lanes plus audacieux (les meilleurs prennent 2 fois plus de groupes, nous mourions 1 fois par partie) ; v51 doctrine d'escouade sur packs et elkring ; v64 escouades sur ambush, eight, interlock ; 9d1db7f ouvertures d'escouade des experts (collision, packs, swirl) ; 53792dc rushbait-v2 (escouade, anneau sur 5 loups, dépôt 88 / 44 au bout du couloir) et swirl (escouade, boucle sur notre meute et les deux camps du centre).
- **La mécanique d'avant le patch, sur les loups, c'était l'escouade entière en boucle courte** (`squad`, `cycle`, `cycleRing`), pas les binômes : rushbait-v2 « un loup toutes les 9-10 rounds avec toute l'équipe », packs « petits groupes de 2 loups travaillés par toute l'escouade (kill 17, trajet 8) ». Le bot dense de 00rows (`src/rows/`) faisait une variante utile : **un champion tient la capture (5 rounds) pendant que les autres partent nettoyer le groupe suivant**, et un champion à dégâts de zone boucle seul sur la meute la plus proche.
- Ce qui ne se transpose pas : les seuils (loups à 22 gemmes, dépôt 88 / 44), les scripts (empreintes cassées depuis 1.0.0, draft étranger). Les experts de 1.0.2 confirment l'escouade unique sur 00rows, 00collision, 01gold_rush (E38) et le partage sur 00monolith, 00lanes, 00gemfight.
- **Conséquence pour `tune-wolf`** : la demande (binômes ou solos sur les meutes, pas de ralliement à 3) colle aux cartes partagées (00monolith, 00lanes, 00gemfight) et au défaut de modèle trouvé sur 00rows (ralliement inutile) ; sur 00rows, 00collision et 01gold_rush les experts restent groupés. La mesure locale tranchera carte par carte (E40).

### E40 · `tune-wolf` : meutes en binôme ou en solo sur les cartes à loups (23/10 14h55)
- **Hypothèse** : sur les cartes à loups, le bot rallie trois champions sur une meute de trois loups (son modèle de dégâts compte les trois loups vivants jusqu'à la fin) et attend des réapparitions ; une meute à un ou deux champions, avec des dégâts comptés loup après loup, rend du temps de farm.
- **Changement** (`bots/tune-wolf` = `tune-pf-los` `c1ece73` + un drapeau `Tactics::wolfPairs`, commit `1da72e3`), seulement sur les cartes classées « loups » (E37) : **00rows, 00collision, 00monolith, 00gemfight, 01gold_rush** (fiches `rows`, `collision`, `monolith` avec la clé à 20 groupes, et deux nouvelles fiches `gemfight` et `goldrush`) :
  1. choix du groupe (`pickGroup`) : un groupe de loups (sans élan, golem ni monolithe) prend un ou deux champions, jamais un troisième ; dégâts subis = modèle séquentiel (`killDamage`, les loups meurent l'un après l'autre) au lieu de « tous vivants jusqu'au bout » ;
  2. ralliement (`farm`) : deux champions présents attaquent la meute sans attendre de troisième ; seul, le champion attend un partenaire si le modèle séquentiel l'exige ;
  3. dépôt à la taille médiane des experts (rows 26, collision 22, monolith 27, gemfight 26, gold_rush 11 ; moitié près d'un autel) ; avec Prism dans l'équipe, les autres gardent leur plafond de 30 / 12 ;
  4. 00collision : l'escouade (`squad`) de la fiche est coupée (les binômes la remplacent) ;
  5. trace `SET tactics <fiche> wolfPairs 1` au début de partie (152 lignes sur 40 parties : drapeau reconnu sur les 5 cartes).
  - **00lanes en est retirée** : avec le drapeau, ses gemmes baissent de 35 à 47 % dans les quatre séries mesurées (deux constructions × deux variantes, 2 meilleures / 6 pires à chaque fois). Les autres cartes à loups gardent le drapeau.
- **Deuxième variante `tune-wolf-np`** : la même chose, sans Prism sur ces 5 cartes : drafts des experts (`docs/sprint2/data/experts/<carte>.txt`), Heart of Ruin remplacé (son dash n'est pas joué par ce bot) : rows Vendetta, Vesper Vale, Marcella, Ryth ; collision Vesper Vale, Ryth, Ren ; monolith Vesper Vale, Ryth, Marcella, Vendetta, Varg ; gemfight Vesper Vale, Ryth, Ren, Marcella ; gold_rush Vesper Vale, Vendetta, Marcella.
- **Mesure locale** (`scripts/pf/run.py`, `scripts/pf/pool2.py`, contre `tune-recall-c`, `tune-cand1`, `hard-model-economic`, `tune-imit-hor`, 2 côtés ; parties appariées avec `tune-pf-los`, `work/pf/`) :

| 8 parties par carte | `tune-pf-los` | `tune-wolf` | marges meilleures / pires | gemmes | `tune-wolf-np` | marges | gemmes |
|---|---|---|---|---|---|---|---|
| 00rows | 5 | 6 | 7 / 1 | 7 267 → 7 706 | 5 | 5 / 3 | 7 902 |
| 00collision | 5 | **7** | 6 / 2 | 6 596 → 7 887 | **7** | 5 / 3 | 7 703 |
| 00monolith | 4 | **6** | 6 / 2 | 6 287 → 7 280 | **7** | 7 / 1 | 7 918 |
| 00gemfight | 7 | 8 | 4 / 4 | 8 078 → 8 297 | 8 | 5 / 3 | 8 180 |
| 01gold_rush | 5 | 6 | 5 / 3 | 6 375 → 6 949 | 6 | 3 / 5 | 6 329 |
| **5 cartes (40 parties)** | **26** | **33** | **28 / 12 (p ≈ 0,006)** | **+10,2 %** | **33** | 25 / 15 (p ≈ 0,06) | +9,9 % |

  - Par partie, sur ces 5 cartes : rounds de ralliement 39 → 16, attente de réapparition 186 → 101 ; nos morts 4,2 → 3,6, celles des adversaires 17,9 → 19,3. Erreurs du bot : 13 → 47, toutes de la classe connue « assist, engine error 5 », qui varie de 13 à 100 d'une série à l'autre (E32) ; aucune nouvelle classe.
  - **Prism ou pas** : `tune-wolf-np` contre `tune-wolf` sur ces 5 cartes : 33 / 33 victoires, marges 17 / 22, gemmes −0,2 %. **Prism ne coûte rien ici** : on garde `tune-wolf` (avec Prism), comme le prévoit la consigne ; `tune-wolf-np` reste en réserve.
  - **Les cartes à élans ne peuvent pas rester identiques à la partie près** : le moteur est déterministe (une copie exacte de `tune-pf-los` rejoue les mêmes parties, binaire identique), mais **tout changement du code, même un aiguillage vide d'une ligne par tour dans `main.cpp`, fait diverger 9 parties sur 12** : les tours sont limités par le carburant (la boucle de `pickGroup` s'arrête sous 25 000, la vue par lignes de vue de `tune-pf-los` coûte cher), donc quelques instructions de plus déplacent un choix de groupe dès les premiers rounds. Sur ces cartes, le code de `tune-wolf` prend exactement les mêmes décisions que `tune-pf-los` (branche à part, drapeau lu une fois à l'initialisation), et le contrôle est statistique : **31 autres cartes, 248 parties : 199 → 194 victoires, marges 55 / 71 (p ≈ 0,15 bilatéral)** ; une première construction de même sens donnait 199 → 199 et 71 / 79. C'est le bruit d'un changement de binaire (une carte isolée bouge de ±3 victoires sur 8, 00corners 7 → 4 ici, 7 → 6 dans la première construction). 00lanes sans le drapeau : 7 → 8.
  - Réserve : le local ne prédit pas le serveur. Au serveur, 00collision et 00monolith se perdent surtout aux combats (E38) ; `tune-wolf` n'y change rien.
- **Décision proposée** : `tune-wolf` passe la règle (il gagne sur ses cartes : victoires, écart de gemmes, test des signes) ; à tester au non classé (jeu 4, E41) avant tout classé.

```sh
cambc bundle tune-wolf --output work/submit/tune-wolf-1da72e3.zip
```

  Note : `tune-wolf 1da72e3 (on tune-pf-los c1ece73): on 00rows, 00collision, 00monolith, 00gemfight, 01gold_rush, wolf packs taken by one or two champions (sequential damage, no rally for a third), experts' deposit size; local 26 -> 33 / 40 there.`
  Réserve : `cambc bundle tune-wolf-np --output work/submit/tune-wolf-np-1da72e3.zip`, note : `tune-wolf-np 1da72e3: tune-wolf + the experts' drafts without Prism on its five wolf maps.` Retour : resoumettre le ZIP de la version active (`tune-pf-los`).
- Temps local : environ 35 minutes (8 séries de 48 parties, 3 séries de 296, contrôles d'identité).

### E41 · jeu non classé « loups » (23/10 15h00)
- **Jeu 4** (`docs/sprint2/unranked-plan.md`) : `00rows,00collision,00monolith,00gemfight,01gold_rush` (00lanes remplacée par 01gold_rush : `tune-wolf` ne change pas 00lanes, E40), les 8 équipes du plan, côtés `a,b,a,b,a` (équipes 1, 3, 5, 7) et `b,a,b,a,b` (2, 4, 6, 8) : 8 groupes, 40 parties, chaque carte 4 fois de chaque côté.
- **Deux passages** : la version active d'abord (référence, 8 groupes), puis `tune-wolf` une fois soumis (8 groupes) ; ne rien soumettre entre les deux.

```sh
W=00rows,00collision,00monolith,00gemfight,01gold_rush
for t in 695ddbdf-afd9-43bf-9988-2a98fdb0f750 292625c5-0f3a-49f0-a08a-9757b8f58658 2de3fa1c-2f18-4911-9d0d-c282886b9b34 0c75a4f1-2e92-48e4-b1c1-384ddad80450; do
  cambc match-groups create $t --maps $W --sides a,b,a,b,a
done
for t in c877bb23-a84a-4989-bd01-a88511d92cae d9124ac1-e2c0-40ca-ba01-6297618af1dd d4f3c646-d772-4f2c-805f-2d1e35337946 58cf3e57-7f17-4712-903c-88b3a27eb79d; do
  cambc match-groups create $t --maps $W --sides b,a,b,a,b
done
```

- Lecture : `python3 scripts/sprint2/unranked.py --since <début de la référence> --split <heure de soumission de tune-wolf>` ; paires par équipe, carte et côté, test des signes et écart de gemmes ; écarter une équipe dont la version change entre les deux passages. Repère : v68 avait 2 / 8 sur 00rows, 0 / 8 sur 00collision et 00monolith (0 à 187 et 159 à 726 gemmes).
- Quota : 16 groupes pour les deux passages (fenêtre glissante de 24 heures, 50 groupes).

## 10. Cristaux de téléportation (demande de Dorian du 23/10 au soir, base `tune-pf-los`)

Une seule idée : utiliser les cristaux pour franchir les murs fins. Notre bot n'en achète jamais ; « prism best girl » (1re du classement à 2 253 le 23/10 à 19h, bot fixe depuis le 22/10) en achète 4,85 par partie (385 résumés, chiffre de Dorian), une trentaine dans une partie sur 01fracture. Variante : `bots/tune-tp` (copie de `tune-pf-los`), derrière `P_TP` (0 = `tune-pf-los`).

### E42 · les raccourcis de chaque carte (23/10 19h30)
- **Installation** : `scripts/cloud/setup.sh` passe ; **cambc est maintenant en 3.0.5** et le pool compte **40 cartes** : les trois nouvelles (00great_wall, 00lost_world, 00road_of_riches) sont copiées dans `work/pool/` et extraites dans `docs/maps/v100/` (`tune-mapdump`). **Les parties classées du jour sont en patch 1.0.3** (`patchId` des matchs de l'API) : à lire dans les patch notes du site, je ne les ai pas.
- **Méthode** (`scripts/tp/shortcuts.cpp`, sortie `docs/sprint2/data/tp-shortcuts.txt`, classement `scripts/tp/summary.py`) : sur chaque carte, BFS en 8 directions (murs, trous, autels, spawn ennemi et camps vivants bloquent) ; un saut t → t' (Chebyshev ≤ 3, atterrissage marchable) gagne marche(t, t') − 4 rounds. Trajets : spawn → chaque groupe, groupe à gemmes → autel, autel → groupe, groupe → ses 3 voisins les plus proches, spawn → autel. Un raccourci est « sur le chemin » s'il part d'une case d'un plus court chemin à pied (c'est ce que trouve un marcheur qui regarde ses 48 atterrissages à chaque pas : la règle codée), « avec détour » sinon. Sauts regroupés à 3 cases près.
- **Résultat** : 26 cartes sur 40 ont au moins 2 raccourcis sur le chemin qui gagnent 6 rounds ou plus ; 11 n'en ont aucun (00eight, 00elkring, 00fragment, 00lanes, 00monolith, 00packs, 00stampede, 01boss_battle, 01hooks, 01starfish, 01yellow_brick_road). En tête : 01big_world (24 raccourcis, 45 trajets sur 143), 00great_wall (24, 63 trajets sur 101, jusqu'à 29 rounds), 00road_of_riches (22, 121 trajets sur 293, jusqu'à 118), 01starvation (15, jusqu'à 155), 00rushbait_v2 (15), **01shortcut (14 ; 98 rounds de spawn → autel et autel → groupes par (23,29) → (26,26))**, 01concentrated_wealth (13, jusqu'à 84), 00gemfight, **01corridors (12 ; 28 rounds entre deux groupes voisins à travers chaque mur des couloirs)**, 01broken_curve, 00rows (11), 00reverse_spiral (8, jusqu'à 102).
- **00ambush** : peu de gain sur les pièces aux élans des groupes 0 et 1 : on y entre déjà par les buissons du haut ((39..42, 61..62) pour le groupe 0), le saut par-dessus le mur depuis (47,61) ne gagne que 4 rounds ; spawn → groupe 0 gagne 10 rounds par (41,35) → (44,38), et sortir de la pièce vers le groupe 5 9 rounds par (43,63) → (46,60). Les vrais gains de 00ambush : spawn → groupes 7 et 10 (27 rounds, (60,50) → (63,53)), groupe 6 → autel et groupe 7 → autel (23). Surtout, **les groupes 8 et 9 (2 amas de gemmes, 14 gemmes) sont enclos** de murs et de trous : aucun chemin à pied, seul un saut (ou un dash au-dessus des trous) y mène.
- **01fracture** (une trentaine de cristaux dans une partie de prism best girl) : 7 raccourcis sur le chemin, 29 avec détour : spawn, autel → groupe 17 et retour par (21,42) → (19,45) (29 rounds sur le chemin, **107 avec détour**), autel → groupe 16 (27, 65 avec détour) ; **les groupes 0 et 1 (amas de gemmes (13,32) et (47,38)) sont enclos** par les trous. C'est la carte où un saut pris après un détour vaut le plus : la règle « sur le chemin » n'en prend qu'une partie.
- **Groupes atteignables seulement par saut** (enclos de murs et de trous ; les camps qui bouchent un passage ne comptent pas) : 00ambush 8, 9 ; 00quadrants 0 ; 01big_world 0 à 3 ; 01fracture 0, 1 ; 01shortcut 7, 8 ; **01islands 30 groupes sur 46** (îles dans une mer de trous). Il faut un rappel ou un second cristal pour en sortir. Hors du périmètre de cette variante, mais c'est sans doute ce que font les équipes du haut sur 01islands et 01fracture : piste suivante.

### E43 · les cristaux des équipes du haut (23/10 19h35)
- Les résumés déjà téléchargés (`docs/sprint2/data/experts/games.json.gz`, `experts.json`) n'ont pas les objets achetés. Les `.camstat` les ont (achats par champion, inventaire de fin, événements `buyConsumable` avec leur round) ; ils demandent d'être connecté.
- **Script de console prêt** : `python3 scripts/tp/top_crystals.py list` (API publique : `/ladder`, puis les groupes classés de chaque équipe depuis le 22/10 à 9h30 UTC) a choisi **454 parties** : 100 par équipe, réparties sur les 40 cartes (2 ou 3 par carte, les plus récentes), pour prism best girl (2 253), Intercontinental Fish (2 249), Pantheon (2 207), Univardisty of Shingtonwash (2 178), policy wonk (2 167) et procless (2 160). Liste : `work/tp/top-matches.json` (hors Git).
- **À faire par Dorian** : coller `docs/sprint2/data/experts/download-summaries-tp-top.js` dans la console de Chrome, connecté sur le site (environ 25 minutes, 454 téléchargements sur le quota de 1 200 par heure) ; puis `python3 scripts/tp/top_crystals.py count "~/Downloads/summaries-tp-top*.bin"` (il faut `work/tp/top-matches.json` : le régénérer avec `list` sur son PC, ou me passer les `.bin`). Sortie : `docs/sprint2/data/tp-top.txt`, cristaux achetés et utilisés (achetés − restant) par partie, par équipe et par carte, avec le round du premier achat. Le décodage est vérifié sur un résumé local (`cambc run --statistics`) ; en moteur 1.0.x `camstat.py` ne nomme plus les consommables : le cristal est l'identifiant 0.

### E44 · `tune-tp` : achat et saut (23/10 19h40)
- **Mécanique vérifiée en partie locale** (avant de coder la logique, puis dans `tune-tp`) : **pas d'or au départ** (`passive_gold` = 0) : le premier cristal s'achète au premier retour au spawn avec de l'or (rounds 45 à 55 sur 01corridors). `consumables()[tp_crystal].use(dest)` rend vrai, le champion est `is_teleporting()` ; **utilisé au round r, il joue au round r + 3 sur la case d'arrivée** (356 → 359) : le coût réel est 3 rounds de marche (rien d'autre à faire pendant la canalisation). La règle garde 4 (`P_TP_COST`), comme demandé : un peu prudente.
- **Code** (`bots/tune-tp`, `P_TP` = 1 ; `P_TP` = 0 redonne `tune-pf-los`) :
  1. `tp.h` : les 26 cartes à au moins 2 raccourcis (E42), reconnues par taille et nombre de groupes ;
  2. `shop()` : après la boutique habituelle, un cristal si l'or restant le permet (10 d'or, un seul porté), sur ces cartes ;
  3. `stepTo()` → `tryTeleport()`, avant le dash : en marche (`travel`, `deposit`, `expedition`, `retreat`, `assist`, `watchdog`, `rally`, `attack`), pas pendant une capture (`captureGroup`), sans champion ennemi à 7 cases ou moins (y compris sur son spawn), hors de portée d'un camp éveillé ; champ de distances complet vers les buts, atterrissages à 2 ou 3 cases libres (ni terrain ni case occupée ou réservée, `teleport_tiles`), sans danger sur les chemins prudents ; saut si distance − distance à l'arrivée − 4 > `P_TP_GAIN` (6). Case refusée (occupant caché dans un buisson) : la suivante.
  4. Trace : `TB round rang or` (achat), `T round rang mode x y -> x' y' distance distance-arrivée` (saut), `TA round rang x y` (arrivée) ; `scripts/tp/tpstats.py TAG` en fait le bilan.
- Première partie (01corridors contre `tune-pf-los`) : 10 cristaux achetés, 6 sauts (21 à 33 cases de route, 0 à 8 à l'arrivée), victoire au round 1697. Une erreur `engine error 5 … in stepTo` au round 361 (hors du saut : `g_where` le dirait) : à surveiller dans la série.

### E45 · `tune-tp` mesuré en local (23/10 20h15)
- **Champ** : `tune-tp` et `tune-pf-los` contre `tune-recall-c`, `tune-cand1`, `hard-model-economic`, `tune-imit-hor` (`scripts/pf/run.py`, 40 cartes, 2 côtés, 320 parties appariées par bot), plus `tune-tp` contre `tune-pf-los` (80 parties). Lecture : `scripts/pf/pool2.py`, `scripts/tp/split.py` (cartes à cristaux contre cartes de contrôle), `scripts/tp/tpstats.py`, `scripts/pf/idle.py`.
- **Les cristaux** : 7,2 à 8,7 achetés et 5,5 à 7,1 utilisés par partie (sur les 40 cartes ; environ 9 utilisés par partie sur les 26 cartes à cristaux) ; **23 rounds de marche gagnés par saut** (route − arrivée − 3), **128 à 170 rounds de champion par partie** ; 8 canalisations sur 1 600 n'ont pas abouti (étourdissement ou mort). Sauts par mode : marche vers un camp 60 %, aide à un allié 18 %, dépôt 14 %, approche d'un camp 11 %, repli 3 %. Par carte : 00road_of_riches 13 sauts et 855 rounds par partie, 01shortcut 16,5 et 646, 01concentrated_wealth 11 et 548, 01starvation 25 et 543, 00great_wall 24,5 et 428, 00reverse_spiral 17,5 et 413 ; moins de 1 saut sur 00interlock, 00collision, 00split.
- **Résultats appariés** (contre `tune-pf-los`, même carte, même côté, même adversaire) :

| | paires | victoires `tune-pf-los` → `tune-tp` | écart de gemmes meilleur / pire | gemmes | morts |
|---|---|---|---|---|---|
| **26 cartes à cristaux** | 208 | 167 → 168 | **115 / 86 (p = 0,02)** | 182 794 → 182 712 (0 %) | 1 316 → 1 302 |
| 14 cartes de contrôle (pas de cristal) | 112 | 86 → 87 | 48 / 44 (p = 0,34) | +4,1 % | 970 → 882 |
| face-à-face, cartes à cristaux | 52 | **29 victoires sur 52** pour `tune-tp` | | 37 699 contre 32 186 | |
| face-à-face, contrôle | 28 | 16 sur 28 | | | |

  Par adversaire (cartes à cristaux) : contre `tune-cand1` 38 → 42 victoires (31 / 19, gemmes +5,3 %), `hard-model-economic` 48 → 50 (31 / 17), `tune-recall-c` 35 → 37 (22 / 29, −1,6 %), **`tune-imit-hor` 46 → 39** (31 / 21 en écart, gemmes −4,6 %).
- **Lecture** : effet positif mais petit : l'écart de gemmes s'améliore plus souvent qu'il ne se dégrade, sans gain de gemmes ni de victoires au total. Les cartes de contrôle, où rien ne change sauf le binaire, bougent autant d'une partie à l'autre (01hooks 0 / 7, 00monolith 7 / 1) : **aucune conclusion carte par carte avec 8 parties**. Les rounds gagnés (1 à 2 % du temps de champion) restent faibles devant les rounds perdus en capture et en attente (trace I : capture 85 000, attente de réapparition 24 000, ralliement 18 000 sur 320 parties, inchangés) : le temps de marche n'est pas notre goulot principal.
- **Erreurs** : mêmes types qu'avant (`assist`, `observe`) ; les erreurs `observe` des deux bots tombent aux rounds 3 et 4, avant tout achat possible (défaut connu, sensible au binaire), sur d'autres cartes pour chaque bot. Aucune erreur dans `tryTeleport`.

### E46 · seconde variante `tune-tp-flee` : saut en fuite et ennemis proches (23/10 20h20)
- **Changement** (`bots/tune-tp-flee`, `P_TP_FLEE` = 1, `P_TP_FLEE_GAIN` = 6) : la règle « aucun ennemi à 7 cases » devient « aucun ennemi visible (3 au plus) ne peut marcher à portée de nous pendant la canalisation (distance de marche − max(portée, 4) > 3 ; 4 = portée des étourdissements) et l'atterrissage met chacun d'eux à 6 rounds de marche de plus qu'avant (un mur entre eux et nous) ». Le saut est aussi permis en fuite (`flee`, `fallback`) : atterrissage plus près du refuge, la séparation sert de gain.
- **Mesure** (26 cartes à cristaux, mêmes adversaires, 260 parties) : **10 sauts en fuite en 260 parties** : le bot ne fuit que lorsqu'un ennemi est au contact ou à portée + 3 ; trois tours immobiles sous les coups ne sont alors jamais sûrs. Les autres sauts gagnés (environ 1 de plus par partie) viennent des ennemis vus derrière un mur. Contre `tune-tp` : victoires 168 → 171, écart 53 / 43 (p = 0,15), gemmes +0,3 %, morts 1 302 → 1 318 ; contre `tune-pf-los` : 167 → 171, 112 / 89 (p = 0,05) ; face-à-face 31 / 52.
- **Décision** : la fuite à travers un mur ne sert pas avec notre façon de fuir (trop tard) ; elle ne servirait qu'en décrochant plus tôt, ce que `tune-fight` a essayé sans succès (E32). Le relâchement de la règle de sécurité est neutre : **non retenu**, `tune-tp` reste la variante.

### E47 · seuils, décision et livraison de `tune-tp` (23/10 20h45)
- **Seuils** (26 cartes à cristaux, 260 parties chacun) : `tune-tp-c3` (`P_TP_COST` = 3, le coût mesuré) : 9,9 sauts par partie, contre `tune-tp` 35 / 37 (p = 0,59), gemmes +0,8 %, contre `tune-pf-los` 112 / 89 (p = 0,05) : équivalent. `tune-tp-g12` (`P_TP_GAIN` = 12) : 6,5 sauts de 31 rounds, **contre `tune-tp` 66 / 90 (moins bon)**, contre `tune-pf-los` 100 / 101, victoires 167 → 161 : les petits sauts comptent. On garde 6 et 4.
- **Face-à-face contre `tune-pf-los` sur les cartes à cristaux** : `tune-tp` 29 / 52, `tune-tp-flee` 31 / 52, `tune-tp-c3` 30 / 52, `tune-tp-g12` 30 / 52 (les quatre variantes partagent l'idée ; parties non indépendantes, mais le sens est le même partout).
- **Décision proposée** : petit gain local, sans régression visible (victoires égales, écart de gemmes meilleur à p = 0,02, gemmes et morts inchangées, cartes de contrôle au niveau du bruit) ; **à tester au non classé sur les cartes où les sauts gagnent le plus** avant tout classé. `tune-tp-flee`, `tune-tp-c3` et `tune-tp-g12` ne sont pas livrés (les deux derniers restent hors Git, une ligne de `params.h` chacun).

```sh
cambc bundle tune-tp --output work/submit/tune-tp-d9ec761.zip
```

  Note : `tune-tp d9ec761 (on tune-pf-los c1ece73): teleport crystals over thin walls on 26 maps (bought after the shop, jump when it saves 6+ rounds, no enemy within 7, not capturing); local +115/-86 gem margin vs tune-pf-los on those maps.`
  Le ZIP est construit ici (121 667 octets) ; Dorian le reconstruit chez lui avec la même commande (le dossier `work/` n'est pas dans Git). Retour : resoumettre la version active (`tune-pf-los`, ou `tune-wolf` si elle a été soumise entre-temps).
- **Jeu non classé ciblé (jeu 5, `docs/sprint2/unranked-plan.md`)** : les 5 cartes où les sauts gagnent le plus de rounds par partie en local, aucune n'est une carte à loups (pas de recouvrement avec `tune-wolf`, qui ne change que ses 5 cartes : la référence peut se jouer avec `tune-pf-los` ou `tune-wolf`) : `00road_of_riches` (855 rounds par partie), `01shortcut` (646), `01concentrated_wealth` (548), `01starvation` (543), `00great_wall` (428). Les 8 équipes du plan, côtés `a,b,a,b,a` (équipes 1, 3, 5, 7) et `b,a,b,a,b` (2, 4, 6, 8) : 8 groupes, 40 parties ; deux passages (référence, puis `tune-tp`), 16 groupes.
- Temps local : environ 1 h 15 (1 500 parties).

## 11. Protéger le sac de Prism (demande de Dorian du 23/10 au soir, base `tune-wolf`)

Diagnostic du serveur donné par Dorian (v69 = `tune-pf-los`, 175 parties du 23/10 après-midi) : dans nos 79 défaites, Prism meurt 2,7 fois par partie, perd 111 gemmes à la mort et en porte encore 101 à la fin (victoires : 0,95 mort, 36 perdues, 23 à la fin) ; une mort de Prism avec 100 gemmes ou plus toutes les 3 défaites ; pires cartes : 00monolith (200 gemmes perdues par partie), 00elkring (194), 01the_farm (165), 01gold_rush (154). But : `bots/tune-prismsafe` sur `tune-wolf`, une seule idée, protéger le sac, chaque variante derrière un paramètre (0 = `tune-wolf`).

### E48 · les morts de Prism en local contre les adversaires qui se battent le mieux (23/10 20h05)
- **Outil** : `bots/tune-prismsafe` = `tune-wolf` (`1da72e3`) + trace `P_PS_LOG` : Prism garde ses 32 derniers tours (PV, gemmes, mode, champions ennemis à 8 cases ou moins et leurs types, le plus proche, étourdi) et écrit à sa mort une ligne `X round gemmes PV PV_au_début_du_contact durée_du_contact mode mode_au_début ennemis plus_proche étourdi types score_nous score_eux` (le « contact » : les tours d'avant la mort avec un ennemi à 8 cases ou moins, trous de 2 tours au plus). Lecture : `python3 scripts/sprint2/prism_safe.py diag BOT` et `cmp NEW OLD` (nouveau ; les parties viennent de `scripts/pf/run.py`, `work/pf/<BOT>-vs-<OPP>/`). Tous les paramètres des variantes à 0 : le code ajouté disparaît à la compilation (md5 du `.wasm` inchangé après chaque ajout de variante). Première série avec en plus une ligne `Q` tous les 10 rounds, retirée ensuite (E49).
- **Champ** : `tune-imit-hor`, `tune-imit-str`, `tune-imit-van`, `tune-recall-c`, 37 cartes, 2 côtés : 296 parties, **210 victoires**.

| Prism, par partie | toutes | victoires (210) | défaites (86) | serveur, défaites (v69) |
|---|---|---|---|---|
| morts | 1,71 | 0,94 | **3,58** | 2,7 |
| gemmes perdues à la mort | 70 | 55 | **106** | 111 |
| gemmes portées à la fin | 116 | 145 | 46 | 101 |

- **505 morts de Prism, dont 50 avec 100 gemmes ou plus** (26 dans les défaites, 24 défaites sur 86 en ont une : une sur 3,6, comme au serveur). Gemmes perdues : 20 742, dont 13 858 (67 %) dans ces 50 morts.
- **Les morts à gros sac** (50) : sac médian 168 ; round médian 1 013 (7 avant 600, 27 de 600 à 1 199, 9 de 1 200 à 1 699, 7 après) ; **PV au début du contact : médiane 1 275** (36 sur 50 à 800 ou plus : Prism entre dans le contact en bonne santé ; ses PV montent à 2 000-4 500 avec la Santé), contact de 12 rounds en médiane ; **dernier mode `fallback` 35 fois** (32 avec l'ennemi le plus proche à 1 ou 2 cases, 30 avec 2 ennemis ou plus, 24 étourdi dans les 5 derniers tours), `retreat` 8, **`tribute` 6** (tué pendant le tribut, qui dure gemmes / 10 tours : 148 à 2 312 gemmes, 01boss_battle compris) ; au début du contact : `retreat` 10, `fallback` 8, `capture` 7, `flee` 6, `tribute` 6, `fight` 6. Tueurs vus à 8 cases : Ryth 26, Vendetta 16, Vesper Vale 13, Stellar, Marcella, Issac 12. 27 sur 50 quand nous sommes derrière au score.
- **Comment il meurt** (trace F de Prism, les 14 rounds d'avant, exemples) : 00monolith B round 1 047, 260 gemmes, 2 292 PV au contact : `flee` puis `fallback` à 1 case de 3 ennemis, −230 PV par round, étourdi deux fois, mort en 9 rounds ; 00swirl B round 1 253, 211 gemmes, 3 453 PV : 14 rounds de `fallback` à 1-2 cases de 2 ennemis, −210 par round ; 01the_farm A round 1 732, 540 gemmes : `deposit` puis `fallback` à 2 cases, mort en 9 rounds. **Prism ne meurt pas en se jetant dans un combat : il est rattrapé en reculant** (à vitesse égale, reculer ne fait que donner des coups, comme dans E32), souvent étourdi, par 2 à 4 ennemis.
- Pires cartes locales (gemmes perdues par Prism par partie) : **01boss_battle 654** (l'autel bloqué par le monolithe, Prism porte des centaines de gemmes, E36), 00monolith 138, 01the_farm 122, 00collision 120, 00gem_fields 127, 01shortcut 120, 00lanes 117 ; 00elkring 55, 01gold_rush 43.
- Lecture : la protection doit venir **avant** le contact (moins de gemmes portées quand l'ennemi arrive, tribut plus court), pas d'une fuite au contact.

### E49 · trois variantes et leurs raffinements, en parties appariées (23/10 21h15)
- **Variantes** (`bots/tune-prismsafe/src/params.h`, chacune seule, construites dans `bots/tune-ps-<x>` avec un `#define` en tête de `tune.h`) :
  - **a** `P_PS_BANK60` : dans `prismBank`, Prism dépose dès 60 gemmes quand un champion ennemi a été vu dans les 15 derniers rounds (`sightings`, toute la carte) ; raffinements : **a100** (`P_PS_BANK60_GEMS` 100), **a10** (`P_PS_BANK60_DIST` 10 : vu à 10 cases de Prism ou moins) ;
  - **b** `P_PS_RETREAT` : Prism avec 100 gemmes ou plus et un champion ennemi à 8 cases ou moins ne combat pas : `fallBack` vers ses alliés (ou le spawn), `recovering`, puis `retreat()` le rappelle une fois hors de vue (le rappel garde les gemmes) ;
  - **c** `P_PS_CAP` : plafond du sac 200 au lieu de 300, et dépôt obligatoire (30 gemmes ou plus) pour finir avant le round 1 700 quand notre score déposé est sous celui de l'adversaire ; **ac**, **a10c** : combinaisons.
- **Champ** : les 4 adversaires de E48 (champ 1), puis 4 de plus pour réduire le bruit (champ 2 : `tune-imit-classic`, `tune-imit-cvw`, `tune-imit-rsm`, `tune-pf-los`), 37 cartes, 2 côtés. **Base** = `tune-prismsafe`, paramètres à 0, avec la trace (seule façon de compter les gemmes perdues). Mesure : `python3 scripts/sprint2/prism_safe.py cmp tune-ps-<x> tune-prismsafe <adversaires>`.

| contre la base tracée | parties | victoires | gemmes perdues par Prism / partie | morts à ≥ 100 gemmes | défaites : perdues / partie | défaites : sac à la fin | marges meilleures / pires | marge moyenne | gemmes |
|---|---|---|---|---|---|---|---|---|---|
| base | 592 | 404 | 69 | 108 | 109 | 44 | – | +229 | 456 105 |
| **a** | 592 | **407** | **46** | **47** | **59** | **22** | 193 / 248 | +213 | −0,5 % |
| a100 | 592 | 409 | 54 | 62 | 67 | 30 | 179 / 216 | +227 | 0,0 % |
| ac (champ 1) | 296 | 214 → 207 | 62 → 49 | 50 → 25 | 110 → 62 | 44 → 23 | 102 / 138 | +272 → +250 | −1,7 % |
| c (champ 1) | 296 | 214 → 214 | 62 → 47 | 50 → 44 | 110 → 95 | 44 → 32 | 82 / 116 | +272 → +270 | +0,2 % |
| b (champ 1, 1re base) | 296 | 210 → **196** | 70 → 37 | 50 → 23 | 106 → 58 | 46 → 68 | 82 / 139 | +247 → +190 | −2,6 % |
| a10 (champ 1, 1re base) | 296 | 210 → 210 | 70 → 43 | 50 → 31 | 106 → 67 | 46 → 29 | 98 / 126 | +247 → +242 | +1,6 % |
| a10c (champ 1, 1re base) | 296 | 210 → 212 | 70 → 40 | 50 → 29 | 106 → 63 | 46 → 17 | 109 / 131 | +247 → +248 | +1,7 % |

  - **a protège le sac** : morts à 100 gemmes ou plus −56 %, gemmes perdues dans les défaites −46 %, sac porté à la fin des défaites divisé par deux ; Prism meurt un peu plus souvent (1,71 → 1,95 par partie), mais à vide. a100 protège moins (−43 %) ; a10 et c moins encore ; **b coûte 14 victoires** (Prism quitte ses captures et ses combats dès qu'un ennemi paraît : rejetée).
  - **Le prix de a** : la marge (nos gemmes moins les leurs) est plus souvent pire que meilleure (193 / 248), de 16 gemmes par partie en moyenne (Prism dépose plus tôt, donc moins de Focus, et marche plus souvent à l'autel).
- **Contrôle de bruit, la trace elle-même** : `tune-wolf` (sans trace) contre la base tracée sur les mêmes 592 parties : **418 contre 404 victoires** (47 parties gagnées en plus, 33 en moins, p ≈ 0,12 bilatéral), marges 145 / 155. Pas significatif, mais la trace par tour pourrait coûter (carburant de Prism). Avec la ligne `Q` tous les 10 rounds (première base), l'écart était du même ordre (champ 1 : 217 contre 210). **Le candidat se mesure donc sans trace, directement contre `tune-wolf`.**
- **Sans trace, contre `tune-wolf`** (`P_PS_LOG` 0 ; 592 parties) :

| | victoires | marges meilleures / pires | marge moyenne | gemmes | 5 cartes du jeu 6 (80 parties) : victoires, marge moyenne |
|---|---|---|---|---|---|
| `tune-wolf` | 418 | – | +242 | 462 049 | 54, +125 |
| **a** (`tune-ps-a-nolog`) | **417** | 220 / 255 (p ≈ 0,05) | +229 | −0,4 % | **57**, +107 |
| a100 (`tune-ps-a100-nolog`) | 412 | 191 / 235 | +225 | −0,9 % | 53, +59 |

  - Sans trace, a100 passe derrière a (avec la trace, c'était l'inverse : 409 contre 407) : entre ces deux réglages, la différence est du bruit de binaire (±6 victoires sur 592, E40). Ce qui tient dans toutes les séries : **a divise par deux les morts à gros sac**, et **coûte 13 à 16 gemmes de marge par partie, sans changer les victoires**.
- Temps local : 21 séries de 296 parties (6 216 parties, environ 2 heures de calcul sur 4 cœurs ; deux redémarrages du conteneur, séries reprises adversaire par adversaire).

### E50 · décision et livraison de `tune-prismsafe` (23/10 21h25)
- **Aucune variante ne gagne au total contre `tune-wolf`** en local. Celle qui protège le sac en perdant le moins : **a** (dépôt dès 60 gemmes avec un ennemi vu dans les 15 derniers rounds) : victoires 418 → 417 sur 592, marge −13 gemmes par partie (−0,4 % de gemmes), morts de Prism à 100 gemmes ou plus 108 → 47, gemmes perdues par Prism dans les défaites 109 → 59. Sur les 5 cartes du jeu ciblé : 54 → 57 victoires sur 80, marge −18.
- **Pourquoi la livrer quand même** : le local sous-estime ce problème. Au serveur, les adversaires se battent mieux (v69 : 111 gemmes perdues par Prism dans chaque défaite, une mort à gros sac toutes les 3 défaites), et c'est là que le sac se perd ; le coût de a (Prism dépose plus tôt) ne dépend pas, lui, du niveau de l'adversaire. Le résultat local de Dorian sur `tune-pf-los` allait dans le même sens (16 → 9 morts à gros sac sur 148 parties, marges 48 / 70). **C'est le non classé (jeu 6) qui décide.**
- **Le candidat** : `bots/tune-prismsafe` (`7ac206a`) = `tune-wolf` + `P_PS_BANK60` 1, trace coupée (`P_PS_LOG` 0) ; binaire identique (md5) à `tune-ps-a-nolog`, celui qui a été mesuré. Changement global (`prismBank` dans `bot.cpp`), à signaler à l'équipe ; seul Prism est touché. Pour une version qui écrit la ligne `X` à chaque mort de Prism dans les replays du serveur : `P_PS_LOG` 1 (non mesurée sans biais, voir E49).

```sh
cambc bundle tune-prismsafe --output work/submit/tune-prismsafe-7ac206a.zip
```

  Note : `tune-prismsafe 7ac206a (on tune-wolf 1da72e3): Prism banks from 60 gems when an enemy champion was seen in the last 15 rounds; local: big-bag Prism deaths 108 -> 47 / 592, wins 418 -> 417.`
- **Test au serveur** : jeu 6 (`docs/sprint2/unranked-plan.md`) le 24/10 à 11h (heure de Paris), 8 groupes avec la version active puis 8 avec `tune-prismsafe` ; à lire en premier : victoires et marge sur les 40 paires, puis les gemmes perdues par Prism (résumés `.camstat`). Retour : resoumettre le ZIP de la version active (`tune-wolf` si elle l'est).
- **Autre candidat du soir** : `tune-tp` (E44 à E47, autre session) est construit sur `tune-pf-los`, pas sur `tune-wolf` : les deux ne se cumulent pas tels quels ; ne pas soumettre l'un pendant le jeu de l'autre.
- **Pistes suivantes** (non codées) : annuler le tribut (`cancel_submit_gems`) quand un ennemi arrive (6 morts à gros sac sur 50 pendant un tribut, jusqu'à 31 tours d'immobilité à 308 gemmes) ; 01boss_battle (Prism y perd 654 gemmes par partie en local : l'autel est bloqué par le monolithe, E36).
