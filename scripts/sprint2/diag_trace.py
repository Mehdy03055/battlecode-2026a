#!/usr/bin/env python3
"""Mode shares, target switches and ping-pongs of our champions, from the T lines of bots/tune-dbg-trace in the
team-a.stdout of replays: python3 scripts/sprint2/diag_trace.py DIR (replays DIR/<map>__<opp>.repl26a)."""
import zipfile, glob, json, collections, sys
D=sys.argv[1]
per_map=collections.defaultdict(collections.Counter); sw=collections.Counter(); pp=collections.Counter(); rounds=collections.Counter(); stalls=collections.Counter()
for f in sorted(glob.glob(D+'/*.repl26a')):
    mp=f.split('/')[-1].split('__')[0]
    txt=zipfile.ZipFile(f).read('team-a.stdout').decode(errors='replace').replace('\x00','')
    lines=[l.split() for l in txt.splitlines() if l.startswith('T ') and len(l.split())==6]
    stalls[mp]+=sum(1 for l in txt.splitlines() if l.startswith('STALL'))
    by=collections.defaultdict(list)
    for _,r,k,mode,t,g in lines: by[k].append((int(r),mode,int(t)))
    for k,L in by.items():
        prev=None; hist=[]
        for r,mode,t in L:
            per_map[mp][mode]+=1; rounds[mp]+=1
            if t>=0:
                if prev is not None and t!=prev:
                    sw[mp]+=1
                    if any(t==t2 and r-r2<30 for r2,t2 in hist[-3:]): pp[mp]+=1
                    hist.append((r,prev))
                prev=t
allm=sorted({m for c in per_map.values() for m in c}, key=lambda m: -sum(c[m] for c in per_map.values()))
print(f"{'map':12} " + ' '.join(f'{m[:8]:>8}' for m in allm[:12]) + '  switch/100r pingpong stall')
for mp,c in per_map.items():
    n=sum(c.values())
    print(f"{mp:12} " + ' '.join(f'{100*c[m]/n:7.0f}%' for m in allm[:12]) + f"  {100*sw[mp]/rounds[mp]:11.1f} {pp[mp]:8} {stalls[mp]:5}")
