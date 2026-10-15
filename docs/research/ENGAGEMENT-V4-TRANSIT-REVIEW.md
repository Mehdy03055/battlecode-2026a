# Revue de l’évitement : poursuite ou transit — 15 octobre 2026

Lecture seule de la version figée `816481b716b6fc8f14c26d18200cdb2e0ff271b10aa2d53925a79137e9f84896`. Aucun bot modifié. Les rencontres viennent de `20261015T081532539384Z` et leurs analyses officielles supplémentaires de `replays/review-engagement-v4/`.

## Résultat

Aucun seuil de distance ou de durée de rapprochement n’est actuellement démontré comme séparant une poursuite hostile d’un transit de farm. Le prototype interprète aussi les déplacements d’un ennemi blessé qui rappelle/revient au spawn, ou ceux qui approchent un camp convoité, comme une menace persistante. La défaite contre v2 n’est pas seulement le prix normal d’une prudence utile : certains déclenchements contredisent la trajectoire effectivement observée.

### 1. Collision côté A contre v2 : retraite adverse classée comme poursuite

Notre Stellar transporte22 gemmes à750 PV. Il arrive à `(20,19)` au tour40. Issac adverse a220 PV et se trouve à `(22,19)`, puis se replie à `(19,22)` au45 et au spawn B `(6,36)` au50. Il s’éloigne donc pour récupérer, après un déplacement qui a réduit temporairement sa distance à Stellar.

Stellar oscille à `(20,19)` au40, `(17,16)` au45, `(20,19)` au50, `(17,16)` au55 et `(20,19)` au60. Ses750 PV restent intacts pendant cette séquence et il conserve les22 gemmes. V2 capture un troisième loup au66. Le rapprochement mémorisé pendant trois tours ne contient ni la santé de l’ennemi ni son désengagement ; il retarde la livraison sans qu’une poursuite hostile soit prouvée.

### 2. Corners côté A contre v2 : céder tous les objectifs sans perte de gemmes

Les deux équipes convergent vers les mêmes groupes centraux. Entre les tours20 et40, notre Stellar quitte `(31,31)` pour `(32,35)` puis `(27,37)`, tandis que le Stellar adverse approche ses cases de farm `(37,28)` → `(36,29)` → `(34,31)` → `(35,33)`. Nos champions se dispersent ensuite vers les bords.

V2 capture les quatre groupes centraux aux tours37,38,40 et55. Notre première capture arrive seulement au253, sur un groupe périphérique. Score final120:1008 ; aucune des deux équipes ne perd de gemme sur ses morts. Ici la catastrophe principale est l’abandon de la production, pas une nécessité démontrée de protéger des porteurs. La proximité avec un objectif partagé ne suffit pas à distinguer l’attaque d’un champion de celle du camp.

### 3. Collision côté A contre le modèle caster : une part du gain vient d’un piège propre au proxy

Notre Stellar avec22 gemmes recule jusqu’au spawn `(4,3)` vers le tour50. Les trois ennemis coordonnés le suivent et restent autour de `(5,4)`, `(7,5)` et `(7,6)` jusqu’au90, pendant que le spawn rend ses PV à Stellar. Ils ne peuvent pas entrer dans le spawn adverse et ne reprennent pas utilement leur farm ; leur première capture n’arrive qu’au250. Le prototype gagne1184:110.

Cette séquence valide une exploitation de ce poursuivant particulier ; elle ne prouve pas qu’un leader réel acceptera de rester aussi longtemps au bord d’un spawn adverse. Les34/36 contre les deux modèles ne doivent pas être présentés comme34/36 contre des comportements de même qualité que hello.

## Condition hostile proposée avant toute nouvelle variante

Un rapprochement seul doit rester une alerte courte et limitée, pas une preuve permettant d’abandonner indéfiniment l’objectif. Une activation persistante devrait demander une information effectivement observable :

- un contrôle hostile reçu ou observé sur un allié visible ;
- une perte de PV avec un ennemi à portée qui ne s’explique pas par les attaques maximales des camps actifs visibles ;
- ou une poursuite confirmée après notre changement de direction, lorsque l’ennemi continue à ajuster son trajet vers notre nouvelle position et s’éloigne de son propre objectif de camp/spawn.

La troisième condition demande de mémoriser au moins un changement de cap ; deux ou trois simples diminutions de distance ne suffisent pas, car le transit vers un camp peut produire la même série. Les délais exacts restent à déterminer par ablation ; aucun nombre magique n’est recommandé sur ces seuls cas. Les preuves de dégâts doivent être calculées à partir d’un snapshot unique des camps actifs, jamais avec des requêtes répétées pour chaque case voisine.

La prudence doit aussi s’arrêter lorsque l’ennemi s’éloigne, cesse de fermer la distance ou part récupérer ; la mémoire de rapprochement ne doit pas prolonger artificiellement une retraite déjà terminée. Une destination de dépôt sûre doit conserver sa valeur lorsque le porteur est intact et qu’aucune attaque n’a été observée.

Mesure à ajouter avant de comparer un correctif : tours d’évitement sans dégâts ni contrôle hostile, temps porté avant dépôt, captures abandonnées pendant ces épisodes, et durée pendant laquelle un poursuivant est attiré au spawn. Cela distinguera une survie rentable d’un simple abandon des ressources. Aucun correctif codé à ce stade.
