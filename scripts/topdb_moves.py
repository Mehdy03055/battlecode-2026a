#!/usr/bin/env python3
"""Why do champions walk? Classify every move step (r<=300) by purpose:
deposit (toward the nearest altar while carrying gems), shop (toward home with >=90 gold),
heal (toward home below 70% hp), flee (an enemy champion within 6 and moving away), travel (rest).
Usage: python3 scripts/topdb_moves.py MAP --ours VER [VER..] --top TEAM [--top TEAM]
"""
import argparse, collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from server_eval import matches, US
from topdb_analyze import MapInfo


def classify(d, side, mi, agg):
    champs = {c['id']: c for c in d['champs']}
    idx = {c['id']: i for i, c in enumerate(d['champs'])}
    fr = {f[0]: f[1] for f in d['frames']}
    spawnA = [(x, y) for y, row in enumerate(mi.grid) for x, ch in enumerate(row) if ch == 'S']
    home = spawnA if side == 0 else [mi.mirror(p) for p in spawnA]
    cheb = lambda a, b: max(abs(a[0] - b[0]), abs(a[1] - b[1]))
    for r, a, k, fx, fy, tx, ty, sl, tk, tid in d['acts']:
        if k != 4 or r > 300 or r < 5 or champs.get(a, {}).get('team') != side or a not in idx: continue
        s = fr.get(r, [None] * 40)[idx[a]] if r in fr else None
        if not s: continue
        hp = s[2] / max(1, s[3]); gems = s[5]; gold = s[6]
        dh0 = min(cheb((fx, fy), h) for h in home); dh1 = min(cheb((tx, ty), h) for h in home)
        da0 = min(cheb((fx, fy), al) for al in mi.altars); da1 = min(cheb((tx, ty), al) for al in mi.altars)
        en = [fr[r][idx[e]] for e, c in champs.items() if c['team'] != side and fr[r][idx[e]] and fr[r][idx[e]][4]]
        near = [e for e in en if cheb((e[0], e[1]), (fx, fy)) <= 6]
        if gems > 0 and da1 < da0: kind = 'deposit'
        elif dh1 < dh0 and gold >= 90 and hp > 0.7: kind = 'shop'
        elif dh1 < dh0 and hp <= 0.7: kind = 'heal/flee-home'
        elif near and min(cheb((e[0], e[1]), (tx, ty)) for e in near) > min(cheb((e[0], e[1]), (fx, fy)) for e in near): kind = 'flee'
        elif near: kind = 'toward-enemy'
        else: kind = 'travel'
        agg[kind] += 1
        agg['n'] += 1


def show(name, agg):
    n = agg['n'] or 1
    print(f"{name:26s} n={n:5d} " + ' '.join(f"{k} {agg[k]*100//n}%" for k in ('travel', 'deposit', 'shop', 'heal/flee-home', 'flee', 'toward-enemy')))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('map'); ap.add_argument('--ours', nargs='*', default=[]); ap.add_argument('--top', action='append', default=[])
    a = ap.parse_args()
    mi = MapInfo(a.map)
    agg = collections.Counter()
    for v in a.ours:
        for m in matches(v):
            if m['map'] != a.map: continue
            d = json.loads((ROOT / 'work/topdb/decoded' / f"{m['match']}.json").read_text())
            classify(d, 0 if m['teamA'] == US else 1, mi, agg)
    if a.ours: show('ours ' + '+'.join(a.ours), agg)
    cat = [json.loads(l) for l in (ROOT / 'work/topdb/catalog.jsonl').read_text().splitlines()]
    for t in a.top:
        g = collections.Counter(); n = 0
        for r in cat:
            if r['map'] != a.map or t not in (r['teamA'], r['teamB']) or r['created'] < '2026-10-15': continue
            p = ROOT / 'work/topdb/decoded' / f"{r['match']}.json"
            if not p.exists(): continue
            classify(json.loads(p.read_text()), 0 if r['teamA'] == t else 1, mi, g); n += 1
            if n >= 30: break
        show(t, g)


main()
