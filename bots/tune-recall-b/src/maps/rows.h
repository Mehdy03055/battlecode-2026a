#pragma once
#include "tactics.h"

inline Tactics tactics_rows() {
    Tactics t;
    t.name = "rows";
    // Pure race: the recorded script (script_data.h) plays it, the dense bot (rows/) is the fallback.
    // v65 lost 1 / 6 paired games against v62 here (set 1, E30): the v62 retreat.
    t.recallV62 = true;
    return t;
}
