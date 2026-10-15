#pragma once
#include "tactics.h"

inline Tactics tactics_elkring() {
    Tactics t;
    t.name = "elkring";
    // Specialist: PTN (C&I, Stellar, Varg, Ryth, Ren). Small map, groups close together, 12-15 deaths/game for us.
    t.midFactor = 0.5f;  // experiment: farm away from the middle line (our deaths cluster there)
    t.squad = true;  // experiment: squad doctrine (local pace cost on packs: none)
    return t;
}
