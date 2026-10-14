# Sources et versions

Collecte : 15 octobre 2026, événement `cambc2026a`.

| Ressource | Source |
| --- | --- |
| Règles et champions, export officiel inchangé | https://2026a.battlecode.co.uk/game/docs/agents |
| API C++, export officiel inchangé | https://2026a.battlecode.co.uk/game/docs/agents |
| Installation et cycle développement/test/soumission | https://2026a.battlecode.co.uk/game/docs/first-bot |
| CLI 2.1.6 | https://2026a.battlecode.co.uk/game/download |
| API interactive | https://2026a.battlecode.co.uk/game/api |
| Annonces | https://2026a.battlecode.co.uk/game/announcements |
| Patch notes | https://2026a.battlecode.co.uk/game/patch-notes |

Le CLI portable macOS ARM64 a été téléchargé dans `.tools/cambc` (local, ignoré par Git), mais son lancement a terminé avec le code 137. L'installation officielle alternative via pip, isolée dans `.venv`, fonctionne : `cambc==2.1.6`.

`cambc init --yes` a fourni les SDK, starters, fichiers CMake et 9 cartes : collision, corners, elkring, expanse, interlock, lanes, monolith, packs, rows. Le CLI télécharge aussi les outils requis : WASI SDK 33.0, CMake 3.31.8, Ninja 1.12.1. Les caches de compilation restent hors Git.

Les exports constituent un instantané. Avant un tournoi, vérifier les annonces et retélécharger les règles si elles ont changé ; `cambc maps pull` rafraîchit les cartes. Ne pas traiter les exemples de la page Patch notes comme des règles actives.
