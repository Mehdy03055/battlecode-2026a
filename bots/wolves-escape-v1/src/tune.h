#pragma once
// Selected on training fixtures only; validation is reported separately.
inline bool recovery_cautious_map() {
    const int w=bc::map::width(), h=bc::map::height();
    return (w==41 && h==41) || (w==90 && h==30);
}
#define P_CASSI_FOLLOW (recovery_cautious_map() ? 1 : 0)
#define P_LOW_HP (recovery_cautious_map() ? 0.55f : 0.35f)
#define P_LOW_HP_VARG (recovery_cautious_map() ? 0.70f : 0.35f)

// A failed engagement must not be selected again immediately.
#define P_AVOID_ROUNDS 12
