#!/usr/bin/env python3
"""Usage: pool2.py NEW OLD [opp1,opp2,...]: NEW against OLD over every opponent run (work/pf/<BOT>-vs-<OPP>, from run.py), paired by map and side."""
import json, math, collections, sys
from pathlib import Path
D = Path(__file__).resolve().parents[2]/'work'/'pf'
NEW, OLD = sys.argv[1], sys.argv[2]
opps = sys.argv[3].split(',') if len(sys.argv) > 3 else ['tune-recall-c', 'tune-cand1', 'hard-model-economic', 'tune-imit-hor']
def load(t): return {(r['map'], r['side']): r for r in map(json.loads, (D/t/'results.jsonl').read_text().splitlines())}
def idle(t):
    c = collections.Counter(); per = collections.Counter()
    for f in (D/t).glob('*/me.log'):
        m = f.parent.name.rsplit('-', 1)[0]
        for l in f.read_text().splitlines():
            if l.startswith('I '):
                mode = l.split()[3]; c[mode] += 1
                if mode not in ('capture', 'respawnwait', 'rally'): per[m] += 1
    return c, per
tot = collections.Counter(); pm = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
I0 = collections.Counter(); I1 = collections.Counter(); P0 = collections.Counter(); P1 = collections.Counter()
for o in opps:
    a, b = load(f'{NEW}-vs-{o}'), load(f'{OLD}-vs-{o}')
    for k in a:
        ra, rb = a[k], b[k]
        wa, wb = ra['winner'] not in (None, o), rb['winner'] not in (None, o)
        ma = ra.get('me_gems', 0) - ra.get('op_gems', 0); mb = rb.get('me_gems', 0) - rb.get('op_gems', 0)
        tot['wa'] += wa; tot['wb'] += wb; tot['n'] += 1; tot['better'] += ma > mb; tot['worse'] += ma < mb
        tot['ga'] += ra.get('me_gems', 0); tot['gb'] += rb.get('me_gems', 0)
        v = pm[k[0]]; v[0] += wb; v[1] += wa; v[2] += ma > mb; v[3] += ma < mb; v[4] += rb.get('me_gems', 0); v[5] += ra.get('me_gems', 0)
    c0, p0 = idle(f'{OLD}-vs-{o}'); c1, p1 = idle(f'{NEW}-vs-{o}'); I0 += c0; I1 += c1; P0 += p0; P1 += p1
n = tot['better'] + tot['worse']
z = (tot['better'] - n / 2) / math.sqrt(n / 4); p = 0.5 * math.erfc(z / math.sqrt(2))
print(f"wins {tot['wb']} -> {tot['wa']} / {tot['n']}; margin better {tot['better']} worse {tot['worse']} (p = {p:.4f}); gems {tot['gb']} -> {tot['ga']} ({100*(tot['ga']/tot['gb']-1):+.1f} %)")
print('idle by mode pf0 -> pf:')
for mde in sorted(set(I0) | set(I1), key=lambda x: -I0[x]): print(f'  {mde:12} {I0[mde]:6} -> {I1[mde]:6}')
print('per map (8 games): wins pf0 -> pf | margin better/worse | gems pf0 -> pf | idle (hors capture/attente/rally) pf0 -> pf')
for m, v in sorted(pm.items(), key=lambda x: (x[1][1] - x[1][0], x[1][2] - x[1][3])):
    print(f'  {m:22} {v[0]} -> {v[1]} | {v[2]}/{v[3]} | {v[4]:6} -> {v[5]:6} | {P0[m]:5} -> {P1[m]:5}')
