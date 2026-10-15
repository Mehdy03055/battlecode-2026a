#!/usr/bin/env python3
"""Find champions that stand still doing nothing for a long time (alive, no channel, not on spawn).
Usage: python3 scripts/find_freezes.py DECODED.json [--side 0] [--min 40]
"""
import json, sys, collections
f = sys.argv[1]
side = int(sys.argv[sys.argv.index('--side') + 1]) if '--side' in sys.argv else None
minrun = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 40
d = json.load(open(f))
champs = {c['id']: c for c in d['champs']}
idx = {c['id']: i for i, c in enumerate(d['champs'])}
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
act = collections.defaultdict(int)
for a in d['acts']:
    if a[2] in (4, 5, 6, 11, 12, 13, 14):
        act[(a[0], a[1])] += 1
out = []
for c, cc in champs.items():
    if side is not None and cc['team'] != side: continue
    run = 0; start = None
    for r, fr in d['frames']:
        s = fr[idx[c]]
        quiet = s and s[4] and not s[9] and not act.get((r, c))
        if quiet:
            if run == 0: start = r
            run += 1
        else:
            if run >= minrun: out.append((CH[cc['type']], cc['team'], start, run, fr[idx[c]][:3] if fr[idx[c]] else None))
            run = 0
    if run >= minrun: out.append((CH[cc['type']], cc['team'], start, run, None))
for o in out: print(o)
print(f.split('/')[-1][:12], 'freezes>=%d:' % minrun, len(out))
