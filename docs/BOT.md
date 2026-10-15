# Bot Hidden Wolves

**Les versions v1 et v2 ont chacune perdu leurs 30 défis serveur contre hello, Mite et Univardisty of Shingtonwash.** Les performances locales antérieures ne démontraient donc pas le niveau des véritables équipes. [Les replays serveur](research/SERVEUR-V1.md) documentent les retards de capture, la dispersion et les pertes en combat.

La référence soumise est le commit `a43dd761908a71514731fff2e00e9576b7d20dcc` ; ce document décrit ses mécanismes et les pistes de correction, sans attribuer les résultats à des changements ultérieurs. Notre bot est en C++ spécifique à Battlecode UK 2026a. Les starters officiels restent intacts. Les variantes wolves-* sont nos expériences locales, jamais le code privé des équipes adverses.

## Bot principal v2

Le dossier `bots/hidden-wolves` contient désormais exactement le candidat `wolves-coalition-endgame-v2`, source `3e4f02a8…`. L'ancienne version soumise est conservée dans `bots/wolves-release-v1`. Le draft, la micro et le profil d'achats restent ceux de v1 ; les changements concernent l'affectation durable des camps denses, le capturateur unique, les rotations avec attente locale et l'utilité des récompenses en fin de partie.

[RELEASE-V2.md](research/RELEASE-V2.md) donne l'identité du ZIP et la validation. [COALITION-V2](research/COALITION-V2-2026-10-15.md) explique les huit octets et les conditions d'activation ; [ENDGAME-V2](research/COALITION-ENDGAME-V2-2026-10-15.md) documente la correction finale. La [validation serveur v2](research/SERVEUR-V2.md) établit une ouverture et un score meilleurs sur rows, sans victoire. Les limites de combat et la couverture des camps restent déterminantes.

## Décisions de la référence v1

- Draft : Cassi & Issac, Stellar, Tavi, Varg, Ryth, avec priorité à Varg sur les petits pools de camps regroupés et peu dangereux. Les caractéristiques utilisées sont publiques, sans lecture de l'état caché adverse.
- Farm : classement des camps par récompense, temps de trajet, temps de combat estimé, retour à un autel, danger et réservations des alliés. Les membres déjà morts cessent d'être des objectifs d'attaque. Les groupes sont capturés après leur nettoyage.
- Coordination : un octet de mémoire partagée par champion effectif pour annoncer son objectif ; une réservation d'un champion mort est ignorée. Les réservations sont libérées au retour vers un autel ou à la mort.
- Combat : cibles achevables, attaques de zone de Varg, choix entre dégâts, contrôle, bouclier et reset ; un reset vient après une attaque. Respect du conflit marche/attaque des champions à distance.
- Navigation : distances sur le terrain public, vérification de l'occupation pour chaque pas, recalcul après la révélation d'un obstacle, dash droit de deux cases lorsque permis. Réserve de carburant avant les calculs/actions coûteux.
- Dépôts : retour à partir de 24 gemmes, en situation dangereuse ou avec peu de santé ; petits sacs déposés près d'un autel ; retour immédiat si le sac peut porter l'équipe à 1000. Le trajet vers le dépôt doit aussi gérer les embouteillages.
- Achats : comparaison de trois profils (référence Power/Monster, Jungle puis Durability, Power puis Durability puis Jungle). La sélection par caractéristiques de carte est une première politique empirique ; elle exige encore des matchs contre les vrais adversaires.
- Récupération : bouclier/repli, sortie de la zone des monstres blessés, recall puis attente de soin sur le spawn. Achats possibles pendant la mort, et sur le terrain pour Tavi.

## Des observations réelles aux hypothèses de correction

| Observation du replay v1 | Correctif à évaluer | Preuve encore nécessaire |
| --- | --- | --- |
| Rows contre Univardisty : première capture 135 contre 31 ; Cassi, Issac et Stellar attaquent séparément ; Tavi/Varg atteignent la zone ennemie sans farm précoce. | Affecter une puissance suffisante à un groupe proche et limiter les réservations qui envoient les derniers champions trop loin. | Première capture plus rapide, contribution effective de tous les farmers, débit accru et maintien du gain en partie complète. |
| Expanse contre Univardisty : aucune mort, mais 16 captures contre 23 et 724 gemmes acquises contre 1064. | Réduire trajets, attente et coût d'affectation ; comparer coopération et dispersion selon le groupe. | Captures et score par tour supérieurs à version/draft constantes ; confirmation contre l'équipe réelle. |
| Collision contre Univardisty : 20 morts de corps contre zéro et 196 des 218 gemmes acquises perdues. | Évaluer les sorts adverses, le contrôle, la proximité des alliés et le risque du porteur avant de poursuivre un camp ou un combat. | Moins de morts et pertes sans abandonner trop de collecte ; vérifier plusieurs adversaires et cartes. |
| Corners contre Univardisty : 21 morts de corps contre zéro ; le premier combat décisif se déroule dès les tours 23–44. | Tester une ouverture plus sûre, un ordre d'action coordonné et un repli compatible avec la portée des sorts. | Rejouer la séquence initiale et vérifier ensuite la course entière ; une simple survie sans capture ne suffit pas. |

Ces mécanismes sont des hypothèses expérimentales, pas des corrections déjà prouvées. La composition n'isole pas les effets des trajets, achats, priorités et sorts. Les morts de Cassi/Issac comptent deux corps pour un événement lié.

## Ce que les tests locaux établissaient

Les parties complètes sur les neuf cartes, en A et B, vérifient l'exécution de bout en bout face aux références choisies. La série locale de 72 matchs de la v1 avait gagné 69 fois ; le résultat serveur de 0/30 révèle la couverture insuffisante de ces adversaires. `scripts/benchmark.py` conserve scores, durée, morts, conversion collecte→dépôt, sacs restants, erreurs moteur et exceptions interceptées. Un compteur de fautes moteur nul ne suffit pas : les logs doivent aussi être contrôlés.

Les sources et cartes sont identifiées par SHA-256. Les nouvelles exécutions archivent aussi les sources utilisées dans leur dossier local, pour éviter de comparer une version modifiée sous le même nom.

Une victoire à la limite de 2000 tours doit être distinguée d'une course achevée à 1000. Deux bots arrêtés à 0:0 donnent artificiellement une victoire à B : ce cas est signalé par `stalled`. Répéter un match déterministe ne crée pas de nouvelles observations indépendantes.

## Limites et validation suivante

Les choix de draft et d'achats sont testés sur le pool officiel disponible ; ils ne prouvent pas une généralisation à des cartes inédites. Les variantes locales détectent des régressions et comparent des décisions ; elles ne reproduisent pas le niveau ou les algorithmes privés des équipes classées. Les replays concernent des versions datées et les 30 défis v1 ne couvrent que notre côté A. Les trois replays collision répétés ne sont pas des observations indépendantes.

La gestion des autels verrouillés, les passages étroits, le soin de Willow, l'utilisation stratégique des téléportations et la coordination fine des combats restent des axes à approfondir. La victoire au concours n'est pas démontrée par un score contre le starter.

Lire [l'analyse causale des adversaires](research/ADVERSAIRES-2026A.md) pour distinguer faits observés et hypothèses expérimentales.
