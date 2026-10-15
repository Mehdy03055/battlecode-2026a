#include "draft.h"
#include "common.h"
#include "params.h"
#include <vector>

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
    if (P_DRAFT_MODE == 1) {
        if (w == 41 && h == 41 && groups == 20) order = {D::cassi_and_issac, D::ren, D::stellar};
        else if (w == 71 && h == 71 && groups == 30) order = {D::cassi_and_issac, D::stellar, D::ren, D::ryth, D::varg};
        else if (w == 30 && h == 30 && groups == 10) order = {D::cassi_and_issac, D::stellar, D::ren, D::ryth, D::prism};
        else if (w == 80 && h == 80 && groups == 30) order = {D::cassi_and_issac, D::varg, D::vendetta};
        else if (w == 40 && h == 40 && groups == 16) order = {D::cassi_and_issac, D::ren, D::ryth, D::stellar};
        else if (w == 90 && h == 30 && groups == 42) order = {D::cassi_and_issac, D::ren, D::stellar, D::varg, D::tavi};
        else if (w == 50 && h == 50 && groups == 22) order = {D::cassi_and_issac, D::varg, D::stellar, D::tavi, D::ren};
        else if (w == 31 && h == 31 && groups == 8) order = {D::cassi_and_issac, D::stellar, D::ren};
        else if (w == 50 && h == 50 && groups == 9) order = {D::cassi_and_issac, D::varg, D::stellar, D::tavi};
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
    if (bc::map::width()==50 && bc::map::height()==50 && bc::map::camp_groups().size()==9)
        order={D::cassi_and_issac,D::stellar,D::tavi,D::varg,D::ryth,D::ren,D::vendetta,D::prism,D::marcella,D::willow,D::vesper_vale};
    const auto mine = bc::draft::current_draft(bc::team::ally);
    for (auto pick : order)
        if (std::find(mine.begin(), mine.end(), pick) == mine.end()) {
            bc::draft::pick(pick);
            return;
        }
}
