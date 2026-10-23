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
    // tune-recall-c (21/10): no gold clusters in the loop any more (they give no gem; our two v62 ranked games here:
    // 0 gems). Without a cycle the squad picks its groups with pickGroup (still gold clusters, nothing else holds gems
    // short of the monoliths). A monolith plan is proposed in the journal (E30), not coded.
    t.spawnA = {3, 3};
    // Server challenges vs the top 6 (v50): we died 7-19 times per game (contest 51-78) while they lost 0-4:
    // we stayed in losing fights (4 wounded vs 6) because the in-fight stance bonus lowered the exit to 0.41.
    t.breakRatio = 0.85f;
    t.stance = 1.0f;
    return t;
}
