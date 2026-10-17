#!/usr/bin/env python3
"""Summarise one decoded local game on a pool map: captures of gem/gold groups, deposits, deaths.
Usage: python3 scripts/pool_report.py DECODED.json MAP SIDE"""
import json, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
d = json.load(open(sys.argv[1])); mp = sys.argv[2]; side = int(sys.argv[3])
groups = []
for l in (ROOT / 'docs/maps/new' / f'{mp}.txt').read_text().splitlines():
    if l.startswith('group'):
        p = l.split()
        groups.append((int(p[2].split('=')[1]), int(p[3].split('=')[1])))
caps = [c for c in d['caps'] if c[1] == side]
gemcaps = [c for c in caps if groups[c[2]][0] > 0]
print(f"{mp} side {side}: final {d['final_round']} submitted {d['submitted']}")
print(f"  captures {len(caps)} (gem groups {len(gemcaps)}): first gem caps {[(c[0], c[2], groups[c[2]][0]) for c in gemcaps[:8]]}")
print(f"  by group: {sorted(collections.Counter(c[2] for c in caps).items())}")
deps = [x for x in d['deps']]
print(f"  deposits {len(deps)}: {deps[:8]}")
print(f"  deaths {len([x for x in d['deaths']])}")
