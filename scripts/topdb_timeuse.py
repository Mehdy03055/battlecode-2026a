#!/usr/bin/env python3
"""Where does a champion's time go? Per round alive (r<=300): hit camp / hit champion /
cast only / moved only / idle, split by "enemy champion within 8" or not.
Usage: python3 scripts/topdb_timeuse.py MAP --ours VERSION [VERSION..] --top TEAM
"""
import argparse, collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from server_eval import matches, US


def use(d, side, agg, until=300):
    champs = {c['id']: c for c in d['champs']}
    idx = {c['id']: i for i, c in enumerate(d['champs'])}
    acts = collections.defaultdict(set)
    for r, a, k, fx, fy, tx, ty, sl, tk, tid in d['acts']:
        if k in (5, 6):
            acts[(r, a)].add('champ' if tk == 1 else 'camp' if tk == 2 else 'cast')
        elif k == 4: acts[(r, a)].add('move')
        elif k == 11: acts[(r, a)].add('recall')
        elif k == 12: acts[(r, a)].add('tribute')
    for r, fr in d['frames']:
        if r > until or r < 20: continue
        for c, cc in champs.items():
            if cc['team'] != side or cc['type'] == 3 and False: continue
            s = fr[idx[c]]
            if not s or not s[4]: agg['dead'] += 1; continue
            near = any(fr[idx[e]] and fr[idx[e]][4] and max(abs(fr[idx[e]][0]-s[0]), abs(fr[idx[e]][1]-s[1])) <= 8
                       for e, ec in champs.items() if ec['team'] != side)
            a = acts.get((r, c), set())
            k = 'channel' if s[9] else 'champ' if 'champ' in a else 'camp' if 'camp' in a else 'recall/tribute' if a & {'recall', 'tribute'} else 'cast' if 'cast' in a else 'move' if 'move' in a else 'idle'
            agg[('near' if near else 'far', k)] += 1
            agg['n'] += 1


def show(name, agg):
    n = agg['n'] or 1
    tot = n + agg['dead']
    print(f"{name:28s} dead {agg['dead']*100//tot}%  " + ' | '.join(
        f"{w}: " + ' '.join(f"{k[:5]} {agg[(w,k)]*100//n}" for k in ('camp', 'champ', 'cast', 'move', 'idle', 'channel', 'recall/tribute') if agg[(w, k)] >= n/100)
        for w in ('far', 'near')))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('map'); ap.add_argument('--ours', nargs='*', default=[]); ap.add_argument('--top', action='append', default=[])
    a = ap.parse_args()
    agg = collections.Counter()
    for v in a.ours:
        for m in matches(v):
            if m['map'] != a.map: continue
            f = ROOT / 'work/topdb/decoded' / f"{m['match']}.json"
            use(json.loads(f.read_text()), 0 if m['teamA'] == US else 1, agg)
    if a.ours: show('ours ' + '+'.join(a.ours), agg)
    cat = [json.loads(l) for l in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines()]
    for t in a.top:
        g = collections.Counter(); n = 0
        for r in cat:
            if r['map'] != a.map or t not in (r['teamA'], r['teamB']) or r['created'] < '2026-10-15': continue
            p = ROOT / 'work/topdb/decoded' / f"{r['match']}.json"
            if not p.exists(): continue
            use(json.loads(p.read_text()), 0 if r['teamA'] == t else 1, g); n += 1
            if n >= 40: break
        show(t, g)


main()
