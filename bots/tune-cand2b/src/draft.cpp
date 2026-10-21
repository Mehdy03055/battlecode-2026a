#include "draft.h"
#include "common.h"
#include "params.h"
#include <vector>
#include "script_data.h"
#include "mapfp.h"

namespace {
using D = bc::champion_draft;

// Compositions that win most often among the top ten teams on each official
// map (ranked matches of 15 October), recognised by size and camp layout.
// Unknown maps fall back to a general order.
std::vector<D> preferred() {
    const int w = bc::map::width(), h = bc::map::height();
    const int groups = int(bc::map::camp_groups().size());
    const int size = int(bc::draft::team_size());
    std::vector<D> order;
    // Maps with a recorded specialist script: draft in the specialist's order,
    // so our bodies get the same entity indices (and spawn tiles) as the recording.
    for (int i = 0; i < kScriptMapCount; ++i)
        if (kScriptMaps[i].w == w && kScriptMaps[i].h == h && kScriptMaps[i].groups == groups && kScriptMaps[i].fp == mapFingerprint())
            for (int k = 0; k < kScriptMaps[i].nDraft; ++k) order.push_back(static_cast<D>(kScriptMaps[i].draft[k]));
    if (order.empty() && P_DRAFT_MODE == 1) {
        if (w == 41 && h == 41 && groups == 20) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // collision 1.0.2: 22/24 vs 17/24 (E11); 0.0.3: Ren, Stellar, C&I (Nyxius)
        else if (w == 71 && h == 71 && groups == 30) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // corners 1.0.2: 24/24 locally vs 16/24 (sprint 2, E04)
        else if (w == 30 && h == 30 && groups == 10) order = {D::vendetta, D::willow, D::vesper_vale, D::ryth, D::varg};  // elkring 1.0.2: 23/24 vs 16/24 (E04)
        else if (w == 80 && h == 80 && groups == 30) order = {D::varg, D::cassi_and_issac, D::vendetta};
        else if (w == 40 && h == 40 && groups == 16) order = {D::cassi_and_issac, D::ren, D::ryth, D::stellar};
        else if (w == 90 && h == 30 && groups == 42) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // lanes 1.0.2: 22/24 vs 12/24 (E11)
        else if (w == 50 && h == 50 && groups == 22) order = {D::ren, D::varg, D::vendetta, D::ryth, D::cassi_and_issac};
        else if (w == 50 && h == 50 && groups == 20) order = {D::ren, D::varg, D::vendetta, D::ryth, D::cassi_and_issac};  // monolith since 1.0.0 (20 groups): 11/12 vs 8/12 (E06)
        else if (w == 31 && h == 31 && groups == 8) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // packs 1.0.2: 19/24 vs 16/24 (E11)
        else if (w == 50 && h == 50 && groups == 9) order = {D::cassi_and_issac, D::varg, D::stellar, D::tavi};
        else if (w == 30 && h == 80 && groups == 18) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth};  // rushbait-v2 1.0.2, with the elk route: 24/24 vs 14/24 (E09)
        else if (w == 50 && h == 65 && groups == 23) order = {D::cassi_and_issac, D::ryth, D::stellar, D::varg, D::tavi};  // pilgrimage: new team(4) 21/22; 2/2 vs wolves-alex
        else if (w == 41 && h == 30 && groups == 8) order = {D::cassi_and_issac, D::ryth, D::stellar, D::ren, D::varg};  // eight: Fish 25/26; 2/2 vs wolves-alex
        else if (w == 30 && h == 30 && groups == 6) order = {D::cassi_and_issac, D::stellar, D::ren};  // fragment 0.0.3: ren instead of varg, 10/10 locally (server 7/9 vs 27/56)
        else if (w == 40 && h == 40 && groups == 14) order = {D::cassi_and_issac, D::ryth, D::stellar, D::varg};  // interlock 0.0.3: PTN 23/24, Mite 19/23
        // Sprint 2 (patch 1.0.2), our weakest server maps: the Strength core of the meta (Vesper Vale, Vendetta) beat our
        // caster draft locally on two separate fields, 190/240 against 148/240 (docs/sprint2/JOURNAL.md, E04 and E09).
        else if (w == 100 && h == 100 && groups == 12) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // ambush
        else if (w == 31 && h == 31 && groups == 15) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // gold_rush (3 champions)
        else if (w == 51 && h == 40 && groups == 12) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // corridors
        // big_world: the server contradicts Vesper + Vendetta there (-15 vs expected, n = 104, 27 teams) and favours Vendetta +
        // C&I + Varg (+28, n = 36); this draft wins 21/24 locally against 19/24 for the Vesper one (E13).
        else if (w == 100 && h == 100 && groups == 24) order = {D::varg, D::cassi_and_issac, D::vendetta, D::ryth, D::tavi};
        else if (w == 40 && h == 40 && groups == 21) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // shortcut (4 champions)
        else if (w == 61 && h == 71 && groups == 28) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // fracture
        // Candidate 2: the same draft on the maps where the server does not already favour our caster draft (vs expected
        // <= +7 on 21/10) and both local fields gain at least 3 wins out of 24 (E11).
        else if (w == 45 && h == 45 && groups == 21) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // quadrants: 20/24 vs 12/24
        else if (w == 30 && h == 30 && groups == 14) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // reverse_spiral (4 champions): 18/24 vs 15/24
        else if (w == 45 && h == 35 && groups == 32) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // split: 22/24 vs 16/24
        else if (w == 40 && h == 40 && groups == 22) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // broken_curve (3 champions): 22/24 vs 13/24
        else if (w == 61 && h == 61 && groups == 11) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // concentrated_wealth: 19/24 vs 13/24
        else if (w == 31 && h == 31 && groups == 12) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // hooks (4 champions): 21/24 vs 17/24
        // islands: Vesper + Vendetta is at -2 vs expected on the server (n = 97, weak); Vendetta + C&I + Varg at +39 (n = 18);
        // this draft wins 21/24 locally against 19/24 for the Vesper one and 16/24 for the reference (E13).
        else if (w == 60 && h == 60 && groups == 46) order = {D::ryth, D::vendetta, D::cassi_and_issac, D::ren, D::varg};
        else if (w == 50 && h == 50 && groups == 16) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // starfish: 18/24 vs 13/24
    }
    // General order: two bodies first, then packed-camp clearers and stunners.
    const std::vector<D> general{D::cassi_and_issac, D::varg, D::stellar, D::tavi, D::ren,
                                 D::ryth, D::vendetta, D::prism, D::marcella, D::vesper_vale, D::willow};
    for (auto pick : general)
        if (std::find(order.begin(), order.end(), pick) == order.end()) order.push_back(pick);
    (void)size;
    return order;
}
} // namespace

void play_draft() {
    static std::vector<D> order;
    if (order.empty()) order = preferred();
    const auto mine = bc::draft::current_draft(bc::team::ally);
    for (auto pick : order)
        if (std::find(mine.begin(), mine.end(), pick) == mine.end()) {
            bc::draft::pick(pick);
            return;
        }
}
