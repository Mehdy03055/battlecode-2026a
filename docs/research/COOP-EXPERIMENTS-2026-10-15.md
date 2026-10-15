# Expériences de coopération et de farm — 15 octobre 2026

La version soumise v1 (`55d4986567f7c0f8b860b78b5365c0da53daee97b0897c68af451cbeb5176677`) n'a pas été modifiée. Les opposants locaux sont nos propres programmes ; ils ne reproduisent pas exactement les équipes serveur. Les rencontres déterministes de ces petites matrices ne sont pas des échantillons indépendants.

## Ce que les replays serveur établissent

Sur rows contre Univardisty, les cinq corps adverses attaquent les mêmes loups dès les tours 9–16 et capturent au tour31. Notre Cassi attaque un autre groupe seule au13, Issac un troisième au21 et Stellar un quatrième au35 ; Tavi n'inflige ses premiers dégâts à un camp qu'au167, et Varg aucun avant200. Les deux derniers traversent la carte et meurent en PvP. Notre première capture arrive au135.

Sur expanse, une équipe de trois adversaires commence le même loup aux tours10–12. Notre Tavi attaque un loup seul au8. Les premières captures arrivent au24 adverse contre35 pour nous. Le déficit final existe sans aucune mort des deux côtés : le farm et les dépôts sont donc un problème distinct du combat.

Ces observations sont extraites offline avec le visualiseur officiel, via `scripts/inspect_replay.mjs`, sans réimplémentation du format binaire.

## Mutations isolées

- `wolves-approach-v1` : distance du trajet réel jusqu'à une case de portée d'attaque autour du membre vivant le plus proche ; les camps actuellement visibles sont des obstacles. Snapshot `63758b14e9c292cc0e5dc3252e260c511d7fb76852f3a1b37df744cf7f68ce22`.
- Coalition fixe : un premier groupe est choisi une seule fois depuis les racines de spawn publiques, puis tous les champions le finissent ensemble.
- Un capturateur : dès que tous les monstres sont morts, seul le rang0 tient la capture ; les autres reprennent le farm.
- Ouverture seule : même coalition et capturateur appliqués à v1, sans la nouvelle distance.

## Comparaison sur les mêmes 16 rencontres

Deux cartes (expanse/rows), deux côtés et quatre références figées (`wolves-meta`, `wolves-leader`, `wolves-burst-opponent`, `wolves-burst-caster-v1`). Toutes les variantes ci-dessous terminent sans faute moteur ni exception interceptée.

| Variante | Victoires | Gemmes déposées/tour expanse | Gemmes déposées/tour rows | Morts rows (8 parties) |
| --- | ---: | ---: | ---: | ---: |
| v1 soumise | 14/16 | 2.123 | 1.403 | 70 |
| Distance d'approche | 14/16 | 1.998 | 1.418 | 57 |
| Distance + coalition, tous capturent | 14/16 | 1.742 | 1.417 | 64 |
| Distance + coalition, un capturateur | 15/16 | 1.920 | 1.507 | 53 |
| Ouverture seule sur v1 | 12/16 | 2.110 | 1.430 | 63 |

La coalition avec un capturateur améliore la cadence sur rows, mais dégrade expanse. Le test direct de distance seule contre v1 sur les neuf cartes finit à9/18 : ses gains sur collision/expanse/rows ne s'étendent pas à elkring/lanes/monolith. Ne pas fusionner cette distance globalement.

## Première capture et limite causale

Sur les20 rencontres expanse/rows contenant en plus v1 comme opposant :

| Variante | Première capture expanse (moyenne) | Première capture rows (moyenne) | Premier dépôt rows (moyenne) |
| --- | ---: | ---: | ---: |
| Distance d'approche seule | 43.0 | 120.9 | 140.3 |
| Coalition, tous capturent | 20.0 | 30.0 | 43.0 |
| Coalition, un capturateur | 23.0 | 32.0 | 47.0 |

L'ouverture seule sur v1 capture rows aux tours33/31, contre122/135 pour v1 dans les mêmes rencontres. Elle perd pourtant le côtéA594:1056 : après la capture33, sa capture suivante n'arrive qu'au146. Elle perd198 gemmes sur dix morts. La première capture est donc corrigée, mais la dispersion réapparaît ensuite. Le côtéB gagne1056:660.

La prochaine hypothèse utile est une coalition persistante qui passe de camp en camp, avec un seul capturateur/porteur et les autres travailleurs qui commencent ensemble la tâche suivante. Elle devra être testée avec la résistance au focus, et non considérée acquise grâce à l'ouverture rapide.

## Artefacts reproductibles

Les dossiers `replays/benchmarks/` sont ignorés par Git et contiennent sources figées, SHA, résultats, statistiques et replays locaux.

| Expérience | Dossier de benchmark |
| --- | --- |
| v1, 24 rencontres expanse/rows | `20261014T234659756017Z` |
| Approche, 20 rencontres | `20261015T033322012060Z` |
| Coalition et capture collective | `20261015T033314136475Z` |
| Coalition et un capturateur | `20261015T033356031398Z` |
| Approche seule contre v1, 18 rencontres | `20261015T033616639414Z` |
| Ouverture seule contre v1, 18 rencontres | `20261015T033845804800Z` |
| Ouverture seule, 16 références | `20261015T033910118746Z` |

Une version de coalition restreinte aux gros groupes a été rejetée après35/70 victoires hors expanse/rows et deux exceptions interceptées. Ces exceptions sont compatibles avec des actions continuées après épuisement de fuel, mais leur cause exacte n'est pas encore prouvée. Ne pas utiliser cette version en soumission.
