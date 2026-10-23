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
    // Engine 0.0.3 specialists (Nyxius 16/18, hello 22/26, Sneaky Bush 19/26) all open g0 (10,5), g2 (15,9),
    // g4 (19,13), g6 (24,18) at rounds ~17/27/37 and bank at the single altar (27,20).
    t.squad = true;
    t.cycle = {{10, 5}, {15, 9}, {19, 13}, {24, 18}};
    t.spawnA = {4, 2};
    t.sym = 1;
    // tune-wolf (E40): wolf map (E37: the experts take 51 % of their gems on wolf groups): packs by one or two
    // champions, banking at the experts' median deposit (22 gems).
    t.wolfPairs = true;
    t.depGems = 22; t.depMidGems = 11;
    t.squad = false;  // tune-wolf: pairs instead of the whole squad
    return t;
}
