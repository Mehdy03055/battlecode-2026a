#!/usr/bin/env python3
"""Champions that bounce between a few tiles for a long time without attacking.
Usage: python3 scripts/find_oscillations.py DECODED.json --side 0 [--min 24]
A window of MIN rounds counts when the champion stays within 2 tiles, moves on >=60% of rounds and never
attacks or casts on a camp/champion.
"""
import json, sys, collections
f = sys.argv[1]; side = int(sys.argv[sys.argv.index('--side') + 1])
W = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 24
d = json.load(open(f))
champs = {c['id']: c for c in d['champs']}; idx = {c['id']: i for i, c in enumerate(d['champs'])}
CH = ['ryth', 'vesper', 'vendetta', 'cassi', 'issac', 'stellar', 'prism', 'marcella', 'willow', 'ren', 'varg', 'tavi']
mv = collections.defaultdict(set); at = collections.defaultdict(set)
for a in d['acts']:
    if a[2] == 4: mv[a[1]].add(a[0])
    if a[2] in (5, 6, 11, 12): at[a[1]].add(a[0])
frames = dict((r, fr) for r, fr in d['frames'])
rounds = sorted(frames)
res = []
for c, cc in champs.items():
    if cc['team'] != side: continue
    r0 = 0
    while r0 < len(rounds) - W:
        win = rounds[r0:r0 + W]
        ps = [frames[r][idx[c]] for r in win]
        if all(p and p[4] and not p[9] for p in ps):
            xs = [p[0] for p in ps]; ys = [p[1] for p in ps]
            if max(xs) - min(xs) <= 2 and max(ys) - min(ys) <= 2 and not any(r in at[c] for r in win) and sum(1 for r in win if r in mv[c]) >= 0.6 * W:
                res.append((CH[cc['type']], win[0], (min(xs), min(ys)))); r0 += W; continue
        r0 += 4
print(*res, sep='\n'); print(f.split('/')[-1][:12], 'oscillations:', len(res))
