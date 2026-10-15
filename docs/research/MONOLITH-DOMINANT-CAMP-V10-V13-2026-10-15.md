# Monolith : coût du membre dominant et cache de combat

La lecture des parties officielles révèle un Varg sans aucun revenu, absorbé par un groupe contenant un monolithe de 20 000 PV. Deux expériences séparées corrigent l'estimation puis réduisent les appels au moteur. La seconde gagne7/10 sur monolith, mais perd encore les deux parties contre le contrôle à poursuite bornée et conserve11 reprises de frame. Aucune promotion ou soumission n'est effectuée.

## Pourquoi la banque n'est pas la cause suffisante

Dans les vraies parties de V2, les résultats sont322:1004 contre hello au tour 411,198:1010 contre Mite au tour 366 et242:1004 contre Univardisty au tour 423. Contre hello, V2 réalise9 captures contre 33, perd14 corps mais aucune gemme. Le premier camp est capturé39 contre 20. L'écart commence avant le premier dépôt, et ne vient donc pas uniquement d'une mauvaise conversion des sacs.

Varg id4 a0 or gagné et0 gemme dans chacune de ces trois parties, y compris aux tours 350–400. Dans hello–V2, il traverse la carte vers `(46,46)` entre les tours 10 et50, y reste encore au tour 80, puis n'inflige que300 dégâts au monolithe1 aux tours 92–96. Il revient pour250 dégâts aux tours 183–186. La vague n'est jamais capturée.

Le Varg de hello gagne au contraire180 or dès le tour 54 et finit à 1150 or, sans mourir. Dans la partie distincte hello–Univardisty, les deux Varg gagnent leurs premiers revenus aux tours 68 et49 et finissent à 950 et1220 or. Aucun monolithe n'est capturé par l'une ou l'autre équipe dans cette partie de 460 tours : leurs31 et26 captures viennent des cycles ordinaires. Cela décrit une différence observable de production, sans prétendre connaître leur code privé.

Preuves : JSON officiels validés sous `outputs/battlecode-server-v2/analysis/validated/*monolith*.json` et `outputs/battlecode-top-scouting-v4/analysis/validated/hello-univ-monolith-b1-c28cef3d-14b3-4fe3-aea9-f8c2d5bd0d7e.json`, dans le workspace parent.

## v10 : corriger le temps de clear, sans interdire un camp

Le groupe comprend un monolithe de 20 000 PV et huit clusters de 500 PV. Le splash Varg touche plusieurs unités, mais ne peut pas multiplier les dégâts infligés au dernier membre. Le sélecteur solo divisait pourtant les 24 000 PV par trois. Avec son DPS estimé initial de 56, il annonçait environ143 tours, alors que le seul monolithe impose environ357 tours.

`wolves-dominant-camp-v10` part de la V2 figée et ajoute une seule borne :

`temps Varg = max(ancien temps avec splash, plus gros PV encore estimé vivant / DPS)`.

Le maximum utilise les PV visibles déjà lus pendant le scan et les PV de base publics des membres inconnus encore supposés vivants. Une récompense déjà disponible conserve son temps nul. Les groupes homogènes de deux ou trois loups conservent la même estimation. Aucun type de camp, seuil de carte, draft, rôle, dépôt ou comportement de combat n'est modifié. La correction concerne le sélecteur solo ; le modèle de coalition reste inchangé.

La matrice10 donne5/10. Varg produit désormais180–950 or et44–220 gemmes selon la partie. Le défaut ciblé est donc réduit, mais cela ne démontre pas une amélioration globale : parmi les six parties communes contre caster/sustain/scouted de la baseline fraîche `20261015T085903774609Z`, V2 gagne4/6 et v10 gagne3/6.

## v13 : cache local, politique conservée

Le décodage de v10 trouve12 rollovers, tous chez Varg :1 contreV2 A et11 contre scouted A. Dans ces épisodes, Varg reste près du groupe monolithe avec 760 puis1200 PV et aucun sac. Une retraite déclenchée par des PV bas ne suffit pas à expliquer ces traces.

Le SDK confirme que `camp.position()`, `health()` et `strength()` lisent l'état vivant à chaque appel ; `vision::camps()` reconstruit aussi sa liste. Le score de splash exécutait deux requêtes de position pour chaque paire de camps. Dans un voisinage de neuf camps candidats, cela représente jusqu'à 162 lectures de position pour cette seule boucle.

`wolves-dominant-efficient-v13` est une copie de v10 qui capture une fois les positions, PV et forces des camps et ennemis visibles au début de `fight()`. Les comparaisons de splash et d'AoE utilisent ensuite ces valeurs C++. Les vérifications de vie et de position de la cible après un sort restent vivantes avant toute attaque : une cible tuée n'est pas attaquée à partir du snapshot.

`retreat()` capture également une fois les camps et leur état blessé ; les voisins, le test de menace et le masque de sortie réutilisent cette liste. Les scores, poids, ordre d'itération, cibles préférées, seuils, draft et politique de déplacement restent identiques à v10. Ces caches sont locaux à l'appel, sans mémoire d'ennemi caché ni réutilisation au tour suivant.

## Grilles figées de dix parties complètes

Scores candidat:adversaire, côté A puis côté B.

| Adversaire | v10 | v13 |
| --- | --- | --- |
| V2 | 1018:710 ; 1040:674 | 1026:908 ; 1010:814 |
| Burst caster | 982:1040 ; 1040:726 | 1004:872 ; 1032:886 |
| Burst sustain | 1010:828 ; 1010:974 | 1016:902 ; 1004:848 |
| Scouted | 762:1004 ; 834:1004 | 1026:806 ; 792:1018 |
| Leashed | 542:1012 ; 396:1012 | 652:1004 ; 622:1034 |
| Victoires | 5/10 | 7/10 |

Les matrices passent le checker sans faute moteur, exception interceptée ni stagnation0:0. Les20 replays sont décodés entièrement avec le visualiseur officiel : zéro `FuelExhausted` explicite, mais12 rollovers v10 et11 v13. Dans v13,9 concernent Varg,1 Ryth et1 Stellar. Scouted A passe de 11 à 3 et devient gagné ; les trajectoires des autres parties changent également. Le cache ne permet donc pas d'annoncer zéro suspension, ni de mesurer une marge CPU garantie.

V13 fait encore652:1004 et622:1034 contre leashed, avec 21 morts de notre équipe de chaque côté. Les anciens modèles de poursuite restent imparfaits ; le gain7/10 ne prouve aucune victoire contre les leaders. La validation sur les neuf cartes et l'audit des reprises restent nécessaires avant toute intégration.

## Provenance et livraison

| Candidat | SHA256 sources | SHA256 WASM |
| --- | --- | --- |
| Base V2, intacte | `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd` | `1fe1662a5db771e7886de07434892ba15ea8e43c26209453a2d97d17736be3de` |
| dominant-camp-v10 | `feda5b84486321b29b1fa0cedebf7feede6fc9f83bcddbaf14428e8ee86263f8` | `97ce703b7519902b738c6649b8cbd0b222585c5ec431c294c3da7c043380b320` |
| dominant-efficient-v13 | `f40689dd2746a6bbf141c41bc98204eb7c4963a350e572f490c96655ce76caa9` | `e32e7a852bb91180df411064fd8bf7f28d55f644fcd5ead53518d4fb0959761f` |

V10 : `20261015T090111287459Z`. V13 : `20261015T090629208240Z`. Les deux ont `inputs_stable=true`, avec snapshots de sources et SHA des adversaires, du SDK et des cartes. Les copies des résultats et des résumés de décodage sont dans `docs/research/benchmarks/`. Les traces détaillées restent sous `replays/review-dominant-camp-v10/` et `replays/review-dominant-efficient-v13/`.

Les diffs sont séparables : V2→v10 pour la borne du membre dominant ; v10→v13 pour les caches de combat et de retraite. `wolves-hub-v9` n'est pas modifié. Aucun commit, envoi serveur ou changement de release n'est effectué par cet audit.
