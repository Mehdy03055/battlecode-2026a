#pragma once
#include "tactics.h"

inline Tactics tactics_lanes() {
    Tactics t;
    t.name = "lanes";
    // Specialist: Nyxius / Mite: many tiny 22-24 gem groups, six solo workers. Almost no fights (4-5 deaths/game):
    // this map is lost on economy, so no extra caution (cautious tuning cost ~30 rounds of pace).
    return t;
}
