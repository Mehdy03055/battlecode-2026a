#include "bot.h"
#include "config.h"
#include "hard_profile.h"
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

Bot::Group::Group(bc::map::camp_group g) : object(std::move(g)), tiles(object.spawn_tiles()) {
    anchor = object.camps().front().spawn_position();
    for (const auto& c : object.camps()) {
        const auto s = c.base_stats(); base_hp += s.base_health; base_damage += s.base_strength;
        member_hp.push_back(s.base_health);known_dead.push_back(false);
        if (dist(c.spawn_position(),anchor)<=3) local_damage+=s.base_strength;
    }
}

void Bot::initialize() {
    wolves::phase="initialize";
    // Fixed before any candidate evaluation: never invade the enemy's
    // healing area or its six-tile perimeter, even during ordinary farm.
    enemy_spawn_buffer.clear();
    for (const auto p : bc::map::spawn_region(team::enemy).positions())
        enemy_spawn_buffer |= around(p,6);
    terrain = bc::map::walls() | bc::map::holes() | bc::map::altars() | enemy_spawn_buffer;
    altars = bc::map::altars().positions(); altar_goals.clear();
    for (auto a : altars) altar_goals |= around(a,1);
    altar_goals &= ~terrain;
    bc::distance_field field; bc::bitboard visited;
    field.compute(terrain,altar_goals,visited);
    for (auto g : bc::map::camp_groups()) {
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
    const auto type=bc::self().champion_name();
    // Stuns resolve before the following damage dealers on our team.
    const int priority=type==bc::champion_type::ryth ? 90 :
        type==bc::champion_type::ren ? 80 : type==bc::champion_type::prism ? 70 :
        type==bc::champion_type::stellar ? 50 : 30;
    bc::self().set_priority(priority);
    if (!altars.empty()) {
        const vec2 center{bc::map::width()/2,bc::map::height()/2};
        rally=*std::min_element(altars.begin(),altars.end(),[&](auto a,auto b){return dist(a,center)<dist(b,center);});
    }
    if (trace_decisions && rank==0) {
        std::cout<<"groups="<<groups.size()<<" camp_multiplier="<<bc::self().base_stats().camp_damage_multiplier<<'\n';
        for (int i=0;i<int(groups.size());++i) std::cout<<"group="<<i<<" members="<<groups[i].object.camps().size()<<" hp="<<groups[i].base_hp<<" damage="<<groups[i].base_damage<<" gems="<<groups[i].object.gem_value()<<" gold="<<groups[i].object.gold_value()<<" altar="<<groups[i].altar_distance<<'\n';
    }
    initialized = true;
}

void Bot::claim(int) {
    // This opponent reserves all eight bytes for the shared combat target.
}

void Bot::shop() {
    wolves::phase="shop";auto& me=bc::self();
    for (int i=0;i<40 && me.gold_count()>=30;++i) {
        auto item=bc::item_type::power_shard_of_focus;
        if (bought>=5 && bought<10) item=bc::item_type::durability_shard_of_health;
        else if (bought>=10 && bought<15) item=bc::item_type::jungle_shard_of_health;
        else if (bought>=15 && bought%15>=10) item=bc::item_type::power_shard_of_health;
        if (!me.can_buy(item)) break;
        me.buy(item);++bought;
    }
}

bool Bot::aggressive() {
    wolves::phase="aggressive";
    auto& me=bc::self();const auto pos=me.position();
    const int round=bc::round_number();
    auto finish_pursuit=[&]() {
        pursuit_deadline=0;pursuit_cooldown=round+12;
        pursuit_stalled=0;focus_id=-1;
    };
    // Banking wins games. Never chase with a full farm reward in hand.
    if (me.gem_count()>=24 || (me.gem_count() &&
        bc::global_submitted_gems(team::ally)+me.gem_count()>=1000)) {
        if (pursuit_deadline) finish_pursuit();
        return false;
    }
    if (pursuit_deadline && (round>=pursuit_deadline ||
        dist(pos,pursuit_origin)>(6+2*hard_profile()) || dist(pos,pursuit_objective)>12)) {
        finish_pursuit();return false;
    }
    if (round<pursuit_cooldown) return false;
    std::array<std::uint8_t,8> record{};bc::shared_memory.read(0,std::span{record});
    const std::uint32_t packed=std::uint32_t(record[0])|(std::uint32_t(record[1])<<8)|
        (std::uint32_t(record[2])<<16)|(std::uint32_t(record[3])<<24);
    const int written=int(record[6])|(int(record[7])<<8);
    const bool fresh=packed && round>=written && round-written<=8;
    focus_id=fresh ? int(packed-1) : -1;
    auto legal_pursuit=[&](vec2 p) {
        if (!bc::map::is_in_bounds(p) || enemy_spawn_buffer.is_set(p)) return false;
        return !pursuit_deadline ||
            (dist(p,pursuit_origin)<=(6+2*hard_profile()) && dist(p,pursuit_objective)<=12);
    };
    auto enemies=bc::vision::champions(team::enemy);
    std::optional<bc::champion> chosen;
    float best=-1;
    for (const auto& e : enemies) {
        if (!e.is_alive() || !e.is_visible() || !legal_pursuit(e.position())) continue;
        const int d=dist(pos,e.position());
        float score=4.0f/(1+d)+600.0f/(100+e.health())+e.gem_count()*0.025f;
        if (identity(e)==focus_id) score+=12;
        if (e.health()<=me.strength()+200) score+=3;
        if (score>best) {best=score;chosen=e;}
    }
    if (chosen) {
        const auto enemy_pos=chosen->position();
        if (!pursuit_deadline) {
            pursuit_origin=pos;pursuit_objective=pos;
            if (target>=0 && target<int(groups.size()) && dist(pos,groups[target].anchor)<=12)
                pursuit_objective=groups[target].anchor;
            pursuit_deadline=round+(hard_profile()==0?8:hard_profile()==1?12:18);pursuit_stalled=0;
        }
        if (!legal_pursuit(enemy_pos)) {finish_pursuit();return false;}
        if (pos==pursuit_last_position && dist(pos,enemy_pos)>me.attack_range()+1)
            ++pursuit_stalled;
        else pursuit_stalled=0;
        pursuit_last_position=pos;
        if (pursuit_stalled>=3) {finish_pursuit();return false;}
        focus_id=identity(*chosen);
        const std::uint32_t id=std::uint32_t(focus_id)+1;
        if (enemy_pos.x<256 && enemy_pos.y<256) {
            record={std::uint8_t(id),std::uint8_t(id>>8),std::uint8_t(id>>16),std::uint8_t(id>>24),
                std::uint8_t(enemy_pos.x),std::uint8_t(enemy_pos.y),std::uint8_t(round),std::uint8_t(round>>8)};
            bc::shared_memory.write(0,std::span{record});
        }
        bool acted=fight(-1,true);
        if (!chosen->is_alive() || !chosen->is_visible()) return acted;
        int desired=me.attack_range();
        for (const auto& ability : me.abilities())
            if ((ability.is_damage() || ability.is_cc() || ability.is_aoe_damage()) && ability.is_ready())
                desired=std::max(desired,int(spell_range(ability)));
        auto approach=around(chosen->position(),desired) & around(pursuit_origin,(6+2*hard_profile())) & around(pursuit_objective,12);
        approach &= ~enemy_spawn_buffer;
        if (dist(me.position(),chosen->position())>desired && me.can_move())
            acted|=move_to(approach,true,true);
        if (bc::fuel_remaining()>24000) acted|=fight(-1,true);
        return acted || dist(pos,enemy_pos)<=8;
    }
    if (fresh && pursuit_deadline) {
        const vec2 last_seen{int(record[4]),int(record[5])};
        if (legal_pursuit(last_seen) && dist(pos,last_seen)>2) {
            auto approach=around(last_seen,2) & around(pursuit_origin,(6+2*hard_profile())) & around(pursuit_objective,12);
            return move_to(approach,true,true);
        }
    }
    if (pursuit_deadline) {finish_pursuit();return false;}
    focus_id=-1;
    // Preserve the original rendezvous/farm policy; only pursuit is bounded.
    if (!me.gem_count() && me.health()>me.max_health()*0.5f && rally.x>=0 &&
        ((round>=8 && round<32) || (round>=80 && round%64<8)))
        if (move_to(around(rally,2),true,true)) return true;
    return false;
}

float Bot::danger(vec2 p) {
    float score=0;
    for (const auto& e : threats) {
        const int d=dist(p,e.position);
        if (d<=e.range) score+=e.strength;
        else if (d<=e.range+1) score+=e.strength*0.45f;
    }
    return score;
}

bool Bot::move_to(bc::bitboard goals, bool use_dash, bool clear_jam) {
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

bool Bot::fight(int g, bool include_enemies) {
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
        if (identity(e)==focus_id) value+=100;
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

int Bot::select_camp() {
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
    std::array<std::uint8_t,8> claims{}; // shared memory belongs to combat coordination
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

bool Bot::bank() {
    wolves::phase="bank";
    auto& me=bc::self();
    if (!me.gem_count()) return false;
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

bool Bot::retreat() {
    wolves::phase="retreat";
    auto& me=bc::self();const auto pos=me.position();
    auto blocked=terrain|bc::vision::champion_tiles()|bc::vision::camp_tiles()|bc::vision::teleport_tiles();
    blocked.set(pos,false);
    float here=danger(pos),best=here;vec2 step=pos;
    for (auto p : blocked.reachable_tiles(pos,1).positions()) {
        float score=danger(p);
        for (const auto& c : bc::vision::camps()) if (dist(p,c.position())<=3 && c.health()<c.max_health()) score+=c.strength();
        if (score<best) {best=score;step=p;}
    }
    if (step!=pos && me.can_move()) {walked=me.move_absolute(step);return true;}
    for (const auto& a : me.abilities()) if (a.is_shield() && a.is_ready()) {a.use();break;}
    bool camp_threat=false;
    for (const auto& c : bc::vision::camps())
        if (dist(pos,c.position())<=3 && c.health()<c.max_health()) camp_threat=true;
    if (here==0 && !camp_threat) {me.recall();recovering=true;claim(-1);return true;}
    if (here>0) {move_to(bc::map::spawn_region(team::ally));return true;}
    // Get outside the aggro radius before starting a recall.
    bc::bitboard safe;safe.clear();safe.draw_chebyshev(pos,6);
    for (const auto& c : bc::vision::camps()) if (c.health()<c.max_health()) safe&=~around(c.position(),3);
    move_to(safe);return true;
}

void Bot::play_turn() {
    auto& me=bc::self();walked=false;
    threats.clear();
    for (const auto& e : bc::vision::champions(team::enemy))
        if (e.is_alive()) threats.push_back({e.position(),e.strength(),e.attack_range()});
    if (!initialized) initialize();
    shop();
    if (!me.is_alive()) {claim(-1);target=-1;recovering=false;return;}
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
    if (!spawn && (me.health()<me.max_health()*(hard_profile()==0?0.16f:hard_profile()==1?0.25f:0.35f) || recovering)) {retreat();return;}
    // Ward actions preserve ordinary move/attack allowances.
    if (me.ward_cooldown()==0 && me.ward_positions().empty()) {wolves::phase="ward";me.place_ward(me.position());}
    if (aggressive()) return;
    const auto team_gems=bc::global_submitted_gems(team::ally);
    const bool can_finish=me.gem_count() && team_gems+me.gem_count()>=1000;
    const bool near_bank=me.gem_count() && std::any_of(altars.begin(),altars.end(),[&](auto a){return dist(me.position(),a)<=2;});
    if (me.gem_count() && (can_finish || near_bank || me.gem_count()>=24 || me.health()<me.max_health()*0.6f || bc::round_number()>1900 || threat>0)) {
        // Bank before starting a new fight: carried resources can complete the game.
        bank();return;
    }
    target=select_camp();claim(target);
    if (target<0) {
        if (me.gem_count()) {bank();return;}
        if (!spawn && (me.health()<me.max_health()*0.8f || me.gold_count()>=150)) {retreat();return;}
        // An inaccessible or temporarily exhausted pool: guard the nearest altar.
        if (threat>0) fight(-1,true);else move_to(altar_goals);
        return;
    }
    auto& g=groups[target];
    const auto visible=bc::vision::visible_tiles();
    if (!(g.tiles&visible).is_empty() && std::holds_alternative<bc::map::camp_group_reward_available>(g.object.state())) {
        // Capture must survive enemy contesting; use the turn while holding its tile.
        if (g.tiles.is_set(me.position())) {fight(-1,true);return;}
        if (threat>0 && fight(-1,true)) return;
        move_to(g.tiles,false,true);return;
    }
    if (threat>0 && fight(target,true)) return;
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
