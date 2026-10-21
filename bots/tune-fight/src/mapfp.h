#pragma once
// Fingerprint of the camp layout (spawn positions in group order): two versions of a map with the same
// size and group count (lanes, packs, collision were edited in place) must not share a script or tactics.
#include <cambc.h>
inline unsigned mapFingerprint() {
    unsigned long long h = 0, idx = 1;
    for (const auto& grp : cambc::map::camp_groups())
        for (const auto& c : grp.camps()) {
            const auto p = c.spawn_position();
            h = (h + idx * (unsigned long long)(p.x * 97 + p.y + 1)) % 1000000007ULL;
            ++idx;
        }
    return unsigned(h);
}
