#pragma once
#include "tactics.h"

inline Tactics tactics_packs() {
    Tactics t;
    t.name = "packs";
    // Specialist: Mite (C&I, Ren, Stellar), tiny two-wolf groups worked by the whole squad (kill 17, transit 8).
    t.squad = true;  // experiment: squad doctrine (local pace cost on packs: none)
    return t;
}
