# Candidate v3 — neuf cartes, 15 octobre 2026

La candidate locale est `bots/wolves-candidate-v3-final`. Le ZIP `hidden-wolves-2026a-v3.zip` n'est pas envoyé. La v2 reste active sur le serveur avec ses 30 défaites contre hello, Mite et Univardisty. Ce document décrit des résultats de laboratoire, pas des victoires contre ces équipes.

## Résultat commun

Le moteur officiel termine 90 parties du candidat, neuf cartes et deux côtés : 66 victoires, zéro faute moteur et zéro exception interceptée. Sur les 72 parties contre les quatre mêmes contrôles figés, le résultat passe de 38 victoires pour v2 à 52 pour la candidate. Les 18 autres parties opposent la candidate à v2 : 14 victoires.

| Carte | V2 /8 | Candidate /8 | Comportement sélectionné |
| --- | ---: | ---: | --- |
| Collision | 3 | 4 | Déposer dès la première récompense |
| Corners | 2 | 7 | Cinq contrôleurs, objectifs centraux et priorité au combat à portée de sort |
| Elkring | 4 | 5 | Déposer sans attendre un deuxième petit camp |
| Expanse | 8 | 8 | Dépôts fréquents ; victoire déjà maximale dans ces contrôles |
| Interlock | 0 | 2 | Convertir rapidement les premières 22 gemmes |
| Lanes | 4 | 7 | Évaluer toute la liste d'objectifs après le premier tour |
| Monolith | 4 | 5 | Borner le temps de clear par le plus gros membre et mettre les lectures de combat en cache |
| Packs | 7 | 7 | Politique v2 conservée ; les adaptations essayées régressaient |
| Rows | 6 | 7 | Trois packs exploités, Varg dédié, investissement après livraison |
| **Total** | **38** | **52** | Quatre contrôles × deux côtés × neuf cartes |

Sept cartes gagnent des victoires et deux restent stables. Cela ne signifie pas qu'aucune configuration individuelle ne régresse : 18 victoires nouvelles compensent 4 victoires perdues. Le tableau apparié complet est conservé dans le rapport comparatif. Les contrôles sont nos programmes locaux ; ils n'ont pas le code privé des leaders. Ces mêmes situations ont servi au développement et ne sont pas un échantillon indépendant permettant de prévoir un pourcentage de victoire serveur.

## Une stratégie stable par partie

La classification utilise uniquement les ressources et autels publics. Elle est calculée pendant le draft et transmise aux champions dans quatre octets de `draft_memory`, distincts des huit octets de coordination en partie. Un champion construit une seule politique, qu'il garde pendant toute la partie : les protocoles partagés de politiques différentes ne se mélangent pas.

Les six modules de `src/policies` proviennent des expériences figées : `bank` de early-bank-v10, `dense` de production-v5, `hub` de hub-v9, `wide` de allocator-v11, `dominant` de dominant-efficient-v13 et `baseline` de la v2. Leurs seules adaptations d'intégration sont les noms de classe, les includes et la phase de diagnostic commune. La revue vérifie cette identité.

La priorité de classification est hub de gemmes proche d'un autel, majorité de groupes dangereux d'au moins trois membres, nombreux autels, autels rares ou carte étendue, membre dominant dans un grand groupe, puis politique de référence. Aucun nom de carte, identifiant de match ou position adverse future n'est utilisé. La table ci-dessus décrit les neuf cartes officielles actuelles, pas une garantie sur toute carte future.

Les essais de poursuite, d'escorte, de regroupement permanent et de paires fixes qui ne tenaient pas leurs gains sont écartés. Le contrôle de combat à poursuite bornée évite de retenir une victoire provoquée seulement par un adversaire qui reste bloqué devant notre spawn.

## Identité et vérification

- Sources SHA256 : `67373432e5ee20ba9f486ee84d76bb4e81c42a15236417f3aa9700a0bfdeece7`.
- WASM testé SHA256 : `fcd0c2e68f09b0eaafae8493a48abab969c16ad731ec5d5f205a79aca01ca20c`.
- ZIP SHA256 : `2a3b9f21b20ccc64fbe7495cd99d149ee550119768e03cbaa8f9e5e093845ead` ; 67 036 octets, 20 fichiers source.
- Matrice finale : `20261015T090823227884Z`, entrées figées et contrôles sans faute ni exception.
- La reconstruction complète depuis un build vide reproduit exactement le WASM testé.
- Chaque fichier du ZIP est comparé octet pour octet aux sources de la matrice.

Le manifeste `release-v3.json` conserve ces empreintes. Le décodage officiel des 90 replays relève zéro `FuelExhausted` explicite, mais 11 événements `Turn rollover` du candidat, tous sur monolith. Les huit autres cartes n'en ont aucun. La revue de budget est archivée dans `benchmarks/20261015T090823227884Z-official-budget.json` ; absence d'exception ne signifie pas absence de reprise de frame. Le bot conserve des faiblesses contre les contrôles les plus agressifs, notamment interlock, elkring et certaines rencontres de monolith/corners.

## Validation externe suivante

Le bundle est prêt pour un envoi identifié sur Hidden Wolves ESILV et des défis contre les mêmes versions de hello, Mite et Univardisty, suivis de la lecture des replays. Le site transmet les sources et active immédiatement le bot classé lors de l'envoi. Aucune soumission v3 ni résultat officiel v3 n'est affirmé avant cet envoi.
