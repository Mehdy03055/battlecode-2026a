#pragma once
#include "tactics.h"

inline Tactics tactics_elkring() {
    Tactics t;
    t.name = "elkring";
    // Specialist: PTN (C&I, Stellar, Varg, Ryth, Ren). Small map, groups close together, 12-15 deaths/game for us.
    t.midFactor = 0.5f;  // experiment: farm away from the middle line (our deaths cluster there)
    // Mite (71% over 456 games) sends the whole squad around the four kobold groups next to the spawn:
    // g0 (3,6) at round ~18, g2 (9,2) ~33, g4 (3,12) ~56, then g9 (3,19); Varg alone takes g6 (19,2).
    // Capture every ~15 rounds. We started with g4 (the farthest of them) and needed ~40 rounds per capture.
    t.cycle = {{3, 6}, {9, 2}, {3, 12}, {19, 2}, {3, 19}, {26, 9}};
    t.spawnA = {1, 1};
    t.mitePurchases = true;  // first shards: 1 durability, 2 bruiser health, then power (focus or strength)
    // altarWatch 9 (v56, against the local camper) kept the bags unbanked on the server: both altars counted as
    // "hot" 67-87% of the rounds in 8 decoded losses (1-18 deposits/game, 36-360 gems). Mite meets the same
    // pressure and banks 20-25 times. Off: still beats the camper locally (1008-0 on both sides).
    t.altarWatch = 0;
    t.altarExpedition = false;  // tried: the squad escorts carriers to guarded altars; no gain against the camper (865 vs 799 rounds)
    t.squad = true;  // the whole team follows one shared target
    // v65 lost 1 / 6 paired games against v62 here (set 2, E29): the v62 retreat until the replay diagnosis.
    t.recallV62 = true;
    return t;
}
