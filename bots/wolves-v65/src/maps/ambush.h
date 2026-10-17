#pragma once
#include "tactics.h"

inline Tactics tactics_ambush() {
    Tactics t;
    t.name = "ambush";
    // 100x100, every group 40+ tiles from spawn and guarded by elks (2400 health): lone champions took ~16
    // captures in 1100 rounds and died to camps. The whole squad together: 1088 -> 726 rounds vs idle,
    // 18/18 against v63, v14 and the camper. A home cycle (20,44 / 31,44 / 31,49 / 55,34) was not better
    // (708 rounds vs idle but 15/18 against fighters). Top teams finish around round 557.
    t.squad = true;
    // procless (100% on ambush, no deaths, ~500 rounds) loops on three groups only: elk+wolf (106 gems),
    // elk pair (72), centre elks (120). Same loop for our squad: 4/4 against v64, 692-826 rounds against v14.
    t.cycle = {{21, 44}, {31, 44}, {56, 34}};
    t.spawnA = {3, 4};
    return t;
}
