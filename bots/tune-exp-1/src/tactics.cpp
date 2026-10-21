#include "maps/all.h"
#include <cstring>
static bool m_named(const Tactics& t) { return std::strcmp(t.name, "default") != 0; }

const Tactics& tactics() {
    static const Tactics chosen = [] {
        const int w = cambc::map::width(), h = cambc::map::height();
        const int groups = int(cambc::map::camp_groups().size());
    if (w == 61 && h == 71 && groups == 28) {  // 01fracture: variant tune-exp-1
        Tactics t = Tactics(); if (!m_named(t)) t.name = "01fracture"; t.depGems = 41; t.depMidGems = 20; t.squad = true; t.cycleRing = true; t.cycle = {{20,4}, {34,10}, {43,8}, {15,24}, {1,33}, {34,33}}; t.spawnA = {1,1}; t.sym = 2;
        return t;
    }
    if (w == 40 && h == 40 && groups == 21) {  // 01shortcut: variant tune-exp-1
        Tactics t = Tactics(); if (!m_named(t)) t.name = "01shortcut"; t.depGems = 50; t.depMidGems = 25; t.squad = true; t.cycleRing = true; t.cycle = {{12,25}, {38,38}, {19,19}}; t.spawnA = {18,25}; t.sym = 1;
        return t;
    }
    if (w == 30 && h == 30 && groups == 10) {  // 00elkring: variant tune-exp-1
        Tactics t = tactics_elkring(); if (!m_named(t)) t.name = "00elkring"; t.depGems = 22; t.depMidGems = 11; t.squad = true; t.cycleRing = true; t.cycle = {{3,6}, {9,2}, {3,12}, {3,20}, {19,2}}; t.spawnA = {0,0}; t.sym = 2;
        return t;
    }
    if (w == 71 && h == 71 && groups == 30) {  // 00corners: variant tune-exp-1
        Tactics t = tactics_corners(); if (!m_named(t)) t.name = "00corners"; t.depGems = 22; t.depMidGems = 11; t.squad = true; t.cycleRing = true; t.cycle = {{9,41}, {17,22}, {33,32}, {12,16}, {33,35}, {36,32}}; t.spawnA = {13,33}; t.sym = 0;
        return t;
    }
    if (w == 100 && h == 100 && groups == 12) {  // 00ambush: variant tune-exp-1
        Tactics t = tactics_ambush(); if (!m_named(t)) t.name = "00ambush"; t.depGems = 37; t.depMidGems = 18; t.squad = true; t.cycleRing = true; t.cycle = {{20,43}, {31,44}, {55,34}}; t.spawnA = {3,3}; t.sym = 2;
        return t;
    }
    if (w == 100 && h == 100 && groups == 24) {  // 01big_world: variant tune-exp-1
        Tactics t = Tactics(); if (!m_named(t)) t.name = "01big_world"; t.depGems = 36; t.depMidGems = 18; t.squad = true; t.cycleRing = true; t.cycle = {{88,3}, {60,10}, {73,24}}; t.spawnA = {78,11}; t.sym = 2;
        return t;
    }
    if (w == 51 && h == 40 && groups == 12) {  // 01corridors: variant tune-exp-1
        Tactics t = Tactics(); if (!m_named(t)) t.name = "01corridors"; t.depGems = 53; t.depMidGems = 26; t.squad = true; t.cycleRing = true; t.cycle = {{21,19}, {8,19}, {17,19}}; t.spawnA = {24,0}; t.sym = 1;
        return t;
    }
    if (w == 31 && h == 31 && groups == 15) {  // 01gold_rush: variant tune-exp-1
        Tactics t = Tactics(); if (!m_named(t)) t.name = "01gold_rush"; t.depGems = 11; t.depMidGems = 5; t.squad = true; t.cycleRing = true; t.cycle = {{3,8}, {14,3}, {25,5}}; t.spawnA = {1,16}; t.sym = 2;
        return t;
    }
    if (w == 50 && h == 50 && groups == 9) {  // 00rows: variant tune-exp-1
        Tactics t = tactics_rows(); if (!m_named(t)) t.name = "00rows"; t.depGems = 26; t.depMidGems = 13; t.squad = true; t.cycleRing = true; t.cycle = {{18,4}, {31,4}, {42,4}}; t.spawnA = {2,2}; t.sym = 2;
        return t;
    }
    if (w == 30 && h == 80 && groups == 18) {  // 00rushbait_v2: variant tune-exp-1
        Tactics t = tactics_rushbait(); if (!m_named(t)) t.name = "00rushbait_v2"; t.depGems = 29; t.depMidGems = 14; t.squad = true; t.cycleRing = true; t.cycle = {{13,30}, {13,25}, {13,20}, {13,15}, {12,49}, {12,54}}; t.spawnA = {11,38}; t.sym = 2;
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
