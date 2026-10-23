#!/usr/bin/env python3
"""Paired comparison NEW vs OLD (runs of scripts/pf/run.py) split into the maps where tune-tp buys crystals (tp.h) and the
others (noise control: the binary change alone moves those games). Usage: split.py NEW OLD [opp1,opp2,...]"""
import json, math, sys
from pathlib import Path
D = Path(__file__).resolve().parents[2] / 'work' / 'pf'
TP = {'01big_world', '00great_wall', '00road_of_riches', '01starvation', '00rushbait_v2', '01shortcut', '01concentrated_wealth',
      '00gemfight', '01corridors', '01broken_curve', '00rows', '00lost_world', '00swirl', '00reverse_spiral', '01fracture',
      '00gem_fields', '00ambush', '00quadrants', '00pilgrimage', '01gold_rush', '01the_farm', '00contest', '00interlock',
      '00split', '01elk_arena', '00collision'}
NEW, OLD = sys.argv[1], sys.argv[2]
opps = sys.argv[3].split(',') if len(sys.argv) > 3 else ['tune-recall-c', 'tune-cand1', 'hard-model-economic', 'tune-imit-hor']
def load(t): return {(r['map'], r['side']): r for r in map(json.loads, (D / t / 'results.jsonl').read_text().splitlines())}
def sign_p(b, w):
    n = b + w
    if not n: return 1.0
    z = (b - n / 2) / math.sqrt(n / 4); return 0.5 * math.erfc(z / math.sqrt(2))
for label, keep in (('cartes à cristaux (26)', lambda m: m in TP), ('autres cartes (14, contrôle)', lambda m: m not in TP)):
    print(label)
    T = dict(n=0, wa=0, wb=0, b=0, w=0, ga=0, gb=0, da=0, db=0)
    for o in opps:
        a, b = load(f'{NEW}-vs-{o}'), load(f'{OLD}-vs-{o}')
        t = dict(n=0, wa=0, wb=0, b=0, w=0, ga=0, gb=0, da=0, db=0)
        for k in a:
            if not keep(k[0]) or k not in b: continue
            ra, rb = a[k], b[k]
            ma = ra.get('me_gems', 0) - ra.get('op_gems', 0); mb = rb.get('me_gems', 0) - rb.get('op_gems', 0)
            t['n'] += 1; t['wa'] += ra['winner'] not in (None, o); t['wb'] += rb['winner'] not in (None, o)
            t['b'] += ma > mb; t['w'] += ma < mb; t['ga'] += ra.get('me_gems', 0); t['gb'] += rb.get('me_gems', 0)
            t['da'] += ra.get('me_deaths', 0); t['db'] += rb.get('me_deaths', 0)
        for x in T: T[x] += t[x]
        if not t['n']: continue
        print(f"  vs {o:20} {t['n']:3} paires  victoires {t['wb']:3} -> {t['wa']:3}  écart meilleur/pire {t['b']:3}/{t['w']:<3} (p = {sign_p(t['b'], t['w']):.3f})"
              f"  gemmes {t['gb']} -> {t['ga']} ({100 * (t['ga'] / max(t['gb'], 1) - 1):+.1f} %)  morts {t['db']} -> {t['da']}")
    if not T['n']: print('  (pas de parties)'); continue
    print(f"  total {T['n']:3} paires  victoires {T['wb']} -> {T['wa']}  écart meilleur/pire {T['b']}/{T['w']} (p = {sign_p(T['b'], T['w']):.4f})"
          f"  gemmes {T['gb']} -> {T['ga']} ({100 * (T['ga'] / max(T['gb'], 1) - 1):+.1f} %)  morts {T['db']} -> {T['da']}")
