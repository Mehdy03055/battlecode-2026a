#pragma once
// tune-tp: maps where a teleport crystal pays (docs/sprint2/data/tp-shortcuts.txt, scripts/tp/shortcuts.cpp): at least two
// distinct jumps on a shortest walking route that save 6 rounds or more. Recognised by size and camp-group count.
#include <cambc.h>

inline bool tpMap() {
    static const bool yes = [] {
        const int w = cambc::map::width(), h = cambc::map::height();
        const int g = int(cambc::map::camp_groups().size());
        struct M { int w, h, g; };
        static const M maps[] = {
            {100, 100, 24},  // 01big_world: 24 jumps, best 59
            {50, 40, 17},    // 00great_wall: 24, best 29
            {40, 40, 51},    // 00road_of_riches: 22, best 118
            {80, 80, 14},    // 01starvation: 15, best 155
            {30, 80, 18},    // 00rushbait_v2: 15, best 52
            {40, 40, 21},    // 01shortcut: 14, best 98
            {61, 61, 11},    // 01concentrated_wealth: 13, best 84
            {30, 30, 19},    // 00gemfight: 12, best 30
            {51, 40, 12},    // 01corridors: 12, best 28
            {40, 40, 22},    // 01broken_curve: 12, best 14
            {50, 50, 9},     // 00rows: 11, best 35
            {35, 31, 34},    // 00lost_world: 10, best 24
            {45, 30, 22},    // 00swirl: 9, best 24
            {30, 30, 14},    // 00reverse_spiral: 8, best 102
            {61, 71, 28},    // 01fracture: 7, best 29
            {50, 40, 18},    // 00gem_fields: 6, best 31
            {100, 100, 12},  // 00ambush: 6, best 27
            {45, 45, 21},    // 00quadrants: 6, best 22
            {50, 65, 23},    // 00pilgrimage: 5, best 107
            {31, 31, 15},    // 01gold_rush: 4, best 30
            {50, 40, 28},    // 01the_farm: 4, best 12
            {50, 50, 14},    // 00contest: 4, best 10
            {40, 40, 14},    // 00interlock: 4, best 8
            {45, 35, 32},    // 00split: 2, best 17
            {50, 50, 29},    // 01elk_arena: 2, best 14
            {41, 41, 20},    // 00collision: 2, best 10
        };
        for (const auto& m : maps)
            if (m.w == w && m.h == h && m.g == g) return true;
        return false;
    }();
    return yes;
}
