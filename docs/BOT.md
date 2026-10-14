# Bot Hidden Wolves

Notre bot est une implémentation C++ spécifique à Battlecode UK 2026a. Les starters officiels restent intacts. Les variantes wolves-* sont des expériences locales avec notre code, jamais le code privé des équipes adverses.

## Décisions

- Draft : Cassi & Issac, Stellar, Tavi, Varg, Ryth, avec priorité à Varg sur les petits pools de camps regroupés et peu dangereux. Les caractéristiques utilisées sont publiques, sans lecture de l'état caché adverse.
- Farm : classement des camps par récompense, temps de trajet, temps de combat estimé, retour à un autel, danger et réservations des alliés. Les membres déjà morts cessent d'être des objectifs d'attaque. Les groupes sont capturés après leur nettoyage.
- Coordination : un octet de mémoire partagée par champion effectif pour annoncer son objectif ; une réservation d'un champion mort est ignorée. Les réservations sont libérées au retour vers un autel ou à la mort.
- Combat : cibles achevables, attaques de zone de Varg, choix entre dégâts, contrôle, bouclier et reset ; un reset vient après une attaque. Respect du conflit marche/attaque des champions à distance.
- Navigation : distances sur le terrain public, vérification de l'occupation pour chaque pas, recalcul après la révélation d'un obstacle, dash droit de deux cases lorsque permis. Réserve de carburant avant les calculs/actions coûteux.
- Dépôts : retour à partir de 24 gemmes, en situation dangereuse ou avec peu de santé ; petits sacs déposés près d'un autel ; retour immédiat si le sac peut porter l'équipe à 1000. Le trajet vers le dépôt doit aussi gérer les embouteillages.
- Achats : comparaison de trois profils (référence Power/Monster, Jungle puis Durability, Power puis Durability puis Jungle). La sélection par caractéristiques de carte est une première politique empirique ; elle exige encore des matchs contre les vrais adversaires.
- Récupération : bouclier/repli, sortie de la zone des monstres blessés, recall puis attente de soin sur le spawn. Achats possibles pendant la mort, et sur le terrain pour Tavi.

## Ce que les tests établissent

Les parties complètes sur les neuf cartes, en A et B, vérifient les décisions de bout en bout. `scripts/benchmark.py` conserve scores, durée, morts, conversion collecte→dépôt, sacs restants, erreurs moteur et exceptions interceptées. Un compteur de fautes moteur nul ne suffit pas : les logs doivent aussi être contrôlés.

Les sources et cartes sont identifiées par SHA-256. Les nouvelles exécutions archivent aussi les sources utilisées dans leur dossier local, pour éviter de comparer une version modifiée sous le même nom.

Une victoire à la limite de 2000 tours doit être distinguée d'une course achevée à 1000. Deux bots arrêtés à 0:0 donnent artificiellement une victoire à B : ce cas est signalé par `stalled`. Répéter un match déterministe ne crée pas de nouvelles observations indépendantes.

## Limites actuelles

Les choix de draft et d'achats sont testés sur le pool officiel disponible ; ils ne sont pas une preuve de généralisation à des cartes inédites. Les variantes locales servent à détecter les régressions et comparer les décisions, sans reproduire le niveau ou les algorithmes privés des équipes classées. Les replays observés décrivent des versions datées.

La gestion des autels verrouillés, les passages étroits, le soin de Willow, l'utilisation stratégique des téléportations et la coordination fine des combats restent des axes à approfondir. La victoire au concours n'est pas démontrée par un score contre le starter.

Lire [l'analyse causale des adversaires](research/ADVERSAIRES-2026A.md) pour distinguer faits observés et hypothèses expérimentales.
