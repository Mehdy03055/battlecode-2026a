#pragma once
// Per-map knobs live in maps/<map>.h (one file per map); params.h keeps the global constants.
#include "maps/tactics.h"
#define P_DEP_GEMS (tactics().depGems)
#define P_DEP_MID_GEMS (tactics().depMidGems)
#define P_DEP_MID_DIST (tactics().depMidDist)
#define P_LOW_HP (tactics().lowHp)
#define P_LOW_HP_VARG (tactics().lowHpVarg)
#define P_CASSI_FOLLOW (tactics().cassiFollowsIssac ? 1 : 0)
#define P_ESCAPE_HP (tactics().escapeHp)
#define P_CAUGHT_FLEE (tactics().callFlee)
#define P_DIVE (tactics().dive)
#define P_ENGAGE (tactics().engage)
#define P_STANCE (tactics().stance)
#define P_MIDLINE (tactics().midline)
#define P_MID_FACTOR (tactics().midFactor)
#define P_LONE_FACTOR (tactics().loneFactor)
#define P_DANGER_FACTOR (tactics().dangerFactor)
#define P_SQUAD (tactics().squad ? 1 : 0)
#define P_SHARE (tactics().shareRewards ? 1 : 0)
#define P_TEAMTANK (tactics().teamTank ? 1 : 0)
#define P_ALTAR_WATCH (tactics().altarWatch)
#define P_EXPEDITION (tactics().altarExpedition ? 1 : 0)
#define P_WOLF_PAIRS (tactics().wolfPairs ? 1 : 0)

#undef P_BREAK
#define P_BREAK (tactics().breakRatio)
