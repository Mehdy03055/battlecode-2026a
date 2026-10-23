#pragma once
#include "tactics.h"

inline Tactics tactics_monolith() {
    Tactics t;
    t.name = "monolith";
    // Specialist: Quantom (98% wins). Mostly economy, one big central group (448 gems).
    // tune-wolf (E40): wolf map (E37: the experts take 62 % of their gems on wolf groups): packs by one or two
    // champions, banking at the experts' median deposit (27 gems).
    t.wolfPairs = true;
    t.depGems = 27; t.depMidGems = 13;
    return t;
}
