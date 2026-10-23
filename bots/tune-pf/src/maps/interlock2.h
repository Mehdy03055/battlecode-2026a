#pragma once
#include "tactics.h"

inline Tactics tactics_interlock2() {
    Tactics t;
    t.name = "interlock2";
    // Interlock as edited on 17 October (14 groups instead of 16). The whole squad: 12/12 against v63, v14
    // and the camper (8/12 without), 636 rounds vs idle (685).
    t.squad = true;
    return t;
}
