#pragma once
#include <cambc.h>

// Several gem-only groups beside the same altar form one contested hub.
// Independent workers arrive unsupported; control champions can clear and
// defend these short resource cycles together.
inline bool clustered_gem_hub() {
    const auto groups=cambc::map::camp_groups();
    for(const auto altar:cambc::map::altars().positions()) {
        int nearby=0;
        for(const auto& group:groups) {
            if(group.gold_value()!=0 || group.gem_value()<48)continue;
            bool close=false;
            for(const auto& camp:group.camps())
                if(camp.spawn_position().chebyshev_distance(altar)<=6)close=true;
            if(close && ++nearby>=2)return true;
        }
    }
    return false;
}
