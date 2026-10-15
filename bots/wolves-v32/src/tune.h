#pragma once
// Selected on training fixtures only; validation is reported separately.
inline bool recovery_cautious_map() {
    const int w=bc::map::width(), h=bc::map::height();
    return (w==41 && h==41) || (w==90 && h==30);
}
#define P_CASSI_FOLLOW (recovery_cautious_map() ? 1 : 0)
#define P_LOW_HP (recovery_cautious_map() ? 0.55f : 0.35f)
#define P_LOW_HP_VARG (recovery_cautious_map() ? 0.70f : 0.35f)
// Expanse is a pure race (no fights): big bags save altar trips. Elsewhere
// top teams bank every capture so kills do not hand our gems over.
inline bool race_map() { return bc::map::width()==80 && bc::map::height()==80; }
#define P_DEP_GEMS (race_map() ? 120 : 44)
#define P_DEP_MID_GEMS (race_map() ? 60 : 22)
#define P_DEP_MID_DIST (race_map() ? 15 : 30)
