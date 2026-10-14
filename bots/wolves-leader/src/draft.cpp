#include <cambc.h>
#include "draft.h"
#include "config.h"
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
    if constexpr (draft_mode == 3)
        order = {D::cassi_and_issac,D::stellar,D::tavi,D::varg,D::ryth,
            D::ren,D::vendetta,D::marcella,D::vesper_vale,D::prism,D::willow};
    // Packs favor Varg; otherwise the order above is the experiment's control.
    const auto chosen = cambc::draft::current_draft(cambc::team::ally);
    for (auto pick : order)
        if (std::find(chosen.begin(),chosen.end(),pick)==chosen.end()) {
            cambc::draft::pick(pick);
            return;
        }
}
