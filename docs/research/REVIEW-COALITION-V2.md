# Revue de coalition v2 — 15 octobre 2026

Revue en lecture seule des sources de `wolves-coalition-stable-v2`, également identiques à `wolves-coalition-v2` au moment de la revue. SHA256 des sources : `62bc8d91abecd0681d0f97c677b950931350c5a4fb0a3b8ab432e3fa74c02723`. Aucun fichier de bot n’a été modifié.

La matrice `20261015T035306600553Z` contient 54 matchs complets : 33 victoires, dont 11/18 contre v1 et 22/36 contre les deux adversaires coordonnés, contre 20/36 pour v1 dans le contrôle frais. Aucun défaut moteur, aucune exception interceptée et aucun score nul des deux côtés à 2000 tours n’ont été signalés. Cela ne mesure pas directement les suspensions par manque de fuel.

## Finding vérifié

### [P2] Réévaluer une tâche de combat devenue trop coûteuse après les rappels ou décès

Source : `bots/wolves-coalition-stable-v2/src/bot.cpp`, `coalition_task()` lignes 119–164, particulièrement la conservation de la tâche vivante aux lignes 129–133 et l’expiration fixe de 180 tours à la ligne 157. L’estimation de DPS collectif est construite dans `select_camp()`, mais cette sélection n’est plus appelée pendant que le groupe courant reste vivant. Les morts, rappels et retours d’achat peuvent donc réduire fortement les moyens réellement présents sans invalider la tâche.

Trajectoire vérifiée, coalition côté B contre v1 sur **rows**, dans la matrice ci-dessus :

- Dernière capture avant le trou : groupe 3 au tour 458 ; dépôt suivant au 485, portant le score à **990**.
- La coalition attaque ensuite les deux **monolithes** centraux : camp 18, 5007 dégâts entre les tours 499 et 619 ; camp 19, 14971 dégâts entre 499 et 628. Les deux petits groupes de gemmes associés, camps 20 et 21, sont détruits. Aucune récompense centrale n’est capturée.
- Cassi et Issac meurent ensemble au 552 ; Varg meurt au 569. Stellar et Tavi repartent se soigner/rappeler puis reviennent : au 580, Stellar a 250 PV et rappelle ; au 630, Stellar a encore 250 PV et rappelle, tandis que Tavi a 150 PV et rappelle.
- L’équipe revient enfin aux loups : premiers dégâts aux tours 644–651, capture du groupe 1 au 657, dépôt gagnant au 675. Le trou entre captures est de **199 tours**, sans perte de gemmes sur les quatre morts de l’équipe.

La capture finale du groupe 1 n’excluait donc pas un détour raté par les monolithes : les événements de dégâts le démontrent. L’alignement temporel avec le TTL de 180 tours est compatible avec son déclenchement, mais le contenu des huit octets partagés n’est pas exposé par cet export ; le TTL exact n’est pas prétendu observé.

Effet : une tâche choisie avec un effectif optimiste peut maintenir des survivants dans une boucle attaque–rappel pendant que quelques gemmes suffiraient à finir. Corriger par une nouvelle évaluation de faisabilité/progrès lorsque l’effectif disponible ou les PV changent sensiblement, et par une priorité aux récompenses qui terminent la partie. Éviter de simplement raccourcir arbitrairement le TTL : l’hypothèse mérite une ablation et la même grille de contrôle.

Données décodées avec le visualiseur officiel installé, sans réimplémentation du format : `replays/review-coalition/rows-v1-B/`. Le JSON conserve chaque événement de dégâts, décès, capture, dépôt et les positions/canaux par round ; sa provenance contient les SHA du replay et du décodeur.

## Protocole et états examinés

Aucune corruption ou impasse nouvelle du protocole n’a été démontrée. En mode coalition, le byte 0 décrit la tâche commune et les bytes 1–6 les captures individuelles ; le dernier byte est libre. Le mode est déterminé à partir des mêmes informations statiques publiques pour tous les champions et il n’est activé qu’avec six corps alliés au maximum. Les groupes sont encodés comme index + 1, zéro signifiant absence, avec vérification de la limite 254 et validation des indices lus.

Les captures d’un propriétaire mort sont nettoyées, et les chemins vers la banque ou la retraite libèrent sa réservation. Les canaux actifs sont ignorés dans l’élection d’un capturateur. Le groupe qui respawn met à jour le délai et le cache de morts ; les travailleurs attendent hors de ses cases de spawn pour ne pas empêcher son retour. Le capturateur libère sa réservation quand il observe le groupe en respawn ou vivant.

Une réservation hors de vision n’a pas d’expiration propre ; elle persiste jusqu’au retour en vision, au décès, à la banque ou à la retraite. C’est une limite de reprise identifiée par lecture, pas une impasse reproduite dans cette matrice. De même, le capturateur est choisi par distance géométrique, sans preuve actuelle de destination inaccessible. Ces points ne sont pas comptés comme findings vérifiés.

Le retrait garde les requêtes répétées aux camps déjà présentes dans v1. Le cache isolé de `wolves-retreat-exp` est un correctif candidat séparé ; les matrices actuelles sans exception ne prouvent pas que ce chemin ne peut jamais épuiser son fuel. Ne pas le fusionner silencieusement à une source figée : comparer sa version binaire et refaire la validation après toute modification.

## Conclusion

Pas de blocage de sûreté nouveau reproduit sur les octets partagés ou le cycle de capture/respawn. Une faiblesse réelle de planification durable est documentée sur rows ; elle explique la pause de 199 tours et justifie une expérience ciblée. Les pertes contre les groupes PvP sur interlock et certaines autres cartes restent présentes et ne sont pas résolues par ce protocole. La validation locale soutient un nouvel essai serveur mesuré, pas une affirmation de supériorité sur les leaders.

## Addendum : revue du correctif endgame

Source examinée en lecture seule : `wolves-coalition-endgame-v2`, SHA256 `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`, dérivée de stable `62bc8d91…`. Le delta limite la valeur des gemmes d’un camp aux gemmes encore nécessaires pour gagner et ignore sa valeur en or lorsqu’il reste au plus 100 gemmes. Il ne modifie ni le protocole, ni les canaux, ni le draft, ni les routes, ni la durée de vie de la tâche commune.

Le correctif résout **la trajectoire rows côté B contre v1** qui démontrait le finding : dans la matrice ciblée `20261015T035739876663Z`, les captures restent identiques jusqu’au tour458, puis une capture de loups survient au484 au lieu de657 ; le dépôt gagnant arrive au502 au lieu de675. Aucun dégât aux monolithes n’est observé. L’équipe n’a plus qu’une mort (Tavi102), toujours sans gemme perdue, au lieu des quatre morts précédentes. Analyse officielle enregistrée dans `replays/review-coalition/endgame-rows-v1-B/`.

La matrice ciblée rows compte15/16 victoires sans exception et des entrées stables. Elle valide ce scénario, pas la supériorité générale du candidat. La matrice globale `20261015T052713314712Z` était encore en cours au moment de cette revue ; son statut `inputs_stable:false` ne constituait pas encore une validation achevée et aucun résultat partiel n’est retenu comme matrice finale.

Limite résiduelle par lecture : une tâche déjà attribuée n’est toujours pas réévaluée immédiatement lorsque les autres porteurs déposent, ou lorsque l’effectif disponible change. Le correctif améliore le choix à sa prochaine exécution ; il n’annule pas une ancienne tâche devenue peu rentable. Aucun second cas défavorable propre au correctif n’a été reproduit pendant cette revue. Aucun nouveau finding de protocole ou de légalité bloquant n’a été constaté. Promotion subordonnée à une matrice finale complète et figée, puis à des matchs serveur mesurés.
