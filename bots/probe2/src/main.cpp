// Mechanics probe: one champion hits the biggest camp group for a few turns, then backs off; every round
// it prints the health and awake state of that group's monsters (do they regenerate? do neighbours wake?).
#include <cambc.h>
#include <algorithm>
#include <iostream>
#include <vector>
namespace bc = cambc;
using bc::vec2;
static int cheb(vec2 a, vec2 b) { return int(a.chebyshev_distance(b)); }

int main() {
    int hitStart = -1;
    while (true) {
        try {
            if (bc::is_draft()) {
                using D = bc::champion_draft;
                const D order[] = {D::varg, D::stellar, D::ren, D::ryth, D::cassi_and_issac};
                const auto mine = bc::draft::current_draft(bc::team::ally);
                for (auto p : order)
                    if (std::find(mine.begin(), mine.end(), p) == mine.end()) { bc::draft::pick(p); break; }
            } else {
                auto& me = bc::self();
                const int round = int(bc::round_number());
                const auto allies = bc::champions(bc::team::ally);
                int rank = 0;
                for (int i = 0; i < int(allies.size()); ++i) if (allies[i] == me) rank = i;
                // Biggest group by gems.
                int bestG = -1, bestGems = -1, gi = 0;
                for (const auto& grp : bc::map::camp_groups()) { if (int(grp.gem_value()) > bestGems) { bestGems = int(grp.gem_value()); bestG = gi; } ++gi; }
                const auto grp = bc::map::camp_groups()[bestG];
                vec2 target = grp.camps()[0].spawn_position();
                const vec2 home = bc::map::spawn_region(bc::team::ally).positions()[0];
                if (rank != 0 && me.is_alive() && me.can_move()) {
                    // Out of the way: park well short of the camp.
                    const vec2 park{std::max(0, target.x - 12 - rank), std::min(bc::map::height() - 1, target.y)};
                    auto walls = bc::map::walls() | bc::map::holes() | bc::map::altars() | bc::vision::camp_tiles() | bc::vision::champion_tiles(); walls.set(me.position(), false);
                    bc::distance_field field; bc::bitboard visited, ar; ar.clear(); ar.draw_chebyshev(park, 2); ar &= ~walls;
                    field.compute(walls, ar, visited);
                    const vec2 p = me.position(); vec2 best = p; int bd = field.get(p);
                    for (int dx = -1; dx <= 1; ++dx) for (int dy = -1; dy <= 1; ++dy) {
                        vec2 q{p.x + dx, p.y + dy};
                        if ((!dx && !dy) || q.x < 0 || q.y < 0 || q.x >= bc::map::width() || q.y >= bc::map::height() || walls.is_set(q)) continue;
                        if (field.get(q) < bd) { bd = field.get(q); best = q; }
                    }
                    if (best != p) { try { me.move_absolute(best); } catch (const std::exception&) {} }
                }
                if (rank == 0 && me.is_alive()) {
                    vec2 goal = target;
                    bool attacking = hitStart < 0 || round < hitStart + 4;
                    if (!attacking) goal = vec2{(target.x + 2 * home.x) / 3, (target.y + 2 * home.y) / 3};
                    if (attacking && cheb(me.position(), target) <= me.attack_range()) {
                        for (const auto& c : bc::vision::camps())
                            if (c.position() == target && me.can_attack()) { me.attack(c); if (hitStart < 0) hitStart = round; }
                    } else if (me.can_move() && cheb(me.position(), goal) > 1) {
                        auto walls = bc::map::walls() | bc::map::holes() | bc::map::altars() | bc::vision::camp_tiles() | bc::vision::champion_tiles(); walls.set(me.position(), false);
                        bc::distance_field field; bc::bitboard visited, ar; ar.clear(); ar.draw_chebyshev(goal, attacking ? me.attack_range() : 1);
                        ar &= ~walls; field.compute(walls, ar, visited);
                        if (round % 50 == 0) std::cout << "field " << field.get(me.position()) << " goals " << ar.count() << std::endl;
                        const vec2 p = me.position(); vec2 best = p; int bd = field.get(p);
                        for (int dx = -1; dx <= 1; ++dx) for (int dy = -1; dy <= 1; ++dy) {
                            vec2 q{p.x + dx, p.y + dy};
                            if ((!dx && !dy) || q.x < 0 || q.y < 0 || q.x >= bc::map::width() || q.y >= bc::map::height() || walls.is_set(q)) continue;
                            if (field.get(q) < bd) { bd = field.get(q); best = q; }
                        }
                        if (best != p) { try { me.move_absolute(best); } catch (const std::exception& e) { if (round % 50 == 0) std::cout << "movefail " << e.what() << std::endl; } }
                        else if (round % 50 == 0) std::cout << "nobest bd" << bd << " n10 " << field.get(vec2{1,0}) << " n11 " << field.get(vec2{1,1}) << std::endl;
                    }
                    if (round % 50 == 0) std::cout << "canmove " << me.can_move() << " P r" << round << " @" << me.position().x << "," << me.position().y << " tgt " << target.x << "," << target.y << std::endl;
                    if (hitStart >= 0 && round <= hitStart + 40) {
                        std::cout << "R" << round << " me@" << me.position().x << "," << me.position().y << " hp" << me.health() << " |";
                        for (const auto& c : bc::vision::camps()) {
                            const auto sp = c.spawn_position();
                            bool inG = false;
                            for (const auto& m : grp.camps()) if (m.spawn_position() == sp) inG = true;
                            if (inG) std::cout << " (" << sp.x << "," << sp.y << " hp" << c.health() << (c.is_awake() ? " AWAKE" : c.is_asleep() ? " sleep" : " dead") << ")";
                        }
                        std::cout << std::endl;
                    }
                }
            }
        } catch (const std::exception& e) { std::cout << "ERR " << e.what() << std::endl; }
        bc::end_turn();
    }
}
