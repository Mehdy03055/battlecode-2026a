#pragma once
#include "tactics.h"

inline Tactics tactics_corners() {
    Tactics t;
    t.name = "corners";
    // Specialist: Fish (C&I, Ren, Ryth, Stellar, Varg). The four central gem groups decide the game and are
    // fought over from round ~22; we lose that fight every time, so this map is first in line for fight work.
    t.midFactor = 0.5f;  // experiment: farm away from the middle line (our deaths cluster there)
    return t;
}
