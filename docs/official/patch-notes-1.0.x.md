# Patch notes 1.0.0, 1.0.1, 1.0.2 (copied from the site on 21/10/2026)

Source: https://2026a.battlecode.co.uk/game/patch-notes (signed in). Engine version of local runs: `cambc` 3.0.4 reports `engineVersion` 1.0.2.

## Patch 1.0.0 Notes - Week 2 (published 2026-10-20 05:34 UTC)

### Cassi
- Health: 700 → 600
- Health per shard: 71.25 → 65
- Strength per shard: 3.5 → 3
- Focus per shard: 15 → 13

### Issac
- Health per shard: 95 → 80
- Strength per shard: 4.75 → 3

We felt that Cassi and Issac was overly picked on every map and thus are toning them down a little. We wish to keep their niche of having the highest base stats (combined) in the early game, but heavily reduce their scaling into mid-late game.

### Stellar
- Focus: 100 → 85
- Strength: 35 → 30
- Focus per shard: 10 → 9

### Varg
- Strength: 50 → 40

### Ren
- Strength: 40 → 35
- Focus per shard: 10 → 9

### Ryth
- Strength: 50 → 45

### Marcella
- Passive: gain 2 gold per gem tributed, and stun immunity
- Focus: 50 → 60
- Focus per shard: 10 → 15

### Willow
- Strength: 45 → 55
- Focus: 105 → 120

### Vesper Vale
- Passive bonus gold: 20% → 33%
- Strength: 45 → 50

### Vendetta
- Strength per shard: 5 → 6

### Prism
- Passive focus per gem: 0.2 → 1
- Health per shard: 75 → 60
- Strength per shard: 3.5 → 2.5
- Focus per shard: 10 → 8

### Tavi
- Stun damage (S2): 2.2 × Focus → 1.4 × Focus
- Strength: 35 → 45

### Heart of Ruin (new, 12th champion)
- Melee
- Passive: increases damage dealt by up to 50% based on missing % health (50% bonus at 0% health, 25% at 50%, 0% at 100%). Applies to all damage sources (abilities and basic attack).
- Health 1000 (+100 per shard), Strength 40 (+5 per shard), Focus 100 (+15 per shard)
- S1: shield self for 1.5 × Focus for 5 turns
- S2: 2-tile range dash. On landing, deals 1.75 × Focus and stuns enemies/camps for 1 turn within Chebyshev radius 1 of the landing tile.

### Camps
- Wolf: gems 22 → 4, gold 90 → 40
- Elk: gems 36 → 15, gold 160 → 90, range 3 → 4
- Gem cluster: health 500 → 120, gems 24 → 7
- Gold cluster: health 500 → 120, gold 35 → 20
- Monolith: range 3 → 5
- Golem (new): health 5000, strength 120, range 4, gold 160, gems 36, respawn 80 rounds

"We felt that games were ending way too quickly, and so are toning down gold and gem income per camp. The listed numbers are so low as we plan to alter the value of camp groups through the use of Gem and Gold clusters." "Some camps were getting cheesed by Stellar, Prism, Ryth and other champions that have long ranged damage", hence the new ranges. Golem is "a bridge between the regular camps and Monolith".

### System
- Kill reward gold: 50 → 100
- Ward cooldown: 1 → 10
- Altar lock health: 3 → 5

### Breaking SDK details
New enum values for the new camp and champion, and a new dash ability structure (`ability_dash` / `AbilityDash`). Old submissions relying on the old patterns fail to compile.

## Patch 1.0.1 Notes (published 2026-10-20 19:05 UTC)

### Heart of Ruin (emergency nerf, "near 100% usage rates in top ladder")
- Strength per shard: 5 → 4
- Focus per shard: 15 → 12

### Ladder
A submission that no longer compiles after a patch is marked "invalid bot", with a 24-hour grace period before it starts auto-losing ranked matches.

## Patch 1.0.2 Notes (published 2026-10-21 01:31 UTC)

### Stellar
- Health: 750 → 650
- Health per shard: 75 → 65
- Focus: 85 → 70
- Focus per shard: 9 → 7

### Heart of Ruin
- Strength: 40 → 30
- Strength per shard: 4 → 3.5
- Dash landing damage (S2): 1.75 × Focus → 1.5 × Focus

### Ren
- Stun damage (S1): 1.25 × Focus → 0.75 × Focus

"Focus champions have a lot of front loaded damage ... extremely high pick rates all across the board."

### Vesper Vale
- Health: 900 → 1000
- Strength: 50 → 55

### Vendetta
- Health: 800 → 1000

### Tavi
- Health: 750 → 900
- Focus: 100 → 110

"Strength champions are struggling to endure the amount of burst in the game."

### Prism
- Passive focus per gem: 1 → 1.5
