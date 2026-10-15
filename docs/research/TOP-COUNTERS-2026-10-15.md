# Contres vérifiés et limites du laboratoire — 15 octobre 2026

La release serveur reste v2. Ses 30 rencontres officielles contre hello, Mite et Univardisty sont toutes perdues. Aucun des prototypes ci-dessous n'a été envoyé. Une victoire contre nos programmes de laboratoire ne constitue pas une victoire contre ces équipes, dont les sources sont privées.

## Les leaders se battent différemment selon la carte

Les cinq replays publics de [hello contre Univardisty](https://2026a.battlecode.co.uk/game/visualiser/01bf313a-f6bb-4db0-ae75-82efffa63035) ont été téléchargés par le navigateur puis décodés hors ligne avec le visualiseur officiel installé. La comparaison des versions de soumission avec nos anciennes rencontres n'est pas établie. Le manifeste et le résumé décodé sont archivés dans `benchmarks/top-hello-univ-*-v4.json`.

| Carte | Score hello : Univardisty | Tours | Captures | Morts |
| --- | ---: | ---: | ---: | ---: |
| Rows | 1056 : 858 | 352 | 16 : 14 | 0 : 0 |
| Corners | 1008 : 152 | 838 | 20 : 12 | 8 : 21 |
| Collision | 1010 : 692 | 760 | 48 : 26 | 3 : 8 |
| Monolith | 1004 : 740 | 460 | 31 : 26 | 3 : 3 |
| Packs | 404 : 1000 | 479 | 9 : 22 | 7 : 2 |

Sur rows, l'écart est économique : pas de mort, mais une meilleure production. Sur corners, hello concentre les contrôles sur le front isolé d'Univardisty avant l'arrivée de son soigneur. Sur packs, cette même équipe hello perd nettement la course aux captures. Une composition unique ou une imitation du dernier vainqueur ne suffit donc pas.

Les séquences exactes, avec vérification de la vision, sont dans `ENGAGEMENT-V4-2026-10-15.md`. Les conséquences à tester sont le financement des farmers, le choix de cycles de ressources courts et la présence du soutien avant d'engager.

## Améliorations et résultats trompeurs

`wolves-role-invest-v4` exploite trois packs au lieu de deux sur rows et investit l'or du Varg après son dépôt. Les victoires sans pression passent de 450/475 tours pour le rôle v3 à 430/444, sans mort. Cela reste trop lent face aux 352 tours observés pour hello. Voir `ROLE-INVEST-V4-2026-10-15.md`.

L'esquive `wolves-engagement-v4` passe de 22/36 à 34/36 contre deux anciens modèles de combat, mais ne gagne que 5/18 contre v2. L'inspection révèle deux biais : elle abandonne des ressources devant un ennemi en transit, et les modèles poursuivent jusque dans le spawn adverse. Le nouveau contrôle figé `wolves-leashed-burst-v5` arrête ces poursuites et reprend le farm. V2 gagne 9/18 contre lui ; la combinaison économie + esquive ne gagne que 8/18. Ce gain apparent n'est donc pas promu. Voir `ENGAGEMENT-V4-TRANSIT-REVIEW.md` et `LEASHED-BURST-V5-2026-10-15.md`.

La formation v5 de cinq contrôleurs gagne les huit tests corners contre v2, les deux anciens modèles et le contrôle de récolte. Son usage sur les autres cartes régresse. Le prototype hub v7 active cette formation uniquement lorsque plusieurs groupes de gemmes sans or partagent un autel proche. Ses huit confrontations ciblées contre ces mêmes contrôles sont gagnées ; les deux contre le modèle à poursuite bornée sont perdues. Le choix initial d'un groupe périphérique laisse alors le hub central à l'adversaire. Cette limite doit être corrigée avant une promotion.

## Méthode de validation

Les expériences utilisent le moteur officiel, toutes les parties sont complètes et les deux côtés sont testés. Les sources et modules sont figés pendant chaque matrice. Les JSON contiennent les SHA des sources, WASM, SDK, CMake et cartes. `scripts/check_benchmark.py` vérifie notamment les exceptions interceptées, fautes moteur et stagnations.

Les replays sont inspectés séparément pour les événements de reprise de frame : une absence d'exception ou de faute moteur ne démontre pas une absence de suspension. Le calcul des menaces de retraite a été mis en cache dans les nouveaux prototypes pour éviter de recharger les camps à chaque case voisine.

Les versions non retenues restent des expériences, sans envoi serveur. La prochaine validation externe doit porter sur un bundle testé et identifié, avec une comparaison des mêmes adversaires et des mêmes cartes.
