# Revue de l'escorte locale et du rappel — 15 octobre 2026

Lecture seule des candidats. La release serveur v2 reste inchangée et ses résultats réels restent **0/30**. Aucun résultat de laboratoire ci-dessous ne prouve une supériorité sur les équipes du classement.

## Effet mesuré de l'escorte

`wolves-escort-v4` part de `wolves-role-invest-v4` et ajoute uniquement le renfort temporaire d'Issac au groupe de Varg. Issac doit voir Varg vivant à au plus quatre cases du groupe, se trouver à douze cases du groupe et voir un membre de ce groupe encore vivant. Il rejoint ensuite la tâche commune lorsque la récompense devient disponible.

- Source escort : `41ec110178ae66050592b4310b3914da3e95c5ee83e716add95d52169eeebd6b`.
- WASM escort : `d0123dc4cd149065ed1c5931847b67ccfe542a679e6f95f244df5b6896abc2d9`.
- Source investissement de référence : `ba9931ba81eaa76876bda13118eba02a7fef6773b1fee674c043f220e88f14da`.
- Matrices appariées rows : investissement `20261015T055449888133Z`, escorte `20261015T081440998637Z`.

| Adversaire et côté du candidat | Investissement v4 : fin / morts | Escorte : fin / morts |
| --- | ---: | ---: |
| V2, A | 430 / 0 | 423 / 0 |
| V2, B | 444 / 0 | 437 / 0 |
| Deux proxies et starter, A | 430 / 0 | 423 / 0 |
| Deux proxies et starter, B | 444 / 0 | 437 / 0 |
| Meta, A | 459 / 2 | 460 / 2 |
| Meta, B | 541 / 6 | 541 / 6 |
| Leader, A | 485 / 5 | 488 / 4 |
| Leader, B | 517 / 3 | 580 / 6 |

Les sept tours gagnés dans les parties simples représentent environ 1,6 %. Ce n'est pas une accélération de l'ouverture : côté A, les douze premières captures sont exactement identiques jusqu'au tour 297 ; côté B, les dix premières le sont jusqu'au 269. L'escorte A termine avec seize captures et 1056 gemmes collectées/déposées, contre dix-sept captures et 1122 collectées pour l'investissement, dont 66 encore portées. Le gain vient donc surtout de la conversion plus rapide de la seizième récompense. L'or total gagné/dépensé par Varg à la fin est identique.

La confrontation directe donne une victoire de chaque côté : escorte A gagne 1056:990 au tour 423 ; escorte B perd 990:1056 au tour 430, avant sa livraison attendue au tour 437. Contre leader B, le candidat reste gagnant mais termine 63 tours plus tard, avec trois morts supplémentaires et une conversion 0,80 au lieu de 0,842. Ces observations ne justifient pas l'ajout de l'escorte au candidat combiné.

Les quatorze matchs escort ont zéro faute moteur et zéro exception interceptée des deux équipes. Le décodage officiel des quatorze replays observe zéro `FuelExhausted` et zéro `Turn rollover`, des deux côtés. Les fichiers JSON décodés se trouvent dans `work/escort-v4-review/` du workspace parent. La matrice contient les empreintes et indique `inputs_stable: true`.

## Revue des états légaux

La revue ne trouve pas d'appel SDK manifestement illégal introduit par l'escorte ou l'investissement :

- Les champions morts et les canaux de rappel, dépôt ou téléportation sont traités avant l'affectation d'escorte. La santé et la position de Varg ne sont lues qu'après `is_alive()` et `is_visible()`.
- Le propriétaire d'une capture conserve sa priorité avant l'escorte. Issac abandonne la fonction de renfort lorsque le groupe n'est plus vivant ; il ne reçoit pas un second propriétaire via un nouvel octet partagé.
- L'investissement exige un sac vide, l'absence d'ennemi visible et la proximité d'un autel. Il libère la réservation de capture avant de rappeler. Un camp endommagé dangereux à portée trois empêche ce rappel. La condition correspond à une proximité d'autel et non à une preuve historique de dépôt : cette nuance n'est pas un défaut SDK.

La version combinée `wolves-combined-v5` ajoute l'esquive à l'investissement, sans l'escorte. Son empreinte est `7d5ad71e039274f31fdc9c7b110324f679dc7d27d6ba42aeb79ecd7525d7df6e`. Les canaux et les morts y sont également traités avant l'esquive. Les positions et capacités adverses proviennent de la vision ; le bouclier est testé prêt et le mouvement est choisi sur une case voisine libre. Aucun défaut légal évident n'est établi.

Deux limites restent stratégiques : l'esquive précède le dépôt et peut donc retarder une livraison gagnante ; un capturateur qui esquive peut conserver sa réservation. La mémoire de poursuite conserve trois tours d'approche sans tenir compte d'un désengagement ultérieur. Ces limites doivent être jugées par les rencontres et les trajectoires, pas par la seule absence d'exceptions. Le contrôle à poursuite bornée est documenté dans `LEASHED-BURST-V5-2026-10-15.md`.
