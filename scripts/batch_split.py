#!/usr/bin/env python3
"""Per-opponent breakdown of the latest (or given) scripts/batch.py run: wins, rounds, gems per candidate/opponent/map.
Usage: python3 scripts/batch_split.py [BATCH_DIR]"""
import sys, glob, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from statsjson import load
D = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob('/private/tmp/claude-501/bc/batch-*'), key=os.path.getmtime)[-1]
agg = collections.defaultdict(list)
for f in glob.glob(D + '/*.json'):
    c, o, m, side, k = os.path.basename(f)[:-5].split('~'); side = int(side)
    try: d = load(f)
    except Exception: continue
    agg[(c, o, m)].append((d['outcome'] == ('teamA' if side == 0 else 'teamB'), d['round'], d['teams'][side]['submittedGems'], d['teams'][1 - side]['submittedGems']))
for k in sorted(agg):
    v = agg[k]
    print(*k, f"{sum(x[0] for x in v)}/{len(v)}", 'rounds', [x[1] for x in v], 'gems', [f'{x[2]}:{x[3]}' for x in v])
