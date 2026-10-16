#include "hub.h"
#include "../config.h"
#include "../hub_strategy.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <limits>
#include <optional>
#include <span>
#include <variant>

namespace bc = cambc;
using bc::vec2;
using bc::team;
namespace {
int dist(vec2 a, vec2 b) { return int(a.chebyshev_distance(b)); }
bc::bitboard around(vec2 p, int range) {
    bc::bitboard b; b.clear(); b.draw_chebyshev(p,range); return b;
}
int identity(const bc::champion& c) { return static_cast<int>(static_cast<bc::handle_champion_t>(c)); }
int identity(const bc::map::camp_group& g) { return static_cast<int>(static_cast<bc::handle_camp_group_t>(g)); }
int group_id(const bc::camp& c) { return identity(c.camp_group()); }
float spell_range(const bc::ability& a) {
    return std::visit([](const auto& info) -> float {
        if constexpr (requires { info.range; }) return info.range;
        else return 0;
    },a.info().value());
}
bool exclusive(const bc::ability& a) {
    return std::visit([](const auto& info) { return info.exclusive_with_movement; },a.info().value());
}
}

HubBot::Group::Group(bc::map::camp_group g) : object(std::move(g)), tiles(object.spawn_tiles()) {
    anchor = object.camps().front().spawn_position();
    for (const auto& c : object.camps()) {
        const auto s = c.base_stats(); base_hp += s.base_health; base_damage += s.base_strength;
        member_hp.push_back(s.base_health);known_dead.push_back(false);
        if (dist(c.spawn_position(),anchor)<=3) local_damage+=s.base_strength;
    }
}

void HubBot::initialize() {
    wolves::phase="initialize";
    terrain = bc::map::walls() | bc::map::holes() | bc::map::altars() | bc::map::spawn_region(team::enemy);
    altars = bc::map::altars().positions(); altar_goals.clear();
    for (auto a : altars) altar_goals |= around(a,1);
    altar_goals &= ~terrain;
    bc::distance_field field; bc::bitboard visited;
    field.compute(terrain,altar_goals,visited);
    const auto map_groups=bc::map::camp_groups();
    for (auto g : map_groups) {
        groups.emplace_back(std::move(g));
        auto& stored = groups.back();
        stored.altar_distance = field.get(stored.anchor);
    }
    if constexpr (shop_mode == 3) {
        std::size_t largest=0;float total_damage=0;
        for (const auto& g : groups) {largest=std::max(largest,g.object.camps().size());total_damage+=g.base_damage;}
        // Empirical starting policy; holdouts and real opponents remain necessary.
        if (groups.size()<=10 && largest>=4 && total_damage<300) shop_profile=1;
        else if (groups.size()<=16 || largest>=8) shop_profile=2;
    }
    allies = bc::champions(team::ally);
    std::sort(allies.begin(),allies.end(),[](const auto& a,const auto& b){return identity(a)<identity(b);});
    for (int i=0;i<int(allies.size());++i) if (allies[i]==bc::self()) rank=i;
    bc::self().set_priority(20-rank);
    if (trace_decisions && rank==0) {
        std::cout<<"groups="<<groups.size()<<" camp_multiplier="<<bc::self().base_stats().camp_damage_multiplier<<'\n';
        for (int i=0;i<int(groups.size());++i) std::cout<<"group="<<i<<" members="<<groups[i].object.camps().size()<<" hp="<<groups[i].base_hp<<" damage="<<groups[i].base_damage<<" gems="<<groups[i].object.gem_value()<<" gold="<<groups[i].object.gold_value()<<" altar="<<groups[i].altar_distance<<'\n';
    }
    int heavy_groups=0;
    for (const auto& g : groups)
        if (g.object.camps().size()>=3 && g.base_damage>0 && g.base_damage<=90 && g.base_hp<=6000) ++heavy_groups;
    // A formation amortizes travel and shared damage on dense monster
    // groups. On sparse resource maps the original independent workers
    // remain more efficient.
    hub_formation=clustered_gem_hub(map_groups,altars);
    if (hub_formation) for (const auto altar : altars) {
        std::vector<int> cluster;
        for (int i=0;i<int(groups.size());++i) {
            const auto& group=groups[i];
            if (group.object.gold_value()!=0 || group.object.gem_value()<48) continue;
            if (std::any_of(group.object.camps().begin(),group.object.camps().end(),[&](const auto& camp){return dist(camp.spawn_position(),altar)<=6;}))cluster.push_back(i);
        }
        if (cluster.size()>=2)for (int i:cluster)groups[i].hub_cycle=true;
    }
    coalition_enabled=allies.size()<=6 && (hub_formation || heavy_groups*2>=int(groups.size()));
    if (coalition_enabled) {
        for (int i=0;i<int(allies.size());++i)
            if (allies[i].is_alive() && allies[i].is_visible() && allies[i].champion_name()==bc::champion_type::varg) varg_rank=i;
        if (varg_rank>=0) {
            bc::distance_field routes;bc::bitboard visited;
            routes.compute(terrain,bc::map::spawn_region(team::ally),visited);
            int nearest=bc::distance_field::unreachable;
            for (int i=0;i<int(groups.size());++i) {
                const auto members=groups[i].object.camps();
                if (members.size()!=3 || !std::all_of(members.begin(),members.end(),[](const auto& c){return c.is_wolf();})) continue;
                int distance=bc::distance_field::unreachable;
                for (const auto& c : members) distance=std::min(distance,int(routes.get(c.spawn_position())));
                if (distance<nearest) {nearest=distance;dedicated_group=i;}
            }
        }
    }
    initialized = true;
}

void HubBot::plan_write(int offset, int value) {
    const std::uint8_t byte=value>=0 && value<254 ? value+1 : 0;
    bc::shared_memory.write(offset,std::span{&byte,1});
}

void HubBot::claim(int g) {
    // Formation: byte0 is a durable clearing task; bytes1..6 reserve an
    // individual capture. Otherwise use the original per-worker claims.
    if (!coalition_enabled && rank>=0 && rank<8) plan_write(rank,g);
}

void HubBot::release_capture() {
    if (coalition_enabled && rank>=0 && rank<6) plan_write(rank+1,-1);
}

int HubBot::coalition_task() {
    wolves::phase="coalition_task";
    if (!coalition_enabled) return select_camp_solo();
    auto& me=bc::self();const int round=bc::round_number();
    std::array<std::uint8_t,8> plan{};bc::shared_memory.read(0,std::span{plan});
    for (int i=0;i<int(allies.size()) && i<6;++i)
        if (plan[i+1] && !allies[i].is_alive()) {plan_write(i+1,-1);plan[i+1]=0;}
    const auto visible=bc::vision::visible_tiles();
    if (plan[7] && (varg_rank<0 || !allies[varg_rank].is_alive())) {
        plan_write(7,-1);plan[7]=0;
    }
    if (rank>=0 && rank<6 && plan[rank+1]) {
        const int own=plan[rank+1]-1;
        if (own>=int(groups.size())) release_capture();
        else {
            auto& g=groups[own];
            if ((g.tiles&visible).is_empty()) return own;
            const auto state=g.object.state();
            if (std::holds_alternative<bc::map::camp_group_reward_available>(state)) return own;
            if (const auto* respawn=std::get_if<bc::map::camp_group_respawning>(&state)) {
                g.respawn_until=round+respawn->timer;g.was_cleared=true;
                std::fill(g.known_dead.begin(),g.known_dead.end(),true);
            }
            release_capture();plan[rank+1]=0;
        }
    }
    // After the opening payment, the splash fighter cycles the nearest
    // local wolf pack. The other four remain one clearing formation and
    // can progress to the third profitable local pack.
    if (rank==varg_rank && dedicated_group>=0 && bc::global_submitted_gems(team::ally)>0) {
        plan_write(7,dedicated_group);plan[7]=dedicated_group+1;
        if (plan[0]==dedicated_group+1) plan_write(0,-1);
        return dedicated_group;
    }
    int common=plan[0] ? int(plan[0])-1 : -1;
    if (common>=int(groups.size())) common=-1;
    if (plan[7] && common==int(plan[7])-1) {plan_write(0,-1);common=-1;}
    if (common!=observed_task) {observed_task=common;observed_task_since=round;}
    if (common>=0) {
        auto& g=groups[common];
        if (!(g.tiles&visible).is_empty()) {
            const auto state=g.object.state();
            if (const auto* respawn=std::get_if<bc::map::camp_group_respawning>(&state)) {
                g.respawn_until=round+respawn->timer;g.was_cleared=true;
                std::fill(g.known_dead.begin(),g.known_dead.end(),true);
            } else if (std::holds_alternative<bc::map::camp_group_alive>(state)) {
                // A durable task does not run the allocator every turn.
                // Refresh its old dead-member cache when the group returns.
                if (g.was_cleared) std::fill(g.known_dead.begin(),g.known_dead.end(),false);
                g.was_cleared=false;g.respawn_until=0;
            } else if (std::holds_alternative<bc::map::camp_group_reward_available>(state)) {
                // Elect the closest visible free worker. A worker can hold
                // one capture while the rest immediately receive a new task.
                int holder=-1,best_distance=bc::distance_field::unreachable;
                const auto capture_tiles=g.tiles.positions();
                for (int i=0;i<int(allies.size()) && i<6;++i) {
                    if (plan[i+1] || !allies[i].is_alive() || !allies[i].is_visible()) continue;
                    const auto& candidate=allies[i];
                    if (candidate.is_recalling() || candidate.is_submitting_gems() || candidate.is_teleporting()) continue;
                    int d=bc::distance_field::unreachable;
                    const auto candidate_position=candidate.position();
                    for (auto p : capture_tiles) d=std::min(d,dist(p,candidate_position));
                    if (d<best_distance) {best_distance=d;holder=i;}
                }
                if (holder>=0) {
                    plan_write(holder+1,common);plan[holder+1]=common+1;
                    plan_write(0,-1);
                    if (holder==rank) return common;
                    common=-1;
                }
            }
        }
        // A failed or abandoned assignment cannot hold the team forever.
        if (common>=0 && round-observed_task_since>180) common=-1;
    }
    if (common<0) {
        plan_write(0,-1);
        common=select_camp();
        plan_write(0,common);observed_task=common;observed_task_since=round;
    }
    return common;
}

void HubBot::shop() {
    wolves::phase="shop";
    auto& me = bc::self();
    if (me.gold_count()<30) return;
    const auto type=me.champion_name();
    const bool caster=type==bc::champion_type::cassi || type==bc::champion_type::stellar || type==bc::champion_type::prism;
    for (int n=0;n<40 && me.gold_count()>=30;++n) {
        bc::item_type item = caster ? bc::item_type::power_shard_of_focus : bc::item_type::power_shard_of_strength;
        if (bought<5) item=caster ? bc::item_type::power_shard_of_focus : bc::item_type::monster_shard_of_strength;
        else if (bought<8 && caster) item=bc::item_type::durability_shard_of_health;
        else if (bought<10 && !caster && type!=bc::champion_type::tavi) item=bc::item_type::jungle_shard_of_health;
        else if (bought<10 && type==bc::champion_type::tavi) item=bc::item_type::treasure_shard_of_strength;
        else if (bought>=20 && bought%10>=7) item=bc::item_type::power_shard_of_health;
        if (shop_mode == 1 || (shop_mode == 3 && shop_profile == 1)) {
            const bool spell_builder=caster || type==bc::champion_type::tavi || type==bc::champion_type::ren;
            if (bought<5) item=spell_builder ? bc::item_type::jungle_shard_of_focus : bc::item_type::jungle_shard_of_strength;
            else if (bought<10) item=bc::item_type::durability_shard_of_health;
            else item=spell_builder ? bc::item_type::power_shard_of_focus : bc::item_type::power_shard_of_strength;
        }
        if (shop_mode == 2 || (shop_mode == 3 && shop_profile == 2)) {
            if (bought<5) item=caster ? bc::item_type::power_shard_of_focus : bc::item_type::power_shard_of_strength;
            else if (bought<10) item=bc::item_type::durability_shard_of_health;
            else if (bought<15) item=bc::item_type::jungle_shard_of_health;
            else item=caster ? bc::item_type::power_shard_of_focus : bc::item_type::power_shard_of_strength;
        }
        if (!me.can_buy(item)) break;
        me.buy(item);++bought;
    }
    if (me.can_buy(bc::consumable_type::altar_lock)) me.buy(bc::consumable_type::altar_lock);
}

float HubBot::danger(vec2 p) {
    float score=0;
    for (const auto& e : threats) {
        const int d=dist(p,e.position);
        if (d<=e.range) score+=e.strength;
        else if (d<=e.range+1) score+=e.strength*0.45f;
    }
    return score;
}

bool HubBot::avoid_engagement() {
    if(threats.empty())return false;
    auto& me=bc::self();const auto pos=me.position();
    int close=0,pursuing=0;for(const auto& e:threats)if(dist(pos,e.position)<=e.engage_range+1){++close;if(e.pursuit_until>=bc::round_number())++pursuing;}
    if(!close || !pursuing || (!me.gem_count() && close<2 && me.health()>me.max_health()*0.65f))return false;
    // Yield a resource only when the visible local fighting force is worse.
    // A passing enemy is not enough to abandon a healthy supported formation.
    auto combat_power=[](const bc::champion& c) {
        float power=c.strength();
        for(const auto& a:c.abilities()) {
            if(a.is_damage()||a.is_cc()||a.is_aoe_damage())power+=a.damage_amount()/8;
            if(a.is_cc())power+=15;
        }
        return power*c.health()/std::max(1.0f,c.max_health());
    };
    float friendly=0,hostile=0;
    for(const auto& c:allies)if(c.is_alive()&&c.is_visible()&&dist(pos,c.position())<=5)friendly+=combat_power(c);
    for(const auto& c:bc::vision::champions(team::enemy))if(c.is_alive()&&dist(pos,c.position())<=6)hostile+=combat_power(c);
    if(me.health()>=me.max_health()*0.45f && hostile<=friendly*0.9f)return false;
    // Neighbour comparison is purely local over the visible-enemy snapshot.
    // It runs before a farm attack can consume the ranged movement allowance.
    auto exposure=[&](vec2 p){float value=0;
        for(const auto& e:threats){const int d=dist(p,e.position);
            if(d<=e.engage_range)value+=100+e.strength;
            else if(d==e.engage_range+1)value+=25;
            value+=std::max(0,8-d)*0.1f;
        }return value;
    };
    auto blocked=terrain|bc::vision::champion_tiles()|bc::vision::camp_tiles()|bc::vision::teleport_tiles();blocked.set(pos,false);
    vec2 best=pos;float score=exposure(pos);
    for(auto p:blocked.reachable_tiles(pos,1).positions())if(exposure(p)<score-0.1f){best=p;score=exposure(p);}
    if(best==pos || !me.can_move())return false;
    const int round=bc::round_number();
    for(const auto& a:me.abilities())if(a.is_shield()&&a.is_ready()){a.use();break;}
    if(bc::round_number()!=round||bc::fuel_remaining()<6000)return true;
    wolves::phase="avoid_engagement";walked=me.move_absolute(best);
    return walked;
}

bool HubBot::move_to(bc::bitboard goals, bool use_dash, bool clear_jam) {
    wolves::phase="move_to";
    if (bc::fuel_remaining()<18000) return false;
    auto& me=bc::self(); const auto origin=me.position();
    auto blocked=terrain | bc::vision::camp_tiles() | bc::vision::champion_tiles() | bc::vision::teleport_tiles();
    blocked.set(origin,false);
    goals &= ~blocked;
    if (trace_decisions && bc::round_number()%80==0) std::cout<<"move rank="<<rank<<" origin="<<origin.x<<","<<origin.y<<" goals="<<goals.positions().size()<<" in="<<goals.is_set(origin)<<" target="<<target<<" stuck="<<stuck<<"\n";
    if (goals.is_empty() || goals.is_set(origin)) return false;
    bc::distance_field field;bc::bitboard visited;
    // Static routes remain stable around moving allies; occupancy is checked for the actual step.
    auto route_blocked=terrain | bc::vision::camp_tiles();route_blocked.set(origin,false);
    field.compute_to(route_blocked,goals,around(origin,2)&~blocked,visited);
    auto pick=[&](const bc::bitboard& choices,vec2 from) {
        vec2 best=from;
        float best_score=field.get(from)+0.4f*danger(from)/(60.0f+danger(from));
        for (auto p : choices.positions()) {
            if (field.get(p)==bc::distance_field::unreachable) continue;
            const float value=field.get(p)+0.4f*danger(p)/(60.0f+danger(p));
            if (value<best_score-0.01f) {best=p;best_score=value;}
        }
        return best;
    };
    bool moved=false;
    if (me.can_move()) {
        const auto local=blocked.reachable_tiles(origin,1);const auto next=pick(local,origin);
        if (bc::fuel_remaining()<8000) return false;
        if (next!=origin) {
            moved=me.move_absolute(next);walked|=moved;
        }
    }
    // A successful ranged walk consumes its basic attack, but compatible dash abilities still work.
    if (use_dash && bc::fuel_remaining()>18000 && me.can_cast() && field.get(me.position())>=3) {
        for (const auto& a : me.abilities()) if (a.is_dash() && a.is_ready()) {
            const auto pos=me.position();
            blocked=terrain | bc::vision::camp_tiles() | bc::vision::champion_tiles() | bc::vision::teleport_tiles();
            blocked.set(pos,false);
            auto dash_walls=blocked & ~bc::map::holes();
            bc::bitboard choices;choices.clear();
            for (int dx=-1;dx<=1;++dx) for (int dy=-1;dy<=1;++dy) {
                if (!dx && !dy) continue;
                const vec2 middle=pos+vec2{dx,dy}, landing=pos+vec2{2*dx,2*dy};
                if (bc::map::is_in_bounds(landing) && !dash_walls.is_set(middle) && !blocked.is_set(landing)) choices.set(landing);
            }
            choices &= a.valid_tiles();
            const auto dest=pick(choices,pos);
            if (dest!=pos && field.get(dest)+1<field.get(pos)) {
                wolves::phase="dash";const bool ok=a.use(dest);walked|=ok;moved|=ok;
            }
            break;
        }
    }
    // If every optimal step is occupied, recompute with current occupants instead of oscillating.
    if (!moved && me.can_move() && bc::fuel_remaining()>18000) {
        // A failed attempt can reveal a hidden unit. Rebuild occupancy before retrying.
        blocked=terrain | bc::vision::camp_tiles() | bc::vision::champion_tiles() | bc::vision::teleport_tiles();
        blocked.set(origin,false);
        goals &= ~blocked;
        if (goals.is_empty()) return false;
        field.compute_to(blocked,goals,around(origin,1)&~blocked,visited);
        const auto next=pick(blocked.reachable_tiles(origin,1),origin);
        if (bc::fuel_remaining()<8000) return false;
        if (next!=origin) {
            moved=me.move_absolute(next);walked|=moved;
        }
    }
    if (clear_jam && !moved && stuck>=3 && me.can_move() && bc::fuel_remaining()>10000) {
        // Let another carrier pass when a bank route is jammed by allies.
        blocked=terrain | bc::vision::camp_tiles() | bc::vision::champion_tiles() | bc::vision::teleport_tiles();
        const auto pos=me.position();blocked.set(pos,false);
        auto choices=blocked.reachable_tiles(pos,1).positions();
        choices.erase(std::remove_if(choices.begin(),choices.end(),[&](auto p){return p==pos || danger(p)>danger(pos)+1;}),choices.end());
        if (!choices.empty()) {moved=me.move_absolute(choices[(bc::round_number()+rank)%choices.size()]);walked|=moved;}
    }
    return moved;
}

bool HubBot::fight(int g, bool include_enemies) {
    wolves::phase="fight";
    if (bc::fuel_remaining()<22000) return false;
    auto& me=bc::self();
    auto camps=bc::vision::camps();auto enemies=bc::vision::champions(team::enemy);
    std::optional<bc::camp> camp_target;
    std::optional<bc::champion> enemy_target;
    float best=-1;
    const auto pos=me.position();
    for (const auto& c : camps) {
        if (!c.is_visible()) continue;
        if (g>=0 && std::none_of(groups[g].object.camps().begin(),groups[g].object.camps().end(),[&](const auto& member){return member==c;})) continue;
        if (c.health()<=0 || dist(pos,c.position())>4) continue;
        float value=1000/(50+c.health());
        if (dist(pos,c.position())<=me.attack_range()) value+=3;
        if (c.health()<=me.strength()*1.1f) value+=6;
        if (me.champion_name()==bc::champion_type::varg)
            for (const auto& other : camps) if (dist(c.position(),other.position())<=1) value+=1.5f;
        if (value>best) {best=value;camp_target=c;}
    }
    best=-1;
    if (include_enemies) for (const auto& e : enemies) {
        if (!e.is_alive() || dist(pos,e.position())>4) continue;
        float value=1000/(100+e.health())+e.gem_count()*0.02f;
        if (dist(pos,e.position())<=me.attack_range()) value+=3;
        if (e.health()<=me.strength()*1.4f) value+=8;
        if (value>best) {best=value;enemy_target=e;}
    }
    auto alive=[&]() {
        if (enemy_target) return enemy_target->is_alive() && enemy_target->is_visible();
        return camp_target && camp_target->is_visible() && camp_target->health()>0;
    };
    auto target_pos=[&]() {return enemy_target ? enemy_target->position() : camp_target->position();};
    auto target_hp=[&]() {return enemy_target ? enemy_target->health() : camp_target->health();};
    auto attack=[&]() {
        if (!alive() || !me.can_attack() || dist(me.position(),target_pos())>me.attack_range()) return false;
        if (enemy_target) me.attack(*enemy_target);else me.attack(*camp_target);
        return true;
    };
    if (!camp_target && !enemy_target) return false;
    bool did=false;
    // Prefer damage/CC before a basic attack. Attack reset is cast after attacking.
    int chosen=-1;float chosen_value=0;auto abilities=me.abilities();
    for (int i=0;i<2;++i) {
        const auto& a=abilities[i];
        if (!a.is_ready() || (walked && exclusive(a))) continue;
        float value=0;
        if ((a.is_damage() || a.is_cc()) && dist(pos,target_pos())<=spell_range(a)) {
            if ((enemy_target && !a.can_target_enemies()) || (!enemy_target && !a.can_target_camps())) continue;
            value=std::min(a.damage_amount(),target_hp());
            if (a.is_cc()) value+=enemy_target ? enemy_target->strength()*1.5f : camp_target->strength()*1.5f;
        } else if (a.is_aoe_damage() && dist(pos,target_pos())<=spell_range(a)) {
            const auto info=a.get<bc::ability_aoe_damage>();
            for (const auto& c : camps) if (dist(c.position(),target_pos())<=info.radius) value+=std::min(c.health(),a.damage_amount());
            for (const auto& e : enemies) if (dist(e.position(),target_pos())<=info.radius) value+=std::min(e.health(),a.damage_amount())*1.4f;
            if (info.duration) value+=30;
        } else if (a.is_attack_reset() && dist(pos,target_pos())<=me.attack_range() && me.can_attack()) value=me.strength();
        else if (a.is_shield() && (!enemy_target || danger(pos)>0)) {
            const float incoming=enemy_target ? danger(pos)*4 : camp_target->strength()*5;
            value=std::min(a.shield_amount(),incoming)*0.7f;
            if (me.health()<me.max_health()*0.6f) value*=1.5f;
        }
        if (value>chosen_value) {chosen=i;chosen_value=value;}
    }
    if (bc::fuel_remaining()<10000) return false;
    if (chosen>=0 && !abilities[chosen].is_attack_reset()) {
        const auto& a=abilities[chosen];
        if (a.is_shield()) did=a.use();
        else if (a.is_aoe_damage()) did=a.use(target_pos());
        else if (enemy_target) did=a.use(*enemy_target);
        else did=a.use(*camp_target);
    }
    did|=attack();
    if (chosen>=0 && abilities[chosen].is_attack_reset() && !me.can_attack() && alive() && abilities[chosen].is_ready()) {
        if (abilities[chosen].use()) {did=true;attack();}
    }
    if (g>=0 && camp_target && (!camp_target->is_visible() || camp_target->health()<=0)) {
        const auto members=groups[g].object.camps();
        for (std::size_t i=0;i<members.size();++i)
            if (members[i]==*camp_target) groups[g].known_dead[i]=true;
    }
    // Vendetta may have reset both cooldowns on a kill; never waste a second target-less cast.
    return did;
}

int HubBot::select_camp() {
    wolves::phase="select_camp";
    auto& me=bc::self();const int round=bc::round_number();const auto pos=me.position();
    bc::distance_field travel;bc::bitboard reached;
    // Camps are physical blockers for the real approach route, not a
    // zero-cost point that a route can pass through.
    travel.compute(terrain|bc::vision::camp_tiles(),around(pos,0),reached);
    const auto visible=bc::vision::visible_tiles();const auto seen=bc::vision::camps();
    const auto distances=travel.export_linear_buffer();
    const int width=bc::map::width(), height=bc::map::height();
    const int reach=me.attack_range();
    auto approach_distance=[&](vec2 p) {
        int best=bc::distance_field::unreachable;
        for (int y=std::max(0,p.y-reach);y<=std::min(height-1,p.y+reach);++y)
            for (int x=std::max(0,p.x-reach);x<=std::min(width-1,p.x+reach);++x)
                best=std::min(best,int(distances[y*width+x]));
        return best;
    };
    const auto type=me.champion_name(); const float health=me.health();
    std::array<bool,8> ally_alive{};
    for (int j=0;j<int(allies.size()) && j<8;++j) ally_alive[j]=allies[j].is_alive();
    std::vector<bool> in_vision(width*bc::map::height(),false);
    for (auto tile : visible.positions()) in_vision[tile.y*width+tile.x]=true;
    std::array<std::uint8_t,8> claims{};bc::shared_memory.read(0,std::span{claims});
    int available=0;
    for (int j=0;j<int(allies.size()) && j<6;++j)
        if (ally_alive[j] && claims[j+1]==0 && !(claims[7] && j==varg_rank)) ++available;
    const float coalition_scale=1.0f+0.65f*std::max(0,std::min(4,available)-1);
    float score_best=0,hub_score=0;int chosen=-1,hub_chosen=-1;
    const int remaining=std::max(1,1000-int(bc::global_submitted_gems(team::ally)));
    const float damage=me.strength();
    float dps=damage*1.12f;
    for (const auto& a : me.abilities())
        if (a.is_damage() || a.is_cc() || a.is_aoe_damage()) dps+=a.damage_amount()/8;
    for (int i=0;i<int(groups.size());++i) {
        if (bc::fuel_remaining()<40000) break;
        auto& group=groups[i];
        int d=bc::distance_field::unreachable;
        std::vector<int> member_distance;member_distance.reserve(group.object.camps().size());
        for (const auto& member : group.object.camps()) {
            const int approach=approach_distance(member.spawn_position());
            member_distance.push_back(approach);d=std::min(d,approach);
        }
        if (d>=bc::distance_field::unreachable) continue;
        float hp=group.base_hp, incoming=group.base_damage, wait=0;bool reward=false,hub_available=true;
        const bool in_view=std::any_of(group.object.camps().begin(),group.object.camps().end(),[&](const auto& c){const auto p=c.spawn_position();return in_vision[p.y*width+p.x];});
        if (in_view) {
            const auto state=group.object.state();
            if (const auto* respawn=std::get_if<bc::map::camp_group_respawning>(&state)) {
                group.respawn_until=round+respawn->timer;group.was_cleared=true;
                std::fill(group.known_dead.begin(),group.known_dead.end(),true);
                wait=std::max(0,respawn->timer-d);
                hub_available=respawn->timer<=d+2;
            } else if (std::holds_alternative<bc::map::camp_group_reward_available>(state)) {
                hp=0;incoming=0;reward=true;group.respawn_until=0;group.was_cleared=true;
                std::fill(group.known_dead.begin(),group.known_dead.end(),true);
            } else {
                if (group.was_cleared) std::fill(group.known_dead.begin(),group.known_dead.end(),false);
                group.was_cleared=false;group.respawn_until=0;hp=0;incoming=0;
                int member_index=0;
                for (const auto& member : group.object.camps()) {
                    const auto found=std::find_if(seen.begin(),seen.end(),[&](const auto& c){return c==member;});
                    if (found!=seen.end()) {const auto health=found->health();hp+=health;incoming+=found->strength();group.known_dead[member_index]=health<=0;}
                    else {const auto p=member.spawn_position(); if (in_vision[p.y*width+p.x]) group.known_dead[member_index]=true;
                    else if (!group.known_dead[member_index]) {hp+=group.member_hp[member_index];incoming+=group.base_damage/group.object.camps().size();}}
                    ++member_index;
                }
            }
        } else if (group.respawn_until>round+d+2) {wait=group.respawn_until-round-d;hub_available=false;}
        else if (group.was_cleared) {
            // Outside vision, a completed respawn window invalidates the
            // previous wave's corpses. Unknown members become approach goals.
            std::fill(group.known_dead.begin(),group.known_dead.end(),false);
            group.was_cleared=false;
        }
        // Do not measure progress from a defeated member at this end of
        // a long group when the remaining engagement is further away.
        if (!reward && hp>0) {
            int remaining_distance=bc::distance_field::unreachable;
            for (std::size_t j=0;j<member_distance.size();++j)
                if (!group.known_dead[j]) remaining_distance=std::min(remaining_distance,member_distance[j]);
            if (remaining_distance<bc::distance_field::unreachable) d=remaining_distance;
        }
        float coalition_dps=dps*coalition_scale;
        if (type==bc::champion_type::varg && group.object.camps().size()>1)
            coalition_dps+=damage*std::min(2.0f,float(group.object.camps().size()-1));
        float combat_time=hp/std::max(coalition_dps,1.0f);
        const float shield=type==bc::champion_type::varg ? me.focus()*2.5f*std::max(1.0f,combat_time/8) : 0;
        // Risk is the next monster engagement, not the sum of every distant
        // monster in a long physical group. Large groups can be cleared in stages.
        const float engagement_hp = group.object.camps().empty() ? hp : std::min(hp,group.base_hp/group.object.camps().size());
        const float engagement_time = engagement_hp/std::max(coalition_dps,1.0f);
        const float local_incoming = group.local_damage;
        const float expected_damage=std::max(0.0f,std::min(incoming,local_incoming)*engagement_time*0.55f-shield);
        if (expected_damage>health*3.0f && incoming>=180 && hp>0) continue;
        if (group.altar_distance>=bc::distance_field::unreachable && group.object.gem_value()>0) continue;
        const float gold_weight=remaining<=100 ? 0.0f : type==bc::champion_type::tavi ? 0.20f : 0.11f;
        const float useful_gems=std::min(float(group.object.gem_value()),float(remaining));
        float value=(useful_gems+gold_weight*group.object.gold_value()) /
            (d+wait+combat_time+6+group.altar_distance*0.55f+group.object.gem_value()*0.08f);
        value /= 1.0f + expected_damage/std::max(health,1.0f)*0.25f;
        if (reward) value*=1.5f;
        if (i==target) value*=1.28f;
        if (claims[7] && i==int(claims[7])-1) value=0;
        // Captures are already assigned; the coalition clears another
        // group rather than sharing the same five-round holding task.
        for (int j=0;j<int(allies.size()) && j<6;++j)
            if (i<254 && claims[j+1]==i+1 && ally_alive[j]) value=0;
        for (const auto& e : threats) {
            const int ed=dist(e.position,group.anchor);
            if (ed<d && ed<6) value*=0.65f;
        }
        // Stable tie breaking spreads initial workers before the first shared-memory write.
        value*=1.0f+0.015f*((i+rank*7)%5);
        if (value>score_best) {score_best=value;chosen=i;}
        // The formation serves these short gem cycles, rather than paying
        // a gold detour while its opponent owns every tile around the altar.
        // Keep the ordinary allocator as fallback when all cycles are absent,
        // reserved, too far from respawn, or unsafe for an isolated worker.
        const bool exposed=available<2 && danger(group.anchor)*2.5f>health;
        if (hub_formation && group.hub_cycle && hub_available && !exposed && value>hub_score) {hub_score=value;hub_chosen=i;}
    }
    if (trace_decisions && round%80==0) std::cout<<"select rank="<<rank<<" group="<<chosen<<" score="<<score_best<<" fuel="<<bc::fuel_remaining()<<'\n';
    return hub_chosen>=0?hub_chosen:chosen;
}

int HubBot::select_camp_solo() {
    wolves::phase="select_camp";
    auto& me=bc::self();const int round=bc::round_number();const auto pos=me.position();
    bc::distance_field travel;bc::bitboard reached;
    travel.compute(terrain,around(pos,0),reached);
    const auto visible=bc::vision::visible_tiles();const auto seen=bc::vision::camps();
    const auto distances=travel.export_linear_buffer();
    const int width=bc::map::width();
    const auto type=me.champion_name(); const float health=me.health();
    std::array<bool,8> ally_alive{};
    for (int j=0;j<int(allies.size()) && j<8;++j) ally_alive[j]=allies[j].is_alive();
    std::vector<bool> in_vision(width*bc::map::height(),false);
    for (auto tile : visible.positions()) in_vision[tile.y*width+tile.x]=true;
    std::array<std::uint8_t,8> claims{};bc::shared_memory.read(0,std::span{claims});
    float score_best=0;int chosen=-1;
    const float damage=me.strength();
    float dps=damage*1.12f;
    for (const auto& a : me.abilities())
        if (a.is_damage() || a.is_cc() || a.is_aoe_damage()) dps+=a.damage_amount()/8;
    for (int i=0;i<int(groups.size());++i) {
        if (bc::fuel_remaining()<40000) break;
        auto& group=groups[i];
        int d=distances[group.anchor.y*width+group.anchor.x];
        if (d>=bc::distance_field::unreachable) continue;
        float hp=group.base_hp, incoming=group.base_damage;bool reward=false;
        const bool in_view=std::any_of(group.object.camps().begin(),group.object.camps().end(),[&](const auto& c){const auto p=c.spawn_position();return in_vision[p.y*width+p.x];});
        if (in_view) {
            const auto state=group.object.state();
            if (const auto* respawn=std::get_if<bc::map::camp_group_respawning>(&state)) {
                group.respawn_until=round+respawn->timer;group.was_cleared=true;
                std::fill(group.known_dead.begin(),group.known_dead.end(),true);
                if (respawn->timer>d+2) continue;
            } else if (std::holds_alternative<bc::map::camp_group_reward_available>(state)) {
                hp=0;incoming=0;reward=true;group.respawn_until=0;group.was_cleared=true;
                std::fill(group.known_dead.begin(),group.known_dead.end(),true);
            } else {
                if (group.was_cleared) std::fill(group.known_dead.begin(),group.known_dead.end(),false);
                group.was_cleared=false;group.respawn_until=0;hp=0;incoming=0;
                int member_index=0;
                for (const auto& member : group.object.camps()) {
                    const auto found=std::find_if(seen.begin(),seen.end(),[&](const auto& c){return c==member;});
                    if (found!=seen.end()) {const auto health=found->health();hp+=health;incoming+=found->strength();group.known_dead[member_index]=health<=0;}
                    else {const auto p=member.spawn_position(); if (in_vision[p.y*width+p.x]) group.known_dead[member_index]=true;
                    else if (!group.known_dead[member_index]) {hp+=group.member_hp[member_index];incoming+=group.base_damage/group.object.camps().size();}}
                    ++member_index;
                }
            }
        } else if (group.respawn_until>round+d+2) continue;
        float combat_time=hp/std::max(dps,1.0f);
        if (type==bc::champion_type::varg && group.object.camps().size()>1) combat_time/=1.0f+std::min(2.0f,float(group.object.camps().size()-1));
        const float shield=type==bc::champion_type::varg ? me.focus()*2.5f*std::max(1.0f,combat_time/8) : 0;
        // Risk is the next monster engagement, not the sum of every distant
        // monster in a long physical group. Large groups can be cleared in stages.
        const float engagement_hp = group.object.camps().empty() ? hp : std::min(hp,group.base_hp/group.object.camps().size());
        const float engagement_time = engagement_hp/std::max(dps,1.0f);
        const float local_incoming = group.local_damage;
        const float expected_damage=std::max(0.0f,std::min(incoming,local_incoming)*engagement_time*0.55f-shield);
        if (expected_damage>health*3.0f && incoming>=180 && hp>0) continue;
        if (group.altar_distance>=bc::distance_field::unreachable && group.object.gem_value()>0) continue;
        const float gold_weight=type==bc::champion_type::tavi ? 0.20f : 0.11f;
        float value=(group.object.gem_value()+gold_weight*group.object.gold_value()) /
            (d+combat_time+6+group.altar_distance*0.55f+group.object.gem_value()*0.08f);
        value /= 1.0f + expected_damage/std::max(health,1.0f)*0.25f;
        if (reward) value*=1.5f;
        if (i==target) value*=1.28f;
        for (int j=0;j<int(allies.size()) && j<8;++j)
            if (j!=rank && i<254 && claims[j]==i+1 && ally_alive[j]) value*=0.18f;
        for (const auto& e : threats) {
            const int ed=dist(e.position,group.anchor);
            if (ed<d && ed<6) value*=0.65f;
        }
        // Stable tie breaking spreads initial workers before the first shared-memory write.
        value*=1.0f+0.015f*((i+rank*7)%5);
        if (value>score_best) {score_best=value;chosen=i;}
    }
    if (trace_decisions && round%80==0) std::cout<<"select rank="<<rank<<" group="<<chosen<<" score="<<score_best<<" fuel="<<bc::fuel_remaining()<<'\n';
    return chosen;
}

bool HubBot::bank() {
    wolves::phase="bank";
    auto& me=bc::self();
    if (!me.gem_count()) return false;
    release_capture();
    const auto locks=bc::vision::altar_locks();
    bc::bitboard goals;goals.clear();
    for (auto a : altars) {
        const auto lock=std::find_if(locks.begin(),locks.end(),[&](const auto& l){return l.position()==a && l.is_enemy();});
        if (dist(me.position(),a)<=1) {
            if (lock!=locks.end()) {
                if (me.can_attack()) me.attack(*lock);
                return true;
            }
            me.submit_gems(a);claim(-1);return true;
        }
        if (lock==locks.end()) goals|=around(a,1);
    }
    if (goals.is_empty()) goals=altar_goals;
    claim(-1);
    if (!move_to(goals,true,true)) fight(-1,true);
    return true;
}

bool HubBot::retreat() {
    wolves::phase="retreat";
    release_capture();
    auto& me=bc::self();const auto pos=me.position();
    auto blocked=terrain|bc::vision::champion_tiles()|bc::vision::camp_tiles()|bc::vision::teleport_tiles();
    blocked.set(pos,false);
    struct CampThreat {vec2 position;float strength;};
    std::vector<CampThreat> active_camps;
    for(const auto& c:bc::vision::camps())
        if(c.is_visible() && c.health()<c.max_health())active_camps.push_back({c.position(),c.strength()});
    float here=danger(pos),best=here;vec2 step=pos;
    for(auto p:blocked.reachable_tiles(pos,1).positions()) {
        float score=danger(p);
        for(const auto& c:active_camps)if(dist(p,c.position)<=3)score+=c.strength;
        if(score<best){best=score;step=p;}
    }
    if(step!=pos && me.can_move()){walked=me.move_absolute(step);return true;}
    for(const auto& a:me.abilities())if(a.is_shield()&&a.is_ready()){a.use();break;}
    bool camp_threat=false;
    for(const auto& c:active_camps)if(dist(pos,c.position)<=3)camp_threat=true;
    if(here==0 && !camp_threat){me.recall();recovering=true;claim(-1);return true;}
    if(here>0){move_to(bc::map::spawn_region(team::ally));return true;}
    bc::bitboard safe;safe.clear();safe.draw_chebyshev(pos,6);
    for(const auto& c:active_camps)safe&=~around(c.position,3);
    move_to(safe);return true;
}

void HubBot::play_turn() {
    auto& me=bc::self();walked=false;
    previous_threats=std::move(threats);threats.clear();
    for (const auto& e : bc::vision::champions(team::enemy))
        if (e.is_alive()) {
            int reach=e.attack_range()+1;
            for(const auto& a:e.abilities()) {
                if(a.is_damage()||a.is_cc()||a.is_aoe_damage()) reach=std::max(reach,int(std::ceil(spell_range(a))));
                if(a.is_dash()) reach=std::max(reach,e.attack_range()+int(a.get<bc::ability_dash>().range)+1);
            }
            const auto pos=e.position();int until=0;const int id=identity(e);
            for(const auto& old:previous_threats) if(old.identity==id) {
                until=old.pursuit_until;
                if(last_position.x>=0) {
                    const int before=dist(old.position,last_position), now=dist(pos,last_position);
                    // Stop treating a withdrawing champion as a pursuer.
                    if(now>before)until=0;
                    else if(now<before && (e.health()>=e.max_health()*0.4f || me.health()<me.max_health()*0.4f))until=bc::round_number()+3;
                }
                break;
            }
            threats.push_back({pos,e.strength(),e.attack_range(),reach,id,until});
        }
    if (!initialized) initialize();
    shop();
    if (!me.is_alive()) {release_capture();claim(-1);target=-1;recovering=false;return;}
    if (me.is_recalling() || me.is_submitting_gems() || me.is_teleporting()) return;
    const bool spawn=bc::map::spawn_region(team::ally).is_set(me.position());
    if (spawn && me.health()<me.max_health()*0.97f) {claim(-1);return;}
    if (spawn) recovering=false;
    if (!me.can_move() && !me.can_attack() && !me.can_cast()) return;
    if (trace_decisions && bc::round_number()%80==0)
        std::cout<<"round="<<bc::round_number()<<" hp="<<me.health()<<" gems="<<me.gem_count()<<" pos="<<me.position().x<<","<<me.position().y<<" target="<<target<<" fuel="<<bc::fuel_remaining()<<'\n';
    if (me.position()==last_position) ++stuck;else stuck=0;
    last_position=me.position();
    const float threat=danger(me.position());
    if (!spawn && (me.health()<me.max_health()*0.27f || me.health()<threat*2.5f || recovering)) {retreat();return;}
    if(hub_formation && !spawn && avoid_engagement())return;
    // Invest the dedicated farmer's earnings immediately after a
    // successful delivery. Restrict this trip to the altar vicinity so
    // it never abandons a damaged pack halfway through its clear.
    if (rank==varg_rank && dedicated_group>=0 && coalition_enabled && !spawn &&
        me.gem_count()==0 && threats.empty() && me.gold_count()>=(bought<5?150:300) &&
        std::any_of(altars.begin(),altars.end(),[&](auto a){return dist(me.position(),a)<=1;})) {
        bool camp_threat=false;
        for (const auto& c : bc::vision::camps())
            if (dist(me.position(),c.position())<=3 && c.strength()>0 && c.health()<c.max_health()) camp_threat=true;
        if (!camp_threat) {release_capture();me.recall();recovering=true;return;}
    }
    // Ward actions preserve ordinary move/attack allowances.
    if (me.ward_cooldown()==0 && me.ward_positions().empty()) {wolves::phase="ward";me.place_ward(me.position());}
    const auto team_gems=bc::global_submitted_gems(team::ally);
    const bool can_finish=me.gem_count() && team_gems+me.gem_count()>=1000;
    const bool near_bank=me.gem_count() && std::any_of(altars.begin(),altars.end(),[&](auto a){return dist(me.position(),a)<=2;});
    if (me.gem_count() && (can_finish || near_bank || me.gem_count()>=24 || me.health()<me.max_health()*0.6f || bc::round_number()>1900 || threat>0)) {
        // Bank before starting a new fight: carried resources can complete the game.
        bank();return;
    }
    // Around the resource hub, a visible enemy in spell range can act
    // before entering basic-attack range. Defend before spending the turn
    // on a camp; do not chase, and keep deposits above this decision.
    const auto defense_position=me.position();
    // Engage visible enemies whose published ability range reaches us,
    // regardless of whether the resource hub classifier selected this map.
    const auto nearby_enemy_count=std::count_if(threats.begin(),threats.end(),
        [&](const auto& e){return dist(defense_position,e.position)<=e.engage_range;});
    const bool defend_nearby=nearby_enemy_count>=2;
    target=coalition_task();claim(target);
    if (bc::fuel_remaining()<18000) return;
    if (target<0) {
        if (me.gem_count()) {bank();return;}
        if (!spawn && (me.health()<me.max_health()*0.8f || me.gold_count()>=150)) {retreat();return;}
        // An inaccessible or temporarily exhausted pool: guard the nearest altar.
        if (threat>0 || defend_nearby) fight(-1,true);else move_to(altar_goals);
        return;
    }
    auto& g=groups[target];
    const auto visible=bc::vision::visible_tiles();
    if (coalition_enabled && !(g.tiles&visible).is_empty() &&
        std::holds_alternative<bc::map::camp_group_respawning>(g.object.state())) {
        // Waiting for a nearby local wave can beat crossing the entire
        // map. Stay off every spawn tile so the wave can actually return.
        bc::bitboard approach;approach.clear();
        for (const auto& c : g.object.camps()) approach|=around(c.spawn_position(),me.attack_range());
        approach &= ~g.tiles;
        if ((threat>0 || defend_nearby) && fight(-1,true)) return;
        move_to(approach,true,true);return;
    }
    if (!(g.tiles&visible).is_empty() && std::holds_alternative<bc::map::camp_group_reward_available>(g.object.state())) {
        // Capture must survive enemy contesting; use the turn while holding its tile.
        if (g.tiles.is_set(me.position())) {fight(-1,true);return;}
        if ((threat>0 || defend_nearby) && fight(-1,true)) return;
        move_to(g.tiles,false,true);return;
    }
    if ((threat>0 || defend_nearby) && fight(target,true)) return;
    if (fight(target,false)) return;
    bc::bitboard goals;goals.clear();
    std::size_t member_index=0;
    for (const auto& c : g.object.camps()) {
        // A defeated member is no longer an attack goal. Its old approach
        // tiles would otherwise trap a melee farmer next to an empty spawn.
        if (c.is_visible() && c.health()>0) goals|=around(c.position(),me.attack_range());
        else if (!visible.is_set(c.spawn_position()) && !g.known_dead[member_index]) goals|=around(c.spawn_position(),me.attack_range());
        ++member_index;
    }
    if (goals.is_empty()) goals=g.tiles;
    if (move_to(goals)) fight(target,false);
    if (stuck>12 && me.can_move()) {
        target=-1;claim(-1);
        auto blocked=terrain|bc::vision::champion_tiles()|bc::vision::camp_tiles();blocked.set(me.position(),false);
        auto choices=blocked.reachable_tiles(me.position(),1).positions();
        choices.erase(std::remove(choices.begin(),choices.end(),me.position()),choices.end());
        if (!choices.empty()) { wolves::phase="unstuck"; me.move_absolute(choices[(bc::round_number()+rank)%choices.size()]); }
    }
}
