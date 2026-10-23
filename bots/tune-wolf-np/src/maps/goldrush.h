#pragma once
#include "tactics.h"

inline Tactics tactics_goldrush() {
    Tactics t;
    t.name = "goldrush";
    // 31x31, 15 groups, 3 champions; the other 50 %: the monolith.
    // tune-wolf (E40): wolf map (E37: the experts take 50 % of their gems on wolf groups): packs by one or two
    // champions, banking at the experts' median deposit (11 gems).
    t.wolfPairs = true;
    t.depGems = 11; t.depMidGems = 6;
    return t;
}
