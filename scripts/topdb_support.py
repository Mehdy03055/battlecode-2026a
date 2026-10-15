#!/usr/bin/env python3
"""Fight commitment: when an ally within 5 tiles is in a fight (hits or is hit by
an enemy champion this round), what does each other champion do?  hit = attacks
a champion, camp = hits a camp, move, idle. Also per champion type.

Usage: python3 scripts/topdb_support.py --team NAME [--since ..] [--max 200] [--local GLOB:SIDE]
"""
import argparse, collections, glob, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from topdb_analyze import CH


def process(d, side, agg):
    champs = {c['id']: c for c in d['champs']}
    idx = {c['id']: i for i, c in enumerate(d['champs'])}
    frames = {f[0]: f[1] for f in d['frames']}
    fight = collections.defaultdict(set)   # round -> our champs in pvp
    act = collections.defaultdict(set)
    for rnd, actor, kind, fx, fy, tx, ty, slot, tk, tid in d['acts']:
        if actor not in champs:
            continue
        if kind in (5, 6) and tk == 1 and tid in champs and champs[tid]['team'] != champs[actor]['team']:
            if champs[actor]['team'] == side:
                fight[rnd].add(actor)
                act[(rnd, actor)].add('hit')
            else:
                fight[rnd].add(tid)
        elif kind in (5, 6) and tk == 2:
            act[(rnd, actor)].add('camp')
        elif kind == 4:
            act[(rnd, actor)].add('move')
        elif kind == 11:
            act[(rnd, actor)].add('recall')
    for rnd, fighters in fight.items():
        fr = frames.get(rnd)
        if not fr:
            continue
        for c, cc in champs.items():
            if cc['team'] != side or c in fighters and 'hit' in act.get((rnd, c), ()):
                pass
            if cc['team'] != side:
                continue
            s = fr[idx[c]]
            if not s or not s[4]:
                continue
            near = [f for f in fighters if f != c and fr[idx[f]] and max(abs(fr[idx[f]][0] - s[0]), abs(fr[idx[f]][1] - s[1])) <= 5]
            if not near:
                continue
            a = act.get((rnd, c), set())
            k = 'hit' if 'hit' in a else 'recall' if 'recall' in a else 'camp' if 'camp' in a else 'move' if 'move' in a else 'idle'
            agg['all'][k] += 1
            agg[CH[cc['type']]][k] += 1


def report(name, agg):
    print(f'== {name}')
    for t, c in sorted(agg.items(), key=lambda kv: -sum(kv[1].values())):
        n = sum(c.values())
        if n < 50:
            continue
        print(f"   {t:9s} n={n:6d} " + ' '.join(f"{k} {c[k]*100//n:3d}%" for k in ('hit', 'camp', 'move', 'idle', 'recall')))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--team', action='append', default=[])
    ap.add_argument('--since', default='2026-10-15T00:00')
    ap.add_argument('--max', type=int, default=200)
    ap.add_argument('--map')
    ap.add_argument('--local', nargs='*')
    a = ap.parse_args()
    if a.local:
        agg = collections.defaultdict(collections.Counter)
        for spec in a.local:
            f, side = spec.rsplit(':', 1)
            for ff in glob.glob(f):
                process(json.load(open(ff)), int(side), agg)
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
            process(json.loads(p.read_text()), 0 if r['teamA'] == team else 1, agg)
            n += 1
            if n >= a.max:
                break
        report(f'{team} ({n})', agg)


if __name__ == '__main__':
    main()
