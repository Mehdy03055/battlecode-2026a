# Pourquoi on perd contre le top — diagnostic sur base de replays (15 octobre 2026)

## La base

- `work/topdb` (local, non versionné) : 12 715 matchs top-12 contre top-12 depuis le 14/10 12h, replays téléchargés, 1 200+ décodés (`scripts/topdb_fetch.py`, `scripts/topdb_decode.mjs`).
- Nos 360 matchs contre le top y sont aussi, ainsi que chaque série de défis serveur (`docs/research/server-groups/<version>groups.txt`).
- Évaluation d'une version serveur : `python3 scripts/server_eval.py v15` (victoires, gemmes, morts, kills, taux de soutien, dégâts aux champions, or).

Rappel important : les matchs serveur sont **déterministes** et toujours joués du côté A. Les deux lots de défis répètent corners ; une série de 60 comprend 54 couples adversaire/carte et six répétitions de corners. Un lot A de 30 couvre six adversaires sur cinq cartes. Les répétitions déterministes ne sont pas des tirages indépendants.

## Ce qui ne va pas (mesuré)

| Constat | Nous | Top |
| --- | ---: | ---: |
| Morts / kills par partie (v11–v13) | 8–9 / 1,2–1,5 | 1,5 / 8 contre nous ; ~6 / 6 entre eux |
| Première mort (médiane) | round 47–66 | round 185–224 entre eux |
| Dégâts infligés aux champions (v13) | 5 099 | 6 899 |
| Or gagné par partie | 1 800 | 2 800 |
| Mort dans les 12 rounds après être passé sous 30 % PV, 1 ennemi proche | 52 % | 18 % |

1. **L'économie n'est pas le problème principal.** Contre un adversaire passif, v5 atteint 1 000 gemmes avant le rythme des spécialistes sur presque toutes les cartes. Contre le top, on s'effondre parce qu'on meurt (60 rounds de réapparition, gemmes perdues, or adverse).
2. **Les décisions moyennes sont les mêmes que le top** (taux d'attaque, de fuite, distance Cassi–Issac, cohésion) ; ce sont des **bugs d'exécution** qui tuent :
   - un champion à distance voit l'ennemi un tour sur deux (vision non partagée, murs, buissons) et oscille au lieu de tirer ;
   - les appels à l'aide en mémoire partagée basculaient entre deux cellules voisines et n'étaient pas émis par un champion déjà au contact ;
   - un champion « au contact » ripostait toujours, même perdant, même bloqué derrière un mur, et frappait les camps pendant qu'on lui tirait dessus ;
   - un recall lancé sous le feu (souvent d'un ennemi caché) était interrompu en boucle ;
   - avec 0,3 de PV et un seul poursuivant, on restait au contact au lieu de partir.
3. **Corners** : chaque partie se joue au centre vers r25–40 ; même composition que Fish (C&I, Stellar, Ren, Ryth, Varg), même stats (aucun achat), et on perdait le combat 4–0 parce que Stellar et Varg n'y participaient pas.
4. **Rows / expanse** sont des courses pures (aucun combat) : rows se décide au round d'arrivée à 1 000 (Shawn/hello ~351, VeryGood 374, Mite/Univ/Fish ~390–402, nous ~392–402).

## Versions testées sur serveur (contre les 6 meilleurs)

| Version locale | Serveur | Victoires | Morts | Kills | Note |
| --- | --- | ---: | ---: | ---: | --- |
| v5ref | v5 | 6/60 | 8,0 | 1,5 | meilleure économie |
| wolves-v4 (v11) | v11 | 0/60 | 7,8 | 1,2 | |
| wolves-v17 | v13 | 5/60 | 8,9 | 1,4 | soutien d'un allié engagé |
| wolves-v19 | v14 | 4/60 | 7,8 | 1,6 | fuite si combat perdu, pas de camps sous le feu, pas de recall sous le feu |
| wolves-v22 | v15 (lot A) | 3/30 | 6,8 | 2,1 | fuite à moins de 30 % PV |
| wolves-v31 | v17 | **5/55** | **5,9** | **2,7** | v25 (appels d'aide, hystérésis) + fuite à 40 %, abandon de capture menacée, dépôt après chaque capture |

Sur le lot A (cartes de combat + expanse) : morts 10,4 → 9,1 → 6,8, kills 1,6 → 2,1, corners 14 → 8 morts.

## Dépôts

Le top dépose après chaque capture (22–48 gemmes) sur toutes les cartes sauf rows ; nous attendions 60–120 gemmes et les perdions en mourant (collision : 0,8 dépôt par partie). v31 dépose dès 44 gemmes, ou dès 22 si l'autel est à moins de 30 cases ; v32 garde les gros sacs sur expanse, qui est une course sans combat.

## Ce qui reste

- 44 % de nos morts arrivent maintenant **en fuite** : on part trop tard, ou sans étourdir le poursuivant.
- L'écart d'or (achats) se creuse avec les morts : l'adversaire finit avec des Ren/Ryth à 1 900–2 500 PV.
- Rows et expanse : gagner 20 rounds de rythme ferait basculer 3–4 parties par série.

Les tests locaux en miroir (nos versions entre elles) ne prédisent pas le serveur : v11 battait les « modèles de leaders » locaux à 76 % et faisait 0/60 sur serveur. Seule la série de défis serveur tranche.


## Scripts de course (v40)

Sur rows et expanse la partie est une course sans combat : les tops y jouent exactement la même partie à chaque fois (Shawn termine rows au round 351 dans 34 parties sur 35, expanse en 317). `scripts/topdb_script.py` extrait d'un replay les actions de chaque champion (déplacements, attaques, sorts, recall, tribut, balises, achats) ; `bots/wolves-v40/src/script.cpp` les rejoue (miroir si on apparaît côté B), dans l'ordre de draft et de tour du replay. En local, avec un adversaire passif : rows 351 et expanse 313 des deux côtés, identique aux originaux. Au premier écart (case occupée, position différente) le champion repasse au bot adaptatif.

Les autres cartes ne se copient pas : la partie dépend de l'adversaire (le script lanes de Mite reste exact jusqu'au round 85 puis diverge).

## Immobilisations (v47/v48)

Les parties à 0 gemme et plus de 1000 rounds (collision, elkring, interlock, lanes) venaient d'un bug : des champions restaient 30 à 340 rounds sans rien faire, debout sur une case de capture ou à côté, en attente d'une capture qui ne se termine jamais (un monstre du groupe encore vivant hors de vue, case disputée). `scripts/find_freezes.py` les détecte dans un replay, `scripts/freeze_scan.sh BOT` les compte sur 56 parties locales : v44 17 parties touchées (35 immobilisations), v47/v48 0 à 1. Correctif : abandon de la capture après 12 rounds sur les cases (22 au total depuis la désignation), le groupe est écarté 40 rounds. v48 ajoute : si aucun groupe n'est prenable seul (camps tardifs trop forts pour Cassi/Issac), suivre l'allié qui travaille déjà un groupe plutôt que rester au spawn.

## Tactiques par carte (v46)

`bots/wolves-v46/src/maps/<carte>.h` : un fichier par carte (dépôt, soin, fuite, zone du milieu, buddy), chargé par `tactics()`. Les scripts exacts de course (rows, expanse) sont dans `script_data.h`.
