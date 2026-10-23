#!/usr/bin/env python3
"""Board of several variants against the reference, map by map (paired, same games).

  python3 scripts/sprint2/board.py work/gauntlet/ref-all work/gauntlet/d-* [--maps ...]

Each cell: wins, median gem gap, and better-worse games against the reference (first directory).
"""
import json, statistics, sys
from collections import defaultdict
from pathlib import Path


def load(d):
    out = {}
    p = Path(d) / 'results.jsonl'
    if not p.exists():
        return out
    for line in open(p, encoding='utf-8'):
        r = json.loads(line)
        if r.get('result') in ('win', 'loss', 'draw'):
            out[(r['map'], r['opp'], r['side'])] = r
    return out


def score(r):
    return (r['result'] == 'win', r['gems'] - r['opp_gems'])


args = sys.argv[1:]
maps = None
if '--maps' in args:
    i = args.index('--maps')
    maps, args = args[i + 1:], args[:i]
ref, vs = load(args[0]), [(Path(d).name, load(d)) for d in args[1:]]
vs = [(n, v) for n, v in vs if v]
allmaps = sorted({k[0] for _, v in vs for k in v} if vs else {k[0] for k in ref})
for m in (maps or allmaps):
    keys = [k for k in ref if k[0] == m]
    if not keys:
        continue
    print(f"\n{m}: reference {sum(ref[k]['result'] == 'win' for k in keys)}/{len(keys)} wins, median gap "
          f"{statistics.median(ref[k]['gems'] - ref[k]['opp_gems'] for k in keys):+.0f}")
    rows = []
    for n, v in vs:
        ks = [k for k in keys if k in v]
        if not ks:
            continue
        up = sum(score(v[k]) > score(ref[k]) for k in ks)
        dn = sum(score(v[k]) < score(ref[k]) for k in ks)
        w = sum(v[k]['result'] == 'win' for k in ks)
        wr = sum(ref[k]['result'] == 'win' for k in ks)
        med = statistics.median(v[k]['gems'] - v[k]['opp_gems'] for k in ks)
        rows.append((w - wr, up - dn, n, w, len(ks), med, up, dn))
    for d, _, n, w, k, med, up, dn in sorted(rows, reverse=True):
        print(f"  {n:22} {w:3}/{k:<3} ({d:+d})  median gap {med:+6.0f}   better {up:2}  worse {dn:2}")
