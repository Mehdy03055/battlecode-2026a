# Paires v12 : ouverture collective, puis solo — 15 octobre 2026

## Résultat

Le candidat `wolves-opening-pairs-v12` termine à 5/10 : une victoire sur deux contre v2, puis quatre sur huit contre les contrôles. V2 gagnait déjà quatre de ces huit configurations. La transition corrige les grandes régressions de la coalition permanente de route v9, qui ne gagnait que deux contrôles sur huit, mais elle n'établit pas un gain global sur v2. Le candidat n'est pas retenu pour promotion et aucune mutation supplémentaire ne suit ces résultats.

La release serveur reste inchangée ; son bilan réel reste 0/30. Les adversaires ci-dessous sont des programmes de laboratoire, pas les programmes des leaders.

## Changement et protocole

Le dossier part de route v9. Les groupes admissibles ont au moins deux membres, des dégâts positifs plafonnés à 90 et au plus 6000 PV. Le nouveau comportement ne s'active que si ces groupes forment la majorité, que l'ancienne majorité exigeant trois membres n'existe pas, et que l'équipe compte au plus six corps. Les formations déjà actives dans v2 conservent leur comportement d'origine.

Jusqu'au premier dépôt de l'équipe, le bot utilise la coalition de route v9. Dès que `global_submitted_gems(ally)>0`, il revient au fonctionnement solo de v2. Le changement est déclenché par un dépôt public confirmé, sans supposer qu'un achat d'un allié hors vision est connu.

Le premier observateur écrit une seule fois les huit octets avec les anciens objectifs/réservations effacés et le marqueur 255 dans l'octet 7. Chaque champion lit ensuite ce marqueur, désactive sa coalition et remet sa cible, sa tâche observée et sa propre revendication à zéro une seule fois. Le marqueur reste intact : au plus six corps utilisent les octets 0 à 5 en solo, et l'ancien protocole de capture utilisait 1 à 6. Ce candidat ne contient aucune réservation Varg dans l'octet 7.

La transition se produit avant les branches de mort ou de canal, sans interrompre un rappel ou un dépôt déjà en cours. Les autres comportements, draft, objets, compétences, distances et poursuite sont inchangés. Aucun appel dynamique hors vision n'est ajouté. Le candidat reste figé durant les dix rencontres.

- Base route v9 : `c59563c5de51c5d52e8412505eec2edfc5b6a17db78d1b29d2d5f15004bf07a1`.
- Source v12 : `babd88fa409f1c7c8ac18c2baef0aff02fddbf5be0a5c7c5068fee70f0e7e211`.
- WASM compilé/injecté : `f322c4bbae1eac449cd00eca992df430a09d29862bb94414d3b0231c0e9b0043`.

## Dix matchs complets, elkring

| Adversaire | V2 A | V12 A | V2 B | V12 B |
| --- | --- | --- | --- | --- |
| V2 | — | 450:1008 | — | 1008:792 |
| Scouted | 558:1008 | 612:1008 | 1026:738 | 828:1008 |
| Leashed caster | 378:1026 | 882:1008 | 720:1008 | 504:1026 |
| Ancien caster | 522:1008 | 1008:594 | 1026:594 | 1026:954 |
| Ancien sustain | 1026:504 | 1008:792 | 1008:540 | 1008:882 |

Les références v2 sont les huit matchs frais de `20261015T084218645380Z`. Le candidat est mesuré dans `20261015T085944112103Z`. La seule inversion favorable par rapport à v2 est caster A ; scouted B devient une défaite. Le contrôle à poursuite bornée reste gagnant des deux côtés : il n'y a pas de gain de victoire robuste sur cette cohorte.

La première capture reste au tour **20 dans les dix cas**, et le premier dépôt entre 39 et 52. La transition préserve donc le gain d'ouverture démontré par route v9. Le jeu complet reste lent : les quatre victoires sur caster/sustain prennent entre 1087 et 1179 tours, avec 42 à 59 morts. Contre v2, le côté A perd au tour 532 ; le côté B gagne au tour 664. Une première capture rapide ne suffit pas à assurer la cadence ni la conversion ultérieure.

## Vérification et conservation

La matrice confirme `inputs_stable: true`. Les deux équipes ont zéro faute moteur, zéro exception interceptée et aucune stagnation 0:0. `scripts/check_benchmark.py` passe. Les dix replays sont décodés par le visualiseur officiel ; aucun `FuelExhausted` ni `Turn rollover` n'est observé, des deux côtés. La portée de cette observation est limitée à ces dix parties.

Les résultats exacts, leur résumé et le résumé du décodage officiel sont archivés sous `docs/research/benchmarks/20261015T085944112103Z-*`. Les trajectoires détaillées restent dans `work/opening-pairs-v12/` du workspace parent. Aucun bot existant, asset du visualiseur ou replay n'est modifié ou publié. Aucune soumission serveur n'est effectuée.
