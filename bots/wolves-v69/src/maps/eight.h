#pragma once
#include "tactics.h"

inline Tactics tactics_eight() {
    Tactics t;
    t.name = "eight";
    // Elk pairs and trios (132 gems) near both spawns. The whole squad: 12/12 against v63, v14 and the
    // camper (8/12 without), 454 rounds vs idle (472).
    t.squad = true;
    // Server challenges vs the top 6 (v50): we died 7-19 times per game (contest 51-78) while they lost 0-4:
    // we stayed in losing fights (4 wounded vs 6) because the in-fight stance bonus lowered the exit to 0.41.
    t.breakRatio = 0.85f;
    t.stance = 1.0f;
    // corners showed it on the server (v52: 129 -> 309 gems on average vs the top 6): stay on our half,
    // avoid sighted enemies, engage only when clearly ahead.
    t.midFactor = 0.25f;
    t.midline = 0.40f;
    t.dangerFactor = 0.2f;
    t.engage = 2.0f;
    return t;
}
