#pragma once
#include "tactics.h"

inline Tactics tactics_swirl() {
    Tactics t;
    t.name = "swirl";
    // Engine 0.0.3. The cycle is a priority list used every time the squad picks a target, not only the
    // opening: with EvilMangohh's opening {(20,8), (13,12), (8,18), (19,13)} the squad went back to the two
    // gold-only clusters (20,8) and (8,18) at every respawn (13.8 gold-only captures per game on the server,
    // 1.5 for the top teams). Top teams (>= 1800, 18-19/10) loop on our wolf pack and the two centre camps.
    t.squad = true;
    t.cycle = {{13, 12}, {19, 13}, {24, 15}};  // g18 (88 gems), g10, g11
    t.spawnA = {27, 7};
    return t;
}
