#pragma once
// Replays a specialist's recorded race (scripts/topdb_script.py) action by action.
// The game is deterministic, so on a pure race map the same moves give the same
// result. Any mismatch hands the champion back to the adaptive bot.
#include <cambc.h>
#include <cstddef>
#include "script_data.h"

class ScriptBot {
public:
    // True when the script handled this turn; false when the caller must play.
    bool play_turn();

private:
    void setup();
    cambc::vec2 flip(cambc::vec2 p) const;
    const SType* st = nullptr;
    const SMap* map = nullptr;
    bool inited = false, usable = false, mirror = false, desync = false;
    std::size_t cursor = 0;
    int lag = 0;
};
