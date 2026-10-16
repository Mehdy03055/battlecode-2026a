// Dispatch draft and gameplay. A failed turn is logged and still yields.
#include <cambc.h>
#include <iostream>
#include "bot.h"
#include "draft.h"
#include "rows/dense.h"
#include "script.h"

int main() {
    Bot bot;
    DenseBot rows;
    ScriptBot script;
    const bool denseRows = cambc::map::width()==50 && cambc::map::height()==50 && cambc::map::camp_groups().size()==9;
    while (true) {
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
