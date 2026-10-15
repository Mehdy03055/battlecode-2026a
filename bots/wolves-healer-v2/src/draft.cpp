#include <cambc.h>
#include "draft.h"
#include "config.h"
#include <algorithm>
#include <array>

void play_draft() {
    using D = cambc::champion_draft;
    std::array<D,11> order{D::willow,D::ren,D::ryth,D::varg,D::tavi,D::stellar,D::prism,
        D::cassi_and_issac,D::vendetta,D::marcella,D::vesper_vale};
    const auto chosen = cambc::draft::current_draft(cambc::team::ally);
    for (auto pick : order)
        if (std::find(chosen.begin(),chosen.end(),pick)==chosen.end()) {
            cambc::draft::pick(pick);
            return;
        }
}
