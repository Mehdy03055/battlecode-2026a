# Hidden Wolves v2 — release du 15 octobre 2026

**Envoyée, compilée et active ; résultat serveur : 0/30.** Le ZIP est construit depuis les sources du bot principal, identiques octet pour octet au candidat figé `wolves-coalition-endgame-v2`. La v1 soumise reste archivée dans `bots/wolves-release-v1`.

## Identité

| Élément | SHA-256 / valeur |
| --- | --- |
| Sources, méthode du benchmark | `3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd` |
| WASM compilé | `1fe1662a5db771e7886de07434892ba15ea8e43c26209453a2d97d17736be3de` |
| ZIP | `hidden-wolves-2026a-v2.zip`, 11915 octets |
| SHA-256 du ZIP | `ef1315a99a4a8ee8f54311ef5733f77eeab970121dc93fdfaec3c9605dd84fd0` |
| CLI | `cambc 2.1.6`, WASI SDK 33 |

Le ZIP contient seulement les sept fichiers `src/` attendus. Intégrité ZIP et correspondance exacte aux sources vérifiées. Une compilation sous le nom principal a produit le même SHA WASM que les matrices. Le ZIP est conservé dans `outputs/` de cette conversation, à côté du dépôt ; il n'est pas versionné.

## Ce qui change

Sur les cartes contenant suffisamment de groupes denses et abordables, les champions combattent un objectif commun durable. Un seul champion capture pendant que les autres commencent le suivant. L'estimation compare le temps d'attente d'une réapparition locale au coût d'un voyage lointain ; l'attente se fait hors des cases qui bloqueraient la réapparition.

La valeur d'une récompense est plafonnée au nombre de gemmes manquantes ; sous 100 gemmes restantes, l'or n'augmente plus l'intérêt du camp. Cela corrige le cas observé à 990 points où la formation investissait dans deux monolithes : elle gagne maintenant au 502 plutôt qu'au 675, sans dégâts aux monolithes et avec une mort contre quatre. C'est une correction de choix d'objectif ; les tâches déjà attribuées ne sont pas préemptées automatiquement.

Le draft reste celui de v1 et les cartes dispersées gardent son sélecteur solo. Les variantes soigneur, nouveaux modèles de menace, focus partagé, retour boutique et shortlist de camps n'ont pas été intégrées : leurs gains étaient fragiles, insuffisants ou accompagnés de régressions/erreurs.

## Vérification

| Matrice figée | Résultat | Fautes / exceptions de la candidate |
| --- | --- | --- |
| `20261015T052713314712Z`, 9 cartes × 2 côtés × (v1 + 2 adversaires coordonnés) | 33/54 : 11/18 v1, 12/18 caster, 10/18 sustain | 0 / 0 |
| `20261015T052747185011Z`, 9 cartes × 2 côtés × (starter + 4 anciennes références) | 85/90 | 0 / 0 |
| `20261015T035739876663Z`, rows × 2 côtés × 8 adversaires | 15/16 | 0 / 0 |

Toutes les séries sont complètes, contrôlées par `check_benchmark.py`, avec `inputs_stable:true`, SHA des sources/modules/SDK/cartes. Aucun 0:0 à 2000 tours ; toutes les victoires de la candidate atteignent 1000. Les 16 ciblés recoupent les grandes matrices ; ils ne sont pas 16 nouvelles configurations indépendantes.

Contre les deux adversaires coordonnés, la référence v1 gagne 20/36 et v2 gagne 22/36. Deux défaites deviennent des victoires, sans victoire inverse perdue. Ce sont nos propres programmes, pas les codes privés des équipes réelles. Contre les anciennes références, v1 avait 86/90 ; v2 recule d'une victoire. La série 90 contient 25 exceptions **des références**, zéro de la candidate ; ne pas présenter ce taux comme une estimation indépendante de force.

La v1 n’a gagné aucune des 30 confrontations serveur : le problème PvP demeure sur collision/corners/interlock et le débit reste inférieur aux meilleurs. Ces mesures locales soutiennent un essai ciblé et l'analyse de ses replays, sans promesse de classement.

## Analyses associées

- [Coalition et protocole](COALITION-V2-2026-10-15.md)
- [Fin de partie et ablations](COALITION-ENDGAME-V2-2026-10-15.md)
- [Revue causale](REVIEW-COALITION-V2.md)
- [Économie réelle sur expanse](ECONOMIE-SERVEUR-EXPANSE.md)
- [30 défis réels v1](SERVEUR-V1.md)

La v2 a été envoyée avec autorisation explicite sur Hidden Wolves ESILV, soumission `d44b187b-33e5-4aff-841d-93332b65e455`, depuis le commit `2468b569c107057c5e6b2a9a186f9c1e7fe504e5`. L’état Ready et la version active 2 sont vérifiés après les six défis. Elle joue les matchs classés et non classés. [Les 30 résultats réels](SERVEUR-V2.md) donnent les scores, replays et comparaisons v1/v2. Sur rows, le gain économique est confirmé ; aucune carte n’est encore gagnée contre ces leaders.
