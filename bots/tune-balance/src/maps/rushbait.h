#pragma once
#include "tactics.h"

inline Tactics tactics_rushbait() {
    Tactics t;
    t.name = "rushbait";
    // Engine 0.0.3, 30x80: the spawns touch in the middle, one altar at each end (37 steps away). Top teams
    // (>= 1800, 18-19/10: Intercontinental Fish, Let's LARP again, Valenki) clear our own wolf lane with the whole
    // team, one wolf every 9-10 rounds (first capture r18, ours r45), and bank ~66 gems at the altar at the end of
    // that lane; 96% of their captures are on our side of the holes. Until now the map was not recognised here
    // (default tactics: everyone on a different wolf).
    t.squad = true;
    t.cycle = {{13, 31}, {13, 26}, {13, 21}, {13, 16}, {13, 12}};  // our wolves, from the spawn to the altar
    t.spawnA = {11, 38};
    t.sym = 2;
    t.cycleRing = true;
    // Our Stellar waited 812 rounds on the spawn, hit every turn by an enemy standing on its own spawn (19/10).
    t.spawnShelter = true;
    // Bank at the end of the lane: g6 and g8 are 15 and 11 steps from the altar. The default (22 gems within 30
    // steps) sent the carrier to the altar after every wolf: 27.5 deposits of 22 gems per game on the server.
    t.depGems = 30;  // 88 before 20/10 (22 wolves at 4 gems)
    t.depMidGems = 15;  // 44 before 20/10
    t.depMidDist = 20;  // 15 before 20/10
    return t;
}
