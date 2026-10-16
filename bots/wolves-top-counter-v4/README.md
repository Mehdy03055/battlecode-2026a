# Hidden Wolves — candidate v3

Candidate figée, non soumise. Six politiques choisies pendant le draft à partir des ressources publiques ; une seule reste active pendant la partie.

```sh
cambc build wolves-candidate-v3-final
python3 scripts/benchmark.py wolves-candidate-v3-final hidden-wolves wolves-burst-caster-v1 wolves-burst-opponent wolves-scouted-opponent-v4 wolves-leashed-burst-v5 --jobs 3
cambc bundle wolves-candidate-v3-final --output submissions/hidden-wolves-2026a-v3.zip
```

90 matchs complets, 66 victoires ; contre les quatre contrôles communs, 52/72 contre 38/72 pour v2. Voir `docs/research/RELEASE-V3.md`, le comparatif apparié et `release-v3.json` pour les empreintes et les limites. Ces résultats ne prédisent pas les matchs contre les leaders réels.
