#!/usr/bin/env python3
"""Classify idle 'travel' rounds: is the target group visible (line of sight) from the idle tile? Usage: losclass.py TAG"""
import sys, re, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def load_map(m):
    L = [l.rstrip('\n') for l in open(ROOT/f'docs/maps/v100/{m}.txt')]
    W, H = map(int, re.match(r'MAP (\d+)x(\d+)', L[0]).groups())
    g = [l for l in L if len(l) == W and set(l) <= set('.#o"ASEKGgWM')][:H]
    groups = {}
    for l in L:
        mm = re.match(r'group (\d+) .*: (.*)', l)
        if mm: groups[int(mm.group(1))] = [tuple(map(int, c)) for c in re.findall(r'\w\((\d+),(\d+)\)', mm.group(2))]
    return g, groups
def los(g, a, b):
    # supercover-ish line: sample points along the segment between tile centres; opaque = wall or bush (endpoints excluded)
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0)) * 4
    for i in range(1, n):
        t = i / n; x = round(x0 + (x1 - x0) * t); y = round(y0 + (y1 - y0) * t)
        if (x, y) in (a, b): continue
        if g[y][x] in '#"': return False
    return True
tag = sys.argv[1]; d = ROOT/'work/pf'/tag
cls = collections.Counter(); ex = collections.defaultdict(collections.Counter)
for f in d.glob('*/me.log'):
    m = f.parent.name.rsplit('-', 1)[0]
    try: g, groups = load_map(m)
    except FileNotFoundError: continue
    for l in f.read_text().splitlines():
        t = l.split()
        if len(t) < 7 or t[0] != 'I' or t[3] != 'travel': continue
        x, y, tg = int(t[4]), int(t[5]), int(t[6])
        if tg not in groups: cls['no target'] += 1; continue
        sp = groups[tg]; dmin = min(max(abs(x - a), abs(y - b)) for a, b in sp)
        vis = any(los(g, (x, y), s) for s in sp)
        k = ('visible' if vis else 'NO LOS') + (' d<=4' if dmin <= 4 else ' d>4')
        cls[k] += 1; ex[k][(m, x, y, tg)] += 1
print(cls.most_common())
for k in ex: print(k, ex[k].most_common(8))
