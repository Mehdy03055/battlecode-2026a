#pragma once
#include "tactics.h"

inline Tactics tactics_expanse() {
    Tactics t;
    t.name = "expanse";
    // Pure race: the recorded script (script_data.h) plays it; this entry only matters after a desync.
    t.depGems = 120; t.depMidGems = 60; t.depMidDist = 15;
    return t;
}
