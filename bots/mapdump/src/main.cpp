#include <cambc.h>
#include <iostream>
#include <string>
namespace bc = cambc;
int main() {
    bool done=false;
    while (true) {
        if (bc::is_draft()) {
            if (!done) {
                done=true;
                const int w=bc::map::width(), h=bc::map::height();
                std::vector<std::string> g(h,std::string(w,'.'));
                auto put=[&](const bc::bitboard& b,char c){for(auto p:b.positions()) g[p.y][p.x]=c;};
                put(bc::map::bushes(),'"');put(bc::map::holes(),'o');put(bc::map::walls(),'#');
                put(bc::map::altars(),'A');put(bc::map::spawn_region(bc::team::ally),'S');put(bc::map::spawn_region(bc::team::enemy),'E');
                const char* kinds="WKGgM"; // wolf elk gem gold monolith
                int gi=0;
                std::cout<<"MAP "<<w<<"x"<<h<<" sym="<<int(bc::map::symmetry())<<" teamsize="<<bc::draft::team_size()<<"\n";
                for (const auto& grp : bc::map::camp_groups()) {
                    std::cout<<"group "<<gi<<" gems="<<grp.gem_value()<<" gold="<<grp.gold_value()<<" respawn="<<grp.max_respawn_timer()<<" :";
                    for (const auto& c : grp.camps()) {auto p=c.spawn_position();g[p.y][p.x]=kinds[int(c.kind())];std::cout<<" "<<kinds[int(c.kind())]<<"("<<p.x<<","<<p.y<<")";}
                    std::cout<<"\n";++gi;
                }
                for (int y=0;y<h;++y) std::cout<<g[y]<<"\n";
                std::cout<<std::flush;
            }
            bc::draft::pick(bc::champion_draft::varg);
        }
        bc::end_turn();
    }
}
