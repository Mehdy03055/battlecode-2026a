#!/usr/bin/env python3
"""Pairwise comparison of two run.py runs (same opponent, maps, sides).
Usage: cmp.py NEW OLD [--all]   (a game is won when its winner is not the opponent)"""
import sys, json, math
from pathlib import Path
D = Path(__file__).resolve().parents[2]/'work'/'pf'
OPPS = {'tune-recall-c', 'tune-cand1', 'hard-model-economic', 'tune-imit-hor', 'tune-prism', 'tune-ref'}


def load(t):
    return {(r['map'], r['side']): r for r in map(json.loads, (D / t / 'results.jsonl').read_text().splitlines())}


def won(r, opp):
    return r['winner'] is not None and r['winner'] != opp


def margin(r):
    return r.get('me_gems', 0) - r.get('op_gems', 0)


def compare(new, old, show=False):
    A, B = load(new), load(old)
    opp = new.split('-vs-')[1] if '-vs-' in new else 'tune-recall-c'
    better = worse = same = wa = wb = 0
    lines = []
    for k in sorted(A):
        if k not in B:
            continue
        a, b = A[k], B[k]
        wa += won(a, opp)
        wb += won(b, opp)
        da, db = margin(a), margin(b)
        better += da > db
        worse += da < db
        same += da == db
        if won(a, opp) != won(b, opp) or abs(da - db) >= 300:
            lines.append(f"  {k[0]:22} {k[1]} margin {db:6} -> {da:6}" +
                         ('' if won(a, opp) == won(b, opp) else ('  WIN' if won(a, opp) else '  LOSS')))
    n = better + worse
    p = sum(math.comb(n, i) for i in range(better, n + 1)) / 2 ** n if n else 1
    gA = sum(A[k].get('me_gems', 0) for k in A if k in B)
    gB = sum(B[k].get('me_gems', 0) for k in A if k in B)
    print(f'{new} vs {old}: wins {wb} -> {wa} / {len(A)}; margin better {better}, worse {worse}, same {same}; '
          f'p(sign, one-sided) = {p:.3f}; our gems {gB} -> {gA}')
    if show:
        print('\n'.join(lines))
    return better, worse, wb, wa


if __name__ == '__main__':
    compare(sys.argv[1], sys.argv[2], '--all' in sys.argv)
