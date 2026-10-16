// Altar camper: a melee-heavy squad that walks to the altars, splits across them and attacks
// whatever champion comes into reach. A rough stand-in for teams that hold the altars (elkring).
#include <cambc.h>
#include <algorithm>
#include <vector>
namespace bc = cambc;
using bc::vec2;

static int cheb(vec2 a, vec2 b) { return int(a.chebyshev_distance(b)); }

int main() {
    while (true) {
        try {
            if (bc::is_draft()) {
                using D = bc::champion_draft;
                const D order[] = {D::ren, D::ryth, D::varg, D::stellar, D::cassi_and_issac};
                const auto mine = bc::draft::current_draft(bc::team::ally);
                for (auto p : order)
                    if (std::find(mine.begin(), mine.end(), p) == mine.end()) { bc::draft::pick(p); break; }
            } else {
                auto& me = bc::self();
                if (me.is_alive() && !me.is_recalling()) {
                    const auto altars = bc::map::altars().positions();
                    const auto allies = bc::champions(bc::team::ally);
                    int rank = 0;
                    for (int i = 0; i < int(allies.size()); ++i) if (allies[i] == me) rank = i;
                    const vec2 goal = altars.empty() ? me.position() : altars[rank % altars.size()];
                    // Fight first.
                    for (const auto& e : bc::vision::champions(bc::team::enemy)) {
                        try {
                            if (!e.is_alive()) continue;
                            for (const auto& a : me.abilities()) {
                                if (a.info() && a.is_ready() && (a.is_damage() || a.is_cc()) && cheb(me.position(), e.position()) <= 4 && me.can_cast()) {
                                    try { if (a.use(e)) break; } catch (const std::exception&) {}
                                }
                            }
                            if (me.can_attack() && cheb(me.position(), e.position()) <= me.attack_range()) { me.attack(e); break; }
                        } catch (const std::exception&) {}
                    }
                    if (me.can_move() && cheb(me.position(), goal) > 2) {
                        auto walls = bc::map::walls() | bc::map::holes() | bc::map::altars();
                        bc::distance_field field; bc::bitboard visited, root; root.clear(); root.set(goal, true);
                        bc::bitboard around; around.clear(); around.draw_chebyshev(goal, 1);
                        around &= ~walls;
                        field.compute(walls, around, visited);
                        const vec2 p = me.position();
                        vec2 best = p; int bd = field.get(p);
                        for (int dx = -1; dx <= 1; ++dx) for (int dy = -1; dy <= 1; ++dy) {
                            if (!dx && !dy) continue;
                            vec2 q{p.x + dx, p.y + dy};
                            if (q.x < 0 || q.y < 0 || q.x >= bc::map::width() || q.y >= bc::map::height() || walls.is_set(q)) continue;
                            int d = field.get(q);
                            if (d < bd) { bd = d; best = q; }
                        }
                        if (best != p) { try { me.move_absolute(best); } catch (const std::exception&) {} }
                    }
                }
            }
        } catch (const std::exception&) {}
        bc::end_turn();
    }
}
