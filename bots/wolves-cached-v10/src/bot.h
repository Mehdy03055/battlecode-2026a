#pragma once
#include <cambc.h>
#include <vector>

namespace wolves { inline const char* phase = "start"; }
class Bot {
    struct Threat { cambc::vec2 position; float strength; int range; };
    std::vector<Threat> threats;
    struct Group {
        cambc::map::camp_group object;
        cambc::bitboard tiles;
        cambc::vec2 anchor;
        float base_hp = 0, base_damage = 0, local_damage = 0;
        std::vector<float> member_hp;
        std::vector<bool> known_dead;
        bool was_cleared = false;
        int altar_distance = 0, respawn_until = 0;
        explicit Group(cambc::map::camp_group g);
    };
    std::vector<Group> groups;
    std::vector<cambc::champion> allies, enemy_champions;
    std::vector<cambc::camp> physical_camps;
    std::vector<cambc::camp> seen_camps() const;
    std::vector<cambc::champion> seen_enemies() const;
    cambc::bitboard terrain, altar_goals;
    std::vector<cambc::vec2> altars;
    int shop_profile = 0;
    int observed_task = -1, observed_task_since = 0;
    int dedicated_group = -1, varg_rank = -1;
    int rank = -1, target = -1, bought = 0, stuck = 0;
    cambc::vec2 last_position{-1,-1};
    bool initialized = false, walked = false, recovering = false, coalition_enabled = false;
    void initialize();
    void shop();
    void claim(int group);
    void plan_write(int offset, int value);
    void release_capture();
    int coalition_task();
    bool move_to(cambc::bitboard goals, bool dash = true, bool clear_jam = false);
    float danger(cambc::vec2 p);
    bool fight(int group, bool enemies);
    int select_camp();
    int select_camp_solo();
    bool bank();
    bool retreat();
public:
    void play_turn();
};
