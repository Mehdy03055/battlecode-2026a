# CLAUDE.md

Team ESILV - Hidden Wolves, Cambridge Battlecode 2026a. The server plays **patch 2.0.0** (since 26/10); the repository uses **cambc / SDK 4.0.0** (`cambc.toml`, `requirements-dev.txt`). The team works in French: answer and write docs in French unless asked otherwise. Commit messages are in English.

## Read first

- Game rules: `docs/official/GameRules.md`. C++ bot API: `docs/official/BotAPICpp.md`. Both predate the October patches: the 1.0.0-1.0.2 changes (gems /3, gold /2, Heart of Ruin, golem, Stellar and Ren nerfs, new items) are in `docs/sprint2/JOURNAL.md` part 1 and `docs/sprint2/context/balance-change-20-10.md`. Patch 2.0.0 is not documented in the repository yet: read the site's patch notes; the SDK 4.0.0 header (`sdk/cpp/cambc.h`) shows the API, e.g. the new `tribute_*` and `capture_*` item families.
- **Latest work: `docs/sprint2/JOURNAL.md`** (Sprint 2, 21-24/10, part 0 is the summary). `ETAT-BOT-V59.md` and `MATHS-STRATEGIE.md` describe the older 17-map pool (engine 0.0.3); their per-map results no longer apply.
- Improvement ideas, statistics and optimisation: `MATHS-STRATEGIE.md`.
- Map pool: 70 maps (series 00, 01, 02 and `adgato-gemcombat1-5`) in `maps/pool-2026-10-27/`; the 21/10 pool is in `maps/pool-2026-10-21/`. Layouts of the 1.0.x maps: `docs/maps/v100/<map>.txt` (`docs/maps/new/` is the old 0.0.3 pool).
- Meta per map (what the top teams draft, buy and do, from ranked matches): `work/meta/meta_feed.json`, after a `sync` (see the section below and `scripts/meta/README.md`).

## The active bot

- **Active on the server: v70 = `bots/tune-wolf`, commit `1da72e3`** (built on `tune-pf-los`, commit `c1ece73`): wolf maps 00rows, 00collision, 00monolith, 00gemfight and 01gold_rush play packs with one or two champions (journal E37-E41). The only change to `bots/tune-wolf` since `1da72e3` is the guarded modulo in `shop()` (commit `9711ffa`). Earlier server versions: v65 = `tune-recall` (21/10), v66 = `tune-recall-c` (22/10). Update this line at each submission. The Sprint 2 bots live in `bots/tune-*` (several are committed); other candidates: `tune-focus` (shared focus target), `tune-prism`, `tune-cand1b`. Older `bots/wolves-vXX` and `wolves-alex` are history and sparring opponents; do not edit them.
- **Toolchain pitfall (27/10):** built with cambc 4.0.0, `tune-recall-c` trapped (integer divide by zero in `Bot::shop()`) on every shop turn and lost to `starter-cpp`; cambc 3.0.5 built the same code without the trap, and other bots did not trap. The modulo in `shop()` is now guarded in the current bots (`tune-recall-c`, `tune-focus`, `tune-prism`, `tune-prism-v66`, `tune-pf`, `tune-pf-los`, `tune-wolf`, `tune-wolf-np`, `wolves-alex`). Before any `cambc submit`, run the bot locally in `--release` and check its output for `Guest trapped`.
- A map is recognised by width, height and camp-group count (and a spawn fingerprint for scripts). Per-map behaviour lives in:
  - `src/tactics.cpp` + `src/maps/<map>.h`: tactics knobs (`Tactics` struct in `src/maps/tactics.h`), e.g. `squad`, `cycle`, `spawnA`, `sym`, `midFactor`, `breakRatio`, `altarWatch`;
  - `src/draft.cpp`: per-map draft order;
  - `src/script_data.h`: recorded expert scripts (rows, expanse, expanse2, lanes, monolith), matched by size, groups and fingerprint. Generated, do not edit by hand.
- Keep every change scoped to one map so it can be tested and reverted per map. Global changes (e.g. `bot.cpp`) must be flagged to the team.

## Build and run

```sh
cambc build wolves-alex --release
cambc run tune-focus tune-recall-c --map maps/pool-2026-10-27/02arena.map26a --release --out-dir work/runs
cambc view path/to/replay.repl26a
cambc bundle tune-focus --output work/submit/tune-focus-<commit>.zip
```

- `cambc init --yes` refreshes the SDK and the map pool in `maps/`, and removes withdrawn maps it downloaded; copy a new pool into a dated `maps/pool-YYYY-MM-DD/` folder.
- Copying a bot folder copies its `.cambc/` build cache: delete it in the copy, or cmake fails.
- Several `cambc run` processes building the same bot at once can fail silently: build first, then run in parallel.
- Use `--release`: the platform always runs release builds. Fuel budget: 100k per turn in C++.

## Tools

- `scripts/api/` (Python, public API at `https://2026a.battlecode.co.uk/api/v1`, team id `0de32b86-5bad-4f5a-be64-a729408f1f35`): `our_maps.py` + `report_ours.py` (our stats per map), `experts.py` (top-team experts per map and a browser-console download script), `place_replays.py`. Outputs go to `work/api/`. At most ~8 parallel requests.
- `scripts/meta/` (Python, standard library only): meta per map from ranked matches (drafts, items bought, strategies, teleports), using the official match summaries (`.camstat`, 1200 downloads/hour). `meta.py catalog` -> `console` (browser script) -> `sync` -> `work/meta/meta.html` (interface), `meta_feed.json` and `meta_feed.h` (per-map feed for the bot). See `scripts/meta/README.md`.
- Replay bundles need a signed-in browser session: generate a JS file, paste it in the Chrome console on the site, then split the `.bin` with `place_replays.py`.
- Decoding replays: `node scripts/topdb_decode.mjs DIR --map-dir work/pool --cli-bin "$(which cambc)"` (needs Node.js; written for engine 0.0.3 replays, not checked with 4.0.0). Decoded games go to `work/topdb/decoded`, listed in `work/topdb/catalog.jsonl`.
- Analysis of a team on an old 0.0.3 map: `scripts/topdb_analyze_new.py MAP "TEAM"`. Recorded script from an expert win: `scripts/topdb_script_new.py --map "MAP:TEAM" --out FILE.h`, then append the arrays to `script_data.h`.
- Local test series: `scripts/gauntlet.py run BOT [--opponents ...] [--maps ...] [--pairs 2] [--jobs 4] [--pool DIR] --tag NAME` (default pool: newest `maps/pool-*`), then `scripts/gauntlet.py report work/gauntlet/A [work/gauntlet/B]` to compare two runs. Uses `cambc run-batch` (builds once, parallel games). The Sprint 2 tools are in `scripts/sprint2/` (imitators, calibration, SPSA, experts' farmed time).
- Windows: run Python with `PYTHONIOENCODING=utf-8`, and `PYTHONUTF8=1` for the `topdb_*` scripts. Node may need `export PATH="/c/Program Files/nodejs:$PATH"` in bash.

## Meta of the maps (scripts/meta)

The team shares its match data through a private GitHub repository, `battlecode-meta-data`, cloned next to this one (not inside). `python scripts/meta/meta.py sync` pulls it, imports the other members' summaries and catalogs, pushes the new ones of this computer to that data repository (never to this one), and rebuilds `work/meta/`.

- At the start of a session about drafts, builds, strategies or a given map, remind the user to run `sync`, or run it yourself once they agree. The first time, it needs the path of the clone: `sync "C:\...\battlecode-meta-data"`; later `sync` alone. If the path is unknown, ask the user.
- Read `work/meta/meta_feed.json` (format in `scripts/meta/README.md`). For each map it gives the reference and most played compositions, each champion's pick rate, win rate and win rate versus the Elo expectation, the winners' builds, teleports, altar locks, cohesion, deposit size and opening. Check `sample` and `n` before concluding. `work/meta/meta.html` is the interface for people (open it in a browser). `work/meta/meta_data.json` (large) and `work/meta/meta.sqlite` hold the full data.
- "vs expected" (wins minus the wins the two ratings predict) is the number to judge a choice by: top teams win more whatever they pick.
- To add data, one person at a time (the download quota is probably per team): `catalog`, `sync`, `console --limit 600` (the user pastes the script in Chrome, signed in on the site), then `sync`.
- Never put `work/meta/meta.sqlite` or a cookie file in the data repository. The feed can go into a bot with `meta.py build --feed-out bots/wolves-alex/src/meta_feed.h`; change one map at a time, as for any change.

## Testing a change

- Test one variant at a time with `scripts/gauntlet.py`: every map, both sides, a varied field (older `wolves-vXX`, `hard-model-*`, `camper`), and compare it with the current bot run against the same field.
- Do not conclude on a handful of games: 2/2 has p = 0.25. See `MATHS-STRATEGIE.md` section 1.3.
- The local field is weaker than the server (on 19/10 wolves-alex won 88% locally, ~51% on the server; Sprint 2 built stronger imitators, see the journal): the gauntlet catches regressions, the server decides. Unranked games against real teams (journal, `unranked-plan.md`) are the intermediate check. Compare server results per map with `scripts/api/`.
- Keep experiment bots in `bots/tune-*` (git-ignored).

## Git and submissions

- Never commit, push, submit (`cambc submit`) or delete files without explicit consent.
- Experiments go on a branch (e.g. `alex-<topic>`), not on `main`.
- Never commit `.zip`, `.repl26a` replays or `.vscode/`.
- `cambc submit` replaces the team's active bot for ranked games: agree on it with the team first.
