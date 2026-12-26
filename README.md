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

The full experiment log, including the attempts that failed, is in [`docs/sprint2/JOURNAL.md`](docs/sprint2/JOURNAL.md) (in French). Part of the development was done with the help of Claude, as the commit history shows.

## Repository

| Path | Content |
|---|---|
| `bots/tune-wolf/` | Latest active bot (server version v70) |
| `bots/tune-*`, `bots/wolves-*` | Earlier versions and experiments |
| `bots/starter-*` | Official starter bots, used as references |
| `scripts/api/`, `scripts/meta/` | Match statistics and meta analysis tools |
| `scripts/` | Benchmarks and replay analysis |
| `maps/` | Map pools |
| `docs/` | Game rules, research notes and experiment logs |
| `sdk/`, `cmake/` | Files provided by the official SDK |

## Getting started

Requirements: Python 3 and Git.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt   # cambc 4.0.0
cambc init --yes

cambc build tune-wolf --release
cambc run tune-wolf starter-cpp --map maps/pool-2026-10-27/02arena.map26a --release
```

Add `--view` to watch a game. Use `--release`, as the competition server does.
