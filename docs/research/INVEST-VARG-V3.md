# Rappel d'achat de Varg — expérience locale non retenue

15 octobre 2026. Base exacte : source v2 `3e4f02a8…`. Aucun changement à la soumission active. Le nouveau dossier `wolves-varg-invest-v3` ajoute une seule décision : en mode coalition, Varg sans gemmes et sans menace connue rappelle pour dépenser au moins 150 or avant son premier emblem, puis 300 or. Les achats et la retraite restent ceux de v2.

L'hypothèse vient des replays serveur : sur rows, Varg termine avec 1080 ou 1350 or, sans achat. Mais un stock inutilisé ne prouve pas qu'un rappel anticipé améliore le débit global : son absence retire aussi du DPS à la formation.

La matrice `20261015T054722781435Z` contient dix rencontres complètes rows en A/B contre v2, caster, sustain, meta et leader. Résultat **7/10**, aucune faute moteur ni exception de la candidate, `inputs_stable:true`. Elle perd les deux confrontations directes contre v2 (`792:1056`, `594:1056`) et un côté contre caster (`792:1012`). Elle répare une défaite contre meta, ce qui ne compense pas les régressions du contrôle direct. Aucun couplage avec une nouvelle rotation n'est validé par cette matrice.

Source : `0fe0888d2d3ee984e3e3364b702ed78bb7671907b68beba1f657b5fa9b78e7b5`. Les résultats, empreintes et tableau sont dans `docs/research/benchmarks/20261015T054722781435Z-results.json` et `-summary.md`. Les sources/replays détaillés sont figés dans le dossier local du benchmark. Cette variante n'est pas soumise, ni intégrée au bot principal.
