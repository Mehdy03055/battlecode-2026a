#!/usr/bin/env python3
"""Ranking of the maps of docs/sprint2/data/tp-shortcuts.txt (output of shortcuts.cpp): python3 scripts/tp/summary.py FILE"""
import re, sys
cur = None; rows = []
for l in open(sys.argv[1]):
    m = re.match(r'== (\S+) (\d+)x(\d+) groups=(\d+) routes=(\d+) \| path6: (\d+) \(any detour: (\d+)\) \| shortcuts: (\d+) on path', l)
    if m:
        cur = dict(map=m[1], w=m[2], h=m[3], g=m[4], routes=int(m[5]), p6=int(m[6]), sc=int(m[8]), best=0, jo=0); rows.append(cur); continue
    if cur is None: continue
    m = re.match(r'\s+gain\s+(\d+)', l)
    if m: cur['best'] = max(cur['best'], int(m[1]))
    if 'jump-only' in l: cur['jo'] = len(l.split(':')[1].split())
rows.sort(key=lambda r: (-r['sc'], -r['best']))
print('carte                  taille  groupes  raccourcis  trajets>=6  meilleur gain  groupes par saut seulement')
for r in rows:
    print(f"{r['map']:22} {r['w']+'x'+r['h']:7} {r['g']:>4} {r['sc']:9} {r['p6']:6}/{r['routes']:<4} {r['best']:9} {r['jo']:12}")
