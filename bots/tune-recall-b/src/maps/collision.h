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
    // tune-recall-c (21/10): the old list {(10,5),(15,9),(19,13),(24,18)} (4, 4, 11 and 18 gems) kept the squad on the
    // wolves; our half also holds g16 (29,3) one elk + gem cluster, 22 gems, g18 (36,3) three elks + three gem clusters,
    // 66 gems, and g14 (21,3) one elk, 15 gems. Ring over the elk groups first (rich first), then the two gem groups of
    // the centre g6 (24,18) and g4 (19,13); g18 is worn down in waves (v65). Experts >= 1850 (1.0.2) open the other way
    // (g0-g2-g4-g6-g7, first g14 at 182, g16 at 382, g18 at 850): to watch in the set-3 games.
    t.cycle = {{29, 3}, {36, 3}, {21, 3}, {24, 18}, {19, 13}};
    t.cycleRing = true;
    t.spawnA = {4, 2};
    t.sym = 1;
    return t;
}
