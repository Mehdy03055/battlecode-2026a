#include <cambc.h>
#include <algorithm>
#include <vector>
#include "draft.h"
void play_draft() {
 using D=cambc::champion_draft;
 const int w=cambc::map::width(), h=cambc::map::height(), n=cambc::map::camp_groups().size();
 std::vector<D> order;
 if(w==41 && h==41 && n==20) order={D::stellar,D::ren,D::tavi,D::ryth,D::vesper_vale,D::vendetta,D::cassi_and_issac,D::prism,D::marcella,D::willow,D::varg};
 if(w==71 && h==71 && n==30) order={D::willow,D::ren,D::ryth,D::varg,D::tavi,D::vesper_vale,D::vendetta,D::cassi_and_issac,D::stellar,D::prism,D::marcella};
 if(w==30 && h==30 && n==10) order={D::ryth,D::stellar,D::prism,D::ren,D::tavi,D::vesper_vale,D::vendetta,D::cassi_and_issac,D::marcella,D::willow,D::varg};
 if(w==80 && h==80 && n==30) order={D::cassi_and_issac,D::vendetta,D::varg,D::ryth,D::vesper_vale,D::stellar,D::prism,D::marcella,D::willow,D::ren,D::tavi};
 if(w==40 && h==40 && n==16) order={D::ryth,D::stellar,D::prism,D::ren,D::vesper_vale,D::vendetta,D::cassi_and_issac,D::marcella,D::willow,D::varg,D::tavi};
 if(w==90 && h==30 && n==42) order={D::cassi_and_issac,D::stellar,D::ryth,D::ren,D::prism,D::vesper_vale,D::vendetta,D::marcella,D::willow,D::varg,D::tavi};
 if(w==50 && h==50 && n==22) order={D::cassi_and_issac,D::stellar,D::tavi,D::varg,D::ryth,D::vesper_vale,D::vendetta,D::prism,D::marcella,D::willow,D::ren};
 if(w==31 && h==31 && n==8) order={D::stellar,D::ren,D::varg,D::ryth,D::vesper_vale,D::vendetta,D::cassi_and_issac,D::prism,D::marcella,D::willow,D::tavi};
 if(w==50 && h==50 && n==9) order={D::varg,D::ryth,D::cassi_and_issac,D::ren,D::vesper_vale,D::vendetta,D::stellar,D::prism,D::marcella,D::willow,D::tavi};
 if(order.empty()) order={D::cassi_and_issac,D::stellar,D::ren,D::ryth,D::varg,D::tavi,D::prism,D::vendetta,D::willow,D::marcella,D::vesper_vale};
 const auto mine=cambc::draft::current_draft(cambc::team::ally);
 for(auto p:order) if(std::find(mine.begin(),mine.end(),p)==mine.end()) {cambc::draft::pick(p);return;}
}
