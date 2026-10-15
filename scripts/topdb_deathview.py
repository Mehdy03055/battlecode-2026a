#!/usr/bin/env python3
"""Show the rounds before each of our deaths: every champion within 8 tiles of
the victim, with hp and actions (A=hit champ, a=hit camp, sN=spell, m=move, r=recall).

Usage: python3 scripts/topdb_deathview.py VERSION [--n 6] [--before 8] [--map corners]
"""
import argparse, collections, json, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from server_eval import matches, US
from topdb_analyze import CH


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ver')
    ap.add_argument('--n', type=int, default=6)
    ap.add_argument('--before', type=int, default=8)
    ap.add_argument('--map')
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    random.seed(a.seed)
    pool = []
    for m in matches(a.ver):
        if a.map and m['map'] != a.map:
            continue
        f = ROOT / 'work/topdb/decoded' / f"{m['match']}.json"
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        side = 0 if m['teamA'] == US else 1
        champs = {c['id']: c for c in d['champs']}
        for x in d['deaths']:
            if x[1] in champs and champs[x[1]]['team'] == side and champs[x[1]]['type'] != 3:
                pool.append((m, d, side, x))
    for m, d, side, (rnd, cid, lost, killer, kind) in random.sample(pool, min(a.n, len(pool))):
        champs = {c['id']: c for c in d['champs']}
        idx = {c['id']: i for i, c in enumerate(d['champs'])}
        frames = {f[0]: f[1] for f in d['frames']}
        acts = collections.defaultdict(str)
        for r, actor, kind_, fx, fy, tx, ty, slot, tk, tid in d['acts']:
            c = {4: 'm', 11: 'r', 12: 'T'}.get(kind_, '')
            if kind_ == 5:
                c = 'A' if tk == 1 else 'a'
            if kind_ == 6:
                c = f"s{slot}" + ('!' if tk == 1 else '')
            acts[(r, actor)] += c
        print(f"#### {m['map']} {m['match'][:8]} r{rnd}: our {CH[champs[cid]['type']]} dies ({lost} gems); opp {m['teamB'] if side == 0 else m['teamA']}")
        v0 = frames.get(rnd - a.before)
        for r in range(rnd - a.before, rnd + 1):
            fr = frames.get(r)
            if not fr or not fr[idx[cid]]:
                continue
            me = fr[idx[cid]]
            parts = []
            for c2, i in sorted(idx.items(), key=lambda kv: champs[kv[0]]['team'] != side):
                s = fr[i]
                if not s or not s[4] or max(abs(s[0] - me[0]), abs(s[1] - me[1])) > 8:
                    continue
                tag = ('*' if c2 == cid else '') + ('' if champs[c2]['team'] == side else '~')
                parts.append(f"{tag}{CH[champs[c2]['type']][:4]}({s[0]},{s[1]}){s[2]}{'/'+acts[(r, c2)] if acts[(r, c2)] else ''}")
            print(f"  r{r}: " + ' '.join(parts))


if __name__ == '__main__':
    main()
