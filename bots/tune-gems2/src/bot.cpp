#include <cstdio>
#include <cstring>
#include "bot.h"
#include "params.h"
#include <cmath>
#include <iostream>
#include <optional>
#include <span>
#include <variant>

namespace {
using CT = bc::champion_type;
constexpr std::uint16_t kFar = bc::distance_field::unreachable;
// Per-body byte: 0 free, g+1 squad follower, 0x40|(g+1) solo, 0x80|(g+1)
// capturing, 0xC0 away (dead, recalling, depositing or shopping).
constexpr std::uint8_t kAway = 0xC0;
constexpr int kMaxGroups = 63;
constexpr float kWaitCost = P_WAIT_COST;
inline bool isCapturing(std::uint8_t v) { return (v & 0xC0) == 0x80; }
inline bool isSolo(std::uint8_t v) { return (v & 0xC0) == 0x40; }
inline bool isAway(std::uint8_t v) { return v == kAway; }
inline int groupOf(std::uint8_t v) { return isAway(v) ? -1 : int(v & 0x3F) - 1; }

int handleId(const bc::champion& c) { return int(static_cast<bc::handle_champion_t>(c)); }

bool isFocusChampion(CT t) { return t == CT::cassi || t == CT::stellar || t == CT::prism || t == CT::willow; }
bool isRangedType(CT t) {
    return t == CT::cassi || t == CT::stellar || t == CT::prism || t == CT::willow || t == CT::tavi ||
           t == CT::vesper_vale;
}

float spellRange(const bc::ability& a) {
    if (!a.info()) return 0;
    return std::visit([](const auto& i) -> float {
        if constexpr (requires { i.range; }) return i.range;
        else return 0.0f;
    }, *a.info());
}

// Dash payload (range, landing radius, damage modifier, stun turns), or null for other abilities.
const bc::ability_dash* dashInfo(const bc::ability& a) {
    if (!a.info()) return nullptr;
    return std::get_if<bc::ability_dash>(&*a.info());
}

// A dash that hits or stuns on landing (Heart of Ruin), as opposed to a plain move (Ren): kept for fights and camps.
bool strikingDash(const bc::ability& a) {
    const auto* d = dashInfo(a);
    return d && (d->modifier > 0 || d->duration > 0);
}

bool exclusive(const bc::ability& a) {
    if (!a.info()) return false;
    return std::visit([](const auto& i) { return i.exclusive_with_movement; }, *a.info());
}

// Base champion damage per turn against packed camps, before items.
float baseDps(CT t) {
    switch (t) {
    case CT::varg: return 50 * 2.0f + 12;
    case CT::stellar: return 35 + (200 + 140 * 2.5f) / 8;
    case CT::cassi: return 30 + 140 / 8.0f;
    case CT::issac: return 40 + 40 / 8.0f;
    case CT::tavi: return 35 + 220 / 8.0f + 35 / 8.0f;
    case CT::ren: return 40 + 125 / 8.0f;
    case CT::ryth: return 50 + 100 / 8.0f + 50 / 8.0f;
    case CT::vendetta: return 70 + 70 / 8.0f;
    case CT::prism: return 35 + (120 + 80 * 2.5f) / 8;
    case CT::marcella: return 45 + 100 / 8.0f + 45 / 8.0f;
    case CT::vesper_vale: return 45 + 45 / 8.0f;
    case CT::willow: return 45 + 45 / 8.0f;
    case CT::heart_of_ruin: return 30 * 1.2f + 150 * 2 / 8.0f;  // passive up to +50 %; dash 1.5 x Focus on ~2 camps every 8 turns
    }
    return 40;
}

float baseHealth(CT t) {
    switch (t) {
    case CT::ryth: case CT::marcella: return 1200;
    case CT::heart_of_ruin: return 1000 + 150;  // plus the self-shield (1.5 x Focus)
    case CT::varg: return 1300;  // shield
    case CT::vesper_vale: case CT::issac: case CT::ren: return 900;
    case CT::vendetta: return 800;
    case CT::stellar: case CT::tavi: return 750;
    default: return 700;
    }
}

bc::item_type shardFor(int family, bool focus) {
    using I = bc::item_type;
    // family: 0 monster, 1 power, 2 durability, 3 treasure, 4 jungle, 5 home
    static const I strength[] = {I::monster_shard_of_strength, I::power_shard_of_strength,
                                 I::durability_shard_of_strength, I::treasure_shard_of_strength,
                                 I::jungle_shard_of_strength, I::home_shard_of_strength};
    static const I foc[] = {I::monster_shard_of_focus, I::power_shard_of_focus, I::durability_shard_of_focus,
                            I::treasure_shard_of_focus, I::jungle_shard_of_focus, I::home_shard_of_focus};
    return focus ? foc[family] : strength[family];
}

bc::item_type emblemFor(int family, bool focus) {
    using I = bc::item_type;
    static const I strength[] = {I::monster_emblem_of_strength, I::power_emblem_of_strength,
                                 I::durability_emblem_of_strength, I::treasure_emblem_of_strength,
                                 I::jungle_emblem_of_strength, I::home_emblem_of_strength};
    static const I foc[] = {I::monster_emblem_of_focus, I::power_emblem_of_focus, I::durability_emblem_of_focus,
                            I::treasure_emblem_of_focus, I::jungle_emblem_of_focus, I::home_emblem_of_focus};
    return focus ? foc[family] : strength[family];
}
} // namespace

// Lower is a better focus target. Killing Cassi also kills Issac, so she
// counts at half her health; carried gems are stolen on the kill.
float focusScore(const Enemy& e) {
    float m = 1.0f;
    switch (e.kind) {
    case CT::cassi: m = 0.55f; break;                                  // takes Issac with her
    case CT::stellar: case CT::prism: case CT::tavi: m = 0.85f; break;  // fragile damage dealers
    case CT::ren: m = 1.3f; break;                                     // retaliates on every hit
    case CT::ryth: case CT::varg: case CT::marcella: m = 1.15f; break; // frontline tanks
    // Heart of Ruin hits harder the more health it has lost: finish it when it is low, otherwise leave it whole.
    case CT::heart_of_ruin: m = e.hp < 350 ? 0.5f : 1.35f; break;
    default: break;
    }
    return e.hp * m - e.gems * 4.0f;
}

Group::Group(bc::map::camp_group g) : obj(std::move(g)) {
    const auto members = obj.camps();
    n = int(members.size());
    tiles = obj.spawn_tiles();
    gems = int(obj.gem_value());
    gold = int(obj.gold_value());
    respawn = obj.max_respawn_timer();
    int sx = 0, sy = 0;
    for (const auto& c : members) {
        const auto p = c.spawn_position();
        spawns.push_back(p);
        sx += p.x;
        sy += p.y;
        const auto s = c.base_stats();
        baseHp.push_back(s.base_health);
        baseStr.push_back(s.base_strength);
        hp += s.base_health;
        str += s.base_strength;
        if (c.is_monolith()) mono = true;
        if (c.is_gem_cluster()) ++nGem;
        if (c.is_elk()) ++nElk;
        maxStr = std::max(maxStr, float(s.base_strength));
    }
    if (n) center = vec2{sx / n, sy / n};
    memberHp = baseHp;
}

float Group::aliveHp() const {
    float s = 0;
    for (float h : memberHp) s += h;
    return s;
}

float Group::aliveStr() const {
    float s = 0;
    for (int i = 0; i < n; ++i)
        if (memberHp[i] > 0) s += baseStr[i];
    return s;
}

// Damage the nearest champion takes while a party of `dps` clears a group. Hitting one monster wakes the
// whole group; each keeps hitting until it dies, so the monsters are killed in Smith order (least
// health per strength first) and each deals strength x the time until its own death. Monsters without
// strength (gem/gold clusters) cost nothing. The old bound (total strength x total health) counted
// a herd's damage as if no monster ever died: the stampede herd looked twice as deadly as it is.
float seqDamage(std::vector<std::pair<float, float>> hs, float dps) {
    std::sort(hs.begin(), hs.end(), [](const auto& a, const auto& b) { return a.first * b.second < b.first * a.second; });
    float t = 0, dmg = 0;
    dps = std::max(dps, 1.0f);
    for (const auto& [h, s] : hs) {
        if (s <= 0 || h <= 0) continue;
        t += h / dps;
        dmg += s * t;
    }
    return dmg * 0.8f;  // same allowance as the single-monster bound it replaces (partial focus, regeneration)
}

float Group::killDamage(float dps, bool fresh) const {
    std::vector<std::pair<float, float>> hs;
    for (int i = 0; i < n; ++i) hs.push_back({fresh ? baseHp[i] : memberHp[i], baseStr[i]});
    return seqDamage(hs, dps);
}

void Bot::init() {
    {
        const int w = bc::map::width(), hgt = bc::map::height();
        for (int sz = 4; sz <= 16; ++sz) {
            const int cols = (w + sz - 1) / sz, rows = (hgt + sz - 1) / sz;
            if (cols * rows <= 254) { cellSize = sz; cellCols = cols; break; }
        }
    }
    g_where = "init";
    auto& me = bc::self();
    W = bc::map::width();
    H = bc::map::height();
    type = me.champion_name();
    ranged = me.attack_range() > 1;
    melee = !ranged;
    isTavi = type == CT::tavi;
    isVarg = type == CT::varg;
    focusMain = isFocusChampion(type);

    homeTiles = bc::map::spawn_region(bc::team::ally);
    const auto& enemySpawn = bc::map::spawn_region(bc::team::enemy);
    terrain = bc::map::walls() | bc::map::holes() | bc::map::altars() | enemySpawn;
    altars = bc::map::altars().positions();
    altarGoals.clear();
    for (auto a : altars) altarGoals |= around(a, 1);
    altarGoals &= ~terrain;

    int hx = 0, hy = 0, hn = 0;
    for (auto p : homeTiles.positions()) { hx += p.x; hy += p.y; ++hn; }
    if (hn) homeCenter = vec2{hx / hn, hy / hn};
    hx = hy = hn = 0;
    for (auto p : enemySpawn.positions()) { hx += p.x; hy += p.y; ++hn; }
    if (hn) enemyCenter = vec2{hx / hn, hy / hn};

    bc::bitboard visited;
    homeField.compute(terrain, homeTiles, visited);
    altarField.compute(terrain, altarGoals, visited);
    const auto enemyWalls = bc::map::walls() | bc::map::holes() | bc::map::altars() | homeTiles;
    enemyField.compute(enemyWalls, enemySpawn, visited);

    lookup.assign(std::size_t(W) * H, -1);
    for (auto g : bc::map::camp_groups()) {
        groups.emplace_back(std::move(g));
        auto& grp = groups.back();
        const int gi = int(groups.size()) - 1;
        for (int m = 0; m < grp.n; ++m) {
            const auto p = grp.spawns[m];
            lookup[p.y * W + p.x] = std::int16_t(gi * 16 + std::min(m, 15));
            grp.dHome = std::min<int>(grp.dHome, homeField.get(p));
            grp.dAltar = std::min<int>(grp.dAltar, altarField.get(p));
            grp.dEnemy = std::min<int>(grp.dEnemy, enemyField.get(p));
        }
    }

    allies = bc::champions(bc::team::ally);
    std::sort(allies.begin(), allies.end(), [](const auto& a, const auto& b) { return handleId(a) < handleId(b); });
    bodies = int(allies.size());
    // An ally standing in a bush is not visible: its type is filled in later.
    for (int i = 0; i < bodies; ++i) {
        CT t = CT::issac;
        try {
            t = allies[i].champion_name();
        } catch (const std::exception&) {
            typeKnown = false;
        }
        allyTypes.push_back(t);
        if (allies[i] == me) rank = i;
    }
    me.set_priority(20 - rank);
        // Recorded squad route: match the group centres of maps/<map>.h (spawn-A frame) to our groups.
    planCycle.clear();
    if (!tactics().cycle.empty()) {
        const auto sa = tactics().spawnA;
        const vec2 a{sa.first, sa.second};
        const int sym = tactics().sym;
        auto flip = [&](vec2 q) { return vec2{sym == 1 ? q.x : W - 1 - q.x, sym == 0 ? q.y : H - 1 - q.y}; };
        const bool mirrored = cheb(homeCenter, flip(a)) < cheb(homeCenter, a);
        for (const auto& c : tactics().cycle) {
            vec2 want{c.first, c.second};
            if (mirrored) want = flip(want);
            int best = -1, bd = 3;
            for (int g = 0; g < int(groups.size()); ++g) {
                const int d = cheb(groups[g].center, want);
                if (d < bd) { bd = d; best = g; }
            }
            if (best >= 0) planCycle.push_back(best);
        }
    }
    if (rank == 0)
        std::cout << "F " << tactics().name << " squad " << P_SQUAD << " cycle " << planCycle.size() << '/' << tactics().cycle.size()
                  << " dep " << tactics().depGems << '\n';
        ready = true;
}

void Bot::publish(int value) {
    if (rank >= 6) return;
    const std::uint8_t v = std::uint8_t(value);
    if (mem[rank] == v) return;
    mem[rank] = v;
    bc::shared_memory.write(rank, std::span{&v, 1});
}

void Bot::publishTarget() {
    if (target < 0 || target >= kMaxGroups) publish(0);
    else publish(target + 1);
}

void Bot::announceCapture(int group) {
    const std::uint8_t v = std::uint8_t(((group + 1) & 0x7F) | ((mem[7] & 0x80) ^ 0x80));
    mem[7] = v;
    lastAnnounce = v;
    bc::shared_memory.write(7, std::span{&v, 1});
}

void Bot::observe() {
    g_where = "observe";
    auto& me = bc::self();
    const auto pos = me.position();
    visible = bc::vision::visible_tiles();
    camps.clear();
    for (const auto& c : bc::vision::camps()) {
        const float h = c.health();
        if (h <= 0) continue;
        const auto sp = c.spawn_position();
        const int code = lookup[sp.y * W + sp.x];
        // Awake from the engine (tune-gems2): a damaged camp keeps its damage once asleep, so "health below maximum"
        // (v62) marked sleeping camps as awake for good, and the champions kept away from them or stayed stuck.
        bool awake = h < c.max_health();
        try { awake = c.is_awake(); } catch (const std::exception&) {}
        camps.push_back({c, c.position(), h, c.max_health(), c.strength(), code >= 0 ? code >> 4 : -1, int(c.attack_range()), awake});
    }
    enemies.clear();
    campers.clear();
    for (const auto& e : bc::vision::champions(bc::team::enemy)) {
        try {
            if (!e.is_alive()) continue;
            // A champion on its own spawn heals every turn and cannot be reached: not a fight (on maps where
            // the spawns touch, chasing them kept the whole team at home).
            if (bc::map::spawn_region(bc::team::enemy).is_set(e.position())) {
                // It can still hit us from there: kept apart for the heal wait and the safe paths (spawnShelter).
                if (tactics().spawnShelter)
                    campers.push_back({e, e.position(), e.health(), e.max_health(), e.strength(), e.focus(), e.attack_range(),
                                       int(e.gem_count()), false, e.champion_name()});
                continue;
            }
            const auto t = e.champion_name();
            enemies.push_back({e, e.position(), e.health(), e.max_health(), e.strength(), e.focus(), e.attack_range(),
                               int(e.gem_count()), t == CT::cassi, t});
        } catch (const std::exception&) {}
    }
    if (!typeKnown) {
        typeKnown = true;
        for (int i = 0; i < bodies; ++i) {
            try {
                allyTypes[i] = allies[i].champion_name();
            } catch (const std::exception&) {
                typeKnown = false;
            }
        }
    }
    const auto& enemyHome = bc::map::spawn_region(bc::team::enemy);
    for (const auto& e : enemies)
        if (!enemyHome.is_set(e.pos)) sightings.push_back({e.pos, round});
    sightings.erase(std::remove_if(sightings.begin(), sightings.end(), [&](const Sighting& s) { return round - s.round > P_DANGER_MEMORY; }), sightings.end());
    if (sightings.size() > 40) sightings.erase(sightings.begin(), sightings.end() - 40);
    visAllies.clear();
    for (const auto& a : bc::vision::champions(bc::team::ally)) {
        try {
            if (a.is_alive() && !(a == me)) {
                (void)a.focus();
                visAllies.push_back(a);
            }
        } catch (const std::exception&) {}
    }
    bc::shared_memory.read(0, std::span{mem});

    // Capture announcements fix respawn timers outside vision.
    if (mem[7] && mem[7] != lastAnnounce) {
        lastAnnounce = mem[7];
        const int g = (mem[7] & 0x7F) - 1;
        if (g >= 0 && g < int(groups.size())) {
            auto& grp = groups[g];
            if (grp.seen < round) {
                grp.status = 3;
                grp.respawnAt = round + grp.respawn;
                std::fill(grp.memberHp.begin(), grp.memberHp.end(), 0.0f);
            }
        }
    }

    std::vector<std::uint8_t> seenMember(groups.size() * 16, 0);
    for (const auto& c : camps) {
        const auto sp = c.unit.spawn_position();
        const int code = lookup[sp.y * W + sp.x];
        if (code < 0) continue;
        groups[code >> 4].memberHp[code & 15] = c.hp;
        seenMember[code] = 1;
    }
    for (int g = 0; g < int(groups.size()); ++g) {
        auto& grp = groups[g];
        if (grp.status == 3 && round >= grp.respawnAt) {
            grp.status = 0;
            grp.memberHp = grp.baseHp;
        }
        if (cheb(grp.center, pos) > 12) continue;
        if ((grp.tiles & visible).is_empty()) continue;
        const auto state = grp.obj.state();
        grp.seen = round;
        if (const auto* r = std::get_if<bc::map::camp_group_respawning>(&state)) {
            grp.status = 3;
            grp.respawnAt = round + r->timer;
            std::fill(grp.memberHp.begin(), grp.memberHp.end(), 0.0f);
        } else if (std::holds_alternative<bc::map::camp_group_reward_available>(state)) {
            grp.status = 2;
            std::fill(grp.memberHp.begin(), grp.memberHp.end(), 0.0f);
        } else {
            if (grp.status != 1) grp.memberHp = grp.baseHp;
            grp.status = 1;
            for (int m = 0; m < grp.n; ++m)
                if (!seenMember[g * 16 + m] && visible.is_set(grp.spawns[m])) grp.memberHp[m] = 0;
        }
    }
}

void Bot::refresh() {
    g_where = "refresh";
    for (auto& c : camps) c.hp = c.unit.is_visible() ? c.unit.health() : 0.0f;
    for (auto& e : enemies) e.hp = e.unit.is_visible() ? e.unit.health() : 0.0f;
    camps.erase(std::remove_if(camps.begin(), camps.end(), [](const auto& c) { return c.hp <= 0; }), camps.end());
    enemies.erase(std::remove_if(enemies.begin(), enemies.end(), [](const auto& e) { return e.hp <= 0; }), enemies.end());
}

// Build orders copied from the top teams' purchases: main-stat power emblems,
// one durability-health emblem early (less damage, more health for fights)
// and power-health on frontliners. Each step is five shards (an emblem).
void Bot::shop() {
    g_where = "shop";
    auto& me = bc::self();
    if (me.gold_count() < 30) return;
    enum { MON = 0, POW = 1, DUR = 2, TRE = 3, JUN = 4, HOM = 5, BRU = 6 };
    enum { STR = 0, FOC = 1, HP = 2 };
    if (tactics().mitePurchases) {
        // One shard at a time: 1 durability (main stat), 2 bruiser health, then power in the main stat with
        // a health shard every sixth purchase.
        const bool strMain = type == CT::issac || type == CT::varg || type == CT::vendetta || type == CT::marcella;
        const int mainStat = strMain ? STR : FOC;
        for (int guard = 0; guard < 40 && me.gold_count() >= 30; ++guard) {
            int fam, stat;
            const int n = shardsBought;
            if (n == 0) { fam = DUR; stat = mainStat; }
            else if (n <= 2) { fam = BRU; stat = HP; }
            else if ((n - 3) % 6 == 5) { fam = BRU; stat = HP; }
            else { fam = POW; stat = mainStat; }
            const auto item = bc::item_type(std::uint32_t(fam * 6 + stat * 2));
            if (!me.can_buy(item)) return;
            me.buy(item);
            ++shardsBought;
            if (bc::fuel_remaining() < 15000) return;
        }
        return;
    }
    struct Step { int family, stat; };
    std::vector<Step> plan, tail;
    switch (type) {
    case CT::varg: plan = {{JUN, STR}, {DUR, HP}, {POW, STR}}; tail = {{POW, STR}, {POW, STR}, {POW, HP}}; break;
    case CT::issac: case CT::vendetta: case CT::marcella:
        plan = {{POW, STR}, {DUR, HP}, {JUN, STR}}; tail = {{POW, STR}, {POW, STR}, {POW, HP}}; break;
    case CT::ryth: plan = {{POW, STR}, {DUR, HP}, {POW, HP}}; tail = {{POW, STR}, {POW, HP}}; break;
    case CT::ren: plan = {{POW, FOC}, {DUR, HP}}; tail = {{POW, FOC}, {POW, FOC}, {POW, HP}}; break;
    case CT::tavi: plan = {{MON, STR}, {POW, STR}, {DUR, HP}}; tail = {{POW, STR}, {POW, FOC}}; break;
    case CT::willow: case CT::vesper_vale: plan = {{POW, STR}, {DUR, HP}}; tail = {{POW, STR}}; break;
    default: plan = {{POW, FOC}, {DUR, HP}}; tail = {{POW, FOC}, {POW, FOC}, {POW, HP}}; break;
    }
    const auto counts = me.item_count();
    auto shard = [](int f, int st) { return bc::item_type(std::uint32_t(f * 6 + st * 2)); };
    auto emblem = [](int f, int st) { return bc::item_type(std::uint32_t(f * 6 + st * 2 + 1)); };
    std::array<int, 21> owned{};
    for (int f = 0; f < 7; ++f)
        for (int st = 0; st < 3; ++st)
            owned[f * 3 + st] = int(counts[shard(f, st)]) + 5 * int(counts[emblem(f, st)]);
    int gold = int(me.gold_count());
    for (int guard = 0; guard < 60 && gold >= 30; ++guard) {
        std::array<int, 21> required{};
        int pick = -1;
        for (int i = 0; pick < 0 && i < 40; ++i) {
            const Step st = i < int(plan.size()) ? plan[i] : tail[(i - plan.size()) % tail.size()];
            const int k = st.family * 3 + st.stat;
            required[k] += 5;
            if (owned[k] < required[k]) pick = k;
        }
        if (pick < 0) return;
        const auto item = shard(pick / 3, pick % 3);
        if (!me.can_buy(item)) return;
        me.buy(item);
        ++owned[pick];
        gold -= 30;
        if (bc::fuel_remaining() < 15000) return;
    }
}

float Bot::campDps(CT t) const {
    // Rough growth: teams convert most gold into their main stat.
    return baseDps(t) * (1.0f + std::min(2.0f, round / 350.0f));
}

float Bot::myCampDps() const {
    auto& me = bc::self();
    float dps = me.strength();
    if (isVarg) dps *= P_SPLASH;
    for (const auto& a : me.abilities()) {
        if (!a.info()) continue;
        if (a.is_damage()) dps += a.damage_amount() / 8;
        else if (a.is_aoe_damage()) dps += a.damage_amount() * 2.5f / 8;
        else if (a.is_cc()) dps += a.damage_amount() / 8;
        else if (a.is_attack_reset()) dps += me.strength() * (isVarg ? 2.0f : 1.0f) / 8;
    }
    return dps;
}

float Bot::tileDanger(vec2 p) const {
    float d = 0;
    // Enemy Heart of Ruin within 3 tiles with its dash possibly ready: its landing hits and stuns everyone around
    // one tile, so do not stand next to an ally (tune-gems). Its cooldown is read when the engine shows it.
    if (horRound != round) {
        horRound = round;
        horThreats.clear();
        for (const auto& e : enemies) {
            if (e.kind != CT::heart_of_ruin) continue;
            int cd = 0;
            try {
                for (const auto& a : e.unit.abilities())
                    if (a.is_dash()) cd = a.cooldown();
            } catch (const std::exception&) { cd = 0; }
            if (cd <= 1) horThreats.push_back(e.pos);
        }
    }
    for (const auto& h : horThreats)
        if (cheb(p, h) <= 3) {
            int n = 0;
            for (const auto& al : visAllies)
                if (al.is_visible() && al.position() != bc::self().position() && cheb(al.position(), p) <= 1) ++n;
            d += 0.8f * n;
            break;
        }
    for (const auto& c : camps)
        if (c.awake && cheb(p, c.pos) <= c.range) d += c.str / P_CAMP_DANGER_DIV;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= e.range + 1) d += e.str / 25.0f;
    for (const auto& e : campers)
        if (cheb(p, e.pos) <= e.range + 1) d += e.str / 25.0f;
    return d;
}

bool Bot::stepTo(const bc::bitboard& goalsIn, bool allowDash, bool safe) {
    g_where = "stepTo";
    auto& me = bc::self();
    if (bc::fuel_remaining() < 15000) return false;
    const vec2 p = me.position();
    if (goalsIn.is_set(p)) return false;
    auto occupied = bc::vision::camp_tiles() | bc::vision::champion_tiles() | bc::vision::teleport_tiles();
    auto blocked = terrain | occupied;
    blocked.set(p, false);
    auto goals = goalsIn & ~blocked;
    if (goals.is_empty()) goals = goalsIn & ~terrain;
    if (goals.is_empty()) return false;
    auto routeWalls = terrain | bc::vision::camp_tiles();
    routeWalls.set(p, false);
    bc::distance_field field;
    bc::bitboard visited;
    field.compute_to(routeWalls, goals, around(p, 2), visited);
    // compute_to stops at the first tile of the window around us; when we are not that tile our own distance
    // is unknown and any finite neighbour wins, even one that leads away from the goal (two tiles took turns
    // forever). Without a distance for our own tile, compute the whole field.
    if (field.get(p) == kFar) {
        bc::distance_field full;
        bc::bitboard seen;
        full.compute(routeWalls, goals, seen);
        field = full;
    }
    const int here = field.get(p);
    bool moved = false;

    if (allowDash && here >= 4 && here != kFar && me.can_cast() && bc::fuel_remaining() > 15000) {
        for (const auto& a : me.abilities()) {
            if (!a.is_dash() || !a.is_ready()) continue;
            // Heart of Ruin's dash hits and stuns on landing: kept for camps and fights (castAbilities), spent on a
            // plain move only to get away or on a long walk with nothing in sight.
            if (strikingDash(a)) {
                const bool away = mode && (!std::strcmp(mode, "retreat") || !std::strcmp(mode, "flee") ||
                                           !std::strcmp(mode, "fallback") || !std::strcmp(mode, "recall"));
                if (!away && !(here >= 10 && camps.empty() && enemies.empty())) break;
            }
            vec2 best = p;
            int bestD = here - 1;
            for (auto t : (a.valid_tiles() & ~blocked).positions()) {
                if (cheb(t, p) > 2) continue;
                const int d = field.get(t);
                if (d < bestD) { bestD = d; best = t; }
            }
            if (best != p && bestD <= here - 2) {
                try {
                    if (a.use(best)) { moved = true; walked = true; }
                } catch (const std::exception&) {}
            }
            break;
        }
    }
    if (!me.can_move()) return moved;
    const vec2 from = me.position();
    const int cur = field.get(from);
    // Caution must never freeze a walk: after a few rounds without a step, only the route counts.
    if (safe && forceStepOk && stallPos == from && round - stallSince >= P_FORCE_STEP) safe = false;
    for (int attempt = 0; attempt < 2; ++attempt) {
        vec2 best = from;
        float bestScore = (cur == kFar ? 1e9f : float(cur)) + (safe ? tileDanger(from) : 0.0f) - 0.01f;
        for (int dx = -1; dx <= 1; ++dx)
            for (int dy = -1; dy <= 1; ++dy) {
                if (!dx && !dy) continue;
                const vec2 q{from.x + dx, from.y + dy};
                if (q.x < 0 || q.y < 0 || q.x >= W || q.y >= H || blocked.is_set(q)) continue;
                const int d = field.get(q);
                if (d == kFar) continue;
                const float s = float(d) + (safe ? tileDanger(q) : 0.0f);
                if (s < bestScore) { bestScore = s; best = q; }
            }
        if (best == from) break;
        try {
            if (me.move_absolute(best)) { walked = true; return true; }
            blocked.set(best, true);
        } catch (const std::exception&) {
            blocked.set(best, true);
        }
    }
    return moved;
}

bool Bot::basicAttack(bool champsOnly) {
    g_where = "basicAttack";
    auto& me = bc::self();
    if (!me.can_attack()) return false;
    const vec2 p = me.position();
    const int range = me.attack_range();
    const float strength = me.strength();
    auto reset = [&]() {
        if (!me.can_cast()) return false;
        for (const auto& a : me.abilities())
            if (a.is_attack_reset() && a.is_ready()) {
                try { return a.use(); } catch (const std::exception&) { return false; }
            }
        return false;
    };
    // Enemy champions in range first: finish the weakest, prefer carriers.
    int bestE = -1;
    float bestEV = 1e9f;
    for (int i = 0; i < int(enemies.size()); ++i) {
        const auto& e = enemies[i];
        if (cheb(p, e.pos) > range) continue;
        const float v = focusScore(e);
        if (v < bestEV) { bestEV = v; bestE = i; }
    }
    if (bestE >= 0) {
        const auto unit = enemies[bestE].unit;
        try { me.attack(unit); } catch (const std::exception&) { return false; }
        lastAction = round;
        refresh();
        if (unit.is_visible() && unit.is_alive() && reset() && me.can_attack()) {
            try { me.attack(unit); } catch (const std::exception&) {}
            refresh();
        }
        return true;
    }
    if (champsOnly) return false;
    // Camps: only the target group or already-awake monsters.
    int best = -1;
    float bestV = -1e9f;
    for (int i = 0; i < int(camps.size()); ++i) {
        const auto& c = camps[i];
        if (cheb(p, c.pos) > range) continue;
        const bool awake = c.awake;
        if (c.group != target && !awake) continue;
        float v = -c.hp;
        if (isVarg) {
            int near = 0;
            for (const auto& o : camps)
                if (&o != &c && cheb(o.pos, c.pos) <= 1) ++near;
            v += near * 2000.0f;
        }
        if (c.hp <= strength) v += 5000;
        if (v > bestV) { bestV = v; best = i; }
    }
    if (best < 0) return false;
    const auto unit = camps[best].unit;
    try { me.attack(unit); } catch (const std::exception&) { return false; }
    lastAction = round;
    refresh();
    if (unit.is_visible() && reset() && me.can_attack()) {
        try { me.attack(unit); } catch (const std::exception&) {}
        refresh();
    }
    return true;
}

bool Bot::castAbilities(bool enemiesFirst, bool champsOnly) {
    g_where = "castAbilities";
    auto& me = bc::self();
    if (!me.can_cast() || bc::fuel_remaining() < 10000) return false;
    const vec2 p = me.position();
    const auto abilities = me.abilities();
    int bestSlot = -1, bestKind = 0, bestIndex = -1;
    float bestValue = 0;
    vec2 bestTile{0, 0};
    std::optional<bc::champion> bestAlly;
    int dashGems = 0, dashElks = 0, dashEnemies = 0;  // what the chosen dash landing hits (trace)
    auto campAllowed = [&](const CampView& c) { return !champsOnly && (c.group == target || c.awake); };

    for (int s = 0; s < 2; ++s) {
        const auto& a = abilities[s];
        if (!a.info() || !a.is_ready()) continue;
        if (walked && exclusive(a)) continue;
        const float range = spellRange(a);
        if (a.is_damage() || a.is_cc()) {
            const float dmg = a.damage_amount();
            const bool stun = a.is_cc();
            for (int i = 0; i < int(enemies.size()); ++i) {
                const auto& e = enemies[i];
                if (cheb(p, e.pos) > range) continue;
                // Stunning an already stunned enemy wastes the control.
                bool stunned = false;
                if (stun) {
                    try { stunned = e.unit.buffs().has_stun(); } catch (const std::exception&) {}
                }
                float v = std::min(dmg, e.hp) * 1.6f + (stun && !stunned ? 60.0f + e.str : 0.0f);
                if (e.linked) v *= 1.4f;
                if (dmg >= e.hp) v += 400 + e.gems * 4.0f;
                if (enemiesFirst) v *= 1.5f;
                if (v > bestValue) { bestValue = v; bestSlot = s; bestKind = 1; bestIndex = i; }
            }
            if (dmg > 0)
                for (int i = 0; i < int(camps.size()); ++i) {
                    const auto& c = camps[i];
                    if (!campAllowed(c) || cheb(p, c.pos) > range) continue;
                    float v = std::min(dmg, c.hp);
                    if (stun && c.awake) v += c.str * 0.5f;
                    if (v > bestValue) { bestValue = v; bestSlot = s; bestKind = 2; bestIndex = i; }
                }
        } else if (a.is_aoe_damage()) {
            const float dmg = a.damage_amount();
            auto evaluate = [&](vec2 t) {
                float v = 0;
                for (const auto& c : camps)
                    if (campAllowed(c) && cheb(c.pos, t) <= 1) v += std::min(dmg, c.hp);
                for (const auto& e : enemies)
                    if (cheb(e.pos, t) <= 1) v += std::min(dmg, e.hp) * 1.6f;
                return v;
            };
            auto consider = [&](vec2 cp) {
                for (int dx = -1; dx <= 1; ++dx)
                    for (int dy = -1; dy <= 1; ++dy) {
                        const vec2 t{cp.x + dx, cp.y + dy};
                        if (cheb(p, t) > range || t.x < 0 || t.y < 0 || t.x >= W || t.y >= H) continue;
                        const float v = evaluate(t);
                        if (v > bestValue) { bestValue = v; bestSlot = s; bestKind = 3; bestTile = t; }
                    }
            };
            for (const auto& c : camps)
                if (campAllowed(c) && cheb(p, c.pos) <= range + 1) consider(c.pos);
            for (const auto& e : enemies)
                if (cheb(p, e.pos) <= range + 1) consider(e.pos);
        } else if (a.is_dash() && strikingDash(a) && me.can_move()) {
            // Heart of Ruin (tune-gems): the landing tile hits and stuns every enemy and camp within the radius.
            const auto* di = dashInfo(a);
            const float dmg = a.damage_amount();
            const int rad = std::max(1, int(di->radius));
            const int reach = std::max(1, int(di->range));
            const float hpFrac = me.health() / std::max(1.0f, me.max_health());
            auto occupied = bc::vision::camp_tiles() | bc::vision::champion_tiles() | terrain;
            for (auto t : (a.valid_tiles() & ~occupied).positions()) {
                if (t == p || cheb(t, p) > reach) continue;
                float v = 0;
                int kills = 0, gemKills = 0, elkStuns = 0, hits = 0;
                // Camps: useful damage on the target group or awake camps, a big bonus per gem cluster destroyed,
                // the stun of an awake monster that hits.
                for (const auto& c : camps) {
                    if (!campAllowed(c) || cheb(c.pos, t) > rad) continue;
                    v += std::min(dmg, c.hp);
                    bool gem = false;
                    try { gem = c.unit.is_gem_cluster(); } catch (const std::exception&) {}
                    if (gem && dmg >= c.hp) { v += 150; ++gemKills; }
                    if (c.str > 0 && c.awake && di->duration > 0) { v += c.str * 2.0f * float(di->duration); ++elkStuns; }
                }
                // Enemies: damage and stun on each one hit; engage only if it kills or an ally strikes next turn,
                // never alone in the middle of several enemies left standing.
                bool hitEnemy = false, followed = false;
                for (const auto& e : enemies) {
                    if (cheb(e.pos, t) > rad) continue;
                    hitEnemy = true;
                    ++hits;
                    bool stunned = false;
                    try { stunned = e.unit.buffs().has_stun(); } catch (const std::exception&) {}
                    v += std::min(dmg, e.hp) * 1.6f + (di->duration > 0 && !stunned ? 60.0f + e.str : 0.0f);
                    if (dmg >= e.hp) { ++kills; v += 400 + e.gems * 4.0f; }
                    for (const auto& al : visAllies)
                        if (al.is_visible() && cheb(al.position(), e.pos) <= al.attack_range() + 1) followed = true;
                }
                if (hitEnemy) {
                    int loose = 0;
                    bool buddy = false;
                    for (const auto& e : enemies)
                        if (cheb(e.pos, t) > rad && cheb(e.pos, t) <= 3) ++loose;
                    for (const auto& al : visAllies)
                        if (al.is_visible() && cheb(al.position(), t) <= 3) buddy = true;
                    if (!kills && !followed) continue;
                    if (loose >= 2 && !buddy) continue;
                    if (enemiesFirst) v *= 1.5f;
                }
                // Escape: low health with an enemy in reach, a landing tile that gains distance.
                if (hpFrac < 0.3f) {
                    int dNow = 99, dThere = 99;
                    for (const auto& e : enemies) {
                        dNow = std::min(dNow, cheb(e.pos, p) - e.range);
                        dThere = std::min(dThere, cheb(e.pos, t) - e.range);
                    }
                    if (dNow <= 1 && dThere >= dNow + 2 && !hitEnemy) v = std::max(v, 500.0f + dThere);
                }
                if (v > 80 && v > bestValue) {
                    bestValue = v; bestSlot = s; bestKind = 6; bestTile = t;
                    dashGems = gemKills; dashElks = elkStuns; dashEnemies = hits;
                }
            }
        } else if (a.is_shield()) {
            float incoming = 0;
            for (const auto& c : camps)
                if (c.awake && cheb(p, c.pos) <= c.range) incoming += c.str;
            for (const auto& e : enemies)
                if (cheb(p, e.pos) <= e.range + 1) incoming += e.str * 1.5f;
            if (incoming > 0) {
                float v = std::min(a.shield_amount(), incoming * 5) * 0.6f;
                if (round - lastDashEngage <= 2) v *= 2.0f;  // Heart of Ruin: cover the dash that just engaged
                if (v > bestValue) { bestValue = v; bestSlot = s; bestKind = 4; }
            }
        } else if (a.is_heal()) {
            for (const auto& ally : visAllies) {
                if (!ally.is_visible() || cheb(p, ally.position()) > range) continue;
                const float missing = ally.max_health() - ally.health();
                const float v = std::min(missing, a.heal_amount());
                if (v > bestValue && missing > a.heal_amount() * 0.5f) {
                    bestValue = v; bestSlot = s; bestKind = 5; bestAlly = ally;
                }
            }
        }
    }
    if (bestSlot < 0) return false;
    const auto& a = abilities[bestSlot];
    bool ok = false;
    try {
        switch (bestKind) {
        case 1: ok = a.use(enemies[bestIndex].unit); break;
        case 2: ok = a.use(camps[bestIndex].unit); break;
        case 3: ok = a.use(bestTile); break;
        case 4: ok = a.use(); break;
        case 5: ok = a.use(*bestAlly); break;
        case 6:
            ok = a.use(bestTile);
            if (ok) {
                walked = true;
                for (const auto& e : enemies)
                    if (cheb(e.pos, bestTile) <= 1) lastDashEngage = round;
                // Dash trace: D round rank x y gem-clusters-destroyed awake-camps-stunned enemies-hit.
                std::printf("D %d %d %d %d %d %d %d\n", round, rank, int(bestTile.x), int(bestTile.y), dashGems, dashElks, dashEnemies);
            }
            break;
        default: break;
        }
    } catch (const std::exception&) {
        ok = false;
    }
    if (ok && bestKind != 4 && bestKind != 5) refresh();  // (6: after the dash, positions and camps changed)
    if (ok) lastAction = round;
    return ok;
}

// Damage the tank takes while a party clears hp worth of camps hitting for
// str per turn; acceptable while it keeps a margin of its effective life.
bool tankable(float str, float hp, float dps, float life) { return str * hp / std::max(dps, 1.0f) * 0.8f <= life * P_TANK_MARGIN; }

// Waves (tune-gems2): a damaged camp keeps its health while nobody is near (checked locally on 00ambush: an elk at
// 2 045 was still at 2 045 137 rounds later), so a party that cannot kill an elk group at once wears it down: each
// champion leaves when its health no longer covers the walk out of reach, recalls, and comes back healed. Number of
// trips for the whole party, each spending about 60 % of the party's health.
int wavesNeeded(float str, float hp, float dps, float life) {
    const float damage = str * hp / std::max(dps, 1.0f) * 0.8f;
    return int(std::ceil(damage / std::max(1.0f, life * 0.6f)));
}

float Bot::myLife() const {
    auto& me = bc::self();
    return me.health() * (isVarg ? 1.3f : 1.0f);
}

bool Bot::usable(int g) const {
    if (g < 0 || g >= int(groups.size())) return false;
    const auto& grp = groups[g];
    if (round < avoidUntil && cheb(grp.center, avoidAt) <= P_AVOID_RAD) return false;
    if (round - grp.stuckFail < 40) return false;
    if (grp.status == 3 && grp.respawnAt - round > 18) return false;
    if (grp.status == 2)
        for (int i = 0; i < bodies && i < 6; ++i)
            if (i != rank && isCapturing(mem[i]) && groupOf(mem[i]) == g) return false;
    return true;
}

// Each champion maximises its own earning rate: the reward of a group is
// shared in proportion to damage, the time is travel plus the clear time of
// the assumed party. Dangerous groups assume the strongest available allies
// join until the tank survives; farm() then rallies before waking it.
// Squad doctrine: the whole available team follows one shared target (byte 6),
// chosen for the team's combined damage. Cohesion wins fights against
// grouped opponents; the capturer and carriers rejoin afterwards.
int Bot::squadTarget(bool force) {
    int squad = mem[6] ? mem[6] - 1 : -1;
    if (squad >= int(groups.size())) squad = -1;
    (void)force;
    // Follow a usable shared target: rewriting it on stale knowledge makes the
    // team oscillate between groups.
    if (usable(squad)) return squad;
    lastSelect = round;
    int best = -1;
    // Recorded route first: the squad goes to the next group of the specialist's cycle that is usable. As a ring
    // (cycleRing), the search starts after the group the squad just took.
    {
        std::size_t start = 0;
        if (tactics().cycleRing)
            for (std::size_t k = 0; k < planCycle.size(); ++k)
                if (planCycle[k] == squad) { start = k + 1; break; }
        for (std::size_t k = 0; k < planCycle.size(); ++k) {
            const int g = planCycle[(start + k) % planCycle.size()];
            if (usable(g)) { best = g; break; }
        }
    }
    if (best < 0) best = pickGroup(true, squad >= 0 && !usable(squad) ? squad : -1);
    // Someone is on the tiles of the squad group (about to capture, or capturing): the others move on
    // alone, but the shared target stays, otherwise the capturer follows them and the capture is lost.
    if (squad >= 0 && best != squad) {
        bool holding = false;
        for (const auto& a : visAllies) {
            if (!a.is_visible() || a.is_recalling() || a.is_submitting_gems()) continue;
            if (groups[squad].tiles.is_set(a.position())) holding = true;
        }
        for (int i = 0; i < bodies && i < 6; ++i)
            if (i != rank && isCapturing(mem[i]) && groupOf(mem[i]) == squad) holding = true;
        if (groups[squad].tiles.is_set(bc::self().position())) holding = true;
        if (holding) return best;
    }
    if (best != squad) {
#ifdef WOLVES_DEBUG
        std::cout << "SQ r" << round << " k" << rank << " " << squad << "->" << best << " usable=" << usable(squad) << " force=" << force << std::endl;
#endif
        if (noSquadWrite) return best;  // I only step aside for a teammate who captures: the shared target stays
        const std::uint8_t v = best >= 0 ? std::uint8_t(best + 1) : 0;
        mem[6] = v;
        bc::shared_memory.write(6, std::span{&v, 1});
    }
    return best;
}

// Reservation (sprint 2, E24): the lowest-ranked free ally whose published target is this group, when it can take the
// group alone (no camp strength, or a fight it survives with its own damage and health). The others leave it to it.
// Health needed to walk out of reach (+1) of the awake camps around p: their strength for each step still in reach,
// 20 % more, and 60 of margin (tune-gems2). An elk next to us: 60 x 4 steps x 1.2 + 60 = 348.
float Bot::exitNeed(vec2 p) const {
    float incoming = 0;
    int steps = 0;
    for (const auto& c : camps) {
        if (!c.awake || c.str <= 0) continue;
        const int d = cheb(p, c.pos);
        if (d > c.range + 1) continue;
        incoming += c.str;
        steps = std::max(steps, c.range + 2 - d);
    }
    return incoming > 0 ? incoming * float(steps) * 1.2f + 60.0f : 0.0f;
}

int Bot::reservedBy(int g) const {
    if (g < 0 || g >= int(groups.size())) return -1;
    const auto& grp = groups[g];
    for (int i = 0; i < bodies && i < 6 && i < rank; ++i) {
        const auto v = mem[i];
        if (isAway(v) || isCapturing(v) || groupOf(v) != g) continue;
        const CT t = allyTypes[i];
        const float hp = grp.status == 3 ? grp.hp : grp.aliveHp(), str = grp.status == 3 ? grp.str : grp.aliveStr();
        if (str <= 0 || ::tankable(str, hp, campDps(t), baseHealth(t))) return i;
    }
    return -1;
}

int Bot::pickTarget(bool force) {
    if (P_SQUAD) return squadTarget(force);
    // Cassi farms behind Issac: he tanks the camp, and they die together anyway.
    if (type == CT::cassi && P_CASSI_FOLLOW) {
        for (int i = 0; i < bodies && i < 6; ++i)
            if (allyTypes[i] == CT::issac) {
                const auto v = mem[i];
                const int g = groupOf(v);
                if (!isAway(v) && !isCapturing(v) && g >= 0 && usable(g)) return g;
            }
    }
    if (!force && target >= 0 && usable(target) && round - lastSelect < 6) return target;
    lastSelect = round;
    return pickGroup(false, -1);
}

int Bot::pickGroup(bool team, int exclude) {
    g_where = "pickGroup";
    auto& me = bc::self();
    const vec2 p = me.position();
    bc::distance_field field;
    bc::bitboard visited, root;
    root.clear();
    root.set(p, true);
    field.compute(terrain, root, visited);
    const float myDps = myCampDps();
    const float life = myLife();
    const int teamGems = int(bc::global_submitted_gems(bc::team::ally));
    const int remaining = std::max(1, 1000 - teamGems);
    const float goldW = remaining < 150 ? 0.0f : round < 300 ? P_GOLD_W : round < 600 ? P_GOLD_W * 0.5f : P_GOLD_W * 0.16f;

    struct Mate { float dps, life; bool melee; int group; };
    // A monster hits the nearest champion and our wounded step back, so a whole party shares the damage:
    // big camps (the monolith of contest, the herd of stampede) are tankable by the team, not by one body.
    std::vector<Mate> mates;
    std::vector<float> committed(groups.size(), 0.0f), committedTank(groups.size(), 0.0f);
    std::vector<float> lowCommitted(groups.size(), 0.0f), lowTank(groups.size(), 0.0f);  // allies ranked before us
    for (int i = 0; i < bodies && i < 6; ++i) {
        if (i == rank) continue;
        const auto v = mem[i];
        if (isAway(v) || isCapturing(v)) continue;
        const CT t = allyTypes[i];
        const Mate m{campDps(t), baseHealth(t), !isRangedType(t), groupOf(v)};
        mates.push_back(m);
        if (m.group >= 0 && m.group < int(groups.size())) {
            committed[m.group] += m.dps;
            if (m.melee) committedTank[m.group] = std::max(committedTank[m.group], m.life);
            if (i < rank) {
                lowCommitted[m.group] += m.dps;
                if (m.melee) lowTank[m.group] = std::max(lowTank[m.group], m.life);
            }
        }
    }
    std::sort(mates.begin(), mates.end(), [](const Mate& a, const Mate& b) { return a.dps > b.dps; });

    int best = -1;
    float bestScore = 0;
    for (int g = 0; g < int(groups.size()) && g < kMaxGroups; ++g) {
        if (bc::fuel_remaining() < 25000) break;
        const auto& grp = groups[g];
        if (grp.gems == 0 && grp.gold == 0) continue;
        if (grp.gems > 0 && grp.dAltar >= kFar) continue;
        if (g == exclude || !usable(g)) continue;
        if (g != target && reservedBy(g) >= 0) continue;  // reserved by an ally who takes it alone (E24)
        int d = kFar;
        for (auto s : grp.spawns) d = std::min<int>(d, field.get(s));
        if (d >= kFar) continue;
        d = std::max(0, d - me.attack_range());
        float hp = grp.aliveHp(), str = grp.aliveStr(), wait = 0;
        if (grp.status == 3) {
            wait = std::max(0, grp.respawnAt - round - d);
            hp = grp.hp;
            str = grp.str;
        } else if (grp.status == 2) {
            hp = 0;
            str = 0;
        }
        float party = committed[g] + myDps;
        float tank = std::max(committedTank[g], melee ? life : 0.0f);
        const bool fresh = grp.status == 3;
        // Elk groups (no stronger monster): taken in several trips when the party cannot take them at once.
        const bool wavable = grp.nElk > 0 && !grp.mono && grp.maxStr <= 60.0f;
        float waveCost = 0;
        int waves = 0;
        auto tryWaves = [&](float dps) {
            // Party health: ours plus as much per ally as its share of the damage (allies of the same weight).
            const float partyLife = life * std::max(1.0f, dps / std::max(myDps, 1.0f));
            waves = wavesNeeded(str, hp, dps, partyLife);
            if (waves > P_MAX_WAVES) return false;
            // Every extra trip: the recall, the heal turn and the walk back from the spawn.
            waveCost = float(waves - 1) * (6.0f + float(std::min(grp.dHome, 60)));
            return true;
        };
        auto tankable = [&](float strC, float hpC, float dps, float lifeC) {
            return P_TEAMTANK ? grp.killDamage(dps, fresh) <= lifeC * P_TANK_MARGIN : ::tankable(strC, hpC, dps, lifeC);
        };
        float shared = 0;
        if (P_TEAMTANK) {
            shared = life;
            for (const auto& m : mates) shared += m.life;
            shared *= P_TEAM_TANK;
        }
        if (team) {
            party = myDps;
            for (const auto& m : mates) {
                party += m.dps;
                if (m.melee) tank = std::max(tank, m.life);
            }
            if (hp > 0 && !tankable(str, hp, party, P_TEAMTANK && mates.size() >= 2 ? std::max(tank > 0 ? tank : life, shared) : tank > 0 ? tank : life)
                && !(wavable && tryWaves(party))) continue;
        } else if (hp > 0 && P_TEAMTANK && mates.size() >= 2 && !tankable(str, hp, party, tank > 0 ? tank : life)
                   && tankable(str, hp, party + [&] { float s_ = 0; for (const auto& m : mates) s_ += m.dps; return s_; }(), shared)) {
            // Only the whole team can take it: count everyone (farm() rallies them before waking it).
            for (const auto& m : mates) party += m.dps;
        } else if (hp > 0) {
            // Already cleared quickly without us.
            if (g != target && committed[g] > 0 && hp / committed[g] < P_FULL_KILL) continue;
            auto survives = [&]() { return tankable(str, hp, party, tank > 0 ? tank : life); };
            // A recent rally here found nobody: count only real commitments.
            const bool lonely = round - groups[g].rallyFail < 60;
            // Elk groups (tune-gems): a pair, not the whole team. Count the allies already there and one partner
            // (the one this champion's target calls); a group that needs more is left to the team.
            int extra = grp.nElk > 0 ? 1 : 99;
            for (const auto& m : mates) {
                if (survives() || lonely || extra <= 0) break;
                if (m.group == g) continue;
                party += m.dps;
                if (m.melee) tank = std::max(tank, m.life);
                --extra;
            }
            if (!survives() && !(wavable && tryWaves(party))) continue;
        }
        const float kill = hp / std::max(party, 1.0f);
        const float share = team || hp <= 0 ? 1.0f : myDps / std::max(party, 1.0f);
        const float gemValue = float(std::min(grp.gems, remaining));
        float value = gemValue + goldW * grp.gold;
        if (grp.gems == 0) value *= P_GEMLESS;
        if (value <= 0) continue;
        // Waiting is idle time; the group stays available for later anyway.
        float score = value * share / (d + kWaitCost * wait + kill + waveCost + P_OVERHEAD + P_ALTAR_W * std::min(grp.dAltar, 60));
        if (grp.dEnemy + 4 < grp.dHome) score *= 0.75f;
        // Our deaths cluster around the middle line, where the top teams meet us with their whole squad:
        // groups close to it are worth less unless allies are already there.
        if (P_MID_FACTOR < 1.0f && grp.dHome > 0 && grp.dEnemy > 0) {
            const float frac = float(grp.dHome) / float(grp.dHome + grp.dEnemy);
            if (frac > P_MIDLINE) score *= P_MID_FACTOR;
        }
        // Recently seen enemies nearby: farming there gets us picked off.
        bool hunted = false;
        for (const auto& sgt : sightings) {
            if (cheb(sgt.pos, grp.center) <= 8) { score *= P_DANGER_FACTOR; break; }
            if (cheb(sgt.pos, grp.center) <= 25) hunted = true;
        }
        // Enemies roam this area: stay within reach of a teammate.
        if (hunted && !team) {
            bool buddy = false;
            for (const auto& m : mates)
                if (m.group >= 0 && m.group < int(groups.size()) && cheb(groups[m.group].center, grp.center) <= 10) buddy = true;
            if (!buddy) score *= P_LONE_FACTOR;
        }
        if (g == target) score *= P_STICKY;
        // Gem clusters and elks first (sprint 2, tune-gems): the experts take 65 % of their gems from elk groups and
        // clear gem clusters on the way; a group with a gem cluster or an elk outranks the wolves and gold clusters
        // unless it is P_GEM_PRIO times farther, and gem clusters without a monster that hits come first of all.
        // Elks only when a pair takes them: me, the allies already there and one partner at most. Groups that need
        // three bodies or more keep the v62 score (the team went from one to the next and waited at each, 01corridors).
        bool pairOk = true;
        if (grp.nElk > 0 && hp > 0 && str > 0) {
            float p2 = myDps + committed[g], t2 = std::max(committedTank[g], melee ? life : 0.0f), bestAdd = 0, bestLife = 0;
            for (const auto& m : mates)
                if (m.group != g && m.dps > bestAdd) { bestAdd = m.dps; bestLife = m.melee ? m.life : 0.0f; }
            p2 += bestAdd;
            t2 = std::max(t2, bestLife);
            pairOk = tankable(str, hp, p2, t2 > 0 ? t2 : life) || (waves > 0 && waves <= 2);
        }
        if ((grp.nGem > 0 || grp.nElk > 0) && pairOk) score *= P_GEM_PRIO;
        if (grp.nGem > 0 && grp.str <= 0) score *= P_GEM_PRIO;
        // The fiche's loop without squad: its groups are preferred (with a squad, squadTarget follows it in order).
        if (!P_SQUAD && std::find(planCycle.begin(), planCycle.end(), g) != planCycle.end()) score *= P_CYCLE_BONUS;
        // Pair on the big camps (E24): an ally waits at a group it cannot take alone; joining it is worth more than
        // its share of the reward, since it turns a waiting ally into two farming ones.
        // Only towards allies ranked before us (tune-gems): with the bonus both ways, two champions waiting at two
        // elk groups swapped targets every six rounds and neither group was taken (01corridors).
        // The partner keeps its whole share (the call of a champion waiting at an elk group it cannot take alone):
        // with its share halved by the caller's damage, it left for another elk group and no pair ever formed.
        if (g != target && hp > 0 && lowCommitted[g] > 0 &&
            !tankable(str, hp, lowCommitted[g], std::max(lowTank[g], 1.0f)))
            score *= 1.5f * (team ? 1.0f : std::max(party, 1.0f) / std::max(myDps, 1.0f));
        if (score > bestScore) { bestScore = score; best = g; }
    }
    return best;
}

bool Bot::capture(int g) {
    g_where = "capture";
    mode = "capture";
    // Do not let repeated live queries span an implicit turn boundary.
    if (bc::fuel_remaining()<18000) return true;
    auto& me = bc::self();
    const vec2 p = me.position();
    auto& grp = groups[g];
    if (grp.tiles.is_set(p)) {
        captureGroup = g;
        publish((g + 1) | 0x80);
        castAbilities(true);
        basicAttack();
        if (me.ward_cooldown() == 0) {
            try { me.place_ward(p); } catch (const std::exception&) {}
        }
        return true;
    }
    int myD = 1000;
    for (auto s : grp.spawns) myD = std::min(myD, cheb(p, s));
    if (P_SHARE && myD <= 6) {
        auto freeTiles = grp.tiles & ~bc::vision::champion_tiles() & ~terrain;
        if (!freeTiles.is_empty()) {
            captureGroup = g;
            publish((g + 1) | 0x80);
            if (!stepTo(freeTiles, true, false)) {
                castAbilities(true);
                basicAttack();
            }
            return true;
        }
    }
    for (int i = 0; i < bodies && i < 6; ++i)
        if (i != rank && isCapturing(mem[i]) && groupOf(mem[i]) == g) return false;
    // Who captures? Every instance runs the same ranking (best placed, then the preferred carrier, then the
    // lowest id), so exactly one champion stays on the tiles. The old pairwise rule let each champion defer
    // to another one that deferred to somebody else, and nobody captured.
    auto pref = [](CT t, int gems) {
        if (P_CAPTURE_PREF == 1) return (t == CT::varg ? 4 : 0) + (t == CT::tavi ? 3 : 0) + (gems > 0 ? 2 : 0);
        return (t == CT::tavi ? 3 : 0) + (gems > 0 ? 2 : 0) + (isRangedType(t) ? 1 : 0);
    };
    const float myScore = float(pref(type, int(me.gem_count()))) - float(myD);
    for (const auto& a : visAllies) {
        // A preceding dash can hide a previously observed ally in a bush.
        if (!a.is_visible()) continue;
        int d = 1000;
        const auto ap = a.position();
        for (auto s : grp.spawns) d = std::min(d, cheb(ap, s));
        if (d == 0) { deferredCapture = true; return false; }
        if (a.is_recalling() || a.is_submitting_gems()) continue;
        int id = 99;
        for (int i = 0; i < int(allies.size()); ++i)
            if (allies[i] == a) { id = i; break; }
        const float score = float(pref(a.champion_name(), int(a.gem_count()))) - float(d);
        if (score > myScore + 0.5f || (score > myScore - 0.5f && id < rank)) { deferredCapture = true; return false; }
    }
    captureGroup = g;
    publish((g + 1) | 0x80);
    if (!stepTo(grp.tiles, true, false)) {
        castAbilities(true);
        basicAttack();
    }
    return true;
}

bool Bot::farm(int g) {
    g_where = "farm";
    auto& me = bc::self();
    auto& grp = groups[g];
    const vec2 p = me.position();
    if (grp.status == 2) return capture(g);
    std::vector<int> alive;
    for (int i = 0; i < int(camps.size()); ++i)
        if (camps[i].group == g) alive.push_back(i);
    if (alive.empty()) {
        if (grp.status == 3) {
            mode = "respawnwait";
            if (grp.respawnAt - round > cheb(p, grp.center) + 6) return false;
            bc::bitboard near = around(grp.center, 4) & ~terrain;
            for (auto s : grp.spawns) near &= ~around(s, 1);
            if (!near.is_set(p)) stepTo(near, true, true);
            castAbilities(false);
            return true;
        }
        if (rallyGroup == g && round - lastRally <= 2) {
            // Rallying from out of sight (tune-gems): the hold ring of an elk group can be past our vision (corridors),
            // walking back in only to step out again made the champion alternate rally and travel every round.
            if (round % 3 == 0) ++rallyWait;
            if (rallyWait >= P_RALLY_MAX) {
                grp.rallyFail = round;
                rallyWait = 0;
                lastSelect = -100;
                return false;
            }
            mode = "rally";
            lastRally = round;
            castAbilities(false);
            return true;
        }
        mode = "travel";
        bc::bitboard goals;
        goals.clear();
        for (int m = 0; m < grp.n; ++m)
            if (grp.memberHp[m] > 0 || !visible.is_set(grp.spawns[m])) goals |= around(grp.spawns[m], me.attack_range());
        if (goals.is_empty()) goals = grp.tiles;
        else goals &= ~grp.tiles;
        stepTo(goals, true, true);
        castAbilities(false);
        basicAttack();
        return true;
    }
    // Rally: do not wake a dangerous group before enough allies are here.
    bool awake = false;
    float hpLeft = 0, strLeft = 0;
    for (int i : alive) {
        if (camps[i].awake) awake = true;
        hpLeft += camps[i].hp;
        strLeft += camps[i].str;
    }
    if (rallyGroup != g) { rallyGroup = g; rallyWait = 0; }
    // Wait just out of reach: elks and golems hit at 4, the monolith at 5.
    auto holdOut = [&] {
        mode = "rally";
        lastRally = round;
        int reach = 3;
        for (int i : alive) reach = std::max(reach, camps[i].range);
        bc::bitboard hold = around(grp.center, reach + 2) & ~around(grp.center, reach + 1) & ~terrain;
        for (int i : alive) hold &= ~around(camps[i].pos, camps[i].range);
        if (!hold.is_set(p)) stepTo(hold, false, true);
    };
    if (!awake && rallyWait >= P_RALLY_MAX) {
        // Nobody came: give up on this group for a while.
        grp.rallyFail = round;
        rallyWait = 0;
        lastSelect = -100;
        return false;
    }
    int companions = 0;
    for (const auto& a : visAllies)
        if (a.is_visible())
        if (cheb(a.position(), grp.center) <= 7) ++companions;
    if (!awake && !(P_SQUAD && companions >= 2)) {
        float present = myCampDps();
        float tankLife = melee ? myLife() : 0.0f;
        for (const auto& a : visAllies)
        if (a.is_visible())
            if (cheb(a.position(), grp.center) <= 6) {
                present += P_TEAMTANK ? std::max(a.strength() * 1.6f + 15, campDps(a.champion_name())) : a.strength() * 1.6f + 15;
                if (!isRangedType(a.champion_name())) tankLife = std::max(tankLife, a.health());
            }
        if (tankLife <= 0) tankLife = myLife();
        if (P_TEAMTANK) {
            float shared = myLife();
            int n = 1;
            for (const auto& a : visAllies)
                if (a.is_visible() && cheb(a.position(), grp.center) <= 6) { shared += a.health(); ++n; }
            if (n >= 3) tankLife = std::max(tankLife, shared * P_TEAM_TANK);
        }
        float presentLife = myLife();
        for (const auto& a : visAllies)
            if (a.is_visible() && cheb(a.position(), grp.center) <= 6) presentLife += a.health();
        auto tooStrong = [&] {
            // Elk groups (tune-gems2): no wait when the champions here can wear it down in a few trips.
            if (grp.nElk > 0 && !grp.mono && grp.maxStr <= 60.0f && wavesNeeded(strLeft, hpLeft, present, presentLife) <= P_MAX_WAVES)
                return false;
            if (!P_TEAMTANK) return !tankable(strLeft, hpLeft, present, tankLife);
            std::vector<std::pair<float, float>> hs;
            for (int i : alive) hs.push_back({camps[i].hp, camps[i].str});
            return seqDamage(hs, present) > tankLife * P_TANK_MARGIN;
        };
        if (tooStrong()) {
            // An ally already heading here (its target is this group): wait longer before giving up (E24).
            bool coming = false;
            for (int i = 0; i < bodies && i < 6; ++i)
                if (i != rank && !isAway(mem[i]) && groupOf(mem[i]) == g) coming = true;
            if (!coming || round % 3 == 0) ++rallyWait;  // three times the patience while an ally comes
            holdOut();
            return true;
        }
    }
    // Elks (tune-gems): the most solid melee wakes them and takes the hits; a ranged champion whose melee partner
    // is on its way waits out of reach until the partner stands next to the group.
    if (!awake && !melee && grp.nElk > 0) {
        bool tankComing = false, tankHere = false;
        for (int i = 0; i < bodies && i < 6; ++i)
            if (i != rank && !isAway(mem[i]) && !isCapturing(mem[i]) && groupOf(mem[i]) == g && !isRangedType(allyTypes[i]))
                tankComing = true;
        for (const auto& a : visAllies)
            if (a.is_visible() && !isRangedType(a.champion_name()) && cheb(a.position(), grp.center) <= 3) tankHere = true;
        if (tankComing && !tankHere) {
            if (round % 3 == 0) ++rallyWait;
            holdOut();
            return true;
        }
    }
    rallyWait = 0;
    mode = "attack";
    int focus = alive.front();
    float bestV = -1e9f;
    for (int i : alive) {
        const auto& c = camps[i];
        float v = -c.hp - 30.0f * cheb(p, c.pos);
        int neighbours = 0;
        for (int j : alive)
            if (j != i && cheb(camps[j].pos, c.pos) <= 1) ++neighbours;
        if (isVarg) v += neighbours * 1500.0f;
        if (v > bestV) { bestV = v; focus = i; }
    }
    const vec2 fp = camps[focus].pos;
    const int range = me.attack_range();
    castAbilities(false);
#ifdef WOLVES_DEBUG
    if (round % 10 == 0) std::cout << "A r" << round << " k" << rank << " @" << p.x << "," << p.y << " focus " << fp.x << "," << fp.y << " fuel " << bc::fuel_remaining() << std::endl;
#endif
    if (melee) {
        if (cheb(p, fp) > 1) stepTo(around(fp, 1), true, false);
        basicAttack();
        castAbilities(false);
    } else {
        bool inRange = false;
        for (const auto& c : camps)
            if (c.group == g && cheb(p, c.pos) <= range) inRange = true;
        if (inRange) {
            basicAttack();
        } else {
            // Behind the tank on elks (tune-gems): from as far as our range allows.
            const int keep = grp.nElk > 0 ? std::max(1, std::min(range - 1, camps[focus].range)) : 1;
            bc::bitboard goals = around(fp, range) & ~around(fp, keep);
            stepTo(goals, true, false);
        }
        castAbilities(false);
    }
    return true;
}

// Diagnostic: what stepTo sees from here when walking to the altars (printed when an oscillation is detected).
void Bot::dumpStep() {
    auto& me = bc::self();
    const vec2 p = me.position();
    auto occupied = bc::vision::camp_tiles() | bc::vision::champion_tiles() | bc::vision::teleport_tiles();
    auto blocked = terrain | occupied;
    blocked.set(p, false);
    auto routeWalls = terrain | bc::vision::camp_tiles();
    routeWalls.set(p, false);
    auto goals = altarGoals & ~blocked;
    if (goals.is_empty()) goals = altarGoals & ~terrain;
    bc::distance_field field;
    bc::bitboard seen;
    field.compute(routeWalls, goals, seen);
    std::cout << "DUMP r" << round << " k" << rank << " @" << p.x << ',' << p.y << " here " << field.get(p) << " nb:";
    for (int dx = -1; dx <= 1; ++dx)
        for (int dy = -1; dy <= 1; ++dy) {
            if (!dx && !dy) continue;
            const vec2 q{p.x + dx, p.y + dy};
            if (q.x < 0 || q.y < 0 || q.x >= W || q.y >= H) continue;
            std::cout << " (" << q.x << ',' << q.y << " b" << blocked.is_set(q) << " f" << field.get(q) << " d" << tileDanger(q) << ")";
        }
    std::cout << " dangerHere " << tileDanger(p) << " camps:";
    for (const auto& c : camps) std::cout << " (" << c.pos.x << ',' << c.pos.y << (c.awake ? "w" : "s") << ')';
    std::cout << " sightings " << sightings.size() << " depSkip " << depositSkipUntil << std::endl;
}

// The whole squad walks to an altar together (mem[6] = 250 + altar index), kills what guards it, banks
// the bags and goes back to the farming route.
bool Bot::expedition() {
    g_where = "expedition";
    auto& me = bc::self();
    const int idx = int(mem[6]) - 250;
    auto clear = [&]() {
        const std::uint8_t z = 0;
        mem[6] = 0;
        bc::shared_memory.write(6, std::span{&z, 1});
        expSeen = -1;
    };
    if (idx < 0 || idx >= int(altars.size())) { clear(); return false; }
    if (expSeen < 0) expSeen = round;
    if (round - expSeen > P_EXP_TIMEOUT) { clear(); return false; }
    mode = "expedition";
    const vec2 p = me.position();
    const vec2 a = altars[idx];
    const int gems = int(me.gem_count());
    if (gems > 0) {
        inExpedition = true;
        const bool ok = deposit();
        inExpedition = false;
        if (ok) return true;
        return false;
    }
    bool guarded = false;
    for (const auto& e : enemies) if (cheb(e.pos, a) <= 6) guarded = true;
    if (cheb(p, a) <= 4 && !guarded) { clear(); return false; }
    if (!stepTo(around(a, 3) & ~terrain, true, false)) {
        castAbilities(true);
        basicAttack();
    }
    return true;
}

bool Bot::deposit() {
    g_where = "deposit";
    mode = "deposit";
    auto& me = bc::self();
    const vec2 p = me.position();
    publish(kAway);
    const auto locks = bc::vision::altar_locks(bc::team::enemy);
    bc::bitboard goals = altarGoals;
    for (auto a : altars) {
        bool locked = false;
        for (const auto& l : locks)
            if (l.position() == a) locked = true;
        if (cheb(p, a) <= 1) {
            if (locked) {
                for (const auto& l : locks)
                    if (l.position() == a && me.can_attack()) {
                        try { me.attack(l); } catch (const std::exception&) {}
                    }
                return true;
            }
            try {
                me.submit_gems(a);
                return true;
            } catch (const std::exception&) {}
        }
        if (locked) goals &= ~around(a, 1);
    }
    if (goals.is_empty()) goals = altarGoals;
    // Enemies seen lately near an altar: do not walk into them (peeking in and out of their sight made the
    // carriers oscillate for hundreds of rounds). Use the quiet altar; with none, keep farming for a while.
    if (P_ALTAR_WATCH > 0 && !inExpedition) {
        bc::bitboard quiet = goals;
        bool anyHot = false, allHot = true;
        for (auto a : altars) {
            bool hot = false;
            for (const auto& sgt : sightings)
                if (cheb(sgt.pos, a) <= P_ALTAR_WATCH) hot = true;
            for (const auto& e : enemies)
                if (cheb(e.pos, a) <= P_ALTAR_WATCH) hot = true;
            if (hot) { anyHot = true; quiet &= ~around(a, 1); } else allHot = false;
        }
        if (anyHot && allHot) {
            // Both altars are guarded. Alone we would only feed the guards: call the squad to the nearest altar.
            if (P_EXPEDITION && mem[6] < 250 && me.health() > me.max_health() * 0.6f) {
                int bi = 0;
                for (int i = 1; i < int(altars.size()); ++i)
                    if (cheb(p, altars[i]) < cheb(p, altars[bi])) bi = i;
                const std::uint8_t v = std::uint8_t(250 + bi);
                mem[6] = v;
                bc::shared_memory.write(6, std::span{&v, 1});
                expSeen = round;
                return true;
            }
            depositSkipUntil = round + P_DEP_SKIP / 2;
            depositBlocked = 0;
            return false;
        }
        if (anyHot && !quiet.is_empty()) goals = quiet;
    }
    // Walking into the enemies that camp the altars only hands them the bag: do not force the step, and when
    // the way stays blocked, give up for a while and keep farming with the bag.
    forceStepOk = false;
    const bool moved = stepTo(goals, true, true);
    forceStepOk = true;
    if (!moved) {
        castAbilities(true);
        basicAttack();
        if (++depositBlocked >= P_DEP_PATIENCE) {
            depositBlocked = 0;
            depositSkipUntil = round + P_DEP_SKIP;
            return false;
        }
    } else {
        depositBlocked = 0;
    }
    return true;
}

bool Bot::retreat() {
    g_where = "retreat";
    mode = "retreat";
    auto& me = bc::self();
    const vec2 p = me.position();
    publish(kAway);
    // In reach of an awake camp, with a tile of margin: a recall started there is interrupted by the next hit.
    bool hot = false;
    for (const auto& c : camps)
        if (c.awake && cheb(p, c.pos) <= c.range + 1) hot = true;
    bool enemyNear = false;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= e.range + 2) enemyNear = true;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= 7) enemyNear = true;
    for (const auto& sgt : sightings)
        if (round - sgt.round <= 4 && cheb(p, sgt.pos) <= 8) enemyNear = true;
    // Hit by something we cannot see (bush): a recall would be interrupted.
    if (round - hurtRound <= 2 && !hot) enemyNear = true;
    if (!hot && !enemyNear && homeField.get(p) > 5) {
        try {
            me.recall();
            recallWatch = true;
            std::printf("R %d %d start %d %d %d\n", round, rank, int(me.health()), int(p.x), int(p.y));
            return true;
        } catch (const std::exception&) {}
    }
    // Out of reach first (tune-gems2), then the recall: walking home under the hits was what killed us at the elks.
    if (hot) {
        bc::bitboard danger;
        danger.clear();
        for (const auto& c : camps)
            if (c.awake) danger |= around(c.pos, c.range + 1);
        for (const auto& e : enemies) danger |= around(e.pos, e.range + 1);
        const bc::bitboard out = around(p, 8) & ~danger & ~terrain;
        if (!out.is_empty() && stepTo(out, true, true)) return true;
    }
    if (!stepTo(homeTiles, true, true)) {
        castAbilities(true);
        basicAttack();
    }
    return true;
}

// Lanchester-style local balance: total damage per turn times total health,
// counting spells as focus-scaled burst every eight turns.
bool Bot::fightEnemies() {
    g_where = "fightEnemies";
    auto& me = bc::self();
    if (enemies.empty()) return false;
    const vec2 p = me.position();
    auto dpsOf = [](float str, float focus) { return str + focus * 0.4f; };
    float ourHp = me.health(), ourDps = dpsOf(me.strength(), me.focus());
    // Initiating counts only allies close enough to be in the fight with us:
    // allies six tiles back are counted but do not follow a charge.
    float nearHp = ourHp, nearDps = ourDps;
    for (const auto& a : visAllies)
        if (a.is_visible())
        if (cheb(a.position(), p) <= 6) {
            ourHp += a.health();
            ourDps += dpsOf(a.strength(), a.focus());
            if (cheb(a.position(), p) <= P_INIT_RAD) { nearHp += a.health(); nearDps += dpsOf(a.strength(), a.focus()); }
        }
    float theirHp = 0, theirDps = 0;
    int closest = -1, closestD = 99;
    for (int i = 0; i < int(enemies.size()); ++i) {
        const auto& e = enemies[i];
        const int d = cheb(p, e.pos);
        if (d > 8) continue;
        theirHp += e.hp;
        theirDps += dpsOf(e.str, e.focus);
        if (d < closestD) { closestD = d; closest = i; }
    }
    // Support: an ally within reach trades blows. Judge that fight where it
    // happens (allies and enemies around the ally), not around us.
    int sWeak = -1;
    float sRatio = 0;
    {
        int bestD = 99;
        vec2 ap{0, 0};
        for (const auto& a : visAllies) {
            if (!a.is_visible() || a.is_recalling()) continue;
            const int d = cheb(a.position(), p);
            if (d > P_SUPPORT_RAD || d >= bestD) continue;
            for (const auto& e : enemies)
                if (cheb(a.position(), e.pos) <= e.range + 1) { bestD = d; ap = a.position(); break; }
        }
        if (bestD < 99) {
            float aHp = me.health(), aDps = dpsOf(me.strength(), me.focus()), eHp = 0, eDps = 0;
            for (const auto& a : visAllies)
                if (a.is_visible() && cheb(a.position(), ap) <= 6) { aHp += a.health(); aDps += dpsOf(a.strength(), a.focus()); }
            for (int i = 0; i < int(enemies.size()); ++i) {
                const auto& e = enemies[i];
                if (cheb(e.pos, ap) > 6) continue;
                eHp += e.hp;
                eDps += dpsOf(e.str, e.focus);
                if (cheb(e.pos, ap) <= e.range + 2 && (sWeak < 0 || focusScore(e) < focusScore(enemies[sWeak]))) sWeak = i;
            }
            sRatio = (aHp * aDps) / std::max(1.0f, eHp * eDps);
        }
    }
    const bool supportFar = sWeak >= 0 && sRatio >= P_SUPPORT && me.health() >= me.max_health() * 0.3f &&
                            !(type == CT::cassi && sRatio < 1.2f);
    if (closest < 0 && !supportFar) return false;
    if (closest < 0) {
        mode = "support";
        bc::bitboard goal = around(enemies[sWeak].pos, me.attack_range());
        if (ranged)
            for (const auto& e : enemies)
                if (e.range <= 1) goal &= ~around(e.pos, 1);
        if (goal.is_empty()) goal = around(enemies[sWeak].pos, me.attack_range());
        stepTo(goal, true, false);
        castAbilities(true);
        basicAttack();
        return true;
    }
    mode = "fight";
    const float ratio = (ourHp * ourDps) / std::max(1.0f, theirHp * theirDps);
    int weakest = -1;
    for (int i = 0; i < int(enemies.size()); ++i)
        if (cheb(p, enemies[i].pos) <= 6 && (weakest < 0 || focusScore(enemies[i]) < focusScore(enemies[weakest])))
            weakest = i;
    bool killable = false;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= std::max(me.attack_range(), 4) && e.hp <= me.strength() * 2 + me.focus() * 2) killable = true;
    // Call nearby allies whenever enemies are in sight.
    callAllies(p);
    const int gems = int(me.gem_count());
    // In contact: an enemy can hit us next turn. Commit fully unless clearly
    // beaten; backing off under fire only hands out free damage.
    bool contact = false;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= e.range + 1) contact = true;
    // Cassi's death also kills Issac: she never brawls unless clearly winning.
    const bool fragile = type == CT::cassi;
    const float frac = me.health() / me.max_health();
    const float bias = stanceBias();
    const bool beaten = ratio * bias < (fragile ? 1.5f : P_BREAK) || frac < (fragile ? 0.5f : 0.25f);
    const bool fresh = frac >= 0.5f;
    // An ally is already trading blows nearby: abandoning it loses the fight
    // and the ally. Top teams answer with every champion in reach.
    const bool support = supportFar;
    const float initRatio = (nearHp * nearDps) / std::max(1.0f, theirHp * theirDps);
    if ((contact && !beaten) || support || (fresh && initRatio * bias >= P_ENGAGE) || (killable && initRatio * bias >= 0.8f && !fragile)) {
        fightUntil = round + P_STANCE_ROUNDS;
        castAbilities(true);
        if (basicAttack()) {
            castAbilities(true);
            return true;
        }
        weakest = -1;
        for (int i = 0; i < int(enemies.size()); ++i)
            if (cheb(p, enemies[i].pos) <= 6 && (weakest < 0 || focusScore(enemies[i]) < focusScore(enemies[weakest]))) weakest = i;
        // Supporting: hit what threatens the engaged ally.
        if (support && sWeak >= 0) weakest = sWeak;
        if (weakest >= 0 && (gems < 44 || ratio >= 2.0f || contact || support)) {
            bc::bitboard goal = around(enemies[weakest].pos, me.attack_range());
            if (ranged)
                for (const auto& e : enemies)
                    if (e.range <= 1) goal &= ~around(e.pos, 1);
            if (goal.is_empty()) goal = around(enemies[weakest].pos, me.attack_range());
            if (!goal.is_set(p) && me.can_move() && !stepTo(goal, true, false)) return fallBack(enemies[weakest].pos);
            basicAttack(true);
            castAbilities(true, true);
            return true;
        }
        return contact;
    }
    if (contact || closestD <= enemies[closest].range + 3) {
        // Beaten or not dominant while closing in: leave decisively.
        mode = "flee";
        fleeUntil = round + P_STANCE_ROUNDS;
        markRetreat(enemies[closest].pos);
        const vec2 pursuer = enemies[closest].pos;
        const bool cast = castAbilities(true);
        bc::bitboard refuge;
        refuge.clear();
        for (const auto& a : visAllies)
        if (a.is_visible())
            if (cheb(a.position(), pursuer) > cheb(p, pursuer)) refuge |= around(a.position(), 1);
        refuge &= ~terrain;
        if (refuge.is_empty() || beaten) refuge = homeTiles;
        if (!stepTo(refuge, true, true) && !cast) basicAttack();
        return true;
    }
    return false;
}

// Vision is per champion: allies behind walls only learn about our fight
// through shared memory (byte 6: fine map cell + 1). A call close to an
// existing one is not rewritten, so allies do not bounce between cells.
vec2 Bot::cellCenter(int cell) const {
    return vec2{(cell % cellCols) * cellSize + cellSize / 2, (cell / cellCols) * cellSize + cellSize / 2};
}

void Bot::callAllies(vec2 at) {
    if (P_SQUAD) return;
    const int cell = at.x / cellSize + (at.y / cellSize) * cellCols;
    if (mem[6] && cheb(cellCenter(mem[6] - 1), at) <= cellSize + 2) return;
    const std::uint8_t v = std::uint8_t(cell + 1);
    mem[6] = v;
    bc::shared_memory.write(6, std::span{&v, 1});
}

// After backing off, the area stays hostile for a while: farming the same
// group walks us straight back into the fight we just left.
void Bot::markRetreat(vec2 threat) {
    avoidUntil = round + P_AVOID_ROUNDS;
    avoidAt = threat;
    if (target >= 0 && target < int(groups.size()) && cheb(groups[target].center, threat) <= P_AVOID_RAD) {
        target = -1;
        lastSelect = -100;
    }
}

// Stance memory: a fight we are in is judged more kindly, a retreat we have
// started is not abandoned the next turn. Flipping between the two every turn
// costs the move and the attack both ways.
float Bot::stanceBias() const {
    if (round <= fightUntil) return P_STANCE;
    if (round <= fleeUntil) return 1.0f / P_STANCE;
    return 1.0f;
}

float Bot::localRatio(vec2 at, int rad) const {
    auto& me = bc::self();
    auto dpsOf = [](float str, float focus) { return str + focus * 0.4f; };
    float oh = me.health(), od = dpsOf(me.strength(), me.focus()), eh = 0, ed = 0;
    for (const auto& a : visAllies)
        if (a.is_visible() && cheb(a.position(), at) <= rad) { oh += a.health(); od += dpsOf(a.strength(), a.focus()); }
    for (const auto& e : enemies)
        if (cheb(e.pos, at) <= rad) { eh += e.hp; ed += dpsOf(e.str, e.focus); }
    return (oh * od) / std::max(1.0f, eh * ed);
}

// Leave a fight we cannot win or cannot reach: toward allies that are
// farther from the threat, else home.
bool Bot::fallBack(vec2 pursuer) {
    auto& me = bc::self();
    const vec2 p = me.position();
    mode = "fallback";
    lastFallback = round;
    fleeUntil = round + P_STANCE_ROUNDS;
    markRetreat(pursuer);
    bc::bitboard refuge;
    refuge.clear();
    for (const auto& a : visAllies)
        if (a.is_visible() && cheb(a.position(), pursuer) > cheb(p, pursuer) + 1) refuge |= around(a.position(), 1);
    refuge &= ~terrain;
    if (refuge.is_empty()) refuge = homeTiles;
    // Move first: a spell that excludes walking would pin us in place.
    stepTo(refuge, true, true);
    castAbilities(true, true);
    basicAttack(true);
    return true;
}

bool Bot::fightBack() {
    g_where = "fightBack";
    mode = "fight";
    auto& me = bc::self();
    const vec2 p = me.position();
    // Focus: lowest health first (carriers break ties), as every ally sees it.
    int weakest = -1;
    for (int i = 0; i < int(enemies.size()); ++i)
        if (cheb(p, enemies[i].pos) <= 5 && (weakest < 0 || focusScore(enemies[i]) < focusScore(enemies[weakest])))
            weakest = i;
    if (weakest < 0) return false;
    callAllies(p);
    const float ratio = localRatio(p, 6) * stanceBias();
    const bool linkedFragile = (type == CT::cassi || type == CT::issac) && me.health() < me.max_health() * 0.35f;
    // Clearly losing: trading back only feeds the kill. Get out.
    if (ratio < P_CAUGHT_FLEE || (linkedFragile && ratio < 1.0f)) return fallBack(enemies[weakest].pos);
    // Champions only: hitting camps while an enemy shoots us loses the trade.
    bool acted = castAbilities(true, true);
    acted |= basicAttack(true);
    if (acted) {
        castAbilities(true, true);
        return true;
    }
    if (ratio < P_DIVE * (round - lastFallback <= 2 ? 1.3f : 1.0f)) return fallBack(enemies[weakest].pos);
    // Nothing in reach: close the gap to the focus target.
    const vec2 tp = enemies[weakest].pos;
    bc::bitboard goal = around(tp, me.attack_range());
    if (ranged) {
        // Keep a tile of spacing from every melee enemy.
        for (const auto& e : enemies)
            if (e.range <= 1) goal &= ~around(e.pos, 1);
        if (goal.is_empty()) goal = around(tp, me.attack_range());
    }
    // Unreachable (walls, holes): standing here only takes hits.
    if (!goal.is_set(p) && me.can_move() && !stepTo(goal, true, false)) return fallBack(tp);
    castAbilities(true, true);
    basicAttack(true);
    return true;
}

// Join a fight an ally announced nearby when healthy and not carrying much.
bool Bot::assist() {
    g_where = "assist";
    auto& me = bc::self();
    if (P_SQUAD || me.gem_count() >= 44 || me.health() < me.max_health() * 0.55f) return false;
    // Commit to a call for a few rounds, then rest: the call flickers as allies see and lose sight of the
    // enemy, and following it turn by turn made champions alternate between assisting and travelling.
    if (round > assistCommitUntil) {
        if (!mem[6] || mem[6] >= 250 || round < assistCooldown) return false;
        assistCell = mem[6] - 1;
        assistCommitUntil = round + P_ASSIST_COMMIT;
        assistCooldown = round + P_ASSIST_COMMIT + P_ASSIST_REST;
    }
    const vec2 c = cellCenter(assistCell);
    const vec2 p = me.position();
    if (cheb(p, c) > 20) { assistCommitUntil = -100; return false; }
    if (cheb(p, c) <= 3) {
        // Nothing here any more: clear the call.
        if (enemies.empty()) {
            const std::uint8_t zero = 0;
            mem[6] = 0;
            bc::shared_memory.write(6, std::span{&zero, 1});
            assistCommitUntil = -100;
        }
        return false;
    }
    mode = "assist";
    stepTo(around(c, 3) & ~terrain, true, false);
    castAbilities(true);
    basicAttack();
    return true;
}

void Bot::turn() {
    mode = "other";
    enemies.clear();
    turnInner();
    // Compact trace for the server replays (sprint 2): one line when the mode or the target changes, written at the
    // end of the turn so it cannot change this turn's decisions. Q round rank mode target x y enemies-seen.
    {
        static const char* lastMode = nullptr;
        static int lastTarget = -2;
        // The margin keeps the print from running the turn out of fuel (2 000 did, E23 runs: 00lanes 44 -> 256 cut turns).
        if ((mode != lastMode || target != lastTarget) && bc::fuel_remaining() > 12000) {
            auto& me = bc::self();
            const vec2 tp = me.is_alive() ? me.position() : vec2{-1, -1};
            char buf[64];
            const int n = std::snprintf(buf, sizeof buf, "Q %d %d %s %d %d %d %d\n", round, rank, mode, target, int(tp.x), int(tp.y),
                                        int(enemies.size()));
            if (n > 0) std::fwrite(buf, 1, std::size_t(std::min(n, int(sizeof buf) - 1)), stdout);
            lastMode = mode;
            lastTarget = target;
        }
    }
    modeHist[round % 8] = mode;
    // Stall trace: a champion that has neither moved nor acted for a while says why (read from the
    // server diagnostics). One line per 10 rounds, only while stalled.
    {
        auto& me = bc::self();
        if (me.is_alive() && !me.is_recalling() && !me.is_submitting_gems()) {
            if (me.position() != stallPos || lastAction == round) { stallPos = me.position(); stallSince = round; }
            else if (round - stallSince >= 12 && round % 10 == 0 && bc::fuel_remaining() > 8000) {
                std::cout << "STALL " << round << " k" << rank << " t" << int(type) << ' ' << mode << " @" << stallPos.x << ',' << stallPos.y
                          << " hp" << int(me.health()) << " g" << me.gem_count() << " tgt " << target << " cap " << captureGroup
                          << " rec " << recovering << " rw " << rallyWait << " en " << enemies.size();
                if (target >= 0 && target < int(groups.size()))
                    std::cout << " tstat " << groups[target].status << " tdist " << cheb(stallPos, groups[target].center) << " tfail " << (round - groups[target].stuckFail) << " rfail " << (round - groups[target].rallyFail);
                int near = 0, awake = 0;
                for (const auto& c : camps) if (cheb(stallPos, c.pos) <= 3) { ++near; if (c.awake) ++awake; }
                std::cout << " camps3 " << near << " awake " << awake << std::endl;
            }
        }
    }
    // Compact fight trace (kept in server replays): only with enemies near.
    if (P_FIGHT_LOG && !enemies.empty() && bc::fuel_remaining() > 6000) {
        auto& me = bc::self();
        if (me.is_alive()) {
            const vec2 p = me.position();
            int near = 0, closest = 99;
            for (const auto& e : enemies) {
                const int d = cheb(p, e.pos);
                if (d <= 6) ++near;
                closest = std::min(closest, d);
            }
            if (near) {
                bool stunned = false;
                try { stunned = me.buffs().has_stun(); } catch (const std::exception&) {}
                std::cout << "F " << round << ' ' << int(type) << ' ' << mode << ' ' << int(me.health()) << ' ' << near << ' '
                          << closest << ' ' << (lastAction == round ? 1 : 0) << (stunned ? " S" : "") << '\n';
            }
        }
    }
#ifdef WOLVES_DEBUG
    modeCount[mode] += 1;
    if (round % 100 == 99 || round == 1) {
        std::cout << "M r" << round << " k" << rank;
        for (const auto& [k, v] : modeCount) std::cout << " " << k << "=" << v;
        std::cout << std::endl;
    }
#endif
}

void Bot::turnInner() {
    g_where = "turnInner";
    auto& me = bc::self();
    round = int(bc::round_number());
    walked = false;
    if (!ready) { init(); round=int(bc::round_number()); }
    shop();
    if (!me.is_alive()) {
        mode = "dead";
        bc::shared_memory.read(0, std::span{mem});
        publish(kAway);
        target = -1;
        captureGroup = -1;
        recovering = false;
        return;
    }
    if (me.is_recalling() || me.is_submitting_gems() || me.is_teleporting()) {
        if (me.is_recalling()) recallWatch = true;
        mode = me.is_recalling() ? "recall" : "tribute";
        bc::shared_memory.read(0, std::span{mem});
        publish(kAway);
        return;
    }
    observe();
    const vec2 p = me.position();
    if (me.health() < prevHp - 1) {
        // Hit by something we cannot see (bush), not by an awake camp or a visible enemy in reach (tune-gems2: a camp
        // hit used to block the recall for two rounds once out of its reach, and the champion walked home).
        bool explained = false;
        for (const auto& c : camps)
            if (c.awake && cheb(p, c.pos) <= c.range + 1) explained = true;
        for (const auto& e : enemies)
            if (cheb(p, e.pos) <= e.range + 1) explained = true;
        if (!explained) hurtRound = round;
    }
    prevHp = me.health();
    // Recall trace (tune-gems2): R round rank done|cut hp x y, when a recall ends at home or is interrupted.
    if (recallWatch) {
        recallWatch = false;
        int campsIn = 0;
        for (const auto& c : camps)
            if (c.awake && cheb(p, c.pos) <= c.range + 1) ++campsIn;
        // R round rank done|cut hp x y awake-camps-in-reach enemies-seen
        std::printf("R %d %d %s %d %d %d %d %d\n", round, rank, homeTiles.is_set(p) ? "done" : "cut", int(me.health()), int(p.x), int(p.y),
                    campsIn, int(enemies.size()));
    }
#ifdef WOLVES_DEBUG
    if (round % 3 == 0) {
        std::cout << "T r" << round << " k" << rank << " @" << p.x << "," << p.y << " hp" << int(me.health()) << " g" << me.gem_count()
                  << " $" << me.gold_count() << " tgt" << target << " cap" << captureGroup << " st:";
        for (int g = 0; g < int(groups.size()) && g < 9; ++g) std::cout << groups[g].status << (groups[g].status == 3 ? "(" + std::to_string(groups[g].respawnAt) + ")" : "") << ",";
        std::cout << std::endl;
    }
#endif
    stuck = (p == lastPos) ? stuck + 1 : 0;
    lastPos = p;

    // Oscillation watchdog: twenty rounds within two tiles, mostly walking, nothing attacked: a loop
    // between two behaviours (approach / step back). Drop the plan and the deposit for a while.
    posHist[posHistN % 20] = p;
    ++posHistN;
    if (P_OSC_WATCH && posHistN >= 20 && round - lastOscRound > 30 && lastAction < round - 20 && !homeTiles.is_set(p) &&
        !me.is_recalling() && !me.is_submitting_gems()) {
        int minx = 999, maxx = -1, miny = 999, maxy = -1, steps = 0;
        for (int i = 0; i < 20; ++i) {
            minx = std::min(minx, posHist[i].x); maxx = std::max(maxx, posHist[i].x);
            miny = std::min(miny, posHist[i].y); maxy = std::max(maxy, posHist[i].y);
            if (!(posHist[i] == posHist[(i + 19) % 20])) ++steps;
        }
        if (maxx - minx <= 2 && maxy - miny <= 2 && steps >= 10) {
            lastOscRound = round;
            if (target >= 0 && target < int(groups.size())) groups[target].stuckFail = round;
            target = -1;
            captureGroup = -1;
            lastSelect = -100;
            recovering = false;
            depositSkipUntil = round + 30;
            publish(0);
            std::cout << "OSC " << round << " k" << rank << " @" << p.x << ',' << p.y << " g" << me.gem_count() << " hist";
            for (int i = 8; i >= 1; --i) std::cout << ' ' << modeHist[(round - i + 16) % 8];
            std::cout << " tgt " << target << " en " << enemies.size() << std::endl;
            dumpStep();
        }
    }

    // Watchdog: no step and no action for P_WATCHDOG rounds away from the spawn is never intended
    // (waits last at most ~20 rounds). Drop every plan, bank what we carry, then walk somewhere new.
    if (P_WATCHDOG > 0 && !homeTiles.is_set(p) && stallPos == p && round - stallSince >= P_WATCHDOG && lastAction < round - P_WATCHDOG) {
        ++watchdogs;
        if (target >= 0 && target < int(groups.size())) groups[target].stuckFail = round;
        if (captureGroup >= 0 && captureGroup < int(groups.size())) { groups[captureGroup].stuckFail = round; groups[captureGroup].status = 1; }
        captureGroup = -1;
        captureWatched = -1;
        target = -1;
        lastSelect = -100;
        recovering = false;
        rallyWait = 0;
        publish(0);
        stallSince = round;
        mode = "watchdog";
        std::cout << "WATCHDOG " << round << " k" << rank << " @" << p.x << ',' << p.y << " g" << me.gem_count() << std::endl;
        if (me.gem_count() > 0) { deposit(); return; }
        stepTo((watchdogs & 1) ? altarGoals : homeTiles, true, false);
        return;
    }

    if (captureGroup >= 0) {
        auto& grp = groups[captureGroup];
        if (grp.status == 3 || int(me.gem_count()) > lastGems) {
            announceCapture(captureGroup);
            grp.status = 3;
            if (grp.respawnAt <= round) grp.respawnAt = round + grp.respawn;
            captureGroup = -1;
            target = -1;
            publish(0);
        } else if (grp.status != 2 && !grp.tiles.is_set(p)) {
            captureGroup = -1;
            publish(0);
        }
    }
    lastGems = int(me.gem_count());

    const bool onSpawn = homeTiles.is_set(p);
    // Enemies standing on their own spawn are kept out of `enemies` (no fight there), but where the spawns touch
    // (rushbait-v2) they hit us here every turn: the turn-end heal never caught up and we waited forever (our
    // Stellar for 812 rounds on the server, 19/10). Heal on a spawn tile out of their reach, and stop waiting
    // after four turns once above 60% health. Leaving after one turn fed our champions to them at the spawn exit
    // (local gauntlet, 19/10). Only where the map asks for it (spawnShelter, rushbait-v2): elsewhere the champion
    // waits until healed, as before.
    if (onSpawn && me.health() < me.max_health() * 0.97f) {
        bool danger = false;
        for (const auto& e : enemies)
            if (cheb(p, e.pos) <= 4) danger = true;
        if (!danger && (!tactics().spawnShelter || healWait < 4 || me.health() < me.max_health() * 0.6f)) {
            ++healWait;
            mode = "heal";
            publish(kAway);
            bc::bitboard shelter = homeTiles;
            for (const auto& c : campers) shelter &= ~around(c.pos, c.range);
            if (!campers.empty() && !shelter.is_set(p) && !shelter.is_empty() && me.can_move())
                stepTo(shelter, false, false);
            return;
        }
    } else {
        healWait = 0;
    }
    if (onSpawn) recovering = false;

    // A designated capturer finishes its capture before anything else.
    bool captureThreat = false;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= 5) captureThreat = true;
    if (captureThreat && localRatio(p, 6) >= 1.0f) captureThreat = false;
    // A capture that never completes (a member of the group still alive out of sight, a contested
    // tile) must not hold the whole team for hundreds of rounds: give up after P_CAPTURE_TIMEOUT.
    if (captureGroup != captureWatched) { captureWatched = captureGroup; captureStart = round; captureSince = round; }
    if (captureGroup >= 0 && !groups[captureGroup].tiles.is_set(p)) captureSince = round;  // standing-on-the-tiles clock
    if (captureGroup >= 0 && (round - captureSince > P_CAPTURE_TIMEOUT || round - captureStart > P_CAPTURE_TIMEOUT + 10)) {
        groups[captureGroup].stuckFail = round;
        groups[captureGroup].status = 1;
        captureGroup = -1;
        captureWatched = -1;
        target = -1;
        lastSelect = -100;
        publish(0);
    }
    if (captureGroup >= 0 && (groups[captureGroup].tiles.is_set(p) || groups[captureGroup].status == 2) &&
        me.health() > me.max_health() * 0.2f && !captureThreat) {
        capture(captureGroup);
        return;
    }

    const float hpFrac = me.health() / me.max_health();
    const int gems = int(me.gem_count());
    const int teamGems = int(bc::global_submitted_gems(bc::team::ally));
    const int dAltar = altarField.get(p);

    // Low health: bank on the way if the altar is close, otherwise go home.
    bool enemyClose = false;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= 6) enemyClose = true;
    const float fightHp = type == CT::cassi || type == CT::issac ? P_LOW_HP_FIGHT + 0.15f
                          : type == CT::heart_of_ruin && gems < 30 ? 0.3f : P_LOW_HP_FIGHT;
    // Caught: an enemy can hit us next turn. At equal speed running away only
    // hands out free hits, so trade back on the weakest target in reach.
    bool caught = false;
    for (const auto& e : enemies)
        if (cheb(p, e.pos) <= e.range + 1) caught = true;
    // Low and in reach of an enemy: top teams leave (and recall once clear);
    // trading back from here mostly feeds the kill. Finish a dying enemy first.
    if (caught && !onSpawn && hpFrac < (type == CT::cassi || type == CT::issac ? P_ESCAPE_HP + 0.1f : P_ESCAPE_HP)) {
        bool finisher = false;
        for (const auto& e : enemies)
            if (cheb(p, e.pos) <= me.attack_range() && e.hp <= me.strength() * 1.5f) finisher = true;
        if (!finisher) {
            int closestE = 0;
            for (int i = 1; i < int(enemies.size()); ++i)
                if (cheb(p, enemies[i].pos) < cheb(p, enemies[closestE].pos)) closestE = i;
            recovering = true;
            fallBack(enemies[closestE].pos);
            return;
        }
    }
    if (caught && !onSpawn && fightBack()) return;

    // Top teams go home to heal around 55% health (Varg ~75%), while safe,
    // so they enter every fight healthy.
    // Heart of Ruin hits harder while hurt: it stays out until 30 % unless it carries a big bag.
    const bool hor = type == CT::heart_of_ruin && gems < 30;
    // tune-gems2: leave when the health no longer covers the walk out of the camps' reach (exitNeed), not at a fixed
    // 55 %; a floor of 30 % (P_LOW_HP_FLOOR) keeps us out of fights we would enter half dead.
    const float lowHp = hor ? 0.3f : isVarg ? P_LOW_HP_VARG : P_LOW_HP_FLOOR;
    const bool campLow = me.health() < exitNeed(p);
    if (!onSpawn && (hpFrac < lowHp || campLow || recovering || (enemyClose && hpFrac < fightHp))) {
        if (gems > 0 && dAltar <= 6 && hpFrac > 0.2f) {
            deposit();
            return;
        }
        recovering = true;
        retreat();
        return;
    }

    if (fightEnemies()) return;
    if (P_EXPEDITION && mem[6] >= 250 && expedition()) return;
    if (gems < 44 && captureGroup < 0 && assist()) return;

    if (gems > 0) {
        const bool win = teamGems + gems >= 1000;
        const bool shopping = !isTavi && me.gold_count() >= P_SHOP_GOLD;
        if (win || gems >= P_DEP_GEMS || dAltar <= P_DEP_NEAR || round > 1940 || hpFrac < 0.5f || (shopping && gems >= 44) ||
            (gems >= P_DEP_MID_GEMS && dAltar <= P_DEP_MID_DIST)) {
            if ((round >= depositSkipUntil && round > fleeUntil + P_DEP_PAUSE) || win || hpFrac < 0.5f) {
                if (deposit()) return;
            }
        }
    }

    // Shopping trip for non-Tavi champions holding a spare emblem of gold.
    if (!isTavi && gems == 0 && !onSpawn && me.gold_count() >= P_SHOP_GOLD) {
        recovering = true;
        retreat();
        return;
    }

    // Jammed (walls, allies in a corridor): drop this target for a while.
    if (stuck >= 8 && round - lastAction > 4 && target >= 0) {
        groups[target].stuckFail = round;
        stuck = 0;
        auto blocked = terrain | bc::vision::champion_tiles() | bc::vision::camp_tiles() | bc::vision::teleport_tiles();
        blocked.set(p, false);
        auto choices = blocked.reachable_tiles(p, 1).positions();
        choices.erase(std::remove(choices.begin(), choices.end(), p), choices.end());
        if (!choices.empty() && me.can_move()) {
            try { me.move_absolute(choices[(round + rank) % choices.size()]); } catch (const std::exception&) {}
        }
    }
    target = pickTarget(target < 0 || !usable(target));
    // Nothing is safe to take alone (late camps hit harder than a Cassi or Issac can stand): fight
    // beside the ally that is already working a group instead of standing on the spawn.
    if (target < 0 && P_FOLLOW_ALLY) {
        for (int i = 0; i < bodies && i < 6; ++i) {
            if (i == rank) continue;
            const auto v = mem[i];
            const int g = groupOf(v);
            if (!isAway(v) && !isCapturing(v) && g >= 0 && usable(g)) { target = g; break; }
        }
    }
    publishTarget();
    if (target >= 0) {
        if (farm(target)) return;
        const int old = target;
        lastSelect = -100;
        groups[old].status = groups[old].status == 2 ? 3 : groups[old].status;
        if (groups[old].respawnAt <= round) groups[old].respawnAt = round + groups[old].respawn;
        noSquadWrite = deferredCapture;
        deferredCapture = false;
        target = pickTarget(true);
        noSquadWrite = false;
        if (target == old) target = -1;
        publishTarget();
        if (target >= 0 && farm(target)) return;
    }
    if (gems > 0 && round >= depositSkipUntil && round > fleeUntil + P_DEP_PAUSE) {
        if (deposit()) return;
    }
    if (!onSpawn && (hpFrac < 0.9f || me.gold_count() >= 60)) {
        retreat();
        return;
    }
    castAbilities(false);
    basicAttack();
}
