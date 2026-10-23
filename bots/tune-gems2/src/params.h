#pragma once
// Tunable constants. A tuning run drops a tune.h next to this file.
#if __has_include("tune.h")
#include "tune.h"
#endif

#ifndef P_WAIT_COST
#define P_WAIT_COST 1.7f
#endif
#ifndef P_DEP_GEMS
#define P_DEP_GEMS 44
#endif
#ifndef P_DEP_NEAR
#define P_DEP_NEAR 5
#endif
#ifndef P_DEP_MID_GEMS
#define P_DEP_MID_GEMS 22
#endif
#ifndef P_DEP_MID_DIST
#define P_DEP_MID_DIST 30
#endif
#ifndef P_SHOP_GOLD
#define P_SHOP_GOLD 150
#endif
#ifndef P_LOW_HP
#define P_LOW_HP 0.55f
#endif
#ifndef P_GOLD_W
#define P_GOLD_W 0.1875f
#endif
#ifndef P_ALTAR_W
#define P_ALTAR_W 0.3f
#endif
// Sprint 2 (tune-gems): score multiplier of the groups holding a gem cluster or an elk; gem-cluster-only groups
// (no monster that hits) get it twice. 1 = v62 behaviour.
#ifndef P_GEM_PRIO
#define P_GEM_PRIO 3.0f
#endif
// Sprint 2 (tune-gems): score multiplier of the fiche's loop groups when the team does not play as a squad.
#ifndef P_CYCLE_BONUS
#define P_CYCLE_BONUS 1.5f
#endif
#ifndef P_STICKY
#define P_STICKY 2.0f  // tune-gems: 1.25 in v62; hysteresis against the half-turns (E24)
#endif
#ifndef P_FULL_KILL
#define P_FULL_KILL 5.0f
#endif
#ifndef P_TANK_MARGIN
#define P_TANK_MARGIN 1.0f
#endif
#ifndef P_RALLY_MAX
#define P_RALLY_MAX 8
#endif
#ifndef P_SPLASH
#define P_SPLASH 2.0f
#endif
#ifndef P_OVERHEAD
#define P_OVERHEAD 4.0f
#endif
#ifndef P_GEMLESS
#define P_GEMLESS 0.6038f
#endif
#ifndef P_DRAFT_MODE
#define P_DRAFT_MODE 1
#endif
#ifndef P_SQUAD
#define P_SQUAD 0
#endif
#ifndef P_LOW_HP_FIGHT
#define P_LOW_HP_FIGHT 0.45f
#endif
#ifndef P_ENGAGE
#define P_ENGAGE 1.4f
#endif
#ifndef P_BREAK
#define P_BREAK 0.55f
#endif
#ifndef P_CAPTURE_PREF
#define P_CAPTURE_PREF 1
#endif
#ifndef P_DANGER_MEMORY
#define P_DANGER_MEMORY 30
#endif
#ifndef P_DANGER_FACTOR
#define P_DANGER_FACTOR 0.4f
#endif
#ifndef P_LONE_FACTOR
#define P_LONE_FACTOR 0.55f
#endif
#ifndef P_FIGHT_LOG
#define P_FIGHT_LOG 1
#endif
#ifndef P_LOW_HP_VARG
#define P_LOW_HP_VARG 0.7f
#endif
#ifndef P_CASSI_FOLLOW
#define P_CASSI_FOLLOW 1
#endif
#ifndef P_SUPPORT
#define P_SUPPORT 0.7f
#endif
#ifndef P_SUPPORT_RAD
#define P_SUPPORT_RAD 9
#endif
#ifndef P_DIVE
#define P_DIVE 1.0f
#endif
#ifndef P_CAUGHT_FLEE
#define P_CAUGHT_FLEE 0.6f
#endif
#ifndef P_ESCAPE_HP
#define P_ESCAPE_HP 0.4f
#endif
#ifndef P_AVOID_ROUNDS
#define P_AVOID_ROUNDS 0
#endif
#ifndef P_AVOID_RAD
#define P_AVOID_RAD 8
#endif
#ifndef P_INIT_RAD
#define P_INIT_RAD 4
#endif
#ifndef P_STANCE
#define P_STANCE 1.35f
#endif
#ifndef P_STANCE_ROUNDS
#define P_STANCE_ROUNDS 3
#endif
#ifndef P_MIDLINE
#define P_MIDLINE 0.42f
#endif
#ifndef P_MID_FACTOR
#define P_MID_FACTOR 0.5f
#endif
#ifndef P_CAPTURE_TIMEOUT
#define P_CAPTURE_TIMEOUT 12
#endif
#ifndef P_FOLLOW_ALLY
#define P_FOLLOW_ALLY 1
#endif
#ifndef P_WATCHDOG
#define P_WATCHDOG 24
#endif
#ifndef P_CAMP_DANGER_DIV
#define P_CAMP_DANGER_DIV 80.0f
#endif
#ifndef P_FORCE_STEP
#define P_FORCE_STEP 5
#endif
#ifndef P_DEP_PATIENCE
#define P_DEP_PATIENCE 6
#endif
#ifndef P_DEP_SKIP
#define P_DEP_SKIP 30
#endif
#ifndef P_OSC_WATCH
#define P_OSC_WATCH 1
#endif
#ifndef P_EXP_TIMEOUT
#define P_EXP_TIMEOUT 70
#endif
#ifndef P_ASSIST_COMMIT
#define P_ASSIST_COMMIT 10
#endif
#ifndef P_ASSIST_REST
#define P_ASSIST_REST 3
#endif
#ifndef P_DEP_PAUSE
#define P_DEP_PAUSE 8
#endif
#ifndef P_TEAM_TANK
#define P_TEAM_TANK 0.55f
#endif

// tune-gems2: most trips (recall and back) a party plans to wear an elk group down.
#ifndef P_MAX_WAVES
#define P_MAX_WAVES 4
#endif

// tune-gems2: health fraction under which a champion goes home even with no camp in reach (v62: 55 %, P_LOW_HP).
#ifndef P_LOW_HP_FLOOR
#define P_LOW_HP_FLOOR 0.3f
#endif
