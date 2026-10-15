#pragma once
#include "hard_profile.h"
#define P_LOW_HP (hard_profile()==1 ? 0.55f : 0.35f)
#define P_LOW_HP_VARG (hard_profile()==1 ? 0.55f : 0.35f)
#define P_SQUAD (hard_profile()>=2)
#define P_ENGAGE (hard_profile()>=2 ? 0.9f : 1.4f)
#define P_CASSI_FOLLOW 0
#define P_FIGHT_LOG 0
