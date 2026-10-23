#!/usr/bin/env python3
"""Idle rounds per map and per mode from run.py output. Usage: idle.py TAG [TAG2]"""
import sys, json, collections
from pathlib import Path
def load(tag):
    d = Path(__file__).resolve().parents[2]/'work'/'pf'/tag
    res = [json.loads(l) for l in (d/'results.jsonl').read_text().splitlines()]
    per = {}
    for r in res:
        log = (d/f"{r['map']}-{r['side']}"/'me.log')
        modes = collections.Counter(); n = 0
        if log.exists():
            for l in log.read_text().splitlines():
                t = l.split()
                if t and t[0] == 'I' and len(t) >= 5: modes[t[3]] += 1; n += 1
        per[(r['map'], r['side'])] = (r, n, modes)
    return per
A = load(sys.argv[1]); B = load(sys.argv[2]) if len(sys.argv) > 2 else None
tot = collections.Counter()
for k, (r, n, modes) in sorted(A.items()): tot.update(modes)
print('idle rounds by mode (all games):', tot.most_common())
bymap = collections.defaultdict(lambda: [0, 0, 0, 0])
for k, (r, n, modes) in A.items():
    bymap[k[0]][0] += n; bymap[k[0]][1] += r.get('me_gems', 0); bymap[k[0]][2] += (r['winner'] == 'X')
    if B and k in B: bymap[k[0]][3] += B[k][1]
for m, v in sorted(bymap.items(), key=lambda x: -x[1][0]):
    print(f'{m:22} idle {v[0]:6}' + (f'  vs {v[3]:6}' if B else '') + f'  gems {v[1]}')
