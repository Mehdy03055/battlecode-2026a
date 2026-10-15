// Dispatch draft and gameplay. A failed turn is logged and still yields.
#include <cambc.h>
#include <iostream>
#include "bot.h"
#include "draft.h"

int main() {
    Bot bot;
    while (true) {
        try {
            if (cambc::is_draft())
                play_draft();
            else
                bot.turn();
        } catch (const std::exception& error) {
            std::cout << "bot error: " << error.what() << " in " << g_where << " round=" << cambc::round_number() << std::endl;
        } catch (...) {
            std::cout << "bot error: unknown" << std::endl;
        }
        cambc::end_turn();
    }
}
