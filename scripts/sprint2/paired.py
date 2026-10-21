#!/usr/bin/env python3
"""Paired comparison of two gauntlet runs, game by game (the engine is deterministic: same bots, map and side
give the same game, so a variant and the reference are compared on the very same pairings).

  python3 scripts/sprint2/paired.py work/gauntlet/VARIANT work/gauntlet/REF [--maps 00rows 01gold_rush ...] [--games]

Per map: wins of each run, median gem gap (our gems minus theirs at the end) of each run, and how many games the
variant improved / worsened / left unchanged (gem gap, then result), with a one-sided sign test.
"""
import argparse
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path


def load(d):
    rows = {}
    for line in open(Path(d) / 'results.jsonl', encoding='utf-8'):
        r = json.loads(line)
        if r.get('result') in ('win', 'loss', 'draw'):
            rows[(r['map'], r['opp'], r['side'])] = r
    return rows


def sign_p(better, worse):
    """One-sided sign test: P(X >= better) for X ~ Bin(better + worse, 1/2)."""
    n = better + worse
    return sum(math.comb(n, i) for i in range(better, n + 1)) / 2 ** n if n else 1.0


def gap(r):
    return r['gems'] - r['opp_gems']


def score(r):
    # A win is worth more than any gem gap; inside a result the gem gap decides.
    return (1 if r['result'] == 'win' else 0, gap(r))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('variant')
    ap.add_argument('ref')
    ap.add_argument('--maps', nargs='+')
    ap.add_argument('--games', action='store_true', help='list every game that changed')
    a = ap.parse_args()
    v, r = load(a.variant), load(a.ref)
    keys = sorted(set(v) & set(r))
    if a.maps:
        keys = [k for k in keys if k[0] in a.maps]
    by = defaultdict(list)
    for k in keys:
        by[k[0]].append(k)
    print(f"{'map':22} {'n':>3} {'wins v/r':>9} {'med gap v':>10} {'med gap r':>10} {'+':>3} {'-':>3} {'=':>3} {'p':>6}")
    tot = defaultdict(int)
    allv, allr = [], []
    for m in sorted(by):
        ks = by[m]
        wv = sum(v[k]['result'] == 'win' for k in ks)
        wr = sum(r[k]['result'] == 'win' for k in ks)
        gv = [gap(v[k]) for k in ks]
        gr = [gap(r[k]) for k in ks]
        allv += gv
        allr += gr
        up = sum(score(v[k]) > score(r[k]) for k in ks)
        dn = sum(score(v[k]) < score(r[k]) for k in ks)
        eq = len(ks) - up - dn
        for name, val in (('n', len(ks)), ('wv', wv), ('wr', wr), ('up', up), ('dn', dn), ('eq', eq)):
            tot[name] += val
        print(f"{m:22} {len(ks):3} {wv:4}/{wr:<4} {statistics.median(gv):10.0f} {statistics.median(gr):10.0f} "
              f"{up:3} {dn:3} {eq:3} {sign_p(up, dn):6.3f}")
        if a.games:
            for k in ks:
                if score(v[k]) != score(r[k]):
                    print(f"    {k[1]:22} {k[2]}  {r[k]['result']:4} {gap(r[k]):+5} -> {v[k]['result']:4} {gap(v[k]):+5}")
    if len(by) > 1:
        print(f"{'ALL':22} {tot['n']:3} {tot['wv']:4}/{tot['wr']:<4} {statistics.median(allv):10.0f} {statistics.median(allr):10.0f} "
              f"{tot['up']:3} {tot['dn']:3} {tot['eq']:3} {sign_p(tot['up'], tot['dn']):6.3f}")


if __name__ == '__main__':
    main()
