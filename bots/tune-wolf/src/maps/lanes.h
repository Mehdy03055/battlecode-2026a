#pragma once
#include "tactics.h"

inline Tactics tactics_lanes() {
    Tactics t;
    t.name = "lanes";
    // Specialist: Nyxius / Mite: many tiny 22-24 gem groups, six solo workers. Almost no fights (4-5 deaths/game):
    // this map is lost on economy, so no extra caution (cautious tuning cost ~30 rounds of pace).
    // Deaths are only 1/game here while the top teams capture twice as many groups: we avoid every
    // group near a recent sighting and lose the economy, so play bolder.
    t.dangerFactor = 1.0f; t.loneFactor = 1.0f;
    // tune-wolf (E40): no wolfPairs here: the pairs cost 35 % of our gems locally (4 series out of 4).
    return t;
}
