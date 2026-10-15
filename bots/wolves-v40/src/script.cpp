#include "script.h"
#include <iostream>
#include <vector>

namespace bc = cambc;
using bc::vec2;

namespace {
int dist(vec2 a, vec2 b) { return int(a.chebyshev_distance(b)); }
}

void ScriptBot::setup() {
    inited = true;
    const int w = bc::map::width(), h = bc::map::height(), g = int(bc::map::camp_groups().size());
    for (int i = 0; i < kScriptMapCount; ++i)
        if (kScriptMaps[i].w == w && kScriptMaps[i].h == h && kScriptMaps[i].groups == g) map = &kScriptMaps[i];
    if (!map) { std::cout << "script: no map" << std::endl; return; }
    const int mine = int(bc::self().champion_name());
    for (int i = 0; i < map->nTypes; ++i)
        if (map->types[i].type == mine) st = &map->types[i];
    if (!st) { std::cout << "script: type " << int(bc::self().champion_name()) << " not in script" << std::endl; return; }
    // The whole recorded squad must be on our team.
    const auto allies = bc::champions(bc::team::ally);
    if (int(allies.size()) != map->nTypes) { std::cout << "script: allies " << allies.size() << std::endl; return; }
    for (int i = 0; i < map->nTypes; ++i) {
        bool found = false;
        for (const auto& a : allies)
            if (int(a.champion_name()) == map->types[i].type) found = true;
        if (!found) { std::cout << "script: missing type " << map->types[i].type << std::endl; return; }
    }
    // Orientation: the first recorded move starts from our spawn or its mirror.
    for (std::size_t i = 0; i < std::size_t(st->n); ++i)
        if (st->a[i].kind == 4) {
            const vec2 first{st->a[i].fx, st->a[i].fy};
            const vec2 here = bc::self().position();
            if (here == first) { mirror = false; usable = true; }
            else if (here == vec2{w - 1 - first.x, h - 1 - first.y}) { mirror = true; usable = true; }
            break;
        }
}

bool ScriptBot::play_turn() {
    if (!inited) setup();
    if (!usable || desync) return false;
    auto& me = bc::self();
    const int round = int(bc::round_number());
    const int w = bc::map::width(), h = bc::map::height();
    auto tr = [&](int x, int y) { return mirror ? vec2{w - 1 - x, h - 1 - y} : vec2{x, y}; };
    while (cursor < std::size_t(st->n) && st->a[cursor].r < round) ++cursor;
    if (cursor >= std::size_t(st->n)) return false;
    bool any = false;
    try {
        while (cursor < std::size_t(st->n) && st->a[cursor].r == round) {
            const SAct& a = st->a[cursor++];
            any = true;
            const vec2 from = tr(a.fx, a.fy), to = tr(a.tx, a.ty);
            switch (a.kind) {
            case 4:
                if (me.position() != from) { std::cout << "script desync pos r" << round << " at " << me.position().x << "," << me.position().y << " want " << from.x << "," << from.y << " cur" << cursor << std::endl; desync = true; return false; }
                if (!me.move_absolute(to)) { std::cout << "script move fail r" << round << std::endl; desync = true; return false; }
                break;
            case 5: {
                bool done = false;
                for (const auto& c : bc::vision::camps())
                    if (c.position() == to) { me.attack(c); done = true; break; }
                if (!done) {
                    for (const auto& e : bc::vision::champions(bc::team::enemy))
                        if (e.position() == to) { me.attack(e); break; }
                }
                break;
            }
            case 6: {
                const auto abilities = me.abilities();
                if (a.slot < 0 || a.slot > 1) break;
                const auto& ab = abilities[a.slot];
                if (a.tk == 2) {
                    for (const auto& c : bc::vision::camps())
                        if (c.position() == to) { ab.use(c); break; }
                } else if (a.tk == 1) {
                    if (a.fx == 0 && a.fy == 0) ab.use();  // self target
                    else {
                        for (const auto& e : bc::vision::champions(bc::team::enemy))
                            if (e.position() == to) { ab.use(e); break; }
                    }
                } else {
                    ab.use(to);
                }
                break;
            }
            case 11: me.recall(); break;
            case 12: me.submit_gems(to); break;
            case 14: me.place_ward(to); break;
            case 100:
                for (int k = 0; k < a.tx; ++k) {
                    const auto item = bc::item_type(std::uint32_t(a.fx));
                    if (!me.can_buy(item)) { std::cout << "script buy fail r" << round << " item " << int(a.fx) << " gold " << me.gold_count() << std::endl; desync = true; return false; }
                    me.buy(item);
                }
                break;
            default: break;
            }
        }
    } catch (const std::exception& e) {
        std::cout << "script error: " << e.what() << " round=" << round << " type " << int(me.champion_name()) << " pos " << me.position().x << "," << me.position().y << " to " << int(st->a[cursor-1].tx) << "," << int(st->a[cursor-1].ty) << " mirror " << mirror << " kind " << int(st->a[cursor-1].kind) << " slot " << int(st->a[cursor-1].slot) << " tk " << int(st->a[cursor-1].tk) << std::endl;
        desync = true;
        return any;
    }
    return true;
}
