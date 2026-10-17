#pragma once
#include "tactics.h"

inline Tactics tactics_corners() {
    Tactics t;
    t.name = "corners";
    // Specialist: Fish (C&I, Ren, Ryth, Stellar, Varg). The four central gem groups decide the game and are
    // fought over from round ~22; we lose that fight every time, so this map is first in line for fight work.
    // procless (79% on the edited corners, ~383 rounds, no deaths): each champion farms alone, middle groups
    // included. Dropping our middle-line discount: 467 -> 405 rounds vs idle, 4/4 vs v64, 16/16 overall.
    t.midFactor = 1.0f;
    // Server challenges vs the top 6 (v50): we died 7-19 times per game (contest 51-78) while they lost 0-4:
    // we stayed in losing fights (4 wounded vs 6) because the in-fight stance bonus lowered the exit to 0.41.
    t.breakRatio = 0.85f;
    t.stance = 1.0f;
    return t;
}
