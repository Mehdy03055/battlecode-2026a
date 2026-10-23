// Dispatch draft and gameplay. A failed turn is logged and still yields.
#include <cambc.h>
#include <iostream>
#include "bot.h"
#include "draft.h"
#include "rows/dense.h"
#include "script.h"
#include "mapfp.h"
#include "maps/tactics.h"
#include "script_data.h"

int main() {
    Bot bot;
    DenseBot rows;
    ScriptBot script;
    const bool denseRows = cambc::map::width()==50 && cambc::map::height()==50 && cambc::map::camp_groups().size()==9;
    bool probed = false, probedGame = false;
    while (true) {
        if (!probed) {
            probed = true;
            const int w = cambc::map::width(), h = cambc::map::height(), g = int(cambc::map::camp_groups().size());
            int script = -1;
            for (int i = 0; i < kScriptMapCount; ++i)
                if (kScriptMaps[i].w == w && kScriptMaps[i].h == h && kScriptMaps[i].groups == g && kScriptMaps[i].fp == mapFingerprint()) script = i;
            std::cout << "PROBE size=" << w << "x" << h << " groups=" << g << " fp=" << mapFingerprint() << " tactics=" << tactics().name
                      << " script=" << script << " dense=" << denseRows << std::endl;
        }
        if (!probedGame && !cambc::is_draft()) {
            probedGame = true;
            std::cout << "PROBE draft=";
            for (const auto& a : cambc::champions(cambc::team::ally)) { try { std::cout << cambc::to_string(a.champion_name()) << ","; } catch (...) {} }
            std::cout << std::endl;
        }
        try {
            if (cambc::is_draft())
                play_draft();
            else
                if (script.play_turn()) {}
                else if (denseRows) rows.play_turn(); else bot.turn();
        } catch (const std::exception& error) {
            std::cout << "bot error: " << error.what() << " in " << g_where << " round=" << cambc::round_number() << std::endl;
        } catch (...) {
            std::cout << "bot error: unknown" << std::endl;
        }
        cambc::end_turn();
    }
}
