#pragma once
#include "tactics.h"

inline Tactics tactics_stampede() {
    Tactics t;
    t.name = "stampede";
    // Every camp gives only gold except the herd at the east edge (6 elks + 6 gem clusters, 360 gems,
    // respawn 60), shared by both teams: three herds win. Hitting one elk wakes the whole herd (360
    // damage per turn on the nearest champion), so it only falls to the whole team at once.
    // Top teams finish around round 700 (Mite 95%); we farmed gold for 2000 rounds without a gem.
    t.squad = true;
    t.teamTank = true;
    t.shareRewards = false;  // tried: gold reaches everyone, but the herd falls later (1304 vs 1164 rounds vs idle, 8 games)
    return t;
}
