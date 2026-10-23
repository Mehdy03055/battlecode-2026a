#pragma once
#include "tactics.h"

inline Tactics tactics_rows() {
    Tactics t;
    t.name = "rows";
    // Pure race: the recorded script (script_data.h) plays it, the dense bot (rows/) is the fallback.
    return t;
}
