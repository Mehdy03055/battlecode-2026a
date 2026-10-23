#!/usr/bin/env bash
# qf_compare.sh TAG MAPS BOT... : traced games vs 2 opponents both sides, then behaviour per bot and map (indicative).
cd /home/user/battlecode-2026a
tag=$1; maps=$2; shift 2
for b in "$@"; do
  python3 scripts/gauntlet.py run $b --opponents tune-imit-str wolves-v68 --maps $maps --pairs 1 --jobs 4 --tag $tag-$b > work/$tag-$b.log 2>&1
done
python3 - "$tag" "$@" <<'PY'
import sys, json, glob, statistics as st, collections, os, shutil, subprocess
sys.path.insert(0,'scripts/sprint2'); sys.path.insert(0,'scripts/meta')
from experts import farm_time
from pace import side_pace
import diag_trace
tag, bots = sys.argv[1], sys.argv[2:]
for b in bots:
    by=collections.defaultdict(list); modes=collections.defaultdict(collections.Counter); half=collections.Counter(); games=collections.Counter()
    for f in glob.glob(f'work/gauntlet/{tag}-{b}/stats/*.json'):
        opp,mp,_,side=os.path.basename(f)[:-5].split('__'); me='team'+side
        s=json.load(open(f)); r=s['match']['roundsCompleted']
        ft=farm_time(s,me,r); pc=side_pace(s,me)
        by[mp].append((ft['farm'],pc['caps600'],pc['gems600'],pc['deaths'],pc['gems']))
        rp=f.replace('/stats/','/replays/').replace('.json','.repl26a')
        prev={}; ev={}
        for rr,k,mode,t,en in diag_trace.lines_of(rp, side.lower()):
            modes[mp][mode]+=1
            if mode in diag_trace.EVENT: ev[k]=True
            if t>=0:
                if k in prev and t!=prev[k]:
                    if not ev.get(k): half[mp]+=1
                    ev[k]=False
                prev[k]=t
        games[mp]+=1
    print(b)
    for mp,L in sorted(by.items()):
        m=lambda i: st.median(x[i] for x in L); n=sum(modes[mp].values()) or 1
        print(f"  {mp:12} active {100*m(0):3.0f}% caps600 {m(1):4.0f} gems600 {m(2):5.0f} deaths {m(3):4.0f} gems {m(4):5.0f} | travel {100*modes[mp]['travel']/n:3.0f}% attack {100*modes[mp]['attack']/n:3.0f}% rally {100*modes[mp]['rally']/n:3.0f}% assist {100*modes[mp]['assist']/n:3.0f}% | halfturns/champ/game {half[mp]/games[mp]/5:5.1f}")
PY
