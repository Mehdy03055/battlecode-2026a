#include "maps/all.h"
#include "maps/fiches.h"

static Tactics base() {
    {
        const int w = cambc::map::width(), h = cambc::map::height();
        const int groups = int(cambc::map::camp_groups().size());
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
    }
}

// Sprint 2 (tune-gems): the per-map fiche (maps/s2_<map>.h, generated from the experts) goes over the base record.
const Tactics& tactics() {
    static const Tactics chosen = [] {
        Tactics t = base();
        applyFiche(t, cambc::map::width(), cambc::map::height(), int(cambc::map::camp_groups().size()));
        return t;
    }();
    return chosen;
}
