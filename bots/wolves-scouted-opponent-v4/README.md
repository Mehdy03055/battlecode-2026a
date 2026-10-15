# Scouted local control v4

This is our own experimental opponent, derived from `wolves-role-invest-v4`.
It is inspired by public replay observations and shares our engine. It is **not**
hello, Mite, Univardisty, or an independent reproduction of any private bot.

Policies fixed before candidate comparisons:

- Draft Cassi & Issac, Stellar, Tavi, Varg, Ryth (then legal fallback picks).
- On dense layouts with three ordinary wolf packs closer to our spawn than the
  enemy spawn, use a grouped opening and a local circuit. The public map geometry
  identifies the packs; no map name, hard-coded replay coordinate or future enemy
  position is read.
- After the first deposit, Varg farms the nearest pack while the remaining
  formation chooses the other local packs. Nearby Varg is preferred for the
  opening reward; Issac is preferred as a subsequent courier when visible nearby.
- Reinvest gold after a successful delivery when safe: the first thresholds are
  150 gold, then 270. Varg/Issac buy Jungle Strength, Durability Strength, then
  Power Strength; Tavi buys Jungle, Monster, then Power Strength; casters buy
  Power Focus and Durability Health.
- Use visible crowd control before ordinary damage where useful; do not value
  another stun on an already stunned target. Existing combat, navigation and
  banking remain shared with our main implementation.

Calibration used only the official starter. The frozen source hash below was
selected before comparison with v2 or rotation-role-v3:

`f43c1358db8b36631ab9ac6e335de218940c60fff9927eb90a00f857564c2918`

Starter calibration on rows: 1056:330 in 418 rounds (A), 411 rounds (B), with no
engine faults, logged exceptions or deaths. This improves the older burst
control's farming pace but **does not reach the target 300–375 rounds**. It cannot
yet stand in for a leading server team. Earlier construction trials and their
different source hashes remain in local benchmark snapshots.

Source and map snapshots are recorded by `scripts/benchmark.py`. Candidate
comparison results must be appended as measurements, without tuning this frozen
control in response to candidate failures or successes.

## Frozen comparison results

Benchmark `20261015T081741308982Z`: **8/12 wins**, no engine faults or logged
exceptions. `hidden-wolves` is the frozen submitted v2 source hash
`3e4f02a81b06780e77bdcf291317730286b56af74fbacccc57e84341b3c3eacd`;
`wolves-rotation-role-v3` is
`73ea0fe83c9c00de3046589292abdf2f8b2d425b2f7847eda1558648b7ffa5d8`.

Scores below list this control first. A/B denotes this control's side.

| Map and side | Against submitted v2 | Against rotation-role-v3 |
| --- | --- | --- |
| rows A | 1056:726, 418 rounds | 1056:924, 418 rounds |
| rows B | 1056:858, 411 rounds | 1056:858, 411 rounds |
| collision A | 1016:516, 611 rounds | 1016:516, 611 rounds |
| collision B | 822:1010, 826 rounds | 822:1010, 826 rounds |
| corners A | 1008:792, 636 rounds | 1008:792, 636 rounds |
| corners B | 672:1018, 590 rounds | 672:1018, 590 rounds |

Official offline replay decoding confirms that rows has first capture at round
30 and first deposit at 48–49. All three local packs contribute. On side A the
three capture sequences are 30/103/168/227/284/339/393,
60/132/210/268/331/393, and 104/182/282/384. On side B they are
30/103/168/227/284/339/393, 60/145/235/304/364, and 94/175/263/331/394.
The control finishes with 17 captures, 1122 acquired gems, 1056 deposited,
66 carried and no deaths. Varg earns 1890 gold and buys Jungle/Durability/Power
Strength; Issac also acquires completed strength emblems. Only 540 team gold
remains unspent, versus v2's large inactive Varg stock.

This reproduces an economic pressure missing from the old burst controls:
safe early group clear, three-pack production, dedicated splash farmer,
planned investment and score conversion. It still falls well short of the
observed hello replay's 1056 score at round 352 against v2. Its third pack is
late (94/104 rather than hello's 89), and the caster circuit remains slower.
Its corners/collision combat is also much weaker than the real teams: v2 can
beat it on one side. It shares our movement, combat and target-allocation code,
so defeating it would not establish a server-level improvement.

The official timeline decoder records no `FuelExhausted` end-turn reason in
these 12 games, but does record six separate `Turn rollover` events for this
control on corners (one in each A game, two in each B game). Rows and collision
have none. These distinct event types must not be merged with the zero fault or
exception counters; the control is not claimed to have zero scheduling delays.

The 12 benchmark source/map snapshots and full replays are retained under the
benchmark ID above. Offline decoded event traces are in the conversation's
`work/server-replay-analysis/scouted-validation/` directory. This opponent's
source remains frozen after the comparison.
