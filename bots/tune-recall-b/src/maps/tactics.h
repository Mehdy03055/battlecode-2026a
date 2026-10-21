#pragma once
// One Tactics record per map: the knobs that differ between maps, tuned from the
// specialists' replays (docs/research/DIAGNOSTIC-TOP.md) and from server series.
// Each map has its own file in this folder; unknown maps use the defaults below.
#include <cambc.h>
#include <vector>
#include <utility>

struct Tactics {
    const char* name = "default";
    // Banking: deposit at this many gems, or at depMidGems when an altar is within depMidDist.
    int depGems = 44, depMidGems = 22, depMidDist = 30;
    // Recovery: go home to heal below these health fractions (Varg separately).
    float lowHp = 0.35f, lowHpVarg = 0.35f;
    bool cassiFollowsIssac = false;
    // Fights: leave a lost fight below escapeHp; flee/dive thresholds on the local strength ratio.
    float escapeHp = 0.4f, callFlee = 0.6f, dive = 1.0f, engage = 1.4f, stance = 1.35f;
    // A fight is left when (our hp x dps) / (theirs) x stance falls below this (0.55 kept us in 4-vs-6 fights).
    float breakRatio = 0.55f;
    // Where to farm: groups past the middle line are worth midFactor times as much; farming
    // near recent enemy sightings without a buddy is worth loneFactor times as much.
    float midline = 0.42f, midFactor = 1.0f, loneFactor = 0.55f;
    // Groups within 8 tiles of an enemy seen in the last 30 rounds are worth dangerFactor times as much.
    float dangerFactor = 0.4f;
    // Squad doctrine: the whole team follows one shared target (what Mite does on packs).
    bool squad = false;
    // Recorded squad route: group centres (x, y) in the frame of spawn A, visited in this order
    // whenever the squad picks a target; spawnA is a tile of the A spawn (decides if we are mirrored).
    std::vector<std::pair<int, int>> cycle;
    std::pair<int, int> spawnA{0, 0};
    // Shard purchases one by one instead of by emblem (Mite on elkring: 1 durability, 2 bruiser health, then
    // power with a health shard every sixth). 0 = our usual emblem plan.
    bool mitePurchases = false;
    // Altars with an enemy seen within this many tiles in the last 30 rounds are not walked to (0 = ignore).
    int altarWatch = 0;
    // The squad escorts a carrier to an enemy-held altar instead of leaving the bag unbanked.
    bool altarExpedition = false;
    int sym = 2;  // map symmetry of the route: 0 flips x, 1 flips y, 2 both
    // Every champion near a captured group stands on a free tile of it: rewards are shared by all allies on the
    // tiles, so the gold reaches everyone (one capturer took it all and Cassi/Stellar never bought a shard).
    bool shareRewards = false;
    // Big camps (contest monolith, stampede herd): count the damage a party really takes (monsters die one by one)
    // and let the whole team share it, instead of asking one body to tank the group's total strength.
    bool teamTank = false;
    // The recorded cycle as a ring: the squad takes the next usable group after the one it just took, instead
    // of the first usable group of the list. A group about to respawn counts as usable, so the list sent the
    // squad back to the start of the route before its end (rushbait-v2: the last wolf was skipped).
    bool cycleRing = false;
    // Enemies standing on their own spawn (not fought, kept out of `enemies`) can still hit us where the spawns
    // touch (rushbait-v2): count them as danger on the safe paths, and heal on a spawn tile out of their reach,
    // waiting at most four turns once above 60% health. Off elsewhere: waiting on the spawn until healed.
    bool spawnShelter = false;
    // tune-recall-b: the v62 retreat on this map (camp awake = health below maximum, walk home under fire, 55 %, no elk
    // waves), instead of v65's (awake state from the engine, out of reach then recall, computed threshold, waves).
    bool recallV62 = false;
};

const Tactics& tactics();  // chosen from the map size and camp layout
