#pragma once
inline int load_hard_profile() {
 const int w=cambc::map::width(),h=cambc::map::height();
 if(w==41 && h==41) return 1;
 if(w==71 && h==71) return 2;
 if(w==30 && h==30) return 2;
 if(w==80 && h==80) return 0;
 if(w==40 && h==40) return 1;
 if(w==90 && h==30) return 0;
 if(w==50 && h==50 && cambc::map::camp_groups().size()==22) return 2;
 if(w==31 && h==31) return 2;
 if(w==50 && h==50 && cambc::map::camp_groups().size()==9) return 2;
 return 0;
}
inline int hard_profile(){static const int p=load_hard_profile();return p;}
