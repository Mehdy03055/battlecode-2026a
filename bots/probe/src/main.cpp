#include <cambc.h>
#include <iostream>
#include <variant>
namespace bc = cambc;
static const char* names[]={"ryth","vesper","vendetta","cassi","issac","stellar","prism","marcella","willow","ren","varg","tavi"};
int main() {
    bool printed=false;
    while (true) {
        if (bc::is_draft()) {
            auto mine=bc::draft::current_draft(bc::team::ally);
            bc::champion_draft order[]={bc::champion_draft::varg,bc::champion_draft::stellar,bc::champion_draft::tavi,bc::champion_draft::cassi_and_issac,bc::champion_draft::ren};
            for (auto o:order){bool has=false;for(auto m:mine) if(m==o)has=true; if(!has){bc::draft::pick(o);break;}}
        } else {
            try {
            auto& me=bc::self();
            if (!printed && me.champion_name()==bc::champion_type::varg) {
                printed=true;
                for (int t=0;t<0;++t) {
                    bc::champion c{bc::champion_type(t)};
                    auto s=c.base_stats();
                    std::cout<<names[t]<<" hp="<<s.base_health<<"+"<<s.health_growth<<" str="<<s.base_strength<<"+"<<s.strength_growth<<" foc="<<s.base_focus<<"+"<<s.focus_growth<<" campmult="<<s.camp_damage_multiplier<<" range="<<s.base_attack_range<<" vis="<<s.vision_radius;
                    for (auto& a : c.abilities()) {
                        if (!a.info()) {std::cout<<" [none]";continue;}
                        std::visit([&](const auto& i){
                            std::cout<<" [kind="<<int(i.kind)<<" cd="<<i.max_cooldown<<" excl="<<i.exclusive_with_movement;
                            if constexpr (requires{i.range;}) std::cout<<" range="<<i.range;
                            if constexpr (requires{i.modifier;}) std::cout<<" mod="<<i.modifier;
                            if constexpr (requires{i.radius;}) std::cout<<" radius="<<i.radius;
                            if constexpr (requires{i.duration;}) std::cout<<" dur="<<i.duration;
                            std::cout<<"]";
                        },*a.info());
                    }
                    std::cout<<std::endl;
                }
                // fuel costs
                bc::end_turn();
                auto f0=bc::fuel_remaining(); auto camps=bc::vision::camps(); auto f1=bc::fuel_remaining();
                std::cout<<"fuel vision::camps "<<(f0-f1)<<" n="<<camps.size()<<"\n";
                f0=bc::fuel_remaining(); auto ch=bc::vision::champions(); f1=bc::fuel_remaining();
                std::cout<<"fuel vision::champions "<<(f0-f1)<<" n="<<ch.size()<<"\n";
                f0=bc::fuel_remaining(); bc::bitboard walls=bc::map::walls()|bc::map::holes(); f1=bc::fuel_remaining();
                std::cout<<"fuel bitboard or "<<(f0-f1)<<"\n";
                bc::distance_field df; bc::bitboard vis; bc::bitboard root; root.clear(); root.set(me.position(),true);
                f0=bc::fuel_remaining(); df.compute(walls,root,vis); f1=bc::fuel_remaining();
                std::cout<<"fuel distance_field compute full "<<(f0-f1)<<"\n";
                f0=bc::fuel_remaining(); auto buf=df.export_linear_buffer(); f1=bc::fuel_remaining();
                std::cout<<"fuel export_linear_buffer "<<(f0-f1)<<" size="<<buf.size()<<"\n";
                f0=bc::fuel_remaining(); int s=0; for (int i=0;i<(int)buf.size();++i) s+=buf[i]; f1=bc::fuel_remaining();
                std::cout<<"fuel loop over buffer "<<(f0-f1)<<" "<<s<<"\n";
                bc::end_turn(); f0=bc::fuel_remaining(); auto g=bc::map::camp_groups(); f1=bc::fuel_remaining();
                std::cout<<"fuel camp_groups "<<(f0-f1)<<" n="<<g.size()<<"\n";
                bc::end_turn(); f0=bc::fuel_remaining(); auto vg=bc::vision::camp_groups(); f1=bc::fuel_remaining(); std::cout<<"fuel vision camp_groups "<<(f0-f1)<<" n="<<vg.size()<<std::endl; f0=bc::fuel_remaining(); int alive=0; for (auto& gr:vg) { auto st=gr.state(); alive+=st.index(); } f1=bc::fuel_remaining();
                std::cout<<"fuel group states "<<(f0-f1)<<"\n";
                f0=bc::fuel_remaining(); auto pos=me.position(); auto h=me.health(); f1=bc::fuel_remaining();
                std::cout<<"fuel position+health "<<(f0-f1)<<" "<<h<<"\n";
                f0=bc::fuel_remaining(); auto tiles=bc::vision::camp_tiles()|bc::vision::champion_tiles(); f1=bc::fuel_remaining();
                std::cout<<"fuel tiles "<<(f0-f1)<<"\n";
                f0=bc::fuel_remaining(); auto ps=walls.positions(); f1=bc::fuel_remaining();
                std::cout<<"fuel positions() "<<(f0-f1)<<" n="<<ps.size()<<"\n";
                f0=bc::fuel_remaining(); auto ab=me.abilities(); f1=bc::fuel_remaining();
                std::cout<<"fuel abilities() "<<(f0-f1)<<"\n";
                f0=bc::fuel_remaining(); bool r=ab[0].is_ready(); f1=bc::fuel_remaining();
                std::cout<<"fuel is_ready "<<(f0-f1)<<"\n";
                f0=bc::fuel_remaining(); auto rt=walls.reachable_tiles(pos,1); f1=bc::fuel_remaining();
                std::cout<<"fuel reachable_tiles "<<(f0-f1)<<"\n";
                f0=bc::fuel_remaining(); int d=df.get(bc::vec2{10,10}); f1=bc::fuel_remaining();
                std::cout<<"fuel df.get "<<(f0-f1)<<" "<<d<<" ready="<<r<<"\n";
                std::cout<<"fuel remaining at end "<<bc::fuel_remaining()<<" map "<<bc::map::width()<<"x"<<bc::map::height()<<std::endl;
            }
            } catch (const std::exception& e) { std::cout<<"EXC "<<e.what()<<std::endl; }
        }
        bc::end_turn();
    }
}
