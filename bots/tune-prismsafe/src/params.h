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
#ifndef P_STICKY
#define P_STICKY 1.25f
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
#ifndef P_LOS_GOALS
#define P_LOS_GOALS 1  // tune-pf: approach, travel, wait and rally goals from line of sight (shadowcasting), not Chebyshev rings
#endif
#ifndef P_DETOUR
#define P_DETOUR 0  // tune-pf: route around occupied tiles when the next step of the route is taken
#endif
#ifndef P_DETOUR_SLACK
#define P_DETOUR_SLACK 8
#endif
#ifndef P_IDLE_LOG
#define P_IDLE_LOG 1  // tune-pf: one line per idle round: I round rank mode x y target gems route-distance why (B/D/N, - no route asked)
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

// tune-recall: health fraction under which a champion facing camps only goes home (v62: P_LOW_HP 55 % in every case).
#ifndef P_LOW_HP_FLOOR
#define P_LOW_HP_FLOOR 0.3f
#endif
// tune-recall: most trips (recall and back) to wear an elk group down, and the rounds one trip costs.
#ifndef P_MAX_WAVES
#define P_MAX_WAVES 4
#endif
#ifndef P_WAVE_TRIP
#define P_WAVE_TRIP 50.0f
#endif

// tune-prism ("Prism porteur", after the team "prism best girl", 2nd of the ladder): Prism drafted first everywhere,
// buys only Health, captures first and keeps its gems (+1.5 Focus per carried gem since 1.0.2) up to P_PRISM_BAG, banking
// only when its tribute wins, at the end of the game or at the cap; the others bank small bags.
#ifndef P_PRISM_CARRY
#define P_PRISM_CARRY 1
#endif
#ifndef P_PS_CAP
#define P_PS_CAP 0  // tune-prismsafe (c): Prism's bag capped at 200 (not 300), and it banks before round 1700 when we trail
#endif
#ifndef P_PRISM_BAG
#define P_PRISM_BAG (P_PS_CAP ? 200 : 300)
#endif
// tune-prismsafe: protect Prism's bag (server: 2.7 Prism deaths and 111 gems lost per lost game). All 0 = tune-wolf;
// the candidate keeps (a) only, without the trace (E50).
#ifndef P_PS_BANK60
#define P_PS_BANK60 1  // (a) Prism banks from 60 gems when an enemy champion was seen in the last 15 rounds
#endif
#ifndef P_PS_BANK60_GEMS
#define P_PS_BANK60_GEMS 60  // (a) bag size from which a recent sighting makes Prism bank
#endif
#ifndef P_PS_BANK60_DIST
#define P_PS_BANK60_DIST 0  // (a) only sightings within this many tiles of Prism count (0 = anywhere)
#endif
#ifndef P_PS_RETREAT
#define P_PS_RETREAT 0  // (b) Prism with >= 100 gems and an enemy champion within 8 tiles backs off behind its allies, then recalls
#endif
#ifndef P_PS_LOG
#define P_PS_LOG 0  // X line when Prism dies (last state, health when the contact began, killers)
#endif
