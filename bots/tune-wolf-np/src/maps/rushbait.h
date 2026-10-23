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
    // Since 1.0.0 (sprint 2) our wolves are worth 4 gems (11 for g4); the four elk groups on our side of the wall
    // (g11, g13, g15, g17: an elk and two clusters, 22-29 gems) are worth five to seven times more. The squad loops
    // on them, from the spawn towards the far altar. Wolf route of engine 0.0.3: (13,31) (13,26) (13,21) (13,16) (13,12).
    t.cycle = {{13, 50}, {13, 55}, {13, 60}, {13, 65}};
    t.spawnA = {11, 38};
    t.sym = 2;
    t.cycleRing = true;
    // Our Stellar waited 812 rounds on the spawn, hit every turn by an enemy standing on its own spawn (19/10).
    t.spawnShelter = true;
    // Bank at the end of the lane: g6 and g8 are 15 and 11 steps from the altar. The default (22 gems within 30
    // steps) sent the carrier to the altar after every wolf: 27.5 deposits of 22 gems per game on the server.
    // Engine 1.0.0 divides the gems by ~3: bank at 30 (15 within 20 steps of an altar) instead of 88/44 within 15.
    // Elks + these thresholds: 23/24 locally against 14/24 for the wolf route (sprint 2, E05).
    t.depGems = 30;
    t.depMidGems = 15;
    t.depMidDist = 20;
    return t;
}
