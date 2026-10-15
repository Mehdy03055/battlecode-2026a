# Candidate v3: paired nine-map results

The final candidate dispatches one fixed policy per match from public map metadata. Its local results improve on the frozen v2 source across the common controls on seven maps, with no aggregate map regression.

| Map | Frozen v2 wins / 8 | Candidate v3 wins / 8 | Change |
| --- | ---: | ---: | ---: |
| Collision | 3 | 4 | +1 |
| Corners | 2 | 7 | +5 |
| Elkring | 4 | 5 | +1 |
| Expanse | 8 | 8 | 0 |
| Interlock | 0 | 2 | +2 |
| Lanes | 4 | 7 | +3 |
| Monolith | 4 | 5 | +1 |
| Packs | 7 | 7 | 0 |
| Rows | 6 | 7 | +1 |
| **Total** | **38 / 72** | **52 / 72** | **+14 wins** |

The common-control win rate rises from 52.8% to 72.2%. Across the 72 paired control games, v3 wins 18 games that v2 lost and loses 4 games that v2 won. The aggregate change therefore hides some matchup-specific regressions. The per-map counts are more useful for locating the remaining weak maps: Interlock still loses six of eight, while Collision and Elkring each lose four of eight.

The outcome totals are accompanied by higher submitted gems (55,086 to 63,072), higher collected gems (68,806 to 75,404), more capture events (1,630 to 1,743), more kills (277 to 396), and fewer deaths (1,582 to 1,390). Game durations differ, so these sums are descriptive and do not establish which individual strategy change caused the improvement.

The engine completed all 90 games in the final batch without engine faults, caught exceptions, or 0:0 stalls. Decoding the candidate's 90 official replay traces found no explicit `FuelExhausted` event and 11 `Turn rollover` events, all on Monolith. CPU headroom on that map remains a concrete issue.

These are local results against four frozen project controls, not official ladder results against hello, Mite, or Univardisty. The controls reuse our own code, and the set was used during iteration; do not read the 72.2% as a server win-rate estimate. The active server submission remains v2.

## Evidence

- [Paired aggregate JSON](benchmarks/fusion-v3-final-paired.json) and [paired game rows](benchmarks/fusion-v3-final-paired.csv) contain source and binary hashes, replay identities, outcome changes, resource totals, and consistency checks.
- [Final 90-game results](benchmarks/20261015T090823227884Z-summary.md), [official replay budget](benchmarks/20261015T090823227884Z-official-budget.csv), and [release identity](release-v3.json) pin the final build.
- Candidate source hash: `67373432e5ee20ba9f486ee84d76bb4e81c42a15236417f3aa9700a0bfdeece7`.
- Tested WASM hash: `fcd0c2e68f09b0eaafae8493a48abab969c16ad731ec5d5f205a79aca01ca20c`.
- Release ZIP hash: `2a3b9f21b20ccc64fbe7495cd99d149ee550119768e03cbaa8f9e5e093845ead`.
