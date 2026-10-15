#include "draft.h"
#include "common.h"
#include <vector>

// Cassi & Issac give two bodies for one pick; Varg splash and Stellar's area
// spell clear packed camps; Tavi buys in the field; Ren is a durable stunner.
void play_draft() {
    using D = bc::champion_draft;
    const std::vector<D> order{D::cassi_and_issac, D::varg, D::stellar, D::tavi, D::ren,
                               D::ryth, D::vendetta, D::prism, D::marcella, D::vesper_vale, D::willow};
    const auto mine = bc::draft::current_draft(bc::team::ally);
    for (auto pick : order)
        if (std::find(mine.begin(), mine.end(), pick) == mine.end()) {
            bc::draft::pick(pick);
            return;
        }
}
