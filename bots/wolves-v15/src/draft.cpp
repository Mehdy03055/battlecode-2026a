#include "draft.h"
#include "common.h"
#include "plans.h"
#include <vector>

namespace {
using D = bc::champion_draft;

// The specialist's composition on known maps, a general order elsewhere.
std::vector<D> preferred() {
    std::vector<D> order;
    const int groups = int(bc::map::camp_groups().size());
    if (const MapPlan* plan = findPlan(bc::map::width(), bc::map::height(), groups)) order = plan->draft;
    const std::vector<D> general{D::cassi_and_issac, D::varg, D::stellar, D::tavi, D::ren,
                                 D::ryth, D::vendetta, D::prism, D::marcella, D::vesper_vale, D::willow};
    for (auto pick : general)
        if (std::find(order.begin(), order.end(), pick) == order.end()) order.push_back(pick);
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
