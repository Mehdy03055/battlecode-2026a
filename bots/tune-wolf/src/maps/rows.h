#pragma once
#include "tactics.h"

inline Tactics tactics_rows() {
    Tactics t;
    t.name = "rows";
    // Pure race: the recorded script (script_data.h) plays it, the dense bot (rows/) is the fallback.
    // tune-wolf (E40): wolf map (E37: the experts take 81 % of their gems on wolf groups): packs by one or two
    // champions, banking at the experts' median deposit (26 gems).
    t.wolfPairs = true;
    t.depGems = 26; t.depMidGems = 13;
    return t;
}
