#pragma once
#include <cambc.h>
#include <algorithm>
#include "hub_strategy.h"

enum class Policy : std::uint8_t { baseline, bank, dense, hub, wide };

// Classification is computed in the draft, which has a larger budget.
// Each champion then reads the same immutable team record at startup.
inline Policy classify_policy() {
    const auto groups=cambc::map::camp_groups();
    const auto altars=cambc::map::altars().positions();
    if(clustered_gem_hub(groups,altars))return Policy::hub;
    int heavy=0;
    for(const auto& g:groups) {
        float hp=0,damage=0;
        for(const auto& c:g.camps()){const auto stats=c.base_stats();hp+=stats.base_health;damage+=stats.base_strength;}
        if(g.camps().size()>=3 && damage>0 && damage<=90 && hp<=6000)++heavy;
    }
    if(heavy*2>=int(groups.size()))return Policy::dense;
    if(altars.size()>=12)return Policy::wide;
    if(altars.size()<=4 || altars.size()>=8)return Policy::bank;
    return Policy::baseline;
}

inline Policy recorded_policy() {
    const auto& record=cambc::draft_memory;
    if(record.size()>=4 && record[0]==std::byte{0x48} && record[1]==std::byte{0x57} && record[2]==std::byte{3}) {
        const auto value=std::to_integer<std::uint8_t>(record[3]);
        if(value<=static_cast<std::uint8_t>(Policy::wide))return static_cast<Policy>(value);
    }
    return Policy::baseline;
}
