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
    // v50 vs the top 6: 0/6, 22-320 gems. Against Sneaky Bush our team spent rounds 20-170 fighting for the four
    // central groups their 2000-health Ryth holds and captured nothing before round 154; procless first farms
    // its own half (6 groups by round 80). Stay on our half, avoid sighted enemies, engage only when clearly ahead.
    // wolves-alex: own-half tactics off again (we won 15% of the engine-0.0.3 server games on corners). Locally 8/8
    // against v14 and the two hard models on both sides, 2/2 against the own-half version. To be confirmed on the server.
    // Server challenges vs the top 6 (v50): we died 7-19 times per game (contest 51-78) while they lost 0-4:
    // we stayed in losing fights (4 wounded vs 6) because the in-fight stance bonus lowered the exit to 0.41.
    t.breakRatio = 0.85f;
    t.stance = 1.0f;
    return t;
}
