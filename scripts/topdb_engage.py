#!/usr/bin/env python3
"""Engagement policy: what does a team do when an enemy champion is close?

For every champion-round with an alive enemy champion within --rad tiles,
bucket by own hp fraction and number advantage (allies+1 - enemies within rad),
and record the action: hit (attacks a champion), recall, retreat (distance to
nearest enemy grows), approach (shrinks), stay. Also the outcome: died within
10 rounds.

Usage: python3 scripts/topdb_engage.py --team NAME [--team NAME2 ...] [--since ..] [--max 300] [--local FILE:SIDE ...]
"""
import argparse, collections, glob, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

HP_B = [(0, .3), (.3, .5), (.5, .7), (.7, 9)]
ACTS = ['hit', 'recall', 'retreat', 'approach', 'stay']


def process(d, side, agg, rad):
    champs = {c['id']: c for c in d['champs']}
    idx = {c['id']: i for i, c in enumerate(d['champs'])}
    frames = {f[0]: f[1] for f in d['frames']}
    acts = collections.defaultdict(set)
    for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
        if kind in (5, 6) and tk == 1:
            acts[(rnd, actor)].add('hit')
        if kind == 11:
            acts[(rnd, actor)].add('recall')
    death = collections.defaultdict(list)
    for rnd, cid, lost, k, kind in d['deaths']:
        death[cid].append(rnd)
    mine = [c for c in champs if champs[c]['team'] == side]
    theirs = [c for c in champs if champs[c]['team'] != side]
    for rnd, fr in frames.items():
        nx = frames.get(rnd + 1)
        if not nx:
            continue
        for c in mine:
            s = fr[idx[c]]
            if not s or not s[4] or s[9]:
                continue
            def dist(p, q):
                return max(abs(p[0] - q[0]), abs(p[1] - q[1]))
            en = [fr[idx[e]] for e in theirs if fr[idx[e]] and fr[idx[e]][4]]
            en = [e for e in en if dist(e, s) <= rad]
            if not en:
                continue
            al = [fr[idx[a]] for a in mine if a != c and fr[idx[a]] and fr[idx[a]][4] and dist(fr[idx[a]], s) <= rad]
            adv = max(-2, min(2, len(al) + 1 - len(en)))
            hp = s[2] / max(1, s[3])
            hb = next(i for i, (lo, hi) in enumerate(HP_B) if lo <= hp < hi)
            a = acts.get((rnd, c), set())
            if 'hit' in a:
                act = 'hit'
            elif 'recall' in a:
                act = 'recall'
            else:
                s2 = nx[idx[c]]
                if not s2 or not s2[4]:
                    act = 'stay'
                else:
                    d0 = min(dist(e, s) for e in en)
                    d1 = min(dist(nx[idx[e]], s2) if nx[idx[e]] else 99 for e in theirs if fr[idx[e]] and fr[idx[e]][4] and dist(fr[idx[e]], s) <= rad)
                    act = 'retreat' if d1 > d0 else ('approach' if d1 < d0 else 'stay')
            died = any(rnd < r2 <= rnd + 10 for r2 in death[c])
            agg[(hb, adv)][act] += 1
            agg[(hb, adv)]['n'] += 1
            agg[(hb, adv)]['died'] += died


def report(name, agg):
    print(f"== {name}")
    print(f"{'hp':8s} {'adv':>3s} {'n':>6s} " + ' '.join(f'{a:>8s}' for a in ACTS) + f" {'died10':>7s}")
    for hb in range(len(HP_B)):
        for adv in range(-2, 3):
            c = agg.get((hb, adv))
            if not c or c['n'] < 30:
                continue
            n = c['n']
            print(f"{HP_B[hb][0]:.1f}-{min(1,HP_B[hb][1]):.1f}  {adv:+3d} {n:6d} " + ' '.join(f'{c[a]*100/n:7.0f}%' for a in ACTS) + f" {c['died']*100/n:6.0f}%")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--team', action='append', default=[])
    ap.add_argument('--since', default='2026-10-15T00:00')
    ap.add_argument('--max', type=int, default=300)
    ap.add_argument('--rad', type=int, default=5)
    ap.add_argument('--map')
    ap.add_argument('--local', nargs='*')
    a = ap.parse_args()
    if a.local:
        agg = collections.defaultdict(collections.Counter)
        for spec in a.local:
            f, side = spec.rsplit(':', 1)
            for ff in glob.glob(f):
                process(json.load(open(ff)), int(side), agg, a.rad)
        report('local', agg)
    cat = [json.loads(l) for l in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines()]
    for team in a.team:
        agg = collections.defaultdict(collections.Counter)
        n = 0
        for r in cat:
            if team not in (r['teamA'], r['teamB']) or r['created'] < a.since or (a.map and r['map'] != a.map):
                continue
            p = ROOT / 'work/topdb/decoded' / f"{r['match']}.json"
            if not p.exists():
                continue
            process(json.loads(p.read_text()), 0 if r['teamA'] == team else 1, agg, a.rad)
            n += 1
            if n >= a.max:
                break
        report(f'{team} ({n} games)', agg)


if __name__ == '__main__':
    main()
