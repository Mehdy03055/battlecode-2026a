# Comprendre Battlecode 2026a

Synthèse du manuel officiel téléchargé le 15 octobre 2026. Consulter les règles complètes et l'API pour les exceptions propres aux champions.

## Objectif

Contrôler 3 à 5 champions choisis lors de la draft. Vaincre les monstres, capturer leurs camps, puis déposer les gemmes aux autels. Les gemmes transportées ne comptent pas au score. La première équipe à déposer 1 000 gemmes gagne ; à 2 000 rounds, départage par gemmes déposées, or gagné au total, puis éliminations. En cas d'égalité complète, B gagne.

## Cycle principal

1. Choisir un camp adapté à la force et à la santé du champion.
2. Vaincre tous les monstres du groupe.
3. Occuper une case de son emplacement pendant la capture de cinq rounds. Une zone vide ou contestée réinitialise la capture ; plusieurs alliés ne l'accélèrent pas.
4. Se placer à distance de Chebyshev 1 d'un autel, puis canaliser le dépôt. Sa durée dépend du nombre de gemmes au début : `max(1, ceil(gemmes / 10))` fins de tour, avec résolution au début du tour suivant après zéro.
5. Dépenser l'or en améliorations au spawn ou pendant la mort. Repartir farmer.

## Contraintes importantes

- Marche dans huit directions, généralement une case. Ne pas demander un chemin vers un autel ou une case occupée : viser une case libre à portée.
- Corps à corps : déplacement et attaque possibles le même tour. Distance : marche et attaque normale partagent leur disponibilité ; vérifier les exceptions des capacités.
- Une seule capacité réussie par tour, avec normalement huit fins de tour de cooldown par slot.
- Chaque champion voit sa propre zone et son propre ward ; la vision des alliés n'est pas automatiquement partagée.
- Chaque champion a sa propre instance du programme. Mémoire partagée en match : 8 octets. Mémoire de draft : 1 024 octets, ensuite en lecture seule.
- Budget de calcul C++/Rust : 100 000 unités de fuel par tour. Premier tour de draft : ×10 ; premier tour de jeu : ×2. L'épuisement suspend l'exécution qui reprend au round suivant.
- La mort fait perdre les gemmes portées et entraîne une attente de 60 rounds. Le rappel prend normalement cinq fins de tour et peut être interrompu par les dégâts.
- Les monstres agissent avant les champions. Les captures se résolvent avant les canalisations. L'ordre des phases compte.
- Une destination bloquée par un ennemi caché peut retourner `false` sans consommer le déplacement ; reconsidérer la vision et essayer une autre case.

## Ce que fait notre base

Le starter sélectionne des champions, attaque, cherche des camps, rapporte les gemmes et achète des shards. `hidden-wolves` conserve ce comportement pour disposer d'une base compilable. Ce n'est pas encore un bot compétitif.

## Plan de développement proposé

1. Mesurer les performances de référence sur toutes les cartes et dans les deux positions.
2. Répartir les champions entre les camps et éviter les déplacements redondants.
3. Choisir les combats selon les dégâts attendus et le risque de perdre des gemmes.
4. Ajouter l'usage des capacités et des achats propres à chaque champion.
5. Améliorer les décisions de dépôt, rappel et contestation des autels.
6. Optimiser le cheminement et le fuel à partir des replays.

## État du site lors de la préparation

Le compte était déjà membre de Hidden Wolves ESILV. Le site demandait encore de renseigner l'éligibilité : à compléter personnellement avant les étapes compétitives. Aucune annonce n'était publiée. Les patch notes affichées étaient explicitement des exemples non actifs ; ne pas les utiliser comme changements d'équilibrage.
