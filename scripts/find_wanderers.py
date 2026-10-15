#!/usr/bin/env python3
"""Champions that stay alive and walk but never attack/capture/bank/recall for a long time.
Usage: python3 scripts/find_wanderers.py DECODED.json --side 0 [--min 50]
"""
import json, sys, collections
f = sys.argv[1]
side = int(sys.argv[sys.argv.index('--side') + 1])
minrun = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 50
d = json.load(open(f))
champs = {c['id']: c for c in d['champs']}; idx = {c['id']: i for i, c in enumerate(d['champs'])}
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
prod = collections.defaultdict(set)
for a in d['acts']:
    if a[2] in (5, 6, 11, 12):
        prod[a[1]].add(a[0])
res = []
for c, cc in champs.items():
    if cc['team'] != side: continue
    run = 0; start = 0
    for r, fr in d['frames']:
        s = fr[idx[c]]
        if not s or not s[4]:
            if run >= minrun: res.append((CH[cc['type']], start, run))
            run = 0; continue
        if r in prod[c] or s[9]:
            if run >= minrun: res.append((CH[cc['type']], start, run))
            run = 0
        else:
            if run == 0: start = r
            run += 1
    if run >= minrun: res.append((CH[cc['type']], start, run))
for x in res: print(x)
print('wanderers>=%d:' % minrun, len(res), 'total rounds', sum(x[2] for x in res))
