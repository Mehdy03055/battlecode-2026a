#pragma once
#include "tactics.h"

inline Tactics tactics_packs() {
    Tactics t;
    t.name = "packs";
    // Engine 0.0.3: Fish, KratosMessi, Pantheon, PTN open (8,2) r20-26 then (16,2) r41-66, then (11,17) / (18,12).
    t.squad = true;
    t.cycle = {{8, 2}, {16, 2}, {11, 17}, {18, 12}};
    t.spawnA = {1, 1};
    // Specialist: Mite (C&I, Ren, Stellar), tiny two-wolf groups worked by the whole squad (kill 17, transit 8).
    return t;
}
