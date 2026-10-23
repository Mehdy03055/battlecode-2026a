#pragma once
#include "tactics.h"

inline Tactics tactics_gemfight() {
    Tactics t;
    t.name = "gemfight";
    // 30x30, 19 groups, 4 champions.
    // tune-wolf (E40): wolf map (E37: the experts take 62 % of their gems on wolf groups): packs by one or two
    // champions, banking at the experts' median deposit (26 gems).
    t.wolfPairs = true;
    t.depGems = 26; t.depMidGems = 13;
    return t;
}
