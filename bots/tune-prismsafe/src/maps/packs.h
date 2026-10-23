#pragma once
#include "tactics.h"

inline Tactics tactics_packs() {
    Tactics t;
    t.name = "packs";
    // Engine 0.0.3: Fish, KratosMessi, Pantheon, PTN open (8,2) r20-26 then (16,2) r41-66, then (11,17) / (18,12).
    t.squad = true;
    // tune-recall-c (21/10): read as a priority list, the old cycle {(8,2),(16,2),(11,17),(18,12)} always found one of
    // the two wolf groups available and the squad never reached the centre (ranked 3057dfff, lost 248-1020: 0 centre
    // capture, 17 wolf captures for 8 gems, while the opponent took the two centre groups 29 times from round 24).
    // The centre groups g2 (11,17) and g3 (19,13) hold 4 gem clusters and 5 gold clusters each (28 gems, no monster that
    // hits, respawn 50): a ring over both, with our elk pair g6 (23,2) after them, which the squad takes while the centre
    // respawns. Wolves only through pickGroup when none of these is usable. Experts >= 1850 (1.0.2): loops g2-g3.
    t.cycle = {{11, 17}, {19, 13}, {23, 2}};
    t.cycleRing = true;
    t.spawnA = {1, 1};
    // Specialist: Mite (C&I, Ren, Stellar), tiny two-wolf groups worked by the whole squad (kill 17, transit 8).
    return t;
}
