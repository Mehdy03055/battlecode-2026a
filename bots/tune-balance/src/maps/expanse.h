#pragma once
#include "tactics.h"

inline Tactics tactics_expanse() {
    Tactics t;
    t.name = "expanse";
    // Pure race: the recorded script (script_data.h) plays it; this entry only matters after a desync.
    t.depGems = 44; t.depMidGems = 22; t.depMidDist = 15;  // 120/60 before 20/10
    return t;
}
