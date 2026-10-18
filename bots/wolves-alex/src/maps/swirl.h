#pragma once
#include "tactics.h"

inline Tactics tactics_swirl() {
    Tactics t;
    t.name = "swirl";
    // Engine 0.0.3: EvilMangohh 19/21 opens (20,8) r45, (13,12) r56, (8,18) r64, then (19,13).
    t.squad = true;
    t.cycle = {{20, 8}, {13, 12}, {8, 18}, {19, 13}};
    t.spawnA = {27, 7};
    return t;
}
