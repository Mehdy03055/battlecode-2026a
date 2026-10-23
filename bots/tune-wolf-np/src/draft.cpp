#include "draft.h"
#include "common.h"
#include "params.h"
#include <vector>
#include <string_view>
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
    // tune-prism: Prism, Vesper Vale, Marcella, Vendetta, Ryth on every map (the team size cuts the list; no Heart of Ruin),
    // instead of the per-map drafts and the recorded scripts' drafts (the scripts then stay off: foreign composition).
    if (P_PRISM_CARRY && !P_WOLF_PAIRS) order = {D::prism, D::vesper_vale, D::marcella, D::vendetta, D::ryth};
    // tune-wolf-np: on the wolf maps, the experts' drafts (docs/sprint2/data/experts/<map>.txt) without Prism, Heart of
    // Ruin replaced (its dash is not played by this bot).
    if (P_WOLF_PAIRS) {
        const std::string_view n = tactics().name;
        if (n == "rows") order = {D::vendetta, D::vesper_vale, D::marcella, D::ryth};
        else if (n == "collision") order = {D::vesper_vale, D::ryth, D::ren};
        else if (n == "monolith") order = {D::vesper_vale, D::ryth, D::marcella, D::vendetta, D::varg};
        else if (n == "gemfight") order = {D::vesper_vale, D::ryth, D::ren, D::marcella};
        else if (n == "goldrush") order = {D::vesper_vale, D::vendetta, D::marcella};
    }
    // Maps with a recorded specialist script: draft in the specialist's order,
    // so our bodies get the same entity indices (and spawn tiles) as the recording.
    for (int i = 0; i < kScriptMapCount && order.empty(); ++i)
        if (kScriptMaps[i].w == w && kScriptMaps[i].h == h && kScriptMaps[i].groups == groups && kScriptMaps[i].fp == mapFingerprint())
            for (int k = 0; k < kScriptMaps[i].nDraft; ++k) order.push_back(static_cast<D>(kScriptMaps[i].draft[k]));
    if (order.empty() && P_DRAFT_MODE == 1) {
        if (w == 41 && h == 41 && groups == 20) order = {D::ren, D::stellar, D::cassi_and_issac};  // collision: Nyxius (90%), 16/16 locally
        else if (w == 71 && h == 71 && groups == 30) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // corners 1.0.2: 24/24 locally vs 16/24 (sprint 2, E04)
        else if (w == 30 && h == 30 && groups == 10) order = {D::vendetta, D::willow, D::vesper_vale, D::ryth, D::varg};  // elkring 1.0.2: 23/24 vs 16/24 (E04)
        else if (w == 80 && h == 80 && groups == 30) order = {D::varg, D::cassi_and_issac, D::vendetta};
        else if (w == 40 && h == 40 && groups == 16) order = {D::cassi_and_issac, D::ren, D::ryth, D::stellar};
        else if (w == 90 && h == 30 && groups == 42) order = {D::cassi_and_issac, D::ren, D::ryth, D::stellar, D::varg};
        else if (w == 50 && h == 50 && groups == 22) order = {D::ren, D::varg, D::vendetta, D::ryth, D::cassi_and_issac};
        else if (w == 50 && h == 50 && groups == 20) order = {D::ren, D::varg, D::vendetta, D::ryth, D::cassi_and_issac};  // monolith since 1.0.0 (20 groups): 11/12 vs 8/12 (E06)
        else if (w == 31 && h == 31 && groups == 8) order = {D::cassi_and_issac, D::stellar, D::ren};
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
        else if (w == 100 && h == 100 && groups == 24) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // big_world
        else if (w == 40 && h == 40 && groups == 21) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // shortcut (4 champions)
        else if (w == 61 && h == 71 && groups == 28) order = {D::vesper_vale, D::vendetta, D::marcella, D::ryth, D::varg};  // fracture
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
