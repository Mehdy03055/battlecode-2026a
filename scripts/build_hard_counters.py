#!/usr/bin/env python3
"""Mine the training fixtures for harder per-map opponents, without using validation.

Combines the toughest clean training recipe per map in each synthetic policy
family. These opponents are adversarial development controls, not real teams.
"""
import argparse
import json
import shutil
from pathlib import Path
from leader_model_league import ROOT, MAPS, draft_source, source_sha


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('league',type=Path)
    ap.add_argument('--prefix',default='hard-model')
    a=ap.parse_args()
    manifest=json.loads((a.league/'manifest.json').read_text())
    summary=json.loads((a.league/'summary.json').read_text())
    if not summary['inputs_stable'] or summary['executed']!=manifest['expected_matches']:
        raise ValueError('Completed frozen league required')
    rows=[json.loads(l) for l in (a.league/'results.jsonl').read_text().splitlines()]
    reports=[]
    for family in ['economic','focus-leashed']:
        choices={}
        for mp in MAPS:
            options=[]
            for model in manifest['models']:
                if model['family']!=family or model['split']!='training':continue
                rs=[r for r in rows if r['model']==model['name'] and r['map']==mp]
                if len(rs)!=4 or not all(r.get('clean') for r in rs):continue
                # First maximise wins against both old candidates; then the
                # lower score of the two spawn sides and mean score margin.
                worst=min(r['enemy_gems']-r['gems'] for r in rs)
                mean=sum(r['enemy_gems']-r['gems'] for r in rs)
                options.append(((sum(r['win'] for r in rs),-worst,-mean),model,rs))
            if not options:raise ValueError('No jointly clean training model for '+mp)
            _,model,rs=min(options,key=lambda x:x[0])
            choices[mp]=dict(model=model['name'],profile=model['profile'],
                draft=model['draft_picks_by_map'][mp],candidate_wins=sum(r['win'] for r in rs),games=len(rs))
        name=a.prefix+'-'+family
        dest=ROOT/'bots'/name
        if dest.exists():raise FileExistsError(name)
        base='wolves-v4' if family=='economic' else 'wolves-leashed-burst-v5'
        shutil.copytree(ROOT/'bots'/base/'src',dest/'src')
        (dest/'.gitignore').write_text('.cambc/\ncompile_commands.json\n')
        (dest/'src/draft.cpp').write_text(draft_source({mp:c['draft'] for mp,c in choices.items()}))
        body='''#pragma once
inline int hard_profile() {
 const int w=cambc::map::width(),h=cambc::map::height();
'''
        for mp,(w,h,_) in MAPS.items():
            # Rows and monolith share dimensions, but their selected profiles
            # are distinguished by the immutable number of camp groups.
            if (w,h)==(50,50):
                condition=f'w==50 && h==50 && cambc::map::camp_groups().size()=={MAPS[mp][2]}'
            else:condition=f'w=={w} && h=={h}'
            body+=f' if({condition}) return {choices[mp]["profile"]};\n'
        body+=' return 0;\n}\n'
        # Cache the immutable recipe: querying the full camp layout every
        # time a threshold is used would spend the champion's turn budget.
        body=body.replace('inline int hard_profile() {','inline int load_hard_profile() {')
        body+='inline int hard_profile(){static const int p=load_hard_profile();return p;}\n'
        (dest/'src/hard_profile.h').write_text(body)
        if family=='economic':
            (dest/'src/tune.h').write_text('''#pragma once
#include "hard_profile.h"
#define P_LOW_HP (hard_profile()==1 ? 0.55f : 0.35f)
#define P_LOW_HP_VARG (hard_profile()==1 ? 0.55f : 0.35f)
#define P_SQUAD (hard_profile()>=2)
#define P_ENGAGE (hard_profile()>=2 ? 0.9f : 1.4f)
#define P_CASSI_FOLLOW 0
#define P_FIGHT_LOG 0
''')
        else:
            p=dest/'src/bot.cpp';s=p.read_text().replace('#include "config.h"','#include "config.h"\n#include "hard_profile.h"')
            radius='(6+2*hard_profile())'
            duration='(hard_profile()==0?8:hard_profile()==1?12:18)'
            s=s.replace('pursuit_deadline=round+12;',f'pursuit_deadline=round+{duration};')
            s=s.replace('dist(p,pursuit_origin)<=8',f'dist(p,pursuit_origin)<={radius}')
            s=s.replace('dist(pos,pursuit_origin)>8',f'dist(pos,pursuit_origin)>{radius}')
            s=s.replace('around(pursuit_origin,8)',f'around(pursuit_origin,{radius})')
            s=s.replace('me.max_health()*0.16f','me.max_health()*(hard_profile()==0?0.16f:hard_profile()==1?0.25f:0.35f)')
            p.write_text(s)
        reports.append(dict(name=name,base=base,source_sha256=source_sha(name),selections=choices))
    (a.league/'hard-counter-selection.json').write_text(json.dumps(reports,indent=2)+'\n')
    print(json.dumps(reports,indent=2))


if __name__=='__main__':main()
