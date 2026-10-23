// Map dumper for engine 1.0.0 (balance change of 20/10): same output as bots/mapdump (docs/maps/new format),
// with golems ('L'), plus the engine settings, the camp designs and the champion designs, to check the patch notes.
#include <cambc.h>
#include <iostream>
#include <string>
#include <vector>
#include <variant>
namespace bc = cambc;

static char kindChar(const bc::camp& c) {
    if (c.is_wolf()) return 'W';
    if (c.is_elk()) return 'K';
    if (c.is_gem_cluster()) return 'G';
    if (c.is_gold_cluster()) return 'g';
    if (c.is_monolith()) return 'M';
    return 'L';  // golem (new camp of engine 1.0.0) or any other unknown kind
}

static void dump() {
    const int w = bc::map::width(), h = bc::map::height();
    std::vector<std::string> g(h, std::string(w, '.'));
    auto put = [&](const bc::bitboard& b, char c) { for (auto p : b.positions()) g[p.y][p.x] = c; };
    put(bc::map::bushes(), '"');
    put(bc::map::holes(), 'o');
    put(bc::map::walls(), '#');
    put(bc::map::altars(), 'A');
    put(bc::map::spawn_region(bc::team::ally), 'S');
    put(bc::map::spawn_region(bc::team::enemy), 'E');
    std::cout << "MAP " << w << "x" << h << " sym=" << int(bc::map::symmetry()) << " teamsize=" << bc::draft::team_size() << "\n";
    int gi = 0;
    std::vector<int> seenKinds;
    std::vector<std::string> campLines;
    for (const auto& grp : bc::map::camp_groups()) {
        std::cout << "group " << gi << " gems=" << grp.gem_value() << " gold=" << grp.gold_value() << " respawn=" << grp.max_respawn_timer() << " :";
        for (const auto& c : grp.camps()) {
            const auto p = c.spawn_position();
            const char k = kindChar(c);
            g[p.y][p.x] = k;
            std::cout << " " << k << "(" << p.x << "," << p.y << ")";
            const int kind = int(c.kind());
            bool seen = false;
            for (int s : seenKinds) seen |= s == kind;
            if (!seen) {
                seenKinds.push_back(kind);
                try {
                    const auto s = c.base_stats();
                    campLines.push_back("CAMP " + std::string(1, k) + " kind=" + std::to_string(kind) + " health=" + std::to_string(s.base_health) +
                                        " strength=" + std::to_string(s.base_strength) + " range=" + std::to_string(s.base_attack_range) +
                                        " vision=" + std::to_string(s.vision_radius));
                } catch (const std::exception& e) {
                    campLines.push_back("CAMP " + std::string(1, k) + " kind=" + std::to_string(kind) + " error " + e.what());
                }
            }
        }
        std::cout << "\n";
        ++gi;
    }
    for (int y = 0; y < h; ++y) std::cout << g[y] << "\n";
    for (const auto& l : campLines) std::cout << l << "\n";
    namespace k = bc::constants;
    std::cout << "SETTINGS kill_gold=" << k::kill_gold << " assist_gold=" << k::assist_gold << " passive_gold=" << k::passive_gold
              << " ward_cooldown=" << k::ward_cooldown << " altar_lock_hits=" << k::altar_lock_hits << " winning_gems=" << k::winning_gems
              << " max_rounds=" << k::max_rounds << " respawn_time=" << k::respawn_time << " capture_time=" << k::capture_time << "\n";
    for (const auto& ch : bc::champion_designs) {
        try {
            const auto s = ch.base_stats();
            std::cout << "CHAMP " << bc::to_string(ch.champion_name()) << " health=" << s.base_health << "+" << s.health_growth
                      << " strength=" << s.base_strength << "+" << s.strength_growth << " focus=" << s.base_focus << "+" << s.focus_growth
                      << " range=" << s.base_attack_range << " campmult=" << s.camp_damage_multiplier;
            for (const auto& a : ch.abilities()) {
                if (!a.info()) continue;
                std::visit([](const auto& i) {
                    if constexpr (requires { i.modifier; }) std::cout << " | modifier=" << i.modifier;
                    if constexpr (requires { i.range; }) std::cout << " range=" << i.range;
                    if constexpr (requires { i.radius; }) std::cout << " radius=" << i.radius;
                }, *a.info());
            }
            std::cout << "\n";
        } catch (const std::exception& e) {
            std::cout << "CHAMP error " << e.what() << "\n";
        }
    }
    std::cout << std::flush;
}

int main() {
    bool done = false;
    while (true) {
        if (bc::is_draft()) {
            if (!done) {
                done = true;
                try { dump(); } catch (const std::exception& e) { std::cout << "DUMP error " << e.what() << std::endl; }
            }
            try { bc::draft::pick(bc::champion_draft::varg); } catch (const std::exception&) {}
        }
        bc::end_turn();
    }
}
