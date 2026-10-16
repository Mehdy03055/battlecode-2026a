#pragma once
// One Tactics record per map: the knobs that differ between maps, tuned from the
// specialists' replays (docs/research/DIAGNOSTIC-TOP.md) and from server series.
// Each map has its own file in this folder; unknown maps use the defaults below.
#include <cambc.h>

struct Tactics {
    const char* name = "default";
    // Banking: deposit at this many gems, or at depMidGems when an altar is within depMidDist.
    int depGems = 44, depMidGems = 22, depMidDist = 30;
    // Recovery: go home to heal below these health fractions (Varg separately).
    float lowHp = 0.35f, lowHpVarg = 0.35f;
    bool cassiFollowsIssac = false;
    // Fights: leave a lost fight below escapeHp; flee/dive thresholds on the local strength ratio.
    float escapeHp = 0.4f, callFlee = 0.6f, dive = 1.0f, engage = 1.4f, stance = 1.35f;
    // Where to farm: groups past the middle line are worth midFactor times as much; farming
    // near recent enemy sightings without a buddy is worth loneFactor times as much.
    float midline = 0.42f, midFactor = 1.0f, loneFactor = 0.55f;
    // Groups within 8 tiles of an enemy seen in the last 30 rounds are worth dangerFactor times as much.
    float dangerFactor = 0.4f;
    // Squad doctrine: the whole team follows one shared target (what Mite does on packs).
    bool squad = false;
};

const Tactics& tactics();  // chosen from the map size and camp layout
