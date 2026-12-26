# Hidden Wolves: Cambridge Battlecode 2026a

Bot of team **ESILV - Hidden Wolves** for [Cambridge Battlecode 2026](https://2026a.battlecode.co.uk), a programming competition in which autonomous bots play a team strategy game against each other. Each bot drafts champions and controls them turn by turn: they fight enemies, farm neutral camps for gold and gems, and submit the gems at altars to win.

The bot is written in **C++** and runs under a fixed compute budget on every turn.

## How the bot works

- **Per-map behaviour.** The bot recognises the map (size, number of camp groups, spawn fingerprint) and applies a dedicated draft order and tactics.
- **Recorded expert openings** on a few maps, generated from replays of strong teams.
- **Survival rules.** It retreats out of range and recalls when its health drops below a threshold that depends on the threat.
- **Focus on a shared target**, communicated between champions through shared memory.
- **Wolf camps** on selected maps are farmed by packs of one or two champions.

## Method

Every change is measured before being submitted:

- local matches from both sides against a set of reference bots, with significance checks;
- unranked server matches against real teams;
- statistics on ranked matches (drafts, items, strategies) collected from the public API and match summaries.

As an example, on five wolf-camp maps the latest change went from 26 to 33 local wins out of 40.

### Earlier results (v14)

Before the current version, a campaign of **4,032 local configurations** compared v11 to v14 against 56 opponent models:

| Test | v11 | v14 |
|---|---|---|
| All local matches | 766 / 1,008 | 803 / 1,008 |
| Held-out opponent profiles | 204 / 252 | 204 / 252 |
| Harder counter-bots | 17 / 36 | 24 / 36 |

The equal score on held-out profiles means the gain against new opponents was not demonstrated. These local opponents are not the code of the leading teams. v11's last recorded server series lost all 60 challenges against six top teams ([results](docs/research/benchmarks/claude-v11-public-results.json), [method and limits](docs/research/RECOVERY-V12.md)).

The full experiment log, including the attempts that failed, is in [`docs/sprint2/JOURNAL.md`](docs/sprint2/JOURNAL.md) (in French). Part of the development was done with the help of Claude, as the commit history shows.

## Repository

| Path | Content |
|---|---|
| `bots/tune-wolf/` | Latest active bot (server version v70) |
| `bots/tune-*`, `bots/wolves-*` | Earlier versions and experiments |
| `bots/hidden-wolves/` | Historical v2; do not use it to prepare a new candidate |
| `bots/starter-*` | Official starter bots, used as references |
| `scripts/api/`, `scripts/meta/` | Match statistics and meta analysis tools |
| `scripts/` | Benchmarks and replay analysis |
| `maps/` | Map pools |
| `sdk/`, `cmake/`, `cambc.toml` | Files provided by the official SDK |

## Documentation

Most documents are in French.

| Document | Content |
|---|---|
| [`docs/sprint2/JOURNAL.md`](docs/sprint2/JOURNAL.md) | Latest experiment log |
| [`MATHS-STRATEGIE.md`](MATHS-STRATEGIE.md) | Improvement ideas, statistics and optimisation |
| [`docs/COMPRENDRE.md`](docs/COMPRENDRE.md) | Summary and development priorities |
| [`docs/BOT.md`](docs/BOT.md) | Bot mechanisms, v1 history and validation limits |
| [`docs/VALIDATION.md`](docs/VALIDATION.md) | v1 server results and local tests |
| [`docs/research/`](docs/research/) | Past competitions, opponents, server results and sources |
| [`docs/official/GameRules.md`](docs/official/GameRules.md) | Game rules and champions (predates the October patches) |
| [`docs/official/BotAPICpp.md`](docs/official/BotAPICpp.md) | C++ API reference (predates the October patches) |

## Getting started

Requirements: Python 3 and Git.

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt   # cambc 4.0.0
cambc init --yes
```

`cambc init` downloads the build tools (WASI SDK, CMake, Ninja), the SDKs and the maps.

## Build and test

```bash
cambc build tune-wolf --release
cambc run tune-wolf starter-cpp --map maps/pool-2026-10-27/02arena.map26a --release

# Compare a bot against one or several opponents
python3 scripts/benchmark.py tune-wolf starter-cpp --jobs 4
```

Add `--view` to watch a game, and open a saved replay with `cambc view path/to/replay.repl26a`. Use `--release`, as the competition server does. Evaluate a change over several maps, from both sides (A and B), with full games.

## Submitting

```bash
cambc bundle tune-wolf --output submissions/tune-wolf.zip
```

Upload the ZIP on the Submissions page, or run `cambc login` then `cambc submit tune-wolf`. A submission activates the bot for automatic ranked matches, so check first that a local `--release` run shows no `Guest trapped` message. ZIP files, replays, caches, environments and secrets are not versioned.

## Team workflow

- Create a branch for each improvement and compare it with the local references before opening a pull request.
- Record the map, side (A/B) and score of each experiment.
- Keep the starter bots as regression references; they do not reflect the level of the top teams.
- Official resources keep their licence notices; no new licence is applied to them.
