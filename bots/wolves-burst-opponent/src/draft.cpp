#include <cambc.h>
#include "draft.h"
#include "config.h"
#include <algorithm>
#include <array>
void play_draft() {
    using D=cambc::champion_draft;
    std::array<D,11> order{D::ryth,D::stellar,D::prism,D::ren,D::tavi,
        D::cassi_and_issac,D::varg,D::vendetta,D::marcella,D::vesper_vale,D::willow};
    if constexpr (burst_profile == 1)
        order={D::willow,D::ren,D::ryth,D::varg,D::tavi,D::stellar,D::prism,
            D::cassi_and_issac,D::vendetta,D::marcella,D::vesper_vale};
    const auto picked=cambc::draft::current_draft(cambc::team::ally);
    for (const auto champion : order)
        if (std::find(picked.begin(),picked.end(),champion)==picked.end()) {
            cambc::draft::pick(champion);return;
        }
}
