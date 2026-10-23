# scripts/pf : mesure des attentes et comparaisons appariées (23/10)

Écrits pendant l'étude du pathfinding (`docs/sprint2/PATHFINDING.md`). Les bots doivent avoir la trace « I » (`P_IDLE_LOG`, dans `tune-pf*`).

- `python3 scripts/pf/run.py BOT OPP TAG [cartes...]` : BOT contre OPP sur les cartes de `work/pool/` (toutes par défaut), côtés A et B ; écrit `work/pf/TAG/results.jsonl` et le journal de BOT par partie (`work/pf/TAG/<carte>-<côté>/me.log`). `JOBS=2` par défaut. Convention : TAG = `<BOT>-vs-<OPP>`.
- `python3 scripts/pf/idle.py TAG [TAG2]` : rounds perdus (champion vivant, hors spawn, sans pas ni action) par mode et par carte.
- `python3 scripts/pf/losclass.py TAG` : pour les attentes en mode `travel`, le camp visé est-il en ligne de vue ?
- `python3 scripts/pf/cmp.py NEW_TAG OLD_TAG [--all]` : comparaison appariée (même carte, même côté) : victoires, écart de gemmes meilleur / pire, test des signes.
- `python3 scripts/pf/pool2.py NEW OLD [opp1,opp2,...]` : la même chose sur plusieurs adversaires réunis, avec le tableau par carte.

Trace « I » : `I round rang mode x y cible gemmes distance raison`, raison = `B` (case suivante occupée), `D` (seul le danger retient), `N` (aucune case meilleure), `-` (pas de calcul de chemin ce round), `?` (ne peut pas bouger).
