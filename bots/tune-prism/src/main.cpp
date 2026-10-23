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
    // rows: the dense bot (src/rows/) was written for the wolf race of engine 0.0.3; since 1.0.0 the adaptive bot with the
    // rows tactics wins 11/12 locally against 4/12 (sprint 2, E03). Kept in the build, switched off.
    const bool denseRows = false;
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
