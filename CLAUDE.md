# CLAUDE.md

Team ESILV - Hidden Wolves, Cambridge Battlecode 2026a (engine 0.0.3, SDK 2.2.5). The team works in French: answer and write docs in French unless asked otherwise. Commit messages are in English.

## Read first

- Game rules: `docs/official/GameRules.md`. C++ bot API: `docs/official/BotAPICpp.md`.
- Current state of the bot, per-map changes and server results: `ETAT-BOT-V59.md`.
- Improvement ideas, statistics and optimisation: `MATHS-STRATEGIE.md`.
- Map layouts of the current pool (groups, gems, spawn `S`, altars `A`): `docs/maps/new/<map>.txt`.

## The active bot

- `bots/wolves-alex` is the bot running on the server (server version 59, commit `9ade46a`). It started from `bots/wolves-v68`. Older `bots/wolves-vXX` folders are history and useful sparring opponents; do not edit them.
- A map is recognised by width, height and camp-group count (and a spawn fingerprint for scripts). Per-map behaviour lives in:
  - `src/tactics.cpp` + `src/maps/<map>.h`: tactics knobs (`Tactics` struct in `src/maps/tactics.h`), e.g. `squad`, `cycle`, `spawnA`, `sym`, `midFactor`, `breakRatio`, `altarWatch`;
  - `src/draft.cpp`: per-map draft order;
  - `src/script_data.h`: recorded expert scripts (rows, expanse, expanse2, lanes, monolith), matched by size, groups and fingerprint. Generated, do not edit by hand.
- Keep every change scoped to one map so it can be tested and reverted per map. Global changes (e.g. `bot.cpp`) must be flagged to the team.

## Build and run

```sh
cambc build wolves-alex --release
cambc run wolves-alex wolves-v68 --map work/pool/elkring.map26a --release --out-dir work/alex-tests/replays
cambc view path/to/replay.repl26a
cambc bundle wolves-alex --output work/submit/wolves-alex-<commit>.zip
```

- `cambc maps pull` downloads the current pool into `maps/` (new files have uuid suffixes); `work/pool/<map>.map26a` holds clean copies. The 17 pool maps are not committed yet (team decision pending).
- Copying a bot folder copies its `.cambc/` build cache: delete it in the copy, or cmake fails.
- Several `cambc run` processes building the same bot at once can fail silently: build first, then run in parallel.
- Use `--release`: the platform always runs release builds. Fuel budget: 100k per turn in C++.

## Tools

- `scripts/api/` (Python, public API at `https://2026a.battlecode.co.uk/api/v1`, team id `0de32b86-5bad-4f5a-be64-a729408f1f35`): `our_maps.py` + `report_ours.py` (our stats per map), `experts.py` (top-team experts per map and a browser-console download script), `place_replays.py`. Outputs go to `work/api/`. At most ~8 parallel requests.
- Replay bundles need a signed-in browser session: generate a JS file, paste it in the Chrome console on the site, then split the `.bin` with `place_replays.py`.
- Decoding replays: `node scripts/topdb_decode.mjs DIR --map-dir work/pool --cli-bin "$(which cambc)"` (needs Node.js and cambc 2.2.5; `requirements-dev.txt` still says 2.1.6). Analysis: `scripts/topdb_analyze.py`, `scripts/expert_view.py`.
- Not versioned yet (in `work/`, git-ignored): `work/tools/analyze_new.py` and `work/tools/script_new.py` (analysis and recorded scripts for the 0.0.3 maps), `work/alex-tests/grid.sh` + `summary.py` (local test series).
- Windows: run Python with `PYTHONIOENCODING=utf-8`, and `PYTHONUTF8=1` for the `topdb_*` scripts. Node may need `export PATH="/c/Program Files/nodejs:$PATH"` in bash.

## Testing a change

- Test one variant at a time, on both sides (A and B), against several opponents (`wolves-v14`, `hard-model-economic`, `hard-model-focus-leashed`, older `wolves-vXX`) plus head to head against the current bot.
- Do not conclude on a handful of games: 2/2 has p = 0.25. See `MATHS-STRATEGIE.md` section 1.3. Local opponents are weaker than the server's; confirm on the server.
- Keep experiment bots in `bots/tune-*` (git-ignored).

## Git and submissions

- Never commit, push, submit (`cambc submit`) or delete files without explicit consent.
- Experiments go on a branch (e.g. `alex-<topic>`), not on `main`.
- Never commit `.zip`, `.repl26a` replays or `.vscode/`.
- `cambc submit` replaces the team's active bot for ranked games: agree on it with the team first.
