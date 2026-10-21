#include "maps/all.h"
#include <cstring>
static bool m_named(const Tactics& t) { return std::strcmp(t.name, "default") != 0; }

const Tactics& tactics() {
    static const Tactics chosen = [] {
        const int w = cambc::map::width(), h = cambc::map::height();
        const int groups = int(cambc::map::camp_groups().size());
    if (w == 51 && h == 40 && groups == 12) {  // 01corridors: variant tune-exp-corridors-1
        Tactics t = Tactics(); if (!m_named(t)) t.name = "01corridors"; t.squad = true; t.cycleRing = true; t.sym = 1; t.depGems = 58; t.depMidGems = 29; t.cycle = {{21,19}, {17,19}, {8,19}, {29,19}}; t.spawnA = {24,0};
        return t;
    }
    if (w == 41 && h == 41 && groups == 20) return tactics_collision();
    if (w == 71 && h == 71 && groups == 30) return tactics_corners();
    if (w == 30 && h == 30 && groups == 10) return tactics_elkring();
    if (w == 80 && h == 80 && groups == 30) return tactics_expanse();
    if (w == 80 && h == 80 && groups == 24) return tactics_expanse();  // expanse as edited for engine 0.0.3
    if (w == 40 && h == 40 && groups == 16) return tactics_interlock();
    if (w == 90 && h == 30 && groups == 42) return tactics_lanes();
    if (w == 50 && h == 50 && groups == 22) return tactics_monolith();
    if (w == 31 && h == 31 && groups == 8) return tactics_packs();
    if (w == 50 && h == 50 && groups == 9) return tactics_rows();
    if (w == 60 && h == 50 && groups == 13) return tactics_stampede();
    if (w == 50 && h == 50 && groups == 14) return tactics_contest();
    if (w == 100 && h == 100 && groups == 12) return tactics_ambush();
    if (w == 41 && h == 30 && groups == 8) return tactics_eight();
    if (w == 40 && h == 40 && groups == 14) return tactics_interlock2();
    if (w == 45 && h == 30 && groups == 22) return tactics_swirl();
    if (w == 30 && h == 80 && groups == 18) return tactics_rushbait();
        return Tactics();
    }();
    return chosen;
}
