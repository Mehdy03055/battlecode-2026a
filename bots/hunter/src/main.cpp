// Sparring bot modelled on the top teams' fights (Fish on eight): the whole team moves as one stack,
// walks toward the opponent's half, and every champion hits the same target (lowest health among visible
// enemies, Stellar/Tavi/Cassi first) with attacks and damage/stun spells. When no enemy is in sight the stack
// clears the nearest camp so it also scores. A stand-in to measure our deaths in team fights locally.
#include <cambc.h>
#include <algorithm>
#include <vector>
namespace bc = cambc;
using bc::vec2;

static int cheb(vec2 a, vec2 b) { return int(a.chebyshev_distance(b)); }

static void stepToward(vec2 goal, int stop) {
    auto& me = bc::self();
    if (!me.can_move() || cheb(me.position(), goal) <= stop) return;
    auto walls = bc::map::walls() | bc::map::holes() | bc::map::altars() | bc::map::spawn_region(bc::team::enemy) |
                 bc::vision::camp_tiles() | bc::vision::champion_tiles();
    walls.set(me.position(), false);
    bc::bitboard ar; ar.clear(); ar.draw_chebyshev(goal, stop); ar &= ~walls;
    if (ar.is_empty()) return;
    bc::distance_field field; bc::bitboard visited;
    field.compute(walls, ar, visited);
    const vec2 p = me.position(); vec2 best = p; int bd = field.get(p);
    for (int dx = -1; dx <= 1; ++dx) for (int dy = -1; dy <= 1; ++dy) {
        vec2 q{p.x + dx, p.y + dy};
        if ((!dx && !dy) || q.x < 0 || q.y < 0 || q.x >= bc::map::width() || q.y >= bc::map::height() || walls.is_set(q)) continue;
        if (field.get(q) < bd) { bd = field.get(q); best = q; }
    }
    if (best != p) { try { me.move_absolute(best); } catch (const std::exception&) {} }
}

int main() {
    while (true) {
        try {
            if (bc::is_draft()) {
                using D = bc::champion_draft;
                const D order[] = {D::ren, D::stellar, D::cassi_and_issac, D::ryth, D::varg};
                const auto mine = bc::draft::current_draft(bc::team::ally);
                for (auto p : order)
                    if (std::find(mine.begin(), mine.end(), p) == mine.end()) { bc::draft::pick(p); break; }
            } else {
                auto& me = bc::self();
                if (me.is_alive() && !me.is_recalling()) {
                    const vec2 p = me.position();
                    // Recall when low; heal on spawn.
                    if (me.health() < me.max_health() * 0.3f && !bc::map::spawn_region(bc::team::ally).is_set(p)) {
                        try { me.recall(); } catch (const std::exception&) {}
                    } else {
                        // Team centre: the stack moves together.
                        int sx = 0, sy = 0, n = 0;
                        for (const auto& a : bc::vision::champions(bc::team::ally)) { try { if (a.is_alive()) { sx += a.position().x; sy += a.position().y; ++n; } } catch (const std::exception&) {} }
                        const vec2 centre = n ? vec2{sx / n, sy / n} : p;
                        // Focus: lowest effective health among visible enemies off their spawn.
                        std::optional<bc::champion> focus; float best = 1e9f;
                        for (const auto& e : bc::vision::champions(bc::team::enemy)) {
                            try {
                                if (!e.is_alive() || bc::map::spawn_region(bc::team::enemy).is_set(e.position())) continue;
                                const auto t = e.champion_name();
                                float v = e.health() * ((t == bc::champion_type::stellar || t == bc::champion_type::tavi || t == bc::champion_type::cassi) ? 0.6f : 1.0f);
                                if (v < best) { best = v; focus = e; }
                            } catch (const std::exception&) {}
                        }
                        if (focus) {
                            const vec2 fp = focus->position();
                            for (const auto& a : me.abilities()) {
                                if (a.info() && a.is_ready() && (a.is_damage() || a.is_cc()) && me.can_cast()) {
                                    try { if (a.use(*focus)) break; } catch (const std::exception&) {}
                                }
                            }
                            if (me.can_attack() && cheb(p, fp) <= me.attack_range()) { try { me.attack(*focus); } catch (const std::exception&) {} }
                            else stepToward(fp, me.attack_range());
                        } else {
                            // No enemy: keep the stack together and clear the nearest camp toward the enemy half.
                            if (n > 1 && cheb(p, centre) > 3) stepToward(centre, 1);
                            else {
                                std::optional<bc::camp> camp; int bd = 999;
                                for (const auto& c : bc::vision::camps()) { try { int d = cheb(p, c.position()); if (d < bd) { bd = d; camp = c; } } catch (const std::exception&) {} }
                                if (camp) {
                                    if (me.can_attack() && cheb(p, camp->position()) <= me.attack_range()) { try { me.attack(*camp); } catch (const std::exception&) {} }
                                    else stepToward(camp->position(), me.attack_range());
                                } else {
                                    const auto es = bc::map::spawn_region(bc::team::enemy).positions();
                                    if (!es.empty()) stepToward(es[0], 6);
                                }
                            }
                        }
                        // Bank gems at the nearest altar.
                        if (me.gem_count() >= 40) {
                            const auto alt = bc::map::altars().positions();
                            vec2 g = p; int bd2 = 999;
                            for (auto x : alt) if (cheb(p, x) < bd2) { bd2 = cheb(p, x); g = x; }
                            if (bd2 <= 1) { try { me.submit_gems(g); } catch (const std::exception&) {} }
                            else stepToward(g, 1);
                        }
                    }
                }
            }
        } catch (const std::exception&) {}
        bc::end_turn();
    }
}
