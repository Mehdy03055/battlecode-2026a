#pragma once
#include "tactics.h"

inline Tactics tactics_eight() {
    Tactics t;
    t.name = "eight";
    // Elk pairs and trios (132 gems) near both spawns. The whole squad: 12/12 against v63, v14 and the
    // camper (8/12 without), 454 rounds vs idle (472).
    t.squad = true;
    return t;
}
