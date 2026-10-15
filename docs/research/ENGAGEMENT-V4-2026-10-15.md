# Engagement v4 — 15 octobre 2026

## Pourquoi les échanges sont perdus sur les vrais replays

Ces séquences ont été lues dans les replays officiels avec le décodeur installé, y compris la vision du champion concerné. Elles établissent des comportements et leurs conséquences ; elles ne donnent pas accès au code privé des équipes. Les replays contre nous sont dans `outputs/battlecode-server-v2/analysis/validated` ; les rencontres hello–Univardisty dans `outputs/battlecode-top-scouting-v4/analysis/validated`, sous le dossier parent `je-x20`.

1. **Nous contre hello, corners, tours20–27.** Cassi reste à `(31,33)` et inflige30 dégâts à un groupe de gemmes aux tours20,21,22,23 et25. Ren adverse est visible à trois cases dès le tour20 ; les autres adversaires se rapprochent ensuite jusqu’à leur portée de sort. Cassi prend un stun de Prism au25, passe de680 à420 PV et reste immobilisée ; Issac, déjà à35 PV, meurt au27 et entraîne Cassi. Les gemmes n’ont rien rapporté. Il faut prendre la décision de déplacement avant de consommer l’attaque d’un champion à distance, et avant le seuil tardif de retrait fondé sur les attaques de base.

2. **Nous contre Mite, corners, tours20–26.** Stellar tient `(33,33)` sans se déplacer. Trois puis quatre ennemis sont déjà visibles à six–huit cases et arrivent groupés. Stellar passe de750 à610 PV après un sort au22 ; au25 il reçoit un stun de Tavi et tombe à290 PV, puis meurt au26. La menace à quatre cases et l’approche du groupe sont observables avant que les attaques de base ne suffisent à déclencher la retraite.

3. **Nous contre hello, collision, tours41–49.** Tavi transporte22 gemmes avec210 PV. Il avance vers l’autel de `(20,13)` jusqu’à `(24,17)`. Issac adverse est visible au43 à sept cases et se rapproche à quatre cases au45 ; notre recul commence au46 après un premier dégât. Issac continue la poursuite et Tavi meurt au49 avec ses22 gemmes. La décision de banque ignore la poursuite visible en cours.

## Pourquoi hello bat aussi Univardisty

Sur corners, Univardisty capture dès22, hello seulement64, mais hello gagne1008:152 avec21 kills contre8 et20 captures contre12. Au tour20, les cinq champions hello sont regroupés autour de `(31..33,32..35)` ; Stellar, Ryth et Tavi d’Univardisty forment son front, tandis que Willow et Ren sont encore autour de `(53,34)` et `(60,41)`. Le front n’a donc pas immédiatement le soutien du soigneur.

- **Stellar d’Univardisty, tours23–28 :** Ryth inflige100 et stun au23 ; Ren inflige125 et Tavi220 au25 en prolongeant le contrôle sur la même cible ; Ryth ajoute deux attaques de50 au26, puis Ryth/Ren continuent. Stellar meurt au28. Le replay établit une concentration effective des contrôles et dégâts, sans prouver le mécanisme interne de choix de cible.
- **Willow, tours32–36 :** arrivée après la première mort, elle reçoit l’AoE140 de Stellar et le contrôle100 de Ryth au32, puis le contrôle220 de Tavi au33. Les attaques de base continuent aux34–35, et Prism termine au36. Le soin ne compense pas une arrivée exposée dans une chaîne de contrôles.
- **Collision, tours111–120 :** Stellar hello retire200 PV au Ren adverse au111 ; son AoE140 touche Ren et Stellar ensemble au113 ; Cassi termine Ren au115. Issac poursuit Stellar aux117–120, soutenu par un autre sort200 de Stellar hello au119. La proximité des deux cibles adverses permet à une même AoE de contribuer aux deux éliminations.

Univardisty conserve par ailleurs beaucoup de gemmes sans les convertir sur corners : 276 encore portées à la fin, 276 perdues sur les morts. Des porteurs de48,24,168 et36 gemmes meurent aux tours252,510,521 et595. L’avance de farm initiale ne suffit pas lorsque le dépôt et les engagements perdent ces récompenses.

## Prototype isolé

`bots/wolves-engagement-v4` part exactement de v2 gelée (`3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`). Les fichiers principaux de v2 ne sont pas modifiés. Le draft, les objets, le score des camps et les huit octets partagés ne changent pas.

La différence est une décision locale avant le farm ou la banque. Elle mémorise la dernière position **visible** de chaque ennemi et reconnaît pendant trois tours un rapprochement vers la position précédente de notre champion. Une zone conservatrice est calculée à partir des portées d’attaque, de sort et de dash publiques de cet ennemi. Elle ne prétend pas connaître un cooldown prêt : elle ne le consulte pas.

S’il existe un poursuivant observé et soit plusieurs menaces proches, soit des gemmes portées, soit moins de65% de PV, le bot choisit une case voisine moins exposée. Un bouclier disponible peut protéger ce déplacement. La comparaison des cases n’interroge aucun ennemi ni camp dans sa boucle : elle utilise le snapshot et le masque d’occupation. La vision d’un champion hors de vue n’est pas interrogée.

## Ablation et validation

| Variante / grille collision-corners-lanes | Caster /6 | Sustain /6 | v2 /6 | Exceptions |
| --- | ---: | ---: | ---: | ---: |
| Évitement sans historique de poursuite, `20261015T081242994186Z` | 5 | 6 | 2 | 0 |
| Avec poursuite observée, `20261015T081508553560Z` | 6 | 6 | 1 | 0 |

La matrice complète neuf cartes × deux côtés × trois adversaires, `20261015T081532539384Z`, valide des entrées figées et54 résultats :

| Candidat | Caster /18 | Sustain /18 | Total forts /36 | Face à v2 /18 |
| --- | ---: | ---: | ---: | ---: |
| v2 gelée, contrôle `20261015T052713314712Z` | 12 | 10 | 22 | — |
| Engagement v4 | 16 | 18 | **34** | 5 |

Contre les deux modèles forts, les morts passent de1199 à807 et la conversion de27692/36742 (75,4%) à36196/43480 (83,2%). Les deux défaites restantes sont elkring côtéB756:1008 et interlock côtéB254:1012. L’évitement cède des objectifs aux adversaires qui cultivent sans poursuivre : v4 perd13/18 contre v2. Cette limite est explicite ; le gain de34/36 concerne nos modèles de coordination, pas les leaders réels.

Aucune exception interceptée ni faute moteur dans les54 matchs. L’inspection officielle de cinq parties (`replays/review-engagement-v4/`) relève zéro `FuelExhausted`, mais **un `Turn rollover` d’Issac au tour718** sur corners côtéA contre caster ; aucune assertion d’absence globale de suspension n’est donc faite. Les quatre autres parties inspectées n’en ont aucun.

Source figée : `816481b716b6fc8f14c26d18200cdb2e0ff271b10aa2d53925a79137e9f84896`. Module soumis à la matrice : `83b40a913df567806fa3a3c365c3cf32ea42268554fb2e1587eab9583169a223`. La matrice contient les SHA des sources, modules, SDK et CMake, ainsi que les snapshots. Pas de fusion et pas d’upload réalisés par cette expérience.
