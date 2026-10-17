#pragma once
#include "tactics.h"

inline Tactics tactics_collision() {
    Tactics t;
    t.name = "collision";
    // Specialist: Univardisty (91% wins): Ren + Stellar + Tavi, no Cassi & Issac, so no linked deaths.
    // Our deaths here are the highest of any map (12/game): stay cautious and keep Cassi behind Issac.
    t.lowHp = 0.55f; t.lowHpVarg = 0.70f; t.cassiFollowsIssac = true;
    t.midFactor = 0.5f;  // experiment: farm away from the middle line (our deaths cluster there)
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
