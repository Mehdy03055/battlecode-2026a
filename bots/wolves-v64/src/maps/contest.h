#pragma once
#include "tactics.h"

inline Tactics tactics_contest() {
    Tactics t;
    t.name = "contest";
    // Two monoliths (20000 health, 200 damage per turn on the nearest champion, 200 gems, respawn 150);
    // every other camp gives only gold. Top games mostly reach round 2000 (loser median 0 gems), where
    // lifetime gold earned breaks the tie. We took our first monolith at round ~1000.
    // Tried teamTank: first monolith at ~1140 rounds vs idle instead of ~1740, but against v62 the team bled
    // on the monolith and was then hunted down (77 deaths, 0/4): at round 2000 gold earned decides.
    t.teamTank = false;
    return t;
}
