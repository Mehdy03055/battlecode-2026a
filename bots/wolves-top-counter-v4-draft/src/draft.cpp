#include <cambc.h>
#include "draft.h"
#include "config.h"
#include "policy.h"
#include <algorithm>
#include <array>

void play_draft() {
    using D = cambc::champion_draft;
    // Core proven by the live top-team drafts: Varg + Cassi/Issac + Ryth.
    // This order naturally fills maps that allow only three picks, while
    // preserving a durable front line and a second control/damage option
    // when four or five picks are available.
    std::array<D,11> order{D::varg,D::cassi_and_issac,D::ryth,D::ren,D::stellar,
        D::tavi,D::prism,D::willow,D::vendetta,D::marcella,D::vesper_vale};
    const auto policy=classify_policy();
    const std::array<std::uint8_t,4> record{0x48,0x57,3,static_cast<std::uint8_t>(policy)};
    cambc::draft_memory=record;
    if(policy==Policy::hub)
        order={D::ryth,D::stellar,D::prism,D::ren,D::tavi,
            D::cassi_and_issac,D::varg,D::vendetta,D::marcella,D::vesper_vale,D::willow};
    const auto chosen = cambc::draft::current_draft(cambc::team::ally);
    for (auto pick : order)
        if (std::find(chosen.begin(),chosen.end(),pick)==chosen.end()) {
            cambc::draft::pick(pick);
            return;
        }
}
