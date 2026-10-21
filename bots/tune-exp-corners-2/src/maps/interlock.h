#pragma once
#include "tactics.h"

inline Tactics tactics_interlock() {
    Tactics t;
    t.name = "interlock";
    // Specialist: Fish (C&I, Ren, Ryth, Stellar). Altars are close to every group: bank often.
    t.midFactor = 0.5f;  // experiment: farm away from the middle line (our deaths cluster there)
    return t;
}
