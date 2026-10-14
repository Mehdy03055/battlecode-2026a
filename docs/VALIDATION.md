# Vérifications — 15 octobre 2026

- CLI officiel pip `cambc==2.1.6` installé dans un environnement isolé sur macOS ARM64.
- `cambc init --yes` : SDK et starters créés ; 9 cartes téléchargées.
- `cambc build hidden-wolves` : compilation WASM réussie. Le compilateur signale uniquement un argument inutilisé `-mllvm -wasm-use-legacy-eh=false`.
- `cambc run hidden-wolves starter-cpp --rounds 50` sur `collision.map26a` : exécution terminée normalement à la limite de 50 rounds et replay produit. Aucun résultat de victoire, car match volontairement tronqué.
- `cambc bundle hidden-wolves -o submissions` : ZIP créé, 3 997 octets, sans soumission au serveur.

Ces vérifications valident la chaîne de développement C++. Les starters des autres langages ne sont pas testés. Aucun benchmark de performance stratégique ni match complet n'a été effectué.
