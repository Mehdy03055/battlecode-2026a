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
    // Mite (94%) takes no gem: the whole team loops on the four central gold triads (105 gold, around the
    // altars between both monoliths) every 15-20 rounds, 100+ captures, and kills whoever bleeds on a
    // monolith (93 enemy deaths vs 8). Same loop for our squad: 12/12 against v64, v14 and the camper.
    t.squad = true;
    t.cycle = {{18, 27}, {27, 18}, {22, 31}, {31, 22}};
    t.spawnA = {3, 3};
    return t;
}
