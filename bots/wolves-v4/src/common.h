#pragma once
#include <cambc.h>
#include <algorithm>
#include <cstdlib>

namespace bc = cambc;
using bc::vec2;

inline int cheb(vec2 a, vec2 b) { return std::max(std::abs(a.x - b.x), std::abs(a.y - b.y)); }

inline bc::bitboard around(vec2 p, int radius) {
    bc::bitboard b;
    b.clear();
    b.draw_chebyshev(p, float(radius));
    return b;
}

// Last entered routine, reported when a turn throws.
inline const char* g_where = "";
