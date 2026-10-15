#pragma once
#include "common.h"
#include <utility>
#include <vector>

// Per-map plans copied from the team that wins most often on each map
// (scripts/topdb_plans.py). Groups and positions are in the frame of spawn A;
// the bot mirrors them through the map symmetry when it starts on spawn B.
enum Family { MON = 0, POW = 1, DUR = 2, TRE = 3, JUN = 4, HOM = 5, BRU = 6 };

struct BuildStep {
    int family, stat;  // stat: 0 strength, 1 focus, 2 health
};

struct TypePlan {
    bc::champion_type type;
    int open;                                  // first camp group attacked
    std::vector<std::pair<int, float>> prefs;  // share of camp hits per group
    std::vector<BuildStep> build;              // shard purchase order
    BuildStep tail;                            // then this forever
    std::vector<int> cycle;                    // camp order of this champion's party
};

struct MapPlan {
    const char* name = "";
    vec2 spawnA{0, 0};
    int symmetry = 2;
    std::vector<bc::champion_draft> draft;
    int deposit = 60;
    vec2 altar{-1, -1};
    float recallHp = 0.35f;
    float shopAfterCapture = 0.0f;
    std::vector<TypePlan> types;

    const TypePlan* forType(bc::champion_type t) const {
        for (const auto& p : types)
            if (p.type == t) return &p;
        return nullptr;
    }
};
