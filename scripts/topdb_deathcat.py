#!/usr/bin/env python3
"""Categorise our deaths by what the champion did in its last 4 rounds.

Usage: python3 scripts/topdb_deathcat.py VERSION [VERSION ...]
fleeing: mostly moves, hit by enemies, no hits back; fighting: hit champions;
farming: hit camps; idle: neither moved nor hit. Also allies within 4 and
enemies within 5 at death-2, and the gems lost.
"""
import collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from server_eval import matches, US
from topdb_analyze import CH


def main():
    for ver in sys.argv[1:]:
        cat = collections.Counter()
        gems = collections.Counter()
        n = 0
        for m in matches(ver):
            f = ROOT / 'work/topdb/decoded' / f"{m['match']}.json"
            if not f.exists():
                continue
            d = json.loads(f.read_text())
            n += 1
            side = 0 if m['teamA'] == US else 1
            champs = {c['id']: c for c in d['champs']}
            idx = {c['id']: i for i, c in enumerate(d['champs'])}
            frames = {x[0]: x[1] for x in d['frames']}
            acts = collections.defaultdict(list)
            for a in d['acts']:
                acts[(a[0], a[1])].append(a)
            for rnd, cid, lost, k, kind in d['deaths']:
                if cid not in champs or champs[cid]['team'] != side or champs[cid]['type'] == 3:
                    continue
                c = collections.Counter()
                for r in range(rnd - 4, rnd + 1):
                    for a in acts.get((r, cid), []):
                        if a[2] in (5, 6) and a[8] == 1: c['champ'] += 1
                        elif a[2] in (5, 6) and a[8] == 2: c['camp'] += 1
                        elif a[2] == 4: c['move'] += 1
                        elif a[2] == 11: c['recall'] += 1
                        elif a[2] == 12: c['tribute'] += 1
                if c['champ']: k_ = 'fighting'
                elif c['camp']: k_ = 'farming'
                elif c['recall'] or c['tribute']: k_ = 'channel'
                elif c['move'] >= 2: k_ = 'fleeing/moving'
                else: k_ = 'idle'
                fr = frames.get(rnd - 2)
                al = en = 0
                if fr and fr[idx[cid]]:
                    s = fr[idx[cid]]
                    for c2, i in idx.items():
                        t = fr[i]
                        if c2 == cid or not t or not t[4]: continue
                        dd = max(abs(t[0] - s[0]), abs(t[1] - s[1]))
                        if champs[c2]['team'] == side and dd <= 4: al += 1
                        if champs[c2]['team'] != side and dd <= 5: en += 1
                cat[k_] += 1
                cat[f'{k_}|alone' if al == 0 else f'{k_}|with'] += 1
                gems[k_] += lost
        tot = sum(v for k, v in cat.items() if '|' not in k)
        print(f'== {ver}: {tot} deaths (no Cassi) in {n} games')
        for k in ('fighting', 'farming', 'fleeing/moving', 'idle', 'channel'):
            print(f"   {k:15s} {cat[k]*100//max(1,tot):3d}%  alone {cat[k+'|alone']:3d} with-ally {cat[k+'|with']:3d}  gems lost {gems[k]}")


if __name__ == '__main__':
    main()
