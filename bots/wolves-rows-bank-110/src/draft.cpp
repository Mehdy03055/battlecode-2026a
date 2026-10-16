#include <cambc.h>
#include "draft.h"
#include "config.h"
#include "policy.h"
#include <algorithm>
#include <array>

void play_draft() {
    using D = cambc::champion_draft;
    std::array<D,11> order{D::tavi,D::varg,D::vendetta,D::ryth,D::ren,
        D::cassi_and_issac,D::stellar,D::marcella,D::vesper_vale,D::prism,D::willow};
    if constexpr (draft_mode == 1)
        order = {D::cassi_and_issac,D::stellar,D::ryth,D::ren,D::prism,
            D::tavi,D::varg,D::vendetta,D::marcella,D::vesper_vale,D::willow};
    if constexpr (draft_mode == 2)
        order = {D::cassi_and_issac,D::tavi,D::varg,D::vendetta,D::ryth,
            D::ren,D::stellar,D::marcella,D::vesper_vale,D::prism,D::willow};
    if constexpr (draft_mode == 3 || draft_mode == 4)
        order = {D::cassi_and_issac,D::stellar,D::tavi,D::varg,D::ryth,
            D::ren,D::vendetta,D::marcella,D::vesper_vale,D::prism,D::willow};
    if constexpr (draft_mode == 4) {
        const auto groups=cambc::map::camp_groups();
        std::size_t largest=0;float total_damage=0;
        for (const auto& g : groups) {
            largest=std::max(largest,g.camps().size());
            for (const auto& c : g.camps()) total_damage+=c.base_stats().base_strength;
        }
        if (groups.size()<=10 && largest>=4 && total_damage<300)
            order={D::varg,D::cassi_and_issac,D::stellar,D::tavi,D::ryth,
                D::ren,D::vendetta,D::marcella,D::vesper_vale,D::prism,D::willow};
    }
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
